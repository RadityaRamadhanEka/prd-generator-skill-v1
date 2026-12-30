# PRD Generator (Engineering-Grade Agent Skill) — v1.1

[![Validate PRD Skill](https://github.com/RadityaRamadhanEka/prd-generator-skill-v1/actions/workflows/validate.yml/badge.svg)](https://github.com/RadityaRamadhanEka/prd-generator-skill-v1/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

Custom AI Agent Skill (`SKILL.md`) untuk **Software Engineer** yang menghasilkan, memperbarui, dan mengaudit **PRD (Project Requirements Document)** terstruktur, siap diimplementasikan, dan tervalidasi secara deterministik sebelum masuk tahap coding.

Kompatibel dengan **Google Antigravity**, **Claude Code**, **Cursor**, **Windsurf**, **OpenCode**, dan agen lain yang mendukung standar `SKILL.md`.

---

## Fitur Utama
- **3 Mode Kerja**:
  - **Greenfield Mode**: Pembuatan PRD dari nol untuk proyek baru.
  - **Brownfield Mode**: Memindai codebase yang sudah berjalan dan menandai komponen `[EXISTING]`, `[NEW]`, `[ALTER]`.
  - **Review / Audit Mode**: Memvalidasi `PRD.md` yang sudah ada menggunakan validator otomatis & checklist engineering.
- **Deterministic PRD Linter (`validate_prd.py`)**: Script Python zero-dependency untuk mengecek struktur 6 bab, placeholder tertinggal, jebakan DDL SQL (`FLOAT` uang, `TIMESTAMP` non-UTC, FK tanpa `ON DELETE`), sintaks Mermaid, dan traceability ID.
- **Mode Output Fleksibel**: Dokumen tunggal `PRD.md` atau **Split Spec Mode** (`specs/PRD.md`, `specs/ARCHITECTURE.md`, `specs/DATABASE.md`, opsional `specs/SECURITY.md`).

---

## Struktur PRD Wajib (6 Bab Inti)

1. **Overview** — Latar belakang, SMART goals/KPI, peran aktor.
2. **Requirements** — Persyaratan Fungsional (`FR-XX` + *Given/When/Then*), Persyaratan Non-Fungsional (`NFR-XX` kuantitatif), Batasan (`CON-XX`) + *Three-Sided Scope Matrix* (`DO`, `SKIPPED-FOR-NOW`, `WON'T-DO`).
3. **Core Features (Bertahap per Fase)** — Pembagian fitur per Fase 1, 2, 3, 4, dst. + *State Transition Matrix* (`stateDiagram-v2`).
4. **User Flow** — Alur *end-to-end* per peran (Mermaid flowchart) + urutan rilis sesuai fase + *Verification / Test Strategy*.
5. **Architecture** — Gambaran sistem (Mermaid), tech stack, batas modul/API, *Standard Error Code Catalog*, keamanan (`ARCH-SEC`).
6. **Skema Database** — ERD Mermaid (`erDiagram`), ringkasan relasi & kebijakan `ON DELETE`, DDL SQL siap pakai, aturan snapshot historis & *soft delete*.

---

## Struktur Repositori

```text
PRD GENERATOR - V1/
├── .agents/
│   └── skills.json                      # Registrasi otomatis skill untuk Antigravity workspace
├── .github/
│   └── workflows/
│       └── validate.yml                 # CI GitHub Actions (unittest + validasi contoh & SKILL.md)
├── docs/
│   ├── github-research.md               # Hasil riset & perbandingan repo skill PRD di GitHub
│   └── ROADMAP.md                       # Roadmap pengembangan v1.0, v1.1, dan v2.0
├── examples/
│   └── ecommerce-prd.md                 # Contoh output PRD penuh 6 bab (lulus validate_prd.py --strict)
├── scripts/
│   ├── install-global.ps1               # Installer Windows (sync ke ~/.gemini/config/skills/)
│   └── install-global.sh                # Installer macOS/Linux (sync ke ~/.gemini/config/skills/)
├── skills/
│   └── prd-generator/
│       ├── SKILL.md                     # Instruksi utama, 3 mode kerja & workflow 5 tahap
│       ├── scripts/
│       │   └── validate_prd.py          # Validator deterministik Python (zero-dependency)
│       └── references/
│           ├── prd-template.md          # Master template 6 bab PRD
│           ├── schema-dialects.md       # Padanan skema MySQL 8.0, Prisma & Drizzle ORM
│           ├── quality-checklist.md     # Minesweeper audit checklist (pre-engineering gate)
│           └── example-ecommerce.md     # Ringkasan referensi proyek e-commerce 4 fase
├── tests/
│   ├── fixtures/
│   │   └── prd-broken.md                # Fixture uji PRD cacat
│   └── test_validate_prd.py             # Unit test validator PRD
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE                              # MIT License
└── README.md
```

---

## Cara Menggunakan

### 1. Buka sebagai Workspace di Antigravity (Otomatis Terdeteksi)
File `.agents/skills.json` sudah mendaftarkan folder `skills/`. Cukup buka folder proyek ini sebagai workspace di Antigravity.

### 2. Install Global di Antigravity (Berlaku di Semua Proyek)
**Windows (PowerShell):**
```powershell
.\scripts\install-global.ps1
```
**macOS / Linux:**
```bash
chmod +x ./scripts/install-global.sh
./scripts/install-global.sh
```

### 3. Validasi Manual File PRD
```bash
python skills/prd-generator/scripts/validate_prd.py examples/ecommerce-prd.md --strict
```

### 4. Pakai di Claude Code / Cursor / Tool Lain
Salin folder `skills/prd-generator/` ke:
- **Claude Code**: `.claude/skills/prd-generator/` (project) atau `~/.claude/skills/prd-generator/` (global)
- **Universal Agent Skills**: `.agents/skills/prd-generator/`

### Contoh Prompt
> *"Buatkan PRD pakai skill `prd-generator` untuk aplikasi [nama/deskripsi sistem], target stack [Next.js + Go + PostgreSQL]."*

---

## Referensi & Roadmap
- Hasil riset & perbandingan repo GitHub: [docs/github-research.md](./docs/github-research.md)
- Rencana pengembangan (v1.1 & v2.0): [docs/ROADMAP.md](./docs/ROADMAP.md)
