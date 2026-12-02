# PRD - Project Requirements Document: TokoKita E-Commerce Platform

| Atribut | Detail |
| :--- | :--- |
| **Versi Dokumen** | v1.0 (Final) |
| **Mode Proyek** | Greenfield |
| **Tanggal** | 2026-12-02 |
| **Status** | Ready for Engineering |
| **Target Tech Stack** | Next.js (TypeScript) / Go (Fiber/Echo) / PostgreSQL 16 / Redis / S3-Compatible Storage |

---

## 1. Overview

### 1.1 Latar Belakang & Masalah
UMKM dan penjual lokal membutuhkan platform e-commerce mandiri yang ringan namun andal untuk mengelola katalog produk, memproses pesanan secara aman tanpa *overselling* stok, memberikan pelacakan pengiriman yang transparan, serta berkomunikasi langsung dengan pembeli dalam satu sistem terintegrasi.

### 1.2 Tujuan & Metrik Keberhasilan (SMART Goals)
- **Tujuan Utama:** Menyediakan aplikasi marketplace/e-commerce 2-sisi (*buyer* dan *seller*) yang dirilis bertahap dalam 4 fase dengan integritas data transaksi yang ketat.
- **Success Metrics / KPI:**
  - Tingkat keberhasilan penyelesaian checkout (*checkout completion rate*) >= 75% dalam 3 bulan pertama pasca-rilis Fase 2.
  - Nol (*0*) kejadian *overselling* stok pada skenario checkout bersamaan (*concurrent requests*).
  - Waktu rata-rata penjual memproses order berstatus `PAID` hingga input resi `SHIPPED` <= 12 jam.

### 1.3 Target Pengguna & Peran (User Personas / Actors)
| Peran | Deskripsi | Hak Akses Utama |
| :--- | :--- | :--- |
| **Pembeli (`buyer`)** | Pengguna akhir yang mencari, membeli, dan melacak pesanan produk | Lihat katalog, kelola keranjang, checkout & bayar, lacak pengiriman, lihat riwayat, chat penjual, kelola profil & alamat |
| **Pemilik Toko (`seller`)** | Pemilik/pengelola toko yang menjual produk dan memproses pesanan masuk | Kelola profil toko, CRUD produk & stok, proses order masuk & input resi, balas chat pembeli, lihat ringkasan penjualan |

---

## 2. Requirements

### 2.1 Persyaratan Fungsional (Functional Requirements)

| ID | Fase | Peran | Deskripsi Kebutuhan | Acceptance Criteria (Given-When-Then) |
| :--- | :--- | :--- | :--- | :--- |
| `FR-01` | Fase 1 | Pembeli | Melihat katalog produk, kategori, pencarian kata kunci, filter harga, dan detail produk | **Given** produk aktif berstatus `active` **When** pembeli mencari nama produk **Then** sistem menampilkan daftar produk yang cocok beserta harga dan sisa stok terkini |
| `FR-02` | Fase 1 | Pembeli | Menambah, mengubah jumlah, dan menghapus item di keranjang belanja | **Given** produk memiliki stok 5 **When** pembeli menambah qty 6 ke keranjang **Then** sistem menolak dengan pesan batas stok maksimal |
| `FR-03` | Fase 2 | Pembeli | Melakukan checkout dengan pemilihan alamat, kurir, perhitungan total, dan pembuatan pembayaran | **Given** keranjang valid dan `Idempotency-Key` unik **When** pembeli submit checkout **Then** stok dikurangi secara atomik, order `PENDING` dibuat, dan payment URL/VA dikembalikan |
| `FR-04` | Fase 2 | Pembeli & Sistem | Memproses webhook pembayaran dan melacak status pesanan serta nomor resi pengiriman | **Given** payment gateway mengirim webhook valid berstatus lunas **When** signature HMAC terverifikasi **Then** status order berubah `PENDING` ke `PAID` secara idempoten |
| `FR-05` | Fase 3 | Pembeli | Melihat daftar riwayat transaksi, filter status, dan detail invoice snapshot | **Given** harga katalog produk naik setelah transaksi selesai **When** pembeli membuka detail riwayat order lama **Then** harga yang tampil tetap mengikuti snapshot saat checkout |
| `FR-06` | Fase 3 | Pembeli & Pemilik Toko | Mengirim dan menerima pesan chat 1-on-1 terkait produk atau pesanan secara realtime | **Given** room chat antara pembeli dan toko aktif **When** salah satu pihak mengirim pesan **Then** pesan tersimpan di database dan terkirim ke lawan bicara via WebSocket |
| `FR-07` | Fase 4 | Pemilik Toko | Mengelola profil toko, CRUD produk/stok, serta memproses order masuk dan input resi | **Given** order berstatus `PAID` milik toko A **When** pemilik toko A menginput nomor resi valid **Then** status berubah ke `SHIPPED` dan event pelacakan tercatat |
| `FR-08` | Fase 4 | Pembeli & Pemilik Toko | Mengelola profil akun, kata sandi, dan multi-alamat pengiriman | **Given** pengguna terautentikasi **When** memperbarui profil atau alamat miliknya **Then** perubahan tersimpan tanpa bisa mengakses data milik pengguna lain |

### 2.2 Persyaratan Non-Fungsional (Non-Functional Requirements)

| ID | Kategori | Target / Spesifikasi Terukur |
| :--- | :--- | :--- |
| `NFR-01` | **Performa** | p95 API latency <= 250ms untuk read katalog/riwayat, <= 700ms untuk transaksi checkout; halaman katalog LCP <= 2.5s. |
| `NFR-02` | **Skalabilitas** | Mendukung minimal 500 concurrent users dan 300 RPS pada endpoint read katalog dengan caching Redis. |
| `NFR-03` | **Keamanan & Privasi** | JWT Access Token (15 menit) + Refresh Token HTTP-only Cookie; password di-hash Argon2id; validasi RBAC + ownership (`user_id` / `store_id`) untuk mencegah IDOR; rate-limit 60 req/menit per IP pada endpoint auth & checkout. |
| `NFR-04` | **Reliabilitas & Integritas Data** | Checkout & webhook pembayaran berjalan dalam transaksi ACID + idempotency key; target uptime >= 99.9%; backup otomatis harian dengan RPO <= 24 jam. |
| `NFR-05` | **Observabilitas** | Structured JSON logging dengan `request_id`, metrik latency/error rate, serta endpoint `/healthz` dan `/readyz`. |
| `NFR-06` | **Konsistensi Waktu & Mata Uang** | Semua timestamp disimpan dalam UTC (`TIMESTAMPTZ`); seluruh nominal rupiah disimpan sebagai `BIGINT` (atau `DECIMAL(15,2)`), dilarang memakai `FLOAT`/`DOUBLE`. |

### 2.3 Batasan (Constraints & Scope Boundaries)

#### A. Batasan Teknis, Bisnis & Regulasi (`CON-XX`)
- `CON-01` **[Bisnis]:** Pada v1, 1 akun `seller` hanya mengelola 1 toko (`1:1` antara `users` dan `stores`).
- `CON-02` **[Integrasi]:** Pembayaran diproses melalui 1 payment gateway pihak ketiga (sandbox/production) dengan verifikasi signature webhook wajib.
- `CON-03` **[Operasional]:** Sistem menggunakan mata uang tunggal IDR dan bahasa antarmuka Bahasa Indonesia pada v1.

#### B. Three-Sided Scope Matrix
| Kategori | Fitur / Item | Alasan |
| :--- | :--- | :--- |
| **DO (In-Scope)** | Seluruh fitur Fase 1 – Fase 4 pada Bab 3 (`F1-01` s/d `F4-04`) | Kebutuhan inti rilis bertahap e-commerce |
| **SKIPPED-FOR-NOW** | Sistem voucher/promo kompleks, flash sale timer, ulasan/rating bintang, dompet/escrow internal | Ditunda pasca Fase 4 agar inti transaksi dan stabilitas selesai lebih cepat |
| **WON'T-DO** | Aplikasi mobile native iOS/Android terpisah dan multi-currency pada v1 | Di luar lingkup platform web responsif v1 |

---

## 3. Core Features (Bertahap per Fase)

### Fase 1 - Katalog & Keranjang
- **Tujuan Fase:** Pembeli dapat menjelajah produk dengan cepat dan menyusun keranjang belanja yang valid terhadap stok.
- **Daftar Fitur:**
  - `F1-01` **Katalog, Pencarian & Filter Produk**: Listing produk terpaginasi (*cursor/offset*), filter kategori, rentang harga, dan pencarian judul produk. -> *Maps to: `FR-01`*
  - `F1-02` **Detail Produk**: Menampilkan galeri gambar, deskripsi, harga, nama toko, dan ketersediaan stok terkini. -> *Maps to: `FR-01`*
  - `F1-03` **Manajemen Keranjang Belanja**: Tambah produk ke keranjang, ubah kuantitas, hapus item, serta auto-validasi jika stok berubah atau produk dinonaktifkan. -> *Maps to: `FR-02`*

### Fase 2 - Checkout & Pelacakan
- **Tujuan Fase:** Mengubah keranjang menjadi pesanan terbayar dengan proteksi konkurensi stok dan transparansi status pengiriman.
- **Daftar Fitur:**
  - `F2-01` **Checkout & Atomic Stock Reserve**: Pilih alamat pengiriman, metode pengiriman/ongkir, validasi ulang harga & stok dengan *row locking* (`SELECT ... FOR UPDATE`), serta perlindungan `Idempotency-Key`. -> *Maps to: `FR-03`*
  - `F2-02` **Integrasi Pembayaran & Webhook Handler**: Generate tagihan pembayaran, menerima callback webhook terverifikasi HMAC, serta cron job pembatalan otomatis untuk order `PENDING` yang melewati batas waktu bayar (24 jam). -> *Maps to: `FR-03`, `FR-04`*
  - `F2-03` **Pelacakan Pesanan & Resi**: Timeline riwayat perubahan status pesanan dan nomor resi pengiriman secara kronologis. -> *Maps to: `FR-04`*

### Fase 3 - Riwayat & Chat
- **Tujuan Fase:** Meningkatkan kepercayaan dan retensi pengguna lewat arsip transaksi yang akurat serta komunikasi langsung pembeli-penjual.
- **Daftar Fitur:**
  - `F3-01` **Riwayat Transaksi & Invoice Snapshot**: Daftar pesanan selesai/dibatalkan dengan filter status/tanggal dan detail transaksi berbasis snapshot harga & alamat saat pembelian. -> *Maps to: `FR-05`*
  - `F3-02` **Realtime Chat Pembeli–Toko**: Room chat 1-on-1 per pasangan `(buyer_id, store_id)` dengan opsi menautkan konteks produk/order dan indikator pesan belum dibaca. -> *Maps to: `FR-06`*

### Fase 4 - Kelola Toko & Akun
- **Tujuan Fase:** Memberikan kontrol penuh bagi penjual mengelola operasional toko dan bagi seluruh pengguna mengelola akunnya.
- **Daftar Fitur:**
  - `F4-01` **Manajemen Akun & Multi-Alamat**: Edit profil pengguna, ganti password, dan CRUD daftar alamat pengiriman lengkap dengan penanda alamat utama. -> *Maps to: `FR-08`*
  - `F4-02` **Manajemen Profil Toko**: Pembuatan dan pembaruan nama toko, deskripsi, logo, serta kota asal pengiriman. -> *Maps to: `FR-07`*
  - `F4-03` **CRUD Produk & Manajemen Stok**: Tambah/ubah/nonaktifkan produk, upload foto ke Object Storage, dan penyesuaian stok oleh pemilik toko. -> *Maps to: `FR-07`*
  - `F4-04` **Pemrosesan Order Penjual & Ringkasan Penjualan**: Daftar order masuk milik toko, konfirmasi proses barang, input nomor resi, dan rekap jumlah order serta omzet toko. -> *Maps to: `FR-07`*

### State Transition Matrix (Siklus Hidup Pesanan)

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> PAID : payment_verified
    PENDING --> CANCELLED : expired_or_buyer_cancelled
    PAID --> PROCESSED : seller_confirms
    PAID --> CANCELLED : seller_rejects_with_refund
    PROCESSED --> SHIPPED : tracking_number_submitted
    SHIPPED --> DELIVERED : buyer_confirms_receipt
    DELIVERED --> [*]
    CANCELLED --> [*]
```

| State Awal | Event / Aksi | State Tujuan | Aktor / Pemicu | Guard / Syarat |
| :--- | :--- | :--- | :--- | :--- |
| `PENDING` | `payment_verified` | `PAID` | Payment Webhook | HMAC signature valid & nominal cocok |
| `PENDING` | `expired_or_buyer_cancelled` | `CANCELLED` | Pembeli / Cron Job | Kembalikan `products.stock` secara atomik |
| `PAID` | `seller_confirms` | `PROCESSED` | Pemilik Toko | `orders.store_id` milik seller terautentikasi |
| `PROCESSED` | `tracking_number_submitted` | `SHIPPED` | Pemilik Toko | Nomor resi & nama kurir tidak kosong |
| `SHIPPED` | `buyer_confirms_receipt` | `DELIVERED` | Pembeli | `orders.buyer_id` cocok dengan user sesi |

---

## 4. User Flow

### 4.1 Alur Pembeli - Dari Melihat Barang Sampai Pesanan Diterima
1. **Jelajah Katalog**: Pembeli membuka beranda/katalog, mencari atau memfilter produk (`F1-01`), lalu membuka detail produk (`F1-02`).
2. **Keranjang Belanja**: Pembeli menambahkan produk ke keranjang dan menyesuaikan jumlah (`F1-03`).
3. **Checkout & Pembayaran**: Pembeli memilih alamat & kurir, menekan Checkout (`F2-01`), lalu diarahkan ke halaman pembayaran (`F2-02`).
   - *Skenario Gagal*: Jika stok habis saat checkout atau pembayaran kadaluarsa (> 24 jam), sistem menampilkan `STOCK_INSUFFICIENT` atau membatalkan order menjadi `CANCELLED` dan mengembalikan stok.
4. **Pelacakan & Penerimaan**: Setelah webhook memverifikasi pembayaran (`PAID`), pembeli memantau status hingga `SHIPPED` dan melihat resi (`F2-03`), lalu menekan tombol **Pesanan Diterima** saat barang tiba (`DELIVERED`).
5. **Riwayat & Chat**: Pembeli dapat meninjau arsip transaksi (`F3-01`) atau mengirim chat ke toko (`F3-02`) kapan saja jika butuh bantuan.

```mermaid
flowchart TD
    A["Pembeli Buka Katalog"] --> B["Pilih Produk & Tambah ke Keranjang"]
    B --> C["Klik Checkout dan Pilih Alamat"]
    C --> D{"Stok Mencukupi saat Locking?"}
    D -- "Tidak" --> E["Tampilkan Error Stok Habis"]
    D -- "Ya" --> F["Buat Order PENDING & Redirect Payment"]
    F --> G{"Pembayaran Sukses Sebelum 24 Jam?"}
    G -- "Tidak" --> H["Order CANCELLED & Stok Dikembalikan"]
    G -- "Ya" --> I["Order PAID -> PROCESSED -> SHIPPED"]
    I --> J["Pembeli Lacak Resi & Terima Barang"]
    J --> K["Konfirmasi Pesanan Diterima (DELIVERED)"]
```

### 4.2 Alur Pemilik Toko
1. **Setup Toko & Produk**: Pemilik toko login, melengkapi profil toko (`F4-02`), dan mengunggah katalog produk beserta stok awal (`F4-03`).
2. **Terima & Proses Pesanan**: Saat order berstatus `PAID` masuk, pemilik toko memverifikasi pesanan (`PROCESSED`), mengemas barang, lalu menginput nomor resi pengiriman (`SHIPPED`) (`F4-04`).
3. **Layanan Pembeli & Pantau Penjualan**: Pemilik toko membalas pesan pembeli lewat fitur chat (`F3-02`) dan memantau ringkasan order/omzet di dashboard toko (`F4-04`).

```mermaid
flowchart TD
    S1["Pemilik Toko Login"] --> S2["Kelola Profil Toko & Produk"]
    S2 --> S3["Terima Notifikasi Order PAID"]
    S3 --> S4["Konfirmasi Pesanan (PROCESSED)"]
    S4 --> S5["Kirim Barang & Input Resi (SHIPPED)"]
    S5 --> S6["Balas Chat Pembeli & Pantau Rekap Penjualan"]
```

### 4.3 Urutan Rilis Sesuai Fase & Verification Strategy

```mermaid
flowchart LR
    P1["Fase 1: Katalog & Keranjang"] --> P2["Fase 2: Checkout & Pelacakan"]
    P2 --> P3["Fase 3: Riwayat & Chat"]
    P3 --> P4["Fase 4: Kelola Toko & Akun"]
```

| Fase | Ruang Lingkup Rilis | Dependensi Teknis | Kriteria Rilis & Test Strategy Wajib |
| :--- | :--- | :--- | :--- |
| **Fase 1** | Katalog publik, detail produk, keranjang | Auth JWT dasar, PostgreSQL inti, Redis cache, S3 storage | Integration test paginasi, filter pencarian, dan penolakan `qty > stock` |
| **Fase 2** | Checkout atomik, payment gateway, tracking | Tabel & API Fase 1 + Sandbox Payment Webhook + Cron worker | Concurrency test 20 goroutine paralel berebut 1 stok terakhir, idempotency retry test, dan test verifikasi HMAC webhook |
| **Fase 3** | Riwayat order snapshot & chat realtime | Data `orders` Fase 2 + Redis Pub/Sub WebSocket | Uji immutability harga snapshot saat harga produk diubah, serta uji pengiriman pesan chat realtime tanpa duplikasi |
| **Fase 4** | Dashboard toko, CRUD produk, manajemen akun | RBAC `buyer`/`seller` + seluruh modul order | Audit otorisasi anti-IDOR lintas toko (`seller A` dilarang mengubah produk/order `seller B`) dan E2E flow penjual |

---

## 5. Architecture

### 5.1 Gambaran Sistem (System Overview)
Sistem menggunakan arsitektur **Modular Monolith** berbahasa Go agar mudah dideploy, memiliki batas modul domain yang jelas (`auth`, `catalog`, `cart`, `order`, `tracking`, `chat`, `store`), dan mendukung transaksi ACID lintas modul dalam satu database PostgreSQL tanpa kompleksitas *distributed transaction* di v1.

```mermaid
flowchart LR
    Client["Web Client (Next.js)"] --> Proxy["Reverse Proxy / Rate Limiter"]
    Proxy --> API["Backend Modular Monolith (Go API + WS)"]
    API --> DB[("PostgreSQL 16 (Primary ACID)")]
    API --> Redis[("Redis (Cache + Chat PubSub)")]
    API --> S3["Object Storage (S3 / R2)"]
    API --> PG["Payment Gateway & Webhook"]
```

### 5.2 Tech Stack & Komponen Utama
| Layer | Pilihan Teknologi | Status | Tanggung Jawab Utama |
| :--- | :--- | :--- | :--- |
| **Frontend** | Next.js (App Router, TypeScript) | `[NEW]` | SSR katalog (SEO), UI keranjang, checkout, tracking, chat, dashboard toko |
| **Backend API** | Go (Fiber/Echo + WebSocket) | `[NEW]` | Business logic, auth/RBAC, atomic checkout, webhook receiver, realtime chat |
| **Database** | PostgreSQL 16 | `[NEW]` | Penyimpanan transaksional ACID, constraint relasional, snapshot historis |
| **Cache & Realtime** | Redis 7 | `[NEW]` | Cache katalog populer, rate limiting, pub/sub pesan WebSocket |
| **Object Storage** | S3 / Cloudflare R2 | `[NEW]` | Penyimpanan foto produk, logo toko, dan lampiran gambar chat |

### 5.3 Batas Modul, Kontrak API & Standard Error Codes
- **Auth & Account (`[NEW]`)**: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/me`, `PUT /api/v1/me`, `CRUD /api/v1/me/addresses`
- **Catalog & Cart (`[NEW]`)**: `GET /api/v1/products`, `GET /api/v1/products/:id`, `GET /api/v1/cart`, `POST /api/v1/cart/items`, `PATCH /api/v1/cart/items/:id`, `DELETE /api/v1/cart/items/:id`
- **Checkout, Tracking & History (`[NEW]`)**: `POST /api/v1/orders/checkout`, `GET /api/v1/orders`, `GET /api/v1/orders/:id`, `POST /api/v1/orders/:id/confirm-delivery`, `POST /api/v1/webhooks/payment`
- **Chat (`[NEW]`)**: `GET /api/v1/chats/rooms`, `POST /api/v1/chats/rooms`, `GET /api/v1/chats/rooms/:id/messages`, `WS /api/v1/ws/chats`
- **Store Management (`[NEW]`)**: `PUT /api/v1/seller/store`, `CRUD /api/v1/seller/products`, `GET /api/v1/seller/orders`, `POST /api/v1/seller/orders/:id/process`, `POST /api/v1/seller/orders/:id/ship`

#### Format Error Standar & Katalog Kode Error
```json
{
  "error": {
    "code": "STOCK_INSUFFICIENT",
    "message": "Stok produk tidak mencukupi untuk jumlah yang diminta.",
    "request_id": "req_01JXYZ"
  }
}
```

| HTTP Status | Error Code | Kapan Terjadi | Penanganan Client |
| :--- | :--- | :--- | :--- |
| `400` | `VALIDATION_ERROR` | Payload input tidak sesuai skema validasi | Tampilkan pesan validasi per field |
| `401` | `UNAUTHORIZED` | Access token tidak ada atau kadaluarsa | Lakukan refresh token atau arahkan login |
| `403` | `FORBIDDEN_RESOURCE` | User/toko mencoba mengakses resource pihak lain | Tolak request dan catat ke audit log |
| `409` | `STOCK_INSUFFICIENT` | Stok kalah cepat saat *row locking* checkout | Muat ulang keranjang & tampilkan sisa stok |
| `409` | `DUPLICATE_IDEMPOTENCY_KEY` | Request checkout ulang terdeteksi dengan key sama | Kembalikan detail order yang sudah terbuat |
| `422` | `INVALID_STATE_TRANSITION` | Aksi melanggar state machine (misal `CANCELLED` ke `SHIPPED`) | Tolak mutasi & sinkronkan status terbaru |

### 5.4 Keamanan & Ketahanan Sistem (`ARCH-SEC`)
- **Otorisasi & Anti-IDOR**: Setiap endpoint `/seller/*` dan `/orders/*` memverifikasi `user_id` atau `store_id` dari klaim JWT, bukan dari parameter body.
- **Idempotency Checkout**: Klien wajib mengirim header `Idempotency-Key` (UUID v4) pada `POST /api/v1/orders/checkout`.
- **Webhook Verification**: Endpoint `/api/v1/webhooks/payment` memvalidasi HMAC-SHA256 signature header dan mengabaikan event duplikat secara idempoten.

---

## 6. Skema Database

### 6.1 Entity-Relationship Diagram (ERD)
```mermaid
erDiagram
    USERS ||--o{ USER_ADDRESSES : has
    USERS ||--o| STORES : owns
    USERS ||--o| CARTS : owns
    STORES ||--o{ PRODUCTS : sells
    CATEGORIES ||--o{ PRODUCTS : categorizes
    CARTS ||--o{ CART_ITEMS : contains
    PRODUCTS ||--o{ CART_ITEMS : referenced_in
    USERS ||--o{ ORDERS : places
    STORES ||--o{ ORDERS : fulfills
    ORDERS ||--o{ ORDER_ITEMS : contains
    ORDERS ||--o| PAYMENTS : paid_by
    ORDERS ||--o| SHIPMENTS : shipped_via
    SHIPMENTS ||--o{ SHIPMENT_EVENTS : logs
    USERS ||--o{ CHAT_ROOMS : participates
    STORES ||--o{ CHAT_ROOMS : participates
    CHAT_ROOMS ||--o{ CHAT_MESSAGES : contains
```

### 6.2 Ringkasan Entitas & Aturan Integritas
| Tabel | Status | Deskripsi | Relasi & Kebijakan `ON DELETE` | Index Penting |
| :--- | :--- | :--- | :--- | :--- |
| `users` | `[NEW]` | Akun pembeli & pemilik toko | - | `UNIQUE(email)` |
| `user_addresses` | `[NEW]` | Buku alamat pengguna | `FK -> users (ON DELETE CASCADE)` | `INDEX(user_id)` |
| `stores` | `[NEW]` | Profil toko (`1:1` per seller) | `FK -> users (ON DELETE RESTRICT)` | `UNIQUE(owner_id)` |
| `categories` | `[NEW]` | Kategori produk | - | `UNIQUE(slug)` |
| `products` | `[NEW]` | Katalog produk & stok | `FK -> stores (ON DELETE RESTRICT)`, `FK -> categories (ON DELETE RESTRICT)` | `INDEX(store_id, is_active)`, `INDEX(category_id)` |
| `carts` | `[NEW]` | Keranjang aktif pembeli | `FK -> users (ON DELETE CASCADE)` | `UNIQUE(buyer_id)` |
| `cart_items` | `[NEW]` | Item produk di keranjang | `FK -> carts (ON DELETE CASCADE)`, `FK -> products (ON DELETE CASCADE)` | `UNIQUE(cart_id, product_id)` |
| `orders` | `[NEW]` | Header pesanan & snapshot alamat | `FK -> users (ON DELETE RESTRICT)`, `FK -> stores (ON DELETE RESTRICT)` | `UNIQUE(idempotency_key)`, `INDEX(buyer_id, created_at)`, `INDEX(store_id, status)` |
| `order_items` | `[NEW]` | Item pesanan & snapshot harga | `FK -> orders (ON DELETE RESTRICT)`, `FK -> products (ON DELETE RESTRICT)` | `INDEX(order_id)` |
| `payments` | `[NEW]` | Tagihan & status pembayaran | `FK -> orders (ON DELETE RESTRICT)` | `UNIQUE(order_id)`, `UNIQUE(gateway_ref)` |
| `shipments` | `[NEW]` | Kurir & nomor resi | `FK -> orders (ON DELETE RESTRICT)` | `UNIQUE(order_id)`, `INDEX(tracking_number)` |
| `shipment_events` | `[NEW]` | Log kronologis pelacakan | `FK -> shipments (ON DELETE CASCADE)` | `INDEX(shipment_id, occurred_at)` |
| `chat_rooms` | `[NEW]` | Room chat 1-on-1 buyer & toko | `FK -> users (ON DELETE RESTRICT)`, `FK -> stores (ON DELETE RESTRICT)` | `UNIQUE(buyer_id, store_id)` |
| `chat_messages` | `[NEW]` | Pesan dalam room chat | `FK -> chat_rooms (ON DELETE CASCADE)`, `FK -> users (ON DELETE RESTRICT)` | `INDEX(room_id, created_at)` |

### 6.3 DDL SQL (Referensi Implementasi PostgreSQL 16)

```sql
CREATE TABLE users (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email           VARCHAR(255) NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    full_name       VARCHAR(150) NOT NULL,
    phone           VARCHAR(32),
    role            VARCHAR(32) NOT NULL CHECK (role IN ('buyer', 'seller')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE user_addresses (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id         BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    label           VARCHAR(64) NOT NULL,
    recipient_name  VARCHAR(150) NOT NULL,
    phone           VARCHAR(32) NOT NULL,
    full_address    TEXT NOT NULL,
    city            VARCHAR(100) NOT NULL,
    postal_code     VARCHAR(16) NOT NULL,
    is_default      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_user_addresses_user_id ON user_addresses(user_id);

CREATE TABLE stores (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_id        BIGINT NOT NULL UNIQUE REFERENCES users(id) ON DELETE RESTRICT,
    name            VARCHAR(150) NOT NULL,
    slug            VARCHAR(160) NOT NULL UNIQUE,
    description     TEXT,
    logo_url        TEXT,
    origin_city     VARCHAR(100) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE categories (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    slug            VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE products (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_id        BIGINT NOT NULL REFERENCES stores(id) ON DELETE RESTRICT,
    category_id     BIGINT NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
    name            VARCHAR(200) NOT NULL,
    description     TEXT NOT NULL,
    price_idr       BIGINT NOT NULL CHECK (price_idr >= 0),
    stock           INTEGER NOT NULL CHECK (stock >= 0),
    image_urls      JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    deleted_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_products_store_active ON products(store_id, is_active) WHERE deleted_at IS NULL;
CREATE INDEX idx_products_category_id ON products(category_id);

CREATE TABLE carts (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    buyer_id        BIGINT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE cart_items (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cart_id         BIGINT NOT NULL REFERENCES carts(id) ON DELETE CASCADE,
    product_id      BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (cart_id, product_id)
);
CREATE INDEX idx_cart_items_product_id ON cart_items(product_id);

CREATE TABLE orders (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_number        VARCHAR(40) NOT NULL UNIQUE,
    buyer_id            BIGINT NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    store_id            BIGINT NOT NULL REFERENCES stores(id) ON DELETE RESTRICT,
    idempotency_key     VARCHAR(100) NOT NULL UNIQUE,
    status              VARCHAR(24) NOT NULL CHECK (status IN ('PENDING', 'PAID', 'PROCESSED', 'SHIPPED', 'DELIVERED', 'CANCELLED')),
    subtotal_idr        BIGINT NOT NULL CHECK (subtotal_idr >= 0),
    shipping_cost_idr   BIGINT NOT NULL CHECK (shipping_cost_idr >= 0),
    total_amount_idr    BIGINT NOT NULL CHECK (total_amount_idr >= 0),
    shipping_snapshot   JSONB NOT NULL,
    expires_at          TIMESTAMPTZ NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_orders_buyer_created ON orders(buyer_id, created_at DESC);
CREATE INDEX idx_orders_store_status ON orders(store_id, status);

CREATE TABLE order_items (
    id                      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id                BIGINT NOT NULL REFERENCES orders(id) ON DELETE RESTRICT,
    product_id              BIGINT NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    product_name_snapshot   VARCHAR(200) NOT NULL,
    unit_price_idr_snapshot BIGINT NOT NULL CHECK (unit_price_idr_snapshot >= 0),
    quantity                INTEGER NOT NULL CHECK (quantity > 0),
    line_total_idr          BIGINT NOT NULL CHECK (line_total_idr >= 0)
);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);

CREATE TABLE payments (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id        BIGINT NOT NULL UNIQUE REFERENCES orders(id) ON DELETE RESTRICT,
    gateway_ref     VARCHAR(120) NOT NULL UNIQUE,
    payment_method  VARCHAR(50) NOT NULL,
    amount_idr      BIGINT NOT NULL CHECK (amount_idr >= 0),
    status          VARCHAR(24) NOT NULL CHECK (status IN ('PENDING', 'PAID', 'EXPIRED', 'FAILED')),
    paid_at         TIMESTAMPTZ,
    raw_webhook     JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE shipments (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id        BIGINT NOT NULL UNIQUE REFERENCES orders(id) ON DELETE RESTRICT,
    courier_code    VARCHAR(32) NOT NULL,
    service_name    VARCHAR(64) NOT NULL,
    tracking_number VARCHAR(100),
    shipped_at      TIMESTAMPTZ,
    delivered_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_shipments_tracking_number ON shipments(tracking_number);

CREATE TABLE shipment_events (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    shipment_id     BIGINT NOT NULL REFERENCES shipments(id) ON DELETE CASCADE,
    status_label    VARCHAR(64) NOT NULL,
    description     TEXT NOT NULL,
    occurred_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_shipment_events_shipment_occurred ON shipment_events(shipment_id, occurred_at ASC);

CREATE TABLE chat_rooms (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    buyer_id        BIGINT NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    store_id        BIGINT NOT NULL REFERENCES stores(id) ON DELETE RESTRICT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (buyer_id, store_id)
);
CREATE INDEX idx_chat_rooms_store_id ON chat_rooms(store_id);

CREATE TABLE chat_messages (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    room_id         BIGINT NOT NULL REFERENCES chat_rooms(id) ON DELETE CASCADE,
    sender_id       BIGINT NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    related_order_id BIGINT REFERENCES orders(id) ON DELETE SET NULL,
    message_text    TEXT NOT NULL,
    attachment_url  TEXT,
    is_read         BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_chat_messages_room_created ON chat_messages(room_id, created_at ASC);
```

### 6.4 Aturan Migrasi & Snapshot Data
- **Price & Shipping Snapshot**: `order_items` menyimpan `product_name_snapshot` dan `unit_price_idr_snapshot`, sedangkan `orders` menyimpan `shipping_snapshot` (penerima, telepon, alamat lengkap) dalam JSONB agar riwayat order tetap akurat meski produk dihapus (*soft delete*) atau alamat pengguna diubah.
- **Soft Delete vs Hard Delete**: Tabel transaksi (`orders`, `order_items`, `payments`, `shipments`) menggunakan `ON DELETE RESTRICT` sehingga data keuangan dan riwayat tidak pernah hilang terhapus; katalog `products` memakai `deleted_at` (*soft delete*).

---

## Lampiran: Assumptions & Open Questions
- **Asumsi (`ASM-01`)**: Setiap order pada v1 hanya berisi item dari 1 toko (`single-store checkout`); jika keranjang berisi produk dari beberapa toko, checkout dipisah per toko.
- **Asumsi (`ASM-02`)**: Ongkos kirim dihitung melalui API kurir eksternal atau tabel tarif tetap per kota saat Fase 2.
- **Pertanyaan Terbuka (`OQ-01`)**: Payment gateway apa yang dipilih untuk integrasi produksi (Midtrans, Xendit, atau Stripe)?
- **Pertanyaan Terbuka (`OQ-02`)**: Apakah `buyer` otomatis bisa membuka toko di akun yang sama, atau harus registrasi akun terpisah dengan role `seller`?
