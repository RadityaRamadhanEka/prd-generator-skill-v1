# Referensi Multi-Dialect Skema Database (Bab 6)

Panduan konversi standar integritas data dari default **PostgreSQL 16 DDL** ke **MySQL 8.0**, **Prisma ORM**, dan **Drizzle ORM** agar aturan *Minesweeper Audit* tetap terjaga di berbagai tech stack.

---

## 1. Tabel Padanan Tipe Data & Aturan Wajib

| Kebutuhan | PostgreSQL 16 (Default) | MySQL 8.0 (`InnoDB`) | Prisma (`postgresql`) | Drizzle ORM (`pg-core`) |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Key** | `BIGINT GENERATED ALWAYS AS IDENTITY` | `BIGINT UNSIGNED AUTO_INCREMENT` | `BigInt @id @default(autoincrement())` | `bigint("id", { mode: "number" }).primaryKey().generatedAlwaysAsIdentity()` |
| **Nominal Uang** *(IDR/minor unit)* | `BIGINT` *(atau `DECIMAL(15,2)`)* | `BIGINT` *(atau `DECIMAL(15,2)`)* | `BigInt` *(atau `Decimal @db.Decimal(15, 2)`)* | `bigint("amount", { mode: "number" })` *(atau `numeric("amount", { precision: 15, scale: 2 })`)* |
| **Timestamp UTC** | `TIMESTAMPTZ` | `DATETIME(3)` *(wajib UTC di app/DB)* | `DateTime @db.Timestamptz(3)` | `timestamp("created_at", { withTimezone: true })` |
| **Snapshot / Data Semi-Struktur** | `JSONB` | `JSON` | `Json` | `jsonb("shipping_snapshot")` |
| **Foreign Key (Transaksi)** | `REFERENCES orders(id) ON DELETE RESTRICT` | `FOREIGN KEY (...) REFERENCES orders(id) ON DELETE RESTRICT` | `@relation(fields: [orderId], references: [id], onDelete: Restrict)` | `.references(() => orders.id, { onDelete: "restrict" })` |
| **Foreign Key (Child Murni)** | `ON DELETE CASCADE` | `ON DELETE CASCADE` | `onDelete: Cascade` | `{ onDelete: "cascade" }` |
| **Partial Index (Soft Delete)** | `CREATE INDEX ... WHERE deleted_at IS NULL` | Generated column / composite index `(store_id, deleted_at)` | `@@index([storeId, isActive])` *(partial index via SQL migration)* | `index("...").on(...).where(sql\`deleted_at IS NULL\`)` |

> **Aturan tetap di semua dialect:** dilarang memakai `FLOAT`/`DOUBLE`/`REAL` untuk nominal uang, selalu tetapkan `ON DELETE` secara eksplisit pada setiap relasi FK, dan simpan *price/shipping snapshot* pada tabel item transaksi.

---

## 2. Contoh Setara: `orders` & `order_items`

### A. MySQL 8.0 (`sql`)
```sql
CREATE TABLE orders (
    id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_number      VARCHAR(40) NOT NULL UNIQUE,
    buyer_id          BIGINT UNSIGNED NOT NULL,
    store_id          BIGINT UNSIGNED NOT NULL,
    idempotency_key   VARCHAR(100) NOT NULL UNIQUE,
    status            VARCHAR(24) NOT NULL,
    total_amount_idr  BIGINT NOT NULL,
    shipping_snapshot JSON NOT NULL,
    expires_at        DATETIME(3) NOT NULL,
    created_at        DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at        DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    CHECK (total_amount_idr >= 0),
    CHECK (status IN ('PENDING', 'PAID', 'PROCESSED', 'SHIPPED', 'DELIVERED', 'CANCELLED')),
    INDEX idx_orders_buyer_created (buyer_id, created_at),
    INDEX idx_orders_store_status (store_id, status),
    CONSTRAINT fk_orders_buyer FOREIGN KEY (buyer_id) REFERENCES users(id) ON DELETE RESTRICT,
    CONSTRAINT fk_orders_store FOREIGN KEY (store_id) REFERENCES stores(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

**Catatan MySQL:**
- Wajib gunakan `ENGINE=InnoDB` agar `FOREIGN KEY`, `CHECK`, dan transaksi ACID benar-benar ditegakkan.
- Gunakan `DATETIME(3)` dengan session/server timezone `UTC` untuk menghindari batas tahun 2038 dan perilaku konversi implisit pada `TIMESTAMP` lama.

---

### B. Prisma Schema (`prisma`)
```prisma
enum OrderStatus {
  PENDING
  PAID
  PROCESSED
  SHIPPED
  DELIVERED
  CANCELLED
}

model Order {
  id               BigInt      @id @default(autoincrement())
  orderNumber      String      @unique @map("order_number") @db.VarChar(40)
  buyerId          BigInt      @map("buyer_id")
  storeId          BigInt      @map("store_id")
  idempotencyKey   String      @unique @map("idempotency_key") @db.VarChar(100)
  status           OrderStatus @default(PENDING)
  totalAmountIdr   BigInt      @map("total_amount_idr")
  shippingSnapshot Json        @map("shipping_snapshot")
  expiresAt        DateTime    @map("expires_at") @db.Timestamptz(3)
  createdAt        DateTime    @default(now()) @map("created_at") @db.Timestamptz(3)
  updatedAt        DateTime    @updatedAt @map("updated_at") @db.Timestamptz(3)

  buyer User        @relation(fields: [buyerId], references: [id], onDelete: Restrict)
  store Store       @relation(fields: [storeId], references: [id], onDelete: Restrict)
  items OrderItem[]

  @@index([buyerId, createdAt(sort: Desc)], map: "idx_orders_buyer_created")
  @@index([storeId, status], map: "idx_orders_store_status")
  @@map("orders")
}

model OrderItem {
  id                   BigInt @id @default(autoincrement())
  orderId              BigInt @map("order_id")
  productId            BigInt @map("product_id")
  productNameSnapshot  String @map("product_name_snapshot") @db.VarChar(200)
  unitPriceIdrSnapshot BigInt @map("unit_price_idr_snapshot")
  quantity             Int
  lineTotalIdr         BigInt @map("line_total_idr")

  order   Order   @relation(fields: [orderId], references: [id], onDelete: Restrict)
  product Product @relation(fields: [productId], references: [id], onDelete: Restrict)

  @@index([orderId], map: "idx_order_items_order_id")
  @@map("order_items")
}
```

**Catatan Prisma:**
- `CHECK (quantity > 0)` dan `CHECK (total_amount_idr >= 0)` belum diekspresikan native di `schema.prisma`; tambahkan lewat file migrasi SQL kustom atau validasi layer aplikasi + migrasi.
- Selalu serialisasi `BigInt` ke `string` saat dikembalikan lewat JSON API agar tidak memicu `TypeError: Do not know how to serialize a BigInt`.

---

### C. Drizzle ORM — PostgreSQL (`typescript`)
```ts
import {
  bigint,
  check,
  index,
  integer,
  jsonb,
  pgEnum,
  pgTable,
  timestamp,
  varchar,
} from "drizzle-orm/pg-core";
import { sql } from "drizzle-orm";

export const orderStatusEnum = pgEnum("order_status", [
  "PENDING",
  "PAID",
  "PROCESSED",
  "SHIPPED",
  "DELIVERED",
  "CANCELLED",
]);

export const orders = pgTable(
  "orders",
  {
    id: bigint("id", { mode: "number" }).primaryKey().generatedAlwaysAsIdentity(),
    orderNumber: varchar("order_number", { length: 40 }).notNull().unique(),
    buyerId: bigint("buyer_id", { mode: "number" })
      .notNull()
      .references(() => users.id, { onDelete: "restrict" }),
    storeId: bigint("store_id", { mode: "number" })
      .notNull()
      .references(() => stores.id, { onDelete: "restrict" }),
    idempotencyKey: varchar("idempotency_key", { length: 100 }).notNull().unique(),
    status: orderStatusEnum("status").notNull().default("PENDING"),
    totalAmountIdr: bigint("total_amount_idr", { mode: "number" }).notNull(),
    shippingSnapshot: jsonb("shipping_snapshot").notNull(),
    expiresAt: timestamp("expires_at", { withTimezone: true }).notNull(),
    createdAt: timestamp("created_at", { withTimezone: true }).notNull().defaultNow(),
    updatedAt: timestamp("updated_at", { withTimezone: true }).notNull().defaultNow(),
  },
  (table) => [
    index("idx_orders_buyer_created").on(table.buyerId, table.createdAt.desc()),
    index("idx_orders_store_status").on(table.storeId, table.status),
    check("chk_orders_total_non_negative", sql`${table.totalAmountIdr} >= 0`),
  ]
);
```

**Catatan Drizzle ORM:**
- Untuk nilai uang > `Number.MAX_SAFE_INTEGER` (atau multi-currency dengan desimal), gunakan `bigint(..., { mode: "bigint" })` atau `numeric(..., { precision: 15, scale: 2 })`.
- Pastikan kolom waktu selalu memakai `{ withTimezone: true }`.

---

## 3. Catatan Validasi Otomatis
Saat menggunakan dialect selain PostgreSQL DDL di Bab 6:
- `validate_prd.py` saat ini mengaudit blok ```` ```sql ```` secara penuh. Untuk **MySQL 8.0**, blok tetap diaudit sebagai SQL (`BIGINT`/`DECIMAL`, `ON DELETE`).
- Untuk **Prisma** / **Drizzle**, sertakan minimal 1 blok ringkasan DDL ```` ```sql ```` atau jalankan audit checklist manual bagian *Jebakan Database* di [quality-checklist.md](./quality-checklist.md).
