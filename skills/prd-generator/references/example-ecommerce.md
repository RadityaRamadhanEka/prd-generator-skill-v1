# Contoh Referensi: PRD Aplikasi E-Commerce Multi-Fase

Gunakan contoh ini sebagai standar kedalaman detail ketika membuat PRD untuk aplikasi transaksi/marketplace atau saat user memberikan kerangka fase seperti:
- **Fase 1 - Katalog & Keranjang**
- **Fase 2 - Checkout & Pelacakan**
- **Fase 3 - Riwayat & Chat**
- **Fase 4 - Kelola Toko & Akun**

*(Ringkasan struktur acuan — saat men-generate PRD nyata, lengkapi seluruh tabel, acceptance criteria, endpoint, dan DDL SQL secara penuh.)*

---

## Pemetaan Cepat Antar Bab (Traceability Reference)

1. **Overview**:
   - Masalah: Pembeli butuh belanja online dengan stok akurat & pelacakan jelas; pemilik toko butuh manajemen produk, order, dan komunikasi langsung.
   - Aktor: **Pembeli (`buyer`)**, **Pemilik Toko (`seller`)**.
2. **Requirements**:
   - **FR**: Mencakup katalog, pencarian/filter, keranjang, checkout + pembayaran, tracking pengiriman, riwayat order, chat pembeli-penjual, serta manajemen toko & akun.
   - **NFR**: API p95 < 300ms, idempotency checkout, atomic stock locking, RBAC + ownership check (`store_id` / `buyer_id`), UTC timestamp, `DECIMAL`/`BIGINT` untuk harga.
   - **Batasan**: 1 akun toko per seller pada v1, pembayaran via 1 payment gateway, kurir tracking via webhook/polling API eksternal, tidak ada multi-currency di v1.
3. **Core Features (4 Fase)**:
   - **Fase 1 - Katalog & Keranjang**: Listing & detail produk, kategori, pencarian/filter, manajemen keranjang (`add`, `update qty`, `remove`), validasi stok real-time.
   - **Fase 2 - Checkout & Pelacakan**: Ringkasan alamat & ongkir, pembuatan order (atomic stock reserve + `idempotency_key`), integrasi pembayaran + webhook verifikasi, pelacakan status & nomor resi (`PENDING -> PAID -> PROCESSED -> SHIPPED -> DELIVERED / CANCELLED`).
   - **Fase 3 - Riwayat & Chat**: Daftar & detail riwayat transaksi + invoice snapshot, filter status, room chat 1-on-1 antara pembeli & toko (terkait produk/order) dengan notifikasi realtime.
   - **Fase 4 - Kelola Toko & Akun**: Profil akun & multi-alamat pembeli, profil toko, CRUD produk & stok, proses pesanan masuk (konfirmasi, input resi), ringkasan penjualan toko.
4. **User Flow**:
   - **Alur Pembeli**: Lihat katalog -> pilih produk -> tambah ke keranjang -> checkout -> bayar -> lacak pesanan -> pesanan diterima -> lihat riwayat / chat toko.
   - **Alur Pemilik Toko**: Kelola akun & profil toko -> tambah/update produk & stok -> terima notifikasi order lunas -> proses & kirim barang (input resi) -> balas chat pembeli -> pantau riwayat penjualan.
   - **Urutan Rilis**: Fase 1 (Fondasi Katalog & Cart) -> Fase 2 (Transaksi & Tracking) -> Fase 3 (Retensi: Riwayat & Chat) -> Fase 4 (Self-Service Seller & Akun Lengkap).
5. **Architecture**:
   - Modular Monolith (`Auth`, `Catalog`, `Cart`, `Order & Payment`, `Tracking`, `Chat`, `Store`), API Gateway/Reverse Proxy, PostgreSQL (primary ACID), Redis (cache katalog + WebSocket pub/sub chat + rate limit), Object Storage (foto produk & lampiran chat), Payment & Courier Gateway.
6. **Skema Database**:
   - Tabel inti per fase:
     - *Fondasi & Fase 1*: `users`, `user_addresses`, `stores`, `categories`, `products`, `carts`, `cart_items`
     - *Fase 2*: `orders` (dengan `idempotency_key`, `status`, `shipping_snapshot`), `order_items` (dengan `price_snapshot`, `product_name_snapshot`), `payments`, `shipments`, `shipment_events`
     - *Fase 3*: `chat_rooms`, `chat_messages`
     - *Fase 4*: Mengaktifkan kolom & endpoint manajemen penuh pada `stores`, `products`, `users`, plus `audit_logs` bila diperlukan.
