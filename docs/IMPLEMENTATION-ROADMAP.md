# binesh-os — Implementation Roadmap

**Canonical implementation roadmap** · 2026-12-14 · **NOT ASSESSED**

Repository: `binesheb/binesh-os`. Establish actual product scope, lifecycle, user groups, platforms, integrations, data classification and constraints from repository evidence; leave unknowns unassessed.

## Standards baseline

- Secure SDLC: [NIST SSDF SP 800-218 v1.1](https://csrc.nist.gov/pubs/sp/800/218/final).
- Web/API controls where applicable: [OWASP ASVS 5.0.0](https://asvs.owasp.org/), [OWASP Top 10](https://owasp.org/www-project-top-ten/) and [Cheat Sheets](https://cheatsheetseries.owasp.org/); choose verification level by risk.
- Weakness classification: [CWE](https://cwe.mitre.org/).
- Supply-chain security: [SLSA v1.2](https://slsa.dev/spec/v1.2/) and [OpenSSF Scorecard](https://scorecard.dev/).
- OS/container/network/device hardening: applicable [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks) and vendor guidance.
- Tailor to desktop, mobile, embedded, network, library, data or documentation scope; no compliance certification is implied.

## Requirements and design traceability

- [ ] Identify authoritative PRD; record PRD NOT PRESENT if absent and whether required.
- [ ] Trace requirements to code/configuration, tests and acceptance evidence.
- [ ] Resolve stale or contradictory documentation; keep one authoritative source per topic.
- [ ] Document architecture, interfaces, data flows, trust boundaries, threat model and ADRs.
- [ ] Link related project, security, release and operations documents.

## Phased delivery

| Phase | Deliverable / gate | Status |
|---|---|---|
| P0 Discovery | Repo/PRD/source/test/dependency/CI/deployment/doc inventory | NOT ASSESSED |
| P1 Design | Architecture, threat model, data flow, ADRs, acceptance criteria | NOT ASSESSED |
| P2 Foundation | Reproducible build, config/secrets, CI and test harness | NOT ASSESSED |
| P3 Implementation | Traceable features and acceptance tests | NOT ASSESSED |
| P4 Assurance | Security, dependency, static, integration, resilience/recovery tests | NOT ASSESSED |
| P5 Release | Version, notes, SBOM, provenance/signing where feasible, deploy/rollback | NOT ASSESSED |
| P6 Operations | Monitoring, backups/restore, support and vulnerability response | NOT ASSESSED |

## Security and privacy

- [ ] Threat model assets, attack surface, trust boundaries and abuse cases.
- [ ] Review authentication, authorization, least privilege and isolation where applicable.
- [ ] Validate input/output, injection, file processing and abuse/rate controls.
- [ ] Scan secrets and protect credentials across source, logs, images, CI and artifacts.
- [ ] Review encryption, key/certificate lifecycle, data minimization, retention, deletion and audit logs.
- [ ] Review dependencies, provenance, licenses, patch policy, CI permissions, branch protection and workflow pinning.
- [ ] Review host/container/network exposure, service accounts, filesystem permissions and backup/recovery.
- [ ] For firmware/devices: enrollment, debug interfaces, secure boot, signed OTA and anti-rollback as applicable.
- [ ] Findings need stable ID, severity, confidence, exact path/line, evidence, impact, control mapping, fix, verification and residual risk.

## Quality and production gates

- [ ] Unit, integration, end-to-end and negative/authorization tests as applicable.
- [ ] Static analysis, lint/type checks, SCA, license and secret scans.
- [ ] IaC/container/device/configuration scans where relevant.
- [ ] SBOM and artifact integrity/provenance; signing where supported.
- [ ] Compatibility, performance, accessibility and resilience checks as relevant.
- [ ] Migration, backup/restore, rollback and DR rehearsal for stateful systems.
- [ ] Release requires CI evidence and no unresolved release-blocking findings.

## Deployment, operations and docs

Document install/configuration, prerequisites, ports/network flows, secret provisioning, persistence, migrations, health checks, logs/metrics/alerts, backup/restore, upgrades, rollback, support and EOL. Maintain authoritative PRD, architecture/ADR, SECURITY, testing, installation, operations/recovery and troubleshooting docs as needed; cross-link and avoid duplicate instructions.

## Task register

Statuses: **NOT ASSESSED, OPEN, PLANNED, IN PROGRESS, BLOCKED, FIXED—UNVERIFIED, VERIFIED, ACCEPTED RISK**. VERIFIED only with implemented fix, test/evidence, reviewer and date. Accepted risk requires rationale, approver and review date.

| ID | Task | Priority | Status | Acceptance evidence |
|---|---|---|---|---|
| ENG-001 | Complete repo and requirements baseline | High | NOT ASSESSED | Inventory and traceability |
| SEC-001 | Threat model and security assessment | High | NOT ASSESSED | Threat model and mapped tests |
| QA-001 | Automated quality/security gates | High | NOT ASSESSED | CI reports |
| OPS-001 | Deployment/rollback/recovery validation | High | NOT ASSESSED | Rehearsal or justified N/A |

Each finding records confidence, path/line, evidence, impact, standard mapping, remediation, verification, dependency, known owner and residual risk.

## Change control

Safe documentation changes may proceed. Production, credentials, personal data, network exposure, firmware, destructive migrations and persistent storage changes require explicit approval, backup, change plan and rollback. Never claim unverified fixes. Review every audit cycle and preserve history.

## Review log

| Date | Result |
|---|---|
| 2026-12-14 | Standard roadmap created; project-specific state NOT ASSESSED pending evidence-based review |


## Product status and scope

The existing [ROADMAP.md](../ROADMAP.md) is a short navigation pointer to [IMPLEMENTATION_STATUS.md](../IMPLEMENTATION_STATUS.md), not a duplicate implementation/security register. Preserve the implementation status checklist as the feature-progress source and use this document for engineering governance and release evidence.

## Risk register and release exit criteria — 2026-12-17

### Risk register
| Risk | Severity | Status | Required evidence |
|---|---|---|---|
| Firmware update authenticity, rollback and anti-downgrade behavior | High | NOT ASSESSED | Signed firmware verification, version policy and failed-update recovery tests |
| Device identity, enrollment and command authorization | High | NOT ASSESSED | Threat model and negative authorization tests |
| Secret/key provisioning and storage on device | High | NOT ASSESSED | Key lifecycle design and hardware-backed or platform-appropriate protection evidence |
| OTA/network availability and recovery | Medium | NOT ASSESSED | Interrupted update, reconnect and rollback tests |
| Build provenance and dependency integrity | Medium | NOT ASSESSED | Reproducible build, dependency inventory, SBOM and provenance |

### Lifecycle and measurable release gates
Treat this as embedded/device software, not a web application by default. Apply NIST SSDF, CWE, SLSA/OpenSSF supply-chain practices and relevant Espressif/ESP-IDF and hardware-vendor guidance. OWASP ASVS is applicable only to any separately shipped web/API dashboard and must have its own documented verification level. Release gates include firmware build reproducibility, unit/hardware-in-loop tests where available, static analysis, dependency and license review, secret scan, SBOM, signed firmware where supported, secure boot/flash encryption assessment where supported by target hardware, OTA interruption/rollback tests and documented field recovery.

### Ownership and residual risk
Owners and target dates remain unassigned unless stated in the task register. These risks are NOT ASSESSED; this documentation update is not evidence of device testing or secure-boot verification.


### Lifecycle script review — 2026-12-25

BOS-UPD-001 (medium, FIXED—UNVERIFIED): update checks all untracked and tracked changes, verifies expected origin, invokes bootstrap explicitly and uses non-overwriting rollback (`git reset --keep`), reporting that dependency state is not rolled back. Acceptance: clean main fast-forward, dirty/untrusted rejection, synthetic bootstrap failure rollback without destroying user work. Portable test / host verification pending; runtime artifact rollback and firmware OTA gates remain OPEN. Reviewer: ChatGPT, 2026-12-25.

BOS-UPD-001 CI #97: Python jobs passed, ESP32 build failed because PlatformIO looked at root src rather than configured platforms/esp32/src. Corrected project-level `src_dir` (https://docs.platformio.org/en/latest/projectconf/sections/platformio/options/directory/src_dir.html), no firmware source changes or flash. Recheck exact CI before claiming build readiness.

- Follow-up CI #98 https://github.com/binesheb/binesh-os/actions/runs/51782705040: Python 3.10/3.11 jobs passed; ESP32 build still running at observation. Source path fix/actual update script runtime not yet fully verified. No device flashing or release.

- Final exact-commit evidence: CI #98, run 51782705040, succeeded on 768f29316bf995695bbf47798397e563ab4eb268 (Python 3.10/3.11 checks and ESP32 compile). PlatformIO source-path correction is VERIFIED for CI build only. BOS-UPD-001 remains FIXED—UNVERIFIED for actual updater execution, local working-tree preservation, rollback dependency recovery and physical device/OTA/flash qualification; no deployment, release or device flashing was performed. Reviewer: ChatGPT, 2026-12-25.

### BOS-UPD-001A — exact fetched main and local divergence refusal (2027-01-01)

Existing BOS-UPD-001 and UPDATE.md main-only update requirements. Before this correction, `git merge --ff-only origin/main` could accept a local-ahead branch as already current and depended on the configured tracking refspec. The updater now pins the actual fetched main commit, rejects local-ahead/diverged history and checks the branch and clean worktree again before merging. Existing bootstrap and non-overwriting rollback remain unchanged. Source d69e643956cd84a1820494172fbcd0adf74c58a3; [CI 53085591078](https://github.com/binesheb/binesh-os/actions/runs/53085591078) passed on Python 3.10 and 3.11 (11 tests each, including seven new disposable real-Git updater rehearsals: current, custom-refspec fast-forward, ahead, diverged, dirty, unexpected origin and bootstrap failure/source rollback). Test substitutes only origin identity and bootstrap; no network dependency download or actual system/firmware update. ESP32 build and artifact checksum verification passed; release job skipped, no tag, flash or OTA. VERIFIED for isolated source updater execution and CI only. Dependency environment recovery, actual Raspberry Pi target, OTA/signing, hardware acceptance and runtime health checks remain open.
