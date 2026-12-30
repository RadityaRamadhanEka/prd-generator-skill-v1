---
name: prd-generator
description: >-
  Generate, review, or update engineering-ready Product/Project Requirements
  Documents (PRD) in Indonesian (or requested language) covering Overview,
  Functional & Non-Functional Requirements, Constraints, Phased Core Features,
  Multi-Role User Flows & Release Sequence, System Architecture, and Database
  Schema. Supports Greenfield, Brownfield (existing codebase), and PRD Review
  modes. Use when the user asks to create, draft, structure, update, or audit a
  PRD, technical spec, or project blueprint for a software engineering project.
---

# PRD Generator (Engineering-Grade)

Skill ini memandu pembuatan, pembaruan, dan audit **Project/Product Requirements Document (PRD)** yang siap pakai untuk Software Engineer — menjembatani kebutuhan bisnis dengan desain sistem, alur pengguna, kontrak API/error, dan skema database tanpa asumsi tersembunyi.

Skill ini menggabungkan praktik terbaik dari framework PRD open-source:
- **6-Stage Workflow & Minesweeper Audit** (`scalershare/prd-generator`): eksplorasi, pemangkasan scope, desain solusi, penulisan PRD, audit jebakan teknis, dan verifikasi rilis.
- **Fail-Closed Deterministic Linting** (`luv-jeri/projects-prd-generator`): validasi otomatis via script Python sebelum status dinyatakan final.
- **Traceability & Spec-Driven Separation** (`nizaalkhot/skills` & `luongnv89/skills`): ID unik (`FR-*`, `NFR-*`, `CON-*`, `F*-*`, `ARCH-*`, `DB-*`) yang saling terhubung hingga tabel database.
- **Brownfield Codebase Inspection** (`matt-pocock-skills` & `larchanka/skills`): pemindaian kode & schema eksisting agar PRD selaras dengan proyek yang sudah berjalan.
- **Visual-First Diagrams & Phased Milestones** (`nandanosql/prd_generator_skill`): diagram Mermaid wajib untuk User Flow, State Machine, Architecture, dan ERD.

---

## Pilih Mode Kerja

Tentukan mode berdasarkan konteks permintaan user:
1. **Greenfield Mode (Default)**: Membuat PRD dari nol untuk proyek/produk baru. Langsung jalankan **Tahap 1–5**.
2. **Brownfield Mode (Existing Codebase)**: Jika workspace aktif sudah berisi kode proyek. Sebelum Tahap 1 selesai:
   - Pindai manifest stack (`package.json`, `go.mod`, `pyproject.toml`, `Cargo.toml`, `composer.json`), struktur modul/routes/controllers, serta schema/migrasi DB (`prisma/schema.prisma`, `migrations/`, `models/`, `*.sql`).
   - Jangan mengusulkan ulang komponen yang sudah ada; tandai seluruh modul, endpoint, dan tabel pada Bab 5 & Bab 6 dengan tag **`[EXISTING]`**, **`[NEW]`**, atau **`[ALTER]`**.
3. **Review / Audit Mode**: Jika user menyodorkan dokumen PRD yang sudah ada untuk dicek/diperbaiki:
   - Jalankan validator otomatis [scripts/validate_prd.py](./scripts/validate_prd.py) pada file PRD tersebut.
   - Audit isinya menggunakan [references/quality-checklist.md](./references/quality-checklist.md).
   - Sajikan laporan temuan terstruktur (**Critical / Error**, **Warning**, dan **Missing Sections**) lalu tawarkan patch/rewrite bagian yang kurang.

---

## Workflow Eksekusi (Greenfield & Brownfield)

Ikuti 5 tahap berikut secara berurutan. Jangan langsung menulis dokumen final jika konteks proyek masih terlalu kabur.

### Tahap 1: Requirement Discovery (Klarifikasi Terfokus)
Pindai informasi dari prompt user dan codebase aktif (bila Brownfield). Jika masih ada celah kritis, ajukan **maksimal 5–7 pertanyaan terfokus** sekaligus tentang:
1. **Domain & Masalah Utama**: Aplikasi apa yang dibangun/dikembangkan dan siapa aktor/perannya?
2. **Pembagian Fase Rilis**: Apakah sudah ada pembagian fase (Fase 1, 2, 3, 4, ...), atau perlu diusulkan?
3. **Tech Stack & Preferensi DB**: Bahasa/framework backend, frontend, serta DBMS target (misal PostgreSQL, MySQL, Prisma/Drizzle) jika belum terlihat di codebase.
4. **Batasan Teknis/Bisnis**: Target skala pengguna, payment gateway/integrasi pihak ketiga, regulasi, atau batas waktu/budget.
5. **Format Output**: 1 file tunggal (`PRD.md`, default) atau multi-file (`specs/PRD.md`, `specs/ARCHITECTURE.md`, `specs/DATABASE.md`, opsional `specs/SECURITY.md`).

> Jika user meminta "langsung buatkan saja" atau konteks sudah cukup lengkap, lanjut ke Tahap 2 dan catat asumsi secara eksplisit di bagian **Assumptions Register**.

### Tahap 2: Scope Triage & Phasing
Kelompokkan semua fitur ke dalam **Three-Sided Scope Matrix** sebelum merinci fitur:
- **DO (In-Scope)**: Fitur yang wajib ada dan dipetakan ke **Fase 1, Fase 2, Fase 3, Fase 4, ...** sesuai dependensi teknis.
- **SKIPPED-FOR-NOW (Deferred)**: Fitur valid yang sengaja ditunda ke pasca-MVP/fase berikutnya agar tidak *scope creep*.
- **WON'T-DO (Out-of-Scope)**: Hal yang tegas tidak dibangun pada proyek ini.

### Tahap 3: Solution, Architecture & Data Modeling
Pastikan setiap fitur di **Core Features** memiliki pasangan yang konsisten di:
1. **User Flow & Release Sequence**: Langkah end-to-end tiap aktor (plus skenario gagal/edge case), urutan rilis per fase, serta strategi verifikasi/testing per fase.
2. **Architecture**: Topologi sistem, tech stack, batas tanggung jawab komponen, kontrak API/event utama, **Standard Error Code Catalog**, autentikasi/otorisasi, dan integrasi eksternal.
3. **Skema Database**: Entitas, relasi, tipe data presisi, constraint (`PK`, `FK` + `ON DELETE`, `UNIQUE`, `CHECK`), index untuk query utama, **State Transition Matrix / `stateDiagram-v2`** untuk entitas berstatus kompleks, serta aturan snapshot historis.

### Tahap 4: Penulisan Dokumen PRD
Baca dan ikuti struktur wajib di [references/prd-template.md](./references/prd-template.md).
Jika butuh padanan skema database non-PostgreSQL (**MySQL 8.0**, **Prisma**, atau **Drizzle ORM**), rujuk [references/schema-dialects.md](./references/schema-dialects.md).
Jika butuh acuan contoh pengisian proyek multi-fase (seperti e-commerce: Katalog & Keranjang → Checkout & Pelacakan → Riwayat & Chat → Kelola Toko & Akun), rujuk [references/example-ecommerce.md](./references/example-ecommerce.md).

**Aturan Penulisan Wajib:**
- **Bahasa**: Gunakan Bahasa Indonesia yang teknis, lugas, dan konsisten (istilah teknis standar seperti *idempotency*, *checkout*, *foreign key*, *webhook*, *latency* boleh dipertahankan).
- **Semua 6 Bab Utama Wajib Ada** sesuai urutan:
  1. `Overview`
  2. `Requirements` (Persyaratan Fungsional, Persyaratan Non-Fungsional, Batasan)
  3. `Core Features` (terstruktur per Fase: Fase 1, Fase 2, dst.)
  4. `User Flow` (Alur per peran/aktor + Urutan rilis sesuai fase + Test Strategy)
  5. `Architecture` (Gambaran Sistem, tech stack, batas modul/API, error catalog, keamanan)
  6. `Skema Database` (ERD Mermaid, ringkasan tabel/relasi, DDL SQL, state machine, aturan snapshot)
- **NFR Harus Kuantitatif**: Jangan tulis *"sistem harus cepat dan aman"*. Tulis angka & mekanisme spesifik (misal *"p95 latency API <= 300ms pada 500 RPS; Argon2id/bcrypt; rate-limit & RBAC"*).
- **Acceptance Criteria Teruji**: Minimal untuk fitur inti/kritis, sertakan kriteria **Given / When / Then** atau kondisi sukses & gagal.

### Tahap 5: Minesweeper Quality Audit & Deterministic Validation (Wajib)
Sebelum menyatakan PRD final:
1. Jalankan script validator otomatis pada file PRD yang dihasilkan:
   ```bash
   python ./scripts/validate_prd.py <path-to-prd.md>
   ```
   (Jika dijalankan dari luar folder skill, arahkan ke path script `validate_prd.py` pada instalasi skill.)
2. Jika validator melaporkan **ERROR** (misal bab hilang, placeholder tertinggal, kolom uang pakai `FLOAT`, timestamp tanpa `TIMESTAMPTZ`, FK tanpa `ON DELETE`, atau HTML tag di Mermaid), **perbaiki langsung** lalu jalankan ulang validator hingga `0 error(s)`.
3. Lakukan pemeriksaan semantik tambahan memakai [references/quality-checklist.md](./references/quality-checklist.md) (race condition, idempotency, anti-IDOR, dan edge cases).
4. Catat asumsi atau hal yang belum terkonfirmasi di bagian **Assumptions & Open Questions**.

---

## Mode Output
- **Default**: Simpan sebagai satu dokumen `PRD.md` (atau di lokasi yang diminta user).
- **Split Spec Mode** (untuk repo besar atau handoff coding agent): Pisahkan menjadi `specs/PRD.md` (Bab 1–4), `specs/ARCHITECTURE.md` (Bab 5), `specs/DATABASE.md` (Bab 6), dan opsional `specs/SECURITY.md` (detail RBAC, tenant isolation, & threat model) dengan menjaga ID traceability yang sama.
