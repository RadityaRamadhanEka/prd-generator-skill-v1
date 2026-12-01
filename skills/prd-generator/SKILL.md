---
name: prd-generator
description: >-
  Generate engineering-ready Product/Project Requirements Documents (PRD) in
  Indonesian (or requested language) covering Overview, Functional &
  Non-Functional Requirements, Constraints, Phased Core Features, Multi-Role
  User Flows & Release Sequence, System Architecture, and Database Schema. Use
  when the user asks to create, draft, structure, or review a PRD, technical
  spec, or project blueprint for a software engineering project.
---

# PRD Generator (Engineering-Grade)

Skill ini memandu pembuatan **Project/Product Requirements Document (PRD)** yang siap pakai untuk Software Engineer — menjembatani kebutuhan bisnis dengan desain sistem, alur pengguna, dan skema database yang konsisten tanpa asumsi tersembunyi.

Skill ini menggabungkan praktik terbaik dari framework PRD open-source:
- **6-Stage Workflow & Minesweeper Audit** (terinspirasi `scalershare/prd-generator`): eksplorasi, pemangkasan scope, desain solusi, penulisan PRD, audit jebakan teknis, dan verifikasi rilis.
- **Traceability & Spec-Driven Separation** (terinspirasi `nizaalkhot/skills` & `luongnv89/skills`): ID unik (`FR-*`, `NFR-*`, `CON-*`, `F*-*`, `ARCH-*`, `DB-*`) yang saling terhubung hingga tabel database.
- **Three-Sided Scope Matrix** (terinspirasi `luv-jeri/projects-prd-generator`): pemisahan tegas `DO`, `WON'T-DO`, dan `SKIPPED-FOR-NOW`.
- **Visual-First Diagrams & Phased Milestones** (terinspirasi `nandanosql/prd_generator_skill`): diagram Mermaid wajib untuk User Flow, Architecture, dan ERD.

---

## Workflow Eksekusi

Ikuti 5 tahap berikut secara berurutan. Jangan langsung menulis dokumen final jika konteks proyek masih terlalu kabur.

### Tahap 1: Requirement Discovery (Klarifikasi Terfokus)
Sebelum menulis PRD, pindai informasi dari prompt user dan codebase (jika ada workspace aktif). Jika masih ada celah kritis, ajukan **maksimal 5–7 pertanyaan terfokus** sekaligus tentang:
1. **Domain & Masalah Utama**: Aplikasi apa yang dibangun dan siapa aktor/perannya?
2. **Pembagian Fase Rilis**: Apakah sudah ada pembagian fase (Fase 1, 2, 3, 4, ...), atau perlu diusulkan?
3. **Tech Stack & Preferensi DB**: Bahasa/framework backend, frontend, serta DBMS target (misal PostgreSQL, MySQL, MongoDB) jika sudah ditentukan.
4. **Batasan Teknis/Bisnis**: Target skala pengguna, payment gateway/integrasi pihak ketiga, regulasi, atau batas waktu/budget.
5. **Format Output**: 1 file tunggal (`PRD.md`, default) atau multi-file (`specs/PRD.md`, `specs/ARCHITECTURE.md`, `specs/DATABASE.md`).

> Jika user meminta "langsung buatkan saja" atau konteks sudah cukup lengkap, lanjut ke Tahap 2 dan catat asumsi secara eksplisit di bagian **Assumptions Register**.

### Tahap 2: Scope Triage & Phasing
Kelompokkan semua fitur ke dalam **Three-Sided Scope Matrix** sebelum merinci fitur:
- **DO (In-Scope)**: Fitur yang wajib ada dan dipetakan ke **Fase 1, Fase 2, Fase 3, Fase 4, ...** sesuai dependensi teknis (misal: fondasi data/katalog & transaksi dasar sebelum fitur lanjutan seperti chat/analitik/admin lanjutan).
- **SKIPPED-FOR-NOW (Deferred)**: Fitur valid yang sengaja ditunda ke pasca-MVP/fase berikutnya agar tidak *scope creep*.
- **WON'T-DO (Out-of-Scope)**: Hal yang tegas tidak dibangun pada proyek ini.

### Tahap 3: Solution, Architecture & Data Modeling
Pastikan setiap fitur di **Core Features** memiliki pasangan yang konsisten di:
1. **User Flow**: Langkah end-to-end tiap aktor (plus error/edge-case path) dan urutan rilis per fase.
2. **Architecture**: Topologi sistem, tech stack, batas tanggung jawab komponen, kontrak API/event utama, autentikasi/otorisasi, dan integrasi eksternal.
3. **Skema Database**: Entitas, relasi, tipe data presisi, constraint (`PK`, `FK` + `ON DELETE`, `UNIQUE`, `CHECK`), index untuk query utama, serta aturan state/status.

### Tahap 4: Penulisan Dokumen PRD
Baca dan ikuti struktur wajib di [references/prd-template.md](./references/prd-template.md).
Jika butuh acuan contoh pengisian proyek multi-fase (seperti e-commerce: Katalog & Keranjang → Checkout & Pelacakan → Riwayat & Chat → Kelola Toko & Akun), rujuk [references/example-ecommerce.md](./references/example-ecommerce.md).

**Aturan Penulisan Wajib:**
- **Bahasa**: Gunakan Bahasa Indonesia yang teknis, lugas, dan konsisten (istilah teknis standar seperti *idempotency*, *checkout*, *foreign key*, *webhook*, *latency* boleh dipertahankan).
- **Semua 6 Bab Utama Wajib Ada** sesuai urutan:
  1. `Overview`
  2. `Requirements` (Persyaratan Fungsional, Persyaratan Non-Fungsional, Batasan)
  3. `Core Features` (terstruktur per Fase: Fase 1, Fase 2, dst.)
  4. `User Flow` (Alur per peran/aktor + Urutan rilis sesuai fase)
  5. `Architecture` (Gambaran Sistem, komponen, tech stack, API/integrasi)
  6. `Skema Database` (ERD Mermaid + spesifikasi tabel/kolom + DDL SQL + indexing)
- **NFR Harus Kuantitatif**: Jangan tulis *"sistem harus cepat dan aman"*. Tulis *"p95 latency API < 300ms pada 500 RPS; password di-hash Argon2id/bcrypt; seluruh endpoint mutasi terlindungi rate-limit & RBAC"*.
- **Acceptance Criteria Teruji**: Minimal untuk fitur inti/kritis, sertakan kriteria **Given / When / Then** atau kondisi sukses & gagal.

### Tahap 5: Minesweeper Quality Audit (Self-Review Sebelum Output)
Sebelum menyajikan atau menyimpan PRD final, jalankan audit menggunakan checklist di [references/quality-checklist.md](./references/quality-checklist.md). Pastikan minimal hal berikut lolos:
1. **Traceability**: Tidak ada fitur di Bab 3 yang yatim tanpa flow di Bab 4 atau tanpa tabel pendukung di Bab 6.
2. **Database Traps**: Tidak ada FK tanpa kebijakan `ON DELETE`, tidak ada tipe `FLOAT/DOUBLE` untuk nominal uang (pakai `DECIMAL`/`BIGINT`), semua timestamp pakai UTC (`TIMESTAMPTZ`), dan ada index untuk foreign key serta filter yang sering dipakai.
3. **Concurrency & Idempotency**: Alur transaksi/checkout/pembayaran sudah menyebut mekanisme anti-race-condition (misal *row locking* / *atomic stock decrement* / *idempotency key*).
4. **Security & Isolation**: Data milik user/toko memiliki isolasi akses (RBAC / kepemilikan resource) agar tidak terjadi IDOR.
5. **Mermaid Syntax Valid**: Semua node label dengan tanda kurung/simbol khusus dikutip (`A["Label (Info)"]`) dan tidak memakai tag HTML.

Jika ada temuan dari audit yang belum terjawab oleh user, perbaiki langsung pada rancangan atau catat di bagian **Assumptions & Open Questions** agar engineer mengetahuinya sebelum mulai coding.

---

## Mode Output
- **Default**: Simpan sebagai satu dokumen `PRD.md` (atau di lokasi yang diminta user; jika belum ada workspace aktif, tanyakan atau simpan di folder proyek/artefak yang sesuai).
- **Split Spec Mode** (jika user meminta pemisahan untuk coding agent / repo besar): Pisahkan menjadi `specs/PRD.md` (Bab 1–4), `specs/ARCHITECTURE.md` (Bab 5), dan `specs/DATABASE.md` (Bab 6) dengan tetap menjaga ID traceability yang sama.
