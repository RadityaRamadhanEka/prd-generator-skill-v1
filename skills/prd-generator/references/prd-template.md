# Master Template: PRD - Project Requirements Document

Gunakan struktur ini sebagai kerangka wajib output PRD. Sesuaikan nama fase dan peran aktor dengan domain proyek yang diminta.
*(Untuk proyek **Brownfield**, tambahkan tag `[EXISTING]`, `[NEW]`, atau `[ALTER]` di samping nama modul, endpoint, dan tabel pada Bab 5 & Bab 6.)*

---

```markdown
# PRD - Project Requirements Document: [Nama Proyek]

| Atribut | Detail |
| :--- | :--- |
| **Versi Dokumen** | v1.0 (Draft / Final) |
| **Mode Proyek** | Greenfield / Brownfield |
| **Tanggal** | YYYY-MM-DD |
| **Status** | Discovery / Ready for Engineering |
| **Target Tech Stack** | [Backend / Frontend / Database / Infra] |

---

## 1. Overview

### 1.1 Latar Belakang & Masalah
[Jelaskan masalah bisnis/pengguna yang ingin diselesaikan dan mengapa sistem ini perlu dibangun.]

### 1.2 Tujuan & Metrik Keberhasilan (SMART Goals)
- **Tujuan Utama:** [Ringkasan tujuan produk]
- **Success Metrics / KPI:**
  - [Metrik 1 — angka + satuan + target waktu, misal: Checkout completion rate >= 75%]
  - [Metrik 2 — misal: Waktu proses order dari bayar hingga resi terbit < 2 menit]

### 1.3 Target Pengguna & Peran (User Personas / Actors)
| Peran | Deskripsi | Hak Akses Utama |
| :--- | :--- | :--- |
| **[Peran 1, misal: Pembeli]** | [Siapa mereka] | [Aksi utama] |
| **[Peran 2, misal: Pemilik Toko]** | [Siapa mereka] | [Aksi utama] |
| **[Peran 3, misal: Admin Sistem]** *(jika ada)* | [Siapa mereka] | [Aksi utama] |

---

## 2. Requirements

### 2.1 Persyaratan Fungsional (Functional Requirements)
Gunakan ID unik `FR-XX` dan tautkan ke Fase rilisnya.

| ID | Fase | Peran | Deskripsi Kebutuhan | Acceptance Criteria (Ringkas / Given-When-Then) |
| :--- | :--- | :--- | :--- | :--- |
| `FR-01` | Fase 1 | [Peran] | Sistem harus memungkinkan [aksi] | **Given** ... **When** ... **Then** ... |
| `FR-02` | Fase 1 | [Peran] | ... | ... |

### 2.2 Persyaratan Non-Fungsional (Non-Functional Requirements)
Semua NFR wajib memiliki angka/standar yang terukur (`NFR-XX`).

| ID | Kategori | Target / Spesifikasi Terukur |
| :--- | :--- | :--- |
| `NFR-01` | **Performa** | p95 API latency <= 300ms untuk read, <= 800ms untuk transaksi write; halaman utama LCP < 2.5s. |
| `NFR-02` | **Skalabilitas** | Mendukung minimal [X] concurrent users / [Y] RPS tanpa degradasi > 10%. |
| `NFR-03` | **Keamanan & Privasi** | Autentikasi JWT/Session HTTP-only + RBAC per peran; enkripsi TLS in-transit, hashing password Argon2id/bcrypt; proteksi IDOR pada resource milik user/toko. |
| `NFR-04` | **Reliabilitas & Integritas Data** | Transaksi kritikal bersifat ACID & idempotent; target uptime >= 99.9%; backup otomatis harian dengan RPO <= 24 jam. |
| `NFR-05` | **Observabilitas** | Structured logging (JSON) dengan `request_id`/`trace_id`, error tracking, dan healthcheck endpoint (`/healthz`). |
| `NFR-06` | **Konsistensi Waktu & Mata Uang** | Semua timestamp disimpan dalam UTC (`TIMESTAMPTZ`), diformat ke zona waktu lokal di client; nilai uang memakai integer minor unit (`BIGINT`) atau `DECIMAL(15,2)`. |

### 2.3 Batasan (Constraints & Scope Boundaries)

#### A. Batasan Teknis, Bisnis & Regulasi (`CON-XX`)
- `CON-01` **[Teknis]:** [Misal: Wajib berjalan di Docker / kompatibel dengan PostgreSQL 16]
- `CON-02` **[Integrasi]:** [Misal: Pembayaran menggunakan Payment Gateway X dengan webhook signature verification]
- `CON-03` **[Operasional/Regulasi]:** [Misal: Penyimpanan data PII mematuhi aturan privasi lokal]

#### B. Three-Sided Scope Matrix
| Kategori | Fitur / Item | Alasan |
| :--- | :--- | :--- |
| **DO (In-Scope)** | Semua item pada Fase 1 – Fase [N] di Bab 3 | Inti kebutuhan rilis bertahap |
| **SKIPPED-FOR-NOW** | [Misal: Multi-currency, loyalty point, AI recommendation] | Ditunda pasca Fase [N] agar fokus stabilitas inti |
| **WON'T-DO** | [Misal: Aplikasi native iOS/Android terpisah di v1] | Di luar target platform v1 |

---

## 3. Core Features (Bertahap per Fase)

### Fase 1 - [Nama Fase 1, misal: Katalog & Keranjang]
- **Tujuan Fase:** [Apa nilai bisnis yang bisa dipakai user setelah fase ini rilis]
- **Daftar Fitur:**
  - `F1-01` **[Nama Fitur]**: [Deskripsi fungsional, aturan bisnis, edge case (misal stok habis/validasi)] -> *Maps to: `FR-01`*
  - `F1-02` **[Nama Fitur]**: [...]

### Fase 2 - [Nama Fase 2, misal: Checkout & Pelacakan]
- **Tujuan Fase:** [...]
- **Daftar Fitur:**
  - `F2-01` **[Nama Fitur]**: [Sertakan mekanisme locking stok & idempotency] -> *Maps to: `FR-XX`*
  - `F2-02` **[Nama Fitur]**: [...]

### Fase 3 - [Nama Fase 3, misal: Riwayat & Chat]
- **Tujuan Fase:** [...]
- **Daftar Fitur:**
  - `F3-01` **[Nama Fitur]**: [...]

### Fase 4 - [Nama Fase 4, misal: Kelola Toko & Akun]
- **Tujuan Fase:** [...]
- **Daftar Fitur:**
  - `F4-01` **[Nama Fitur]**: [...]

### State Transition Matrix (Entitas Berstatus Kompleks)
Wajib diisi jika terdapat entitas transaksi/siklus hidup (misal `Order`, `Payment`, `Shipment`).

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> PAID : payment_verified
    PENDING --> CANCELLED : expired_or_cancelled
    PAID --> PROCESSED : seller_accepts
    PROCESSED --> SHIPPED : tracking_added
    SHIPPED --> DELIVERED : buyer_confirms_or_courier_delivered
    DELIVERED --> [*]
    CANCELLED --> [*]
```

| State Awal | Event / Aksi | State Tujuan | Aktor / Pemicu | Guard / Syarat |
| :--- | :--- | :--- | :--- | :--- |
| `PENDING` | `payment_verified` | `PAID` | Payment Webhook | Signature valid & nominal cocok |
| `PENDING` | `expired_or_cancelled` | `CANCELLED` | User / Cron Job | Kembalikan stok secara atomik |
| `PAID` | `seller_accepts` | `PROCESSED` | Pemilik Toko | `store_id` cocok dengan pemilik |

---

## 4. User Flow

### 4.1 Alur [Peran 1, misal: Pembeli] - [Ringkasan End-to-End]
1. **[Langkah 1]**: ...
2. **[Langkah 2]**: ...
3. **Skenario Gagal / Edge Case**: [Apa yang terjadi jika stok habis saat checkout, pembayaran kadaluarsa, atau jaringan putus]

```mermaid
flowchart TD
    A["Mulai"] --> B["Langkah 1"]
    B --> C{"Validasi / Kondisi?"}
    C -- "Ya" --> D["Langkah Sukses"]
    C -- "Tidak" --> E["Tampilkan Error / Recovery"]
```

### 4.2 Alur [Peran 2, misal: Pemilik Toko / Admin]
1. **[Langkah 1]**: ...
2. **[Langkah 2]**: ...

```mermaid
flowchart TD
    A["Login Pemilik Toko"] --> B["Kelola Resource"]
    B --> C["Proses Order / Update Status"]
```

### 4.3 Urutan Rilis Sesuai Fase & Verification Strategy
Jelaskan urutan deployment, dependensi antar fase, dan strategi pengujian wajib per fase.

```mermaid
flowchart LR
    P1["Fase 1: Fondasi & Katalog/Keranjang"] --> P2["Fase 2: Checkout & Pelacakan"]
    P2 --> P3["Fase 3: Riwayat & Chat"]
    P3 --> P4["Fase 4: Kelola Toko & Akun"]
```

| Fase | Ruang Lingkup Rilis | Dependensi Teknis | Kriteria Rilis & Test Strategy Wajib |
| :--- | :--- | :--- | :--- |
| **Fase 1** | ... | Setup Auth dasar, DB inti, Storage gambar | Integration test API katalog/cart + validasi stok > 0 |
| **Fase 2** | ... | Tabel & API Fase 1 + Payment/Webhook Sandbox | Concurrency test race-condition stok, idempotency retry test, HMAC webhook test |
| **Fase 3** | ... | Data order Fase 2 + WebSocket/Realtime layer | Snapshot harga historis & pengiriman pesan realtime tanpa duplikasi |
| **Fase 4** | ... | RBAC role toko + seluruh modul order | Audit permission anti-IDOR lintas toko & E2E operasional seller |

---

## 5. Architecture

### 5.1 Gambaran Sistem (System Overview)
[Jelaskan gaya arsitektur: Modular Monolith / Microservices / Serverless, alasan pemilihan untuk fase awal hingga skala lanjut, serta alur request utama.]

```mermaid
flowchart LR
    Client["Web / Mobile Client"] --> Gateway["API Gateway / Reverse Proxy"]
    Gateway --> App["Backend Application (Modular Monolith)"]
    App --> DB[("Primary Database (PostgreSQL)")]
    App --> Cache[("Redis Cache / PubSub")]
    App --> Storage["Object Storage (S3/R2)"]
    App --> External["Third-Party Services (Payment, Courier, Notif)"]
```

### 5.2 Tech Stack & Komponen Utama
| Layer | Pilihan Teknologi | Status *(Brownfield)* | Tanggung Jawab Utama |
| :--- | :--- | :--- | :--- |
| **Frontend** | [...] | `[NEW]` | UI/UX, state management, form validation |
| **Backend API** | [...] | `[NEW]` | Business logic, auth/RBAC, REST/WebSocket API |
| **Database** | [...] | `[NEW]` | Transactional persistence & relational integrity |
| **Cache / Realtime** | [...] | `[NEW]` | Session/rate-limit, pub/sub chat & notifikasi |
| **Object Storage** | [...] | `[NEW]` | Asset media (foto produk, bukti bayar, lampiran chat) |

### 5.3 Batas Modul, Kontrak API & Standard Error Codes
- **Modul Auth & Account `[NEW/EXISTING]`**: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/me`
- **Modul [Nama Modul]**: [Daftar endpoint inti + metode HTTP + peran yang diizinkan]
- **Webhook & Background Jobs**: [Daftar webhook eksternal dengan verifikasi signature & worker async seperti expired-order cleanup]

#### Format Error Standar & Katalog Kode Error
```json
{
  "error": {
    "code": "STOCK_INSUFFICIENT",
    "message": "Stok produk tidak mencukupi untuk jumlah yang diminta.",
    "request_id": "req_01J..."
  }
}
```

| HTTP Status | Error Code | Kapan Terjadi | Penanganan Client / Retry |
| :--- | :--- | :--- | :--- |
| `400` | `VALIDATION_ERROR` | Input tidak valid / format salah | Tampilkan pesan per field |
| `401` | `UNAUTHORIZED` | Token hilang / kadaluarsa | Redirect login / refresh token |
| `403` | `FORBIDDEN_RESOURCE` | Akses resource milik user/toko lain (anti-IDOR) | Tolak & log audit |
| `409` | `STOCK_INSUFFICIENT` | Stok habis saat atomic decrement checkout | Refresh keranjang & tampilkan sisa stok |
| `409` | `DUPLICATE_IDEMPOTENCY_KEY` | Request checkout dikirim ulang dengan key sama | Kembalikan hasil order sebelumnya |
| `422` | `INVALID_STATE_TRANSITION` | Transisi status ilegal (misal `CANCELLED` -> `SHIPPED`) | Tolak mutasi & sinkronkan status terbaru |

### 5.4 Keamanan & Ketahanan Sistem (`ARCH-SEC`)
- **Otorisasi**: Middleware RBAC + ownership check (`WHERE id = :id AND owner_id = :user_id`).
- **Idempotency**: Header `Idempotency-Key` pada endpoint pembuatan order/pembayaran.
- **Webhook Security**: Verifikasi HMAC signature + timestamp replay window + status transition guard.

---

## 6. Skema Database

### 6.1 Entity-Relationship Diagram (ERD)
```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    STORES ||--o{ PRODUCTS : owns
    USERS ||--o| STORES : manages
```

### 6.2 Ringkasan Entitas & Aturan Integritas
| Tabel | Status *(Brownfield)* | Deskripsi | Relasi & Kebijakan `ON DELETE` | Index Penting |
| :--- | :--- | :--- | :--- | :--- |
| `users` | `[NEW]` | Data akun pengguna & peran | - | `UNIQUE(email)` |
| `...` | `[NEW/ALTER]` | ... | `FK -> ... (ON DELETE RESTRICT/CASCADE)` | `INDEX(...)` |

### 6.3 DDL SQL (Referensi Implementasi)
Sertakan skema SQL lengkap (`CREATE TABLE`, tipe presisi, `NOT NULL`, `DEFAULT`, `CHECK`, `FOREIGN KEY`, dan `CREATE INDEX`) untuk seluruh entitas di Fase 1–[N].

```sql
-- Contoh struktur standar
CREATE TABLE users (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email           VARCHAR(255) NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    role            VARCHAR(32) NOT NULL CHECK (role IN ('buyer', 'seller', 'admin')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 6.4 Aturan Migrasi & Snapshot Data
- **Price & Product Snapshot**: Item transaksi (`order_items`) wajib menyimpan salinan harga & nama produk saat checkout agar perubahan katalog di masa depan tidak merusak riwayat transaksi.
- **Soft Delete vs Hard Delete**: Entitas transaksi/audit tidak boleh di-hard-delete (`ON DELETE RESTRICT`); gunakan status atau `deleted_at` untuk katalog.

---

## Lampiran: Assumptions & Open Questions
- **Asumsi (`ASM-XX`)**: [Daftar asumsi yang diambil selama penyusunan PRD]
- **Pertanyaan Terbuka (`OQ-XX`)**: [Hal yang perlu dikonfirmasi stakeholder sebelum sprint implementasi dimulai]
```
