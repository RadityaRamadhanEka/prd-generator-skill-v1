# PRD Generator (Engineering-Grade Agent Skill) — v1

Custom AI Agent Skill (`SKILL.md`) untuk **Software Engineer** yang menghasilkan **PRD (Project Requirements Document)** terstruktur, siap diimplementasikan, dan dilengkapi audit kualitas teknis sebelum masuk tahap coding.

Kompatibel dengan **Google Antigravity**, **Claude Code**, **Cursor**, **Windsurf**, **OpenCode**, dan agen lain yang mendukung standar `SKILL.md`.

---

## Struktur PRD Wajib (6 Bab Inti)

Setiap PRD yang dihasilkan oleh skill ini dijamin mencakup minimal 6 bagian utama berikut:

1. **Overview**
   - Latar belakang & masalah
   - Tujuan & metrik keberhasilan (SMART Goals / KPI)
   - Target pengguna & peran (*actors*)
2. **Requirements**
   - **Persyaratan Fungsional** (`FR-XX`) + *Acceptance Criteria* (*Given / When / Then*)
   - **Persyaratan Non-Fungsional** (`NFR-XX`) yang kuantitatif (latency, skalabilitas, keamanan, reliabilitas, observabilitas, UTC & mata uang presisi)
   - **Batasan** (`CON-XX`) + *Three-Sided Scope Matrix* (`DO`, `SKIPPED-FOR-NOW`, `WON'T-DO`)
3. **Core Features (Bertahap per Fase)**
   - Pembagian fitur terstruktur ke **Fase 1, Fase 2, Fase 3, Fase 4**, dst. (contoh: *Katalog & Keranjang → Checkout & Pelacakan → Riwayat & Chat → Kelola Toko & Akun*)
4. **User Flow**
   - Alur *end-to-end* per peran utama (termasuk skenario gagal / *edge case*) dengan diagram Mermaid
   - **Urutan rilis sesuai fase** beserta dependensi teknis & *Exit Criteria*
5. **Architecture**
   - Gambaran sistem (diagram Mermaid), tech stack, batas modul, kontrak API/webhook utama, dan keamanan/ketahanan (`ARCH-SEC`)
6. **Skema Database**
   - Entity-Relationship Diagram (Mermaid `erDiagram`)
   - Ringkasan relasi & kebijakan `ON DELETE`
   - DDL SQL siap pakai (tipe presisi untuk uang, `TIMESTAMPTZ` UTC, `CHECK`, `UNIQUE`, `INDEX`)
   - Aturan *price/product snapshot* & *soft delete*

---

## Struktur Repositori

```text
PRD GENERATOR - V1/
├── .agents/
│   └── skills.json                      # Registrasi otomatis skill untuk Antigravity workspace
├── docs/
│   └── github-research.md               # Hasil riset & perbandingan repo skill PRD di GitHub
├── scripts/
│   └── install-global.ps1               # Script PowerShell untuk sync skill ke ~/.gemini/config/skills/
├── skills/
│   └── prd-generator/
│       ├── SKILL.md                     # Instruksi utama & workflow 5 tahap
│       └── references/
│           ├── prd-template.md          # Master template 6 bab PRD
│           ├── quality-checklist.md     # Minesweeper audit checklist (pre-engineering gate)
│           └── example-ecommerce.md     # Contoh pemetaan proyek e-commerce 4 fase
└── README.md
```

---

## Cara Menggunakan

### 1. Buka sebagai Workspace di Antigravity (Otomatis Terdeteksi)
File `.agents/skills.json` sudah mendaftarkan folder `skills/`. Cukup buka folder proyek ini sebagai workspace di Antigravity.

### 2. Install Global di Antigravity (Berlaku di Semua Proyek)
Jalankan script PowerShell berikut agar skill disalin ke `C:\Users\<USER>\.gemini\config\skills\prd-generator`:

```powershell
.\scripts\install-global.ps1
```

### 3. Pakai di Claude Code / Cursor / Tool Lain
Salin folder `skills/prd-generator/` ke:
- **Claude Code**: `.claude/skills/prd-generator/` (project) atau `~/.claude/skills/prd-generator/` (global)
- **Universal Agent Skills**: `.agents/skills/prd-generator/`

### Contoh Prompt
> *"Buatkan PRD pakai skill `prd-generator` untuk aplikasi [nama/deskripsi sistem], target stack [Next.js + Go + PostgreSQL]."*

---

## Referensi & Roadmap
- Hasil riset & perbandingan repo GitHub: [docs/github-research.md](./docs/github-research.md)
- Rencana pengembangan (v1.1 & v2.0): [docs/ROADMAP.md](./docs/ROADMAP.md)
