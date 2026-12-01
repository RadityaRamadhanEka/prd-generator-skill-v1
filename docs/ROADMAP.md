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

## Target Sesi Besok: v1.1 (Reliability, Brownfield & Open-Source Ready)

### 1. Deterministic PRD Validator (`skills/prd-generator/scripts/validate_prd.py`)
**Prioritas:** Tinggi  
**Tujuan:** Mengurangi ketergantungan pada review manual LLM dengan script Python zero-dependency untuk validasi otomatis file `PRD.md`.

**Checklist Implementasi:**
- [ ] Cek keberadaan 6 heading wajib (`## 1. Overview` s/d `## 6. Skema Database`) dan urutan bab.
- [ ] Deteksi placeholder yang belum diisi (`[...]`, `TBD`, `TODO`).
- [ ] Audit blok SQL (`CREATE TABLE`):
  - Peringatkan jika kolom harga/uang (`price`, `amount`, `total`, `fee`, `discount`) memakai `FLOAT` atau `DOUBLE`.
  - Peringatkan jika kolom waktu memakai `TIMESTAMP` tanpa `TIMESTAMPTZ`.
  - Cek apakah `FOREIGN KEY` / `REFERENCES` memiliki klausa `ON DELETE`.
- [ ] Cek sintaks dasar blok `mermaid` (deteksi HTML tag seperti `<br>` atau `<b>` di label).
- [ ] Cek kelengkapan traceability ID (`FR-`, `NFR-`, `CON-`).
- [ ] Integrasikan perintah `python scripts/validate_prd.py <path-to-prd.md>` ke **Tahap 5** di `SKILL.md`.

---

### 2. Dukungan Mode Kerja Lengkap di `SKILL.md`
**Prioritas:** Tinggi  
**Tujuan:** Membuat skill siap dipakai tidak hanya untuk proyek baru (*greenfield*), tapi juga proyek berjalan dan audit dokumen lama.

**Checklist Implementasi:**
- [ ] **Greenfield Mode (Default)**: Pembuatan PRD dari ide/kebutuhan baru.
- [ ] **Brownfield Mode (Existing Codebase)**:
  - Instruksi memindai manifest proyek (`package.json`, `go.mod`, `pyproject.toml`, `prisma/schema.prisma`, migrasi SQL, atau folder routes/controllers).
  - Penandaan komponen dengan tag `[EXISTING]`, `[NEW]`, dan `[ALTER]` pada Bab 5 (Architecture) dan Bab 6 (Skema Database).
- [ ] **Review / Audit Mode**:
  - Alur khusus saat user memberikan `PRD.md` yang sudah ada: *Parse → Audit 6 Bab + Jalankan `validate_prd.py` + Cek `quality-checklist.md` → Daftar Temuan (Critical/Warning) → Opsi Patch/Rewrite*.
- [ ] **Split Spec Mode (Update)**: Tambahkan opsi `specs/SECURITY.md` selain `PRD.md`, `ARCHITECTURE.md`, dan `DATABASE.md` untuk proyek skala besar.

---

### 3. Pengayaan Template Teknis (`references/prd-template.md`)
**Prioritas:** Sedang  
**Tujuan:** Menutup celah detail implementasi yang paling sering dibutuhkan engineer sebelum coding.

**Checklist Implementasi:**
- [ ] **State Transition Matrix / `stateDiagram-v2`**: Bagian khusus di Bab 3 atau Bab 6 untuk entitas dengan siklus status (misal Order, Payment, Shipment) agar transisi ilegal terdokumentasi jelas.
- [ ] **Standard Error Code Catalog**: Tabel kode error bisnis di Bab 5.3 (contoh: `409 STOCK_INSUFFICIENT`, `409 DUPLICATE_IDEMPOTENCY_KEY`, `422 INVALID_STATUS_TRANSITION`) beserta format payload error standar.
- [ ] **Verification / Test Strategy per Fase**: Ringkasan skenario uji wajib per fase (unit, integration, concurrency/race-condition test, webhook replay, IDOR check).

---

### 4. Kelengkapan Open-Source & Cross-Platform
**Prioritas:** Sedang  
**Tujuan:** Mempermudah kolaborasi dan pemakaian di Windows, macOS, maupun Linux.

**Checklist Implementasi:**
- [ ] Tambah `LICENSE` (MIT License) di root repo.
- [ ] Tambah `.gitignore` (OS & editor artifacts: `.DS_Store`, `Thumbs.db`, `.vscode/`, `__pycache__/`, `*.pyc`).
- [ ] Tambah `scripts/install-global.sh` untuk pengguna macOS/Linux (pendamping `install-global.ps1`).
- [ ] Tambah `CONTRIBUTING.md` singkat (panduan menambah template domain lain atau aturan checklist baru).
- [ ] Tambah contoh output PRD penuh di `examples/ecommerce-prd.md` (menunjukkan hasil akhir 6 bab lengkap dengan Mermaid & DDL SQL utuh).

---

## Rencana Jangka Menengah: v2.0 (Automation & CI)
- [ ] **CI Skill Linter (`.github/workflows/validate.yml`)**: Otomatis validasi YAML frontmatter `SKILL.md`, link relatif `references/`, dan unit test untuk `validate_prd.py` pada setiap push/PR.
- [ ] **Domain Presets di `references/presets/`**:
  - `preset-saas-multitenant.md` (tenant isolation, subscription/billing, RBAC)
  - `preset-ai-rag-app.md` (ingestion pipeline, vector DB, eval/guardrails, token budget)
  - `preset-internal-tools.md` (approval workflow, audit log, SSO)
- [ ] **Export Helpers**: Integrasi opsional untuk generate skeleton migrasi SQL atau OpenAPI stub langsung dari Bab 5 & 6.

---

## Catatan Eksekusi untuk Sesi Besok
Urutan pengerjaan yang disarankan saat mulai lagi:
1. Tambah `LICENSE`, `.gitignore`, dan `scripts/install-global.sh`.
2. Buat & uji `skills/prd-generator/scripts/validate_prd.py`.
3. Upgrade `SKILL.md` (Brownfield + Review Mode) dan `references/prd-template.md`.
4. Buat contoh penuh `examples/ecommerce-prd.md` dan uji dengan `validate_prd.py`.
5. Jalankan `.\scripts\install-global.ps1` untuk sync ke global, lalu `git add`, `commit`, dan `push` rilis `v1.1.0`.
