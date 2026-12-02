# Roadmap Pengembangan — PRD Generator Skill

Dokumen ini berisi rencana peningkatan **PRD Generator (`prd-generator`)** dari **v1.0** menuju **v1.1** dan **v2.0** berdasarkan hasil audit terhadap standar `agy-customizations` dan praktik terbaik ekosistem PRD skill di GitHub.

---

## Status Saat Ini: v1.0 (Baseline — Selesai)
- [x] `SKILL.md` dengan workflow 5 tahap (*Discovery → Scope Triage → Solution & Data Modeling → Penulisan → Minesweeper Audit*)
- [x] `references/prd-template.md` dengan struktur wajib 6 bab (*Overview, Requirements, Core Features, User Flow, Architecture, Skema Database*)
- [x] `references/quality-checklist.md` (Minesweeper audit gate)
- [x] `references/example-ecommerce.md` (ringkasan referensi 4 fase)
- [x] `.agents/skills.json`, `scripts/install-global.ps1`, `README.md`, `docs/github-research.md`
- [x] Repository terhubung dan di-push ke GitHub (`main`)

---

## Status: v1.1 (Reliability, Brownfield & Open-Source Ready — Selesai)

### 1. Deterministic PRD Validator (`skills/prd-generator/scripts/validate_prd.py`)
**Prioritas:** Tinggi  
**Tujuan:** Mengurangi ketergantungan pada review manual LLM dengan script Python zero-dependency untuk validasi otomatis file `PRD.md`.

**Checklist Implementasi:**
- [x] Cek keberadaan 6 heading wajib (`## 1. Overview` s/d `## 6. Skema Database`) dan urutan bab.
- [x] Deteksi placeholder yang belum diisi (`[...]`, `TBD`, `TODO`).
- [x] Audit blok SQL (`CREATE TABLE`):
  - Peringatkan jika kolom harga/uang (`price`, `amount`, `total`, `fee`, `discount`) memakai `FLOAT` atau `DOUBLE`.
  - Peringatkan jika kolom waktu memakai `TIMESTAMP` tanpa `TIMESTAMPTZ`.
  - Cek apakah `FOREIGN KEY` / `REFERENCES` memiliki klausa `ON DELETE`.
- [x] Cek sintaks dasar blok `mermaid` (deteksi HTML tag seperti `<br>` atau `<b>` di label).
- [x] Cek kelengkapan traceability ID (`FR-`, `NFR-`, `CON-`).
- [x] Integrasikan perintah `python ./scripts/validate_prd.py <path-to-prd.md>` ke **Tahap 5** di `SKILL.md`.

---

### 2. Dukungan Mode Kerja Lengkap di `SKILL.md`
**Prioritas:** Tinggi  
**Tujuan:** Membuat skill siap dipakai tidak hanya untuk proyek baru (*greenfield*), tapi juga proyek berjalan dan audit dokumen lama.

**Checklist Implementasi:**
- [x] **Greenfield Mode (Default)**: Pembuatan PRD dari ide/kebutuhan baru.
- [x] **Brownfield Mode (Existing Codebase)**:
  - Instruksi memindai manifest proyek (`package.json`, `go.mod`, `pyproject.toml`, `prisma/schema.prisma`, migrasi SQL, atau folder routes/controllers).
  - Penandaan komponen dengan tag `[EXISTING]`, `[NEW]`, dan `[ALTER]` pada Bab 5 (Architecture) dan Bab 6 (Skema Database).
- [x] **Review / Audit Mode**:
  - Alur khusus saat user memberikan `PRD.md` yang sudah ada: *Parse → Audit 6 Bab + Jalankan `validate_prd.py` + Cek `quality-checklist.md` → Daftar Temuan (Critical/Warning) → Opsi Patch/Rewrite*.
- [x] **Split Spec Mode (Update)**: Tambahkan opsi `specs/SECURITY.md` selain `PRD.md`, `ARCHITECTURE.md`, dan `DATABASE.md` untuk proyek skala besar.

---

### 3. Pengayaan Template Teknis (`references/prd-template.md`)
**Prioritas:** Sedang  
**Tujuan:** Menutup celah detail implementasi yang paling sering dibutuhkan engineer sebelum coding.

**Checklist Implementasi:**
- [x] **State Transition Matrix / `stateDiagram-v2`**: Bagian khusus di Bab 3 untuk entitas dengan siklus status (misal Order, Payment, Shipment) agar transisi ilegal terdokumentasi jelas.
- [x] **Standard Error Code Catalog**: Tabel kode error bisnis di Bab 5.3 beserta format payload error standar.
- [x] **Verification / Test Strategy per Fase**: Ringkasan skenario uji wajib per fase di Bab 4.3 (unit, integration, concurrency/race-condition test, webhook replay, IDOR check).

---

### 4. Kelengkapan Open-Source & Cross-Platform
**Prioritas:** Sedang  
**Tujuan:** Mempermudah kolaborasi dan pemakaian di Windows, macOS, maupun Linux.

**Checklist Implementasi:**
- [x] Tambah `LICENSE` (MIT License) di root repo.
- [x] Tambah `.gitignore` (OS & editor artifacts).
- [x] Tambah `scripts/install-global.sh` untuk pengguna macOS/Linux (pendamping `install-global.ps1`).
- [x] Tambah `CONTRIBUTING.md` singkat.
- [x] Tambah contoh output PRD penuh di `examples/ecommerce-prd.md` (lulus `validate_prd.py --strict`).

---

## Rencana Jangka Menengah: v2.0 (Automation, Dialects & Handoff)
- [ ] **CI Skill Linter (`.github/workflows/validate.yml`)**: Otomatis validasi YAML frontmatter `SKILL.md`, link relatif `references/`, dan unit test (`tests/`) untuk `validate_prd.py` pada setiap push/PR.
- [ ] **Multi-Dialect Database Support (`references/schema-dialects.md`)**: Opsi output schema selain PostgreSQL DDL (Prisma, Drizzle ORM, MySQL).
- [ ] **PRD-to-Tasks Handoff (`tasks.md`)**: Pemecahan otomatis Fase 1–N menjadi sprint/task backlog siap coding.
- [ ] **Domain Presets di `references/presets/`**:
  - `preset-saas-multitenant.md` (tenant isolation, subscription/billing, RBAC)
  - `preset-ai-rag-app.md` (ingestion pipeline, vector DB, eval/guardrails, token budget)
  - `preset-internal-tools.md` (approval workflow, audit log, SSO)
