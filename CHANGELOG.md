# Changelog

Semua perubahan penting pada proyek **PRD Generator Skill** didokumentasikan di file ini.

Format mengacu pada [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) dan [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Planned
- GitHub Actions CI workflow (`.github/workflows/validate.yml`)
- Unit test suite (`tests/test_validate_prd.py`)
- Multi-dialect database schema support (`Prisma`, `Drizzle ORM`, `MySQL`)
- PRD-to-Tasks handoff (`tasks.md`) & domain presets

---

## [1.1.0] - 2026-12-02

### Added
- Script validator deterministik zero-dependency `skills/prd-generator/scripts/validate_prd.py` untuk mengecek urutan 6 bab, placeholder tertinggal, jebakan DDL SQL, sintaks Mermaid, dan traceability ID (`--strict`, `--json`).
- Dukungan **Brownfield Mode** (`[EXISTING]`, `[NEW]`, `[ALTER]`) dan **Review / Audit Mode** di `skills/prd-generator/SKILL.md`.
- Opsi `specs/SECURITY.md` pada **Split Spec Mode**.
- **State Transition Matrix (`stateDiagram-v2`)**, **Standard Error Code Catalog**, dan **Verification / Test Strategy per Fase** di `references/prd-template.md`.
- Contoh PRD penuh 6 bab di `examples/ecommerce-prd.md` (lulus `validate_prd.py --strict`).
- Kelengkapan open-source & cross-platform: `LICENSE` (MIT), `.gitignore`, `CONTRIBUTING.md`, dan `scripts/install-global.sh`.

### Changed
- Memperbarui `references/quality-checklist.md` dan `README.md` agar selaras dengan validator otomatis dan mode kerja baru.
- Memperbarui `docs/ROADMAP.md` dengan status v1.1 dan rencana v2.0.

---

## [1.0.0] - 2026-12-01

### Added
- Rilis awal custom skill `prd-generator` (`SKILL.md`) dengan workflow 5 tahap dan struktur wajib 6 bab (*Overview, Requirements, Core Features, User Flow, Architecture, Skema Database*).
- Master template `references/prd-template.md`, checklist *Minesweeper Audit* `references/quality-checklist.md`, dan referensi contoh `references/example-ecommerce.md`.
- Registrasi workspace `.agents/skills.json` serta installer Windows `scripts/install-global.ps1`.
- Dokumentasi awal `README.md`, `docs/github-research.md`, dan `docs/ROADMAP.md`.
