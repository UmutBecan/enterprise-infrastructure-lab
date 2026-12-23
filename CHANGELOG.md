# Changelog

Keep a Changelog format; Semantic Versioning for tagged releases. Dates are Europe/Istanbul.

## [Unreleased]
### Removed
- Compiled Python files (`__pycache__`), which held absolute paths from the author's machine; `.gitignore` keeps them out.
### Changed
- `tools/` is listed as MIT software in the license scope, as the v0.1.0 release notes already said. The FAQ names all code.
- README: the first line names the restore drill, the quick start clones the repository first, and an author section is added. CONTRIBUTING no longer carries an internal note or points to a missing file.
- One support address is used everywhere.
- The layer and topology diagrams are redrawn as images with light, dark and phone versions; the remaining Mermaid diagrams follow the reader's theme. The unused source copies in `docs/diagrams/` are removed.

## [0.1.0] - 2026-12-13
### Changed
- Documents are now licensed under CC BY 4.0 (attribution required); software stays MIT in `LICENSE-CODE`. Added ATTRIBUTION.md. Earlier copies remain under MIT for those who received them.
### Added
- `docs/backup-capacity-incident.md`: an anonymized backup-on-a-full-disk incident, the guard-script defects, and why a fixed free-space threshold is not a capacity plan.
- `tools/backup_preflight.py` with tests: refuses to start a backup job unless free space covers the last archive x 1.3 plus a reserve.
- Restore drill evidence: `--evidence` writes a sealed JSON record (measured RTO, simulated RPO, targets from `examples/backup/recovery-objectives.json`, SHA-256 or HMAC-SHA256 seal); `tools/verify_evidence.py` verifies it; auditor mapping in `docs/backup-recovery.md`.
- CONTRIBUTING, SECURITY, FAQ and known limitations, MIT license file (where missing), CI workflow draft.
- scripts/check_redaction.py with tests: flags IPv4 addresses outside RFC 5737 ranges and e-mail addresses.
