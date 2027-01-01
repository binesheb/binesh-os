"""Rehearse the real updater using disposable Git repositories; no network or pip."""
import os
from pathlib import Path
import shutil
import subprocess

import pytest

UPDATER = Path(__file__).resolve().parents[1] / "tools" / "update.sh"
GIT = shutil.which("git")
pytestmark = pytest.mark.skipif(GIT is None or shutil.which("bash") is None, reason="Git and Bash required")


@pytest.fixture
def checkout(tmp_path):
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="Updater Test", GIT_AUTHOR_EMAIL="test@example.invalid",
               GIT_COMMITTER_NAME="Updater Test", GIT_COMMITTER_EMAIL="test@example.invalid")
    marker = tmp_path / "bootstrap-marker"
    env["MARKER"] = str(marker)
    env["BOOTSTRAP_FAIL"] = "0"

    def git(cwd, *args):
        return subprocess.run([GIT, *args], cwd=cwd, env=env, check=True,
                              text=True, capture_output=True).stdout.strip()

    remote = tmp_path / "remote"
    remote.mkdir()
    git(remote, "init", "-b", "main")
    (remote / "tools").mkdir()
    shutil.copyfile(UPDATER, remote / "tools" / "update.sh")
    (remote / "tools" / "bootstrap.sh").write_text(
        '#!/usr/bin/env bash\nprintf validated > "$MARKER"\nexit "$BOOTSTRAP_FAIL"\n'
    )
    (remote / "revision.txt").write_text("initial\n")
    git(remote, "add", ".")
    git(remote, "commit", "-m", "initial")
    local = tmp_path / "local"
    git(tmp_path, "clone", str(remote), str(local))
    # Simulate a canonical origin identity; every fetch/merge/ref operation still uses real
    # local Git and the disposable clone. No external GitHub access is performed.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    wrapper = bin_dir / "git"
    wrapper.write_text(
        '#!/usr/bin/env bash\n'
        'if [[ "$*" == "remote get-url origin" ]]; then\n'
        '  printf "%s\\n" "${TEST_ORIGIN:-https://github.com/binesheb/binesh-os.git}"\n'
        'else\n'
        '  exec "$REAL_GIT" "$@"\n'
        'fi\n'
    )
    wrapper.chmod(0o755)
    env["PATH"] = str(bin_dir) + os.pathsep + env["PATH"]
    env["REAL_GIT"] = GIT

    def commit(cwd, name, text):
        (cwd / name).write_text(text)
        git(cwd, "add", name)
        git(cwd, "commit", "-m", name)
        return git(cwd, "rev-parse", "HEAD")

    def update():
        return subprocess.run(["bash", "tools/update.sh"], cwd=local, env=env,
                              text=True, capture_output=True)

    return remote, local, marker, env, git, commit, update


def test_current_main_is_noop(checkout):
    remote, local, marker, _, git, _, update = checkout
    before = git(local, "rev-parse", "HEAD")
    result = update()
    assert result.returncode == 0, result.stderr
    assert "already up to date" in result.stdout
    assert git(local, "rev-parse", "HEAD") == before
    assert not marker.exists()


def test_fast_forward_uses_actual_fetched_main_even_with_custom_refspec(checkout):
    remote, local, marker, _, git, commit, update = checkout
    target = commit(remote, "revision.txt", "updated\n")
    git(local, "config", "remote.origin.fetch", "+refs/heads/other:refs/remotes/origin/other")
    result = update()
    assert result.returncode == 0, result.stderr
    assert git(local, "rev-parse", "HEAD") == target
    assert marker.read_text() == "validated"


@pytest.mark.parametrize("remote_changed", [False, True])
def test_local_ahead_or_diverged_is_rejected(checkout, remote_changed):
    remote, local, marker, _, git, commit, update = checkout
    before = commit(local, "local-only.txt", "local work\n")
    if remote_changed:
        commit(remote, "revision.txt", "updated\n")
    result = update()
    assert result.returncode == 2
    assert "ahead of or diverged" in result.stderr
    assert git(local, "rev-parse", "HEAD") == before
    assert (local / "local-only.txt").read_text() == "local work\n"
    assert not marker.exists()


def test_dirty_checkout_refuses_update(checkout):
    remote, local, marker, _, git, commit, update = checkout
    before = git(local, "rev-parse", "HEAD")
    (local / "unsaved.txt").write_text("preserve\n")
    commit(remote, "revision.txt", "updated\n")
    result = update()
    assert result.returncode == 2
    assert git(local, "rev-parse", "HEAD") == before
    assert (local / "unsaved.txt").read_text() == "preserve\n"
    assert not marker.exists()


def test_unexpected_origin_refuses_update(checkout):
    remote, local, marker, env, git, commit, update = checkout
    before = git(local, "rev-parse", "HEAD")
    env["TEST_ORIGIN"] = "https://example.invalid/other.git"
    commit(remote, "revision.txt", "updated\n")
    result = update()
    assert result.returncode == 2
    assert "Unexpected origin" in result.stderr
    assert git(local, "rev-parse", "HEAD") == before
    assert not marker.exists()


def test_bootstrap_failure_rolls_back_source(checkout):
    remote, local, marker, env, git, commit, update = checkout
    before = git(local, "rev-parse", "HEAD")
    commit(remote, "revision.txt", "updated\n")
    env["BOOTSTRAP_FAIL"] = "1"
    result = update()
    assert result.returncode == 1
    assert "Source rolled back" in result.stderr
    assert git(local, "rev-parse", "HEAD") == before
    assert (local / "revision.txt").read_text() == "initial\n"
    assert marker.exists()
