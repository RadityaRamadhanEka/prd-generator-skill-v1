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
- [x] Sinkronkan skill ke global (`~/.gemini/config/skills/prd-generator`) & push tag `v1.1.0` ke GitHub.

---

## Target Sesi Besok: Verifikasi Nyata & Fondasi v2.0

### 1. Uji Pakai Skill di Proyek Nyata (Smoke Test 3 Mode)
- [ ] **Greenfield Mode**: Tes generate PRD baru dari nol di chat baru dan cek hasil `validate_prd.py --strict`.
- [ ] **Brownfield Mode**: Buka salah satu repo proyek yang sudah ada di workspace, lalu tes scan stack + tag `[EXISTING]` / `[NEW]` / `[ALTER]`.
- [ ] **Review / Audit Mode**: Tes audit dokumen PRD lama hingga menghasilkan laporan temuan + patch.

### 2. Poles Halaman Repo Open-Source di GitHub
- [ ] Isi **Description** & **Topics** di bagian *About* repo (`agent-skills`, `skill-md`, `prd-generator`, `software-engineering`, `antigravity`, `claude-code`, `mermaid`).
- [ ] Buat **GitHub Release** resmi dari tag `v1.1.0` beserta ringkasan changelog.

---

## Rencana Pengembangan: v2.0 (Automation, Dialects & Handoff)

### 1. Unit Tests & GitHub Actions CI (`tests/` & `.github/workflows/validate.yml`)
- [x] Tambah `tests/test_validate_prd.py` beserta fixture `tests/fixtures/prd-broken.md` (uji deteksi error bab, SQL traps, Mermaid HTML, placeholder, dan traceability).
- [x] Tambah workflow `.github/workflows/validate.yml` untuk otomatis menjalankan test `validate_prd.py`, validasi `examples/ecommerce-prd.md --strict`, cek YAML frontmatter `SKILL.md`, dan cek link relatif `references/` di setiap push/PR.

### 2. Multi-Dialect Database Support (`skills/prd-generator/references/schema-dialects.md`)
- [x] Tambah referensi aturan & contoh konversi skema Bab 6 untuk **Prisma**, **Drizzle ORM**, dan **MySQL** (selain default PostgreSQL DDL) serta tautkan dari `SKILL.md`.
- [ ] Sesuaikan `validate_prd.py` agar mengenali blok Prisma/Drizzle/MySQL jika dialect non-PostgreSQL dipilih.

### 3. PRD-to-Tasks Handoff & Change-Impact Mode (`SKILL.md`)
- [ ] **PRD-to-Tasks Mode (`tasks.md`)**: Opsi tahap lanjutan pasca PRD final untuk memecah Fase 1–N, kontrak API, dan migrasi DB menjadi task backlog berurutan siap coding / import ke GitHub Issues.
- [ ] **Change-Impact / Diff Mode**: Alur khusus saat ada perubahan requirement pada proyek berjalan untuk memetakan dampak ke endpoint, `ALTER TABLE`, dan regression test.

### 4. Domain Presets & Packaging (`references/presets/` & Distribusi)
- [ ] `preset-saas-multitenant.md` (tenant isolation, subscription/billing, RBAC)
- [ ] `preset-ai-rag-app.md` (ingestion pipeline, vector DB, eval/guardrails, token budget)
- [ ] `preset-internal-tools.md` (approval workflow, audit log, SSO)
- [ ] Uji kompatibilitas instalasi via `npx skills add <username>/<repo> --skill prd-generator` dan evaluasi opsi packaging `plugin.json`.

---

## Catatan Urutan Eksekusi untuk Sesi Besok
1. Lakukan uji coba **Greenfield / Brownfield / Review Mode** dan catat bila ada celah prompt di `SKILL.md`.
2. Buat `tests/` + `.github/workflows/validate.yml` dan pastikan CI hijau di GitHub.
3. Tambah `references/schema-dialects.md` (Prisma, Drizzle, MySQL) dan mode `PRD-to-Tasks`.
4. Update `README.md`, sinkronkan via `.\scripts\install-global.ps1`, lalu rilis tag `v2.0.0`.
