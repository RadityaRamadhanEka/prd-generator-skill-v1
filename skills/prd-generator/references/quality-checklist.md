# Minesweeper Quality Audit Checklist (Pre-Engineering Gate)

Checklist ini disarikan dari praktik terbaik `scalershare/prd-generator`, `nizaalkhot/skills`, dan `luv-jeri/projects-prd-generator` untuk mencegah bug arsitektur dan jebakan implementasi sebelum menulis kode.

---

## 1. Kelengkapan Struktur & Traceability
- [ ] Semua 6 bab wajib ada: **Overview**, **Requirements** (FR, NFR, Batasan), **Core Features** (terbagi per Fase), **User Flow** (alur tiap aktor + urutan rilis sesuai fase), **Architecture**, dan **Skema Database**.
- [ ] Setiap item di **Core Features** terhubung ke `FR-XX`, muncul di **User Flow**, memiliki endpoint/modul di **Architecture**, dan punya tabel/kolom pendukung di **Skema Database**.
- [ ] Three-Sided Scope Matrix terisi jelas: `DO`, `SKIPPED-FOR-NOW`, dan `WON'T-DO`.

## 2. Kualitas Persyaratan (FR, NFR, Batasan)
- [ ] Tidak ada NFR yang abstrak/klise (setiap klaim performa, uptime, keamanan punya angka/algoritma spesifik).
- [ ] Batasan teknis, bisnis, integrasi eksternal, dan regulasi tertulis eksplisit.
- [ ] Skenario error / edge case didefinisikan untuk alur kritikal (bukan hanya *happy path*).

## 3. Jebakan Database & Integritas Data (Database Traps)
- [ ] **Uang & Angka Presisi**: Kolom harga, ongkir, diskon, dan total TIDAK memakai `FLOAT`/`DOUBLE`; wajib `DECIMAL(15,2)` atau integer minor unit (`BIGINT`).
- [ ] **Zona Waktu**: Semua kolom waktu memakai `TIMESTAMPTZ` (UTC), bukan `TIMESTAMP` tanpa timezone.
- [ ] **Foreign Key Cascade Policy**: Setiap `FK` menentukan kebijakan eksplisit (`ON DELETE RESTRICT` untuk data finansial/order agar riwayat tidak ikut terhapus; `CASCADE` hanya untuk child murni seperti `cart_items`).
- [ ] **Snapshot Historis**: Data transaksi (`order_items`, alamat pengiriman pada order) menyimpan snapshot nilai saat transaksi terjadi, tidak hanya me-referensi tabel master yang bisa berubah.
- [ ] **Indexing**: Seluruh kolom `FK`, kolom filter utama (`status`, `store_id`, `user_id`, `created_at`), dan kunci pencarian sudah memiliki index.
- [ ] **Uniqueness**: Mencegah duplikasi data (misal `UNIQUE(cart_id, product_id)` atau `UNIQUE(idempotency_key)`).

## 4. Jebakan Konkurensi, State Machine & Keamanan
- [ ] **Race Condition / Overselling**: Pengurangan stok atau klaim kuota menjelaskan mekanisme penguncian (`SELECT ... FOR UPDATE`, atomic conditional `UPDATE ... WHERE stock >= qty`, atau optimistic locking `version`).
- [ ] **Idempotency**: Mutasi pembayaran/checkout dan webhook memiliki mekanisme idempotency agar retry jaringan tidak menciptakan order ganda.
- [ ] **State Machine Jelas**: Status entitas (misal status order) memiliki daftar transisi yang legal dan menolak transisi ilegal (misal dari `CANCELLED` tidak bisa ke `SHIPPED`).
- [ ] **Anti-IDOR & Isolasi Tenant/Toko**: Setiap akses/mutasi oleh pemilik toko atau pembeli terverifikasi kepemilikannya (`store_id` / `user_id` dari token sesi, bukan percaya input body semata).
- [ ] **Upload & Media**: Validasi tipe MIME, ukuran maksimum file, dan penyimpanan lewat object storage (bukan blob di DB).

## 5. Kualitas Diagram & Kesiapan Rilis
- [ ] Diagram Mermaid (`flowchart`, `sequenceDiagram`, `erDiagram`) valid sintaksnya (label dengan karakter khusus/kurung dibungkus tanda kutip `"..."`, tanpa HTML tag).
- [ ] Urutan rilis per fase jelas dependensinya (Fase N+1 tidak memecah kontrak Fase N) dan setiap fase punya *Exit Criteria*.
