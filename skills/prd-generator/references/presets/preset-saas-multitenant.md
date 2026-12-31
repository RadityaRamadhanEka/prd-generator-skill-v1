# Domain Preset: SaaS Multi-Tenant Application

Gunakan preset ini sebagai tambahan acuan di atas [prd-template.md](../prd-template.md) ketika menyusun PRD untuk aplikasi **SaaS B2B/B2C multi-tenant** (multi-organisasi / workspace, RBAC tim, subscription billing, dan batas kuota).

---

## 1. Struktur Peran & Isolasi Tenant

| Peran | Scope | Hak Akses Utama |
| :--- | :--- | :--- |
| **Platform Admin** *(opsional)* | Global | Kelola tenant, suspend/aktifkan akun, pantau metrik sistem |
| **Tenant Owner** | Per `tenant_id` | Kelola billing/plan, hapus workspace, atur semua member |
| **Tenant Admin** | Per `tenant_id` | Undang/cabut member, ubah konfigurasi workspace |
| **Member / Viewer** | Per `tenant_id` | Akses fitur inti sesuai role & izin workspace |

**Strategi Isolasi Data (pilih 1 & tulis eksplisit di Bab 2 & Bab 5):**
- **Shared Database, Shared Schema + `tenant_id` *(default v1)***: Hemat biaya & mudah migrasi, wajib `WHERE tenant_id = :active_tenant_id` di middleware/query layer (direkomendasikan diperkuat **PostgreSQL Row-Level Security / RLS**).
- **Schema-per-Tenant / DB-per-Tenant**: Hanya jika ada tuntutan kepatuhan/regulasi enterprise atau isolasi performa ekstrem.

---

## 2. Rekomendasi Pembagian 4 Fase

- **Fase 1 - Auth, Onboarding & Tenant Setup**: Registrasi, login (JWT/Session HTTP-only), pembuatan workspace/tenant pertama otomatis (`owner`), dan middleware resolusi tenant aktif.
- **Fase 2 - Core Workspace & Manajemen Tim (RBAC)**: Fitur bisnis inti berbasis `tenant_id`, undangan member via email/token kadaluarsa, perpindahan role, serta pencabutan akses instan.
- **Fase 3 - Subscription, Billing & Kuota**: Paket langganan (`free`, `pro`, `enterprise`), integrasi payment/billing webhook idempoten, enforcement batas kuota (jumlah seat, storage, API request/bulan), dan penanganan *grace period* saat pembayaran gagal.
- **Fase 4 - Audit Log, Analitik & Operasional**: Pencatatan aktivitas sensitif (`audit_logs` immutable), dashboard pemakaian kuota per tenant, ekspor laporan, serta opsi SSO/MFA.

---

## 3. NFR & Error Codes Tambahan Khusus SaaS

- **Tenant Isolation NFR**: 0 kebocoran data lintas tenant pada automated integration test (`tenant A` mencoba membaca/mengubah ID resource milik `tenant B` wajib HTTP `403`/`404`).
- **Rate Limiting per Tenant**: Terapkan limit per `tenant_id` (bukan hanya per IP) agar 1 tenant berat tidak mengganggu tenant lain (*noisy neighbor protection*).
- **Webhook Billing Idempotency**: Simpan `event_id` unik dari provider billing agar retry webhook tidak menggandakan perpanjangan masa aktif.

| HTTP Status | Error Code | Kapan Terjadi |
| :--- | :--- | :--- |
| `403` | `INSUFFICIENT_TENANT_ROLE` | Member mencoba aksi khusus `admin`/`owner` |
| `403` | `TENANT_SUSPENDED` | Workspace ditangguhkan akibat tagihan menunggak / moderasi |
| `402` / `429` | `PLAN_QUOTA_EXCEEDED` | Pemakaian melebihi batas paket (seat, project, storage) |
| `410` | `INVITE_EXPIRED` | Token undangan member sudah melewati batas berlaku |

---

## 4. Minesweeper Traps (Wajib Dicek di Tahap 5)

- [ ] **Cross-Tenant Query Leak**: Apakah *setiap* tabel domain (termasuk tabel child bila relevan) & query `JOIN` sudah ter-filter oleh `tenant_id` dari sesi JWT/context, bukan input body?
- [ ] **Race Condition Kuota / Seat**: Saat 2 undangan diterima bersamaan di sisa 1 slot paket, apakah pengecekan kuota berjalan atomik dalam transaksi DB?
- [ ] **Downgrade & Proration Plan**: Apa yang terjadi jika tenant turun dari `pro` (10 seat) ke `free` (3 seat)? Tentukan kebijakan *read-only / lock extra seats*, bukan menghapus data user diam-diam.
- [ ] **Audit Trail**: Perubahan role, penghapusan resource penting, dan perubahan paket wajib tercatat di `audit_logs` (`actor_id`, `tenant_id`, `action`, `metadata`, `created_at`).

---

## 5. Snippet Skema Database Inti (PostgreSQL 16)

```sql
CREATE TABLE tenants (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            VARCHAR(150) NOT NULL,
    slug            VARCHAR(120) NOT NULL UNIQUE,
    status          VARCHAR(24) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'PAST_DUE', 'SUSPENDED')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE tenant_members (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id       BIGINT NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    user_id         BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role            VARCHAR(24) NOT NULL CHECK (role IN ('owner', 'admin', 'member', 'viewer')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, user_id)
);
CREATE INDEX idx_tenant_members_user_id ON tenant_members(user_id);

CREATE TABLE plans (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code            VARCHAR(40) NOT NULL UNIQUE,
    name            VARCHAR(100) NOT NULL,
    price_monthly_idr BIGINT NOT NULL CHECK (price_monthly_idr >= 0),
    max_seats       INTEGER NOT NULL CHECK (max_seats > 0),
    storage_limit_mb INTEGER NOT NULL CHECK (storage_limit_mb > 0),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE subscriptions (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id           BIGINT NOT NULL UNIQUE REFERENCES tenants(id) ON DELETE RESTRICT,
    plan_id             BIGINT NOT NULL REFERENCES plans(id) ON DELETE RESTRICT,
    external_sub_id     VARCHAR(120) UNIQUE,
    status              VARCHAR(24) NOT NULL CHECK (status IN ('TRIALING', 'ACTIVE', 'PAST_DUE', 'CANCELLED')),
    current_period_end  TIMESTAMPTZ NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE billing_events (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    provider_event_id VARCHAR(120) NOT NULL UNIQUE,
    tenant_id       BIGINT REFERENCES tenants(id) ON DELETE SET NULL,
    event_type      VARCHAR(80) NOT NULL,
    payload         JSONB NOT NULL,
    processed_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_billing_events_tenant_id ON billing_events(tenant_id);

CREATE TABLE audit_logs (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id       BIGINT NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    actor_user_id   BIGINT REFERENCES users(id) ON DELETE SET NULL,
    action          VARCHAR(100) NOT NULL,
    target_type     VARCHAR(64) NOT NULL,
    target_id       VARCHAR(64),
    metadata        JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_audit_logs_tenant_created ON audit_logs(tenant_id, created_at DESC);
```
