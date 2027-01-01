# Domain Preset: AI / RAG Application

Gunakan preset ini sebagai tambahan acuan di atas [prd-template.md](../prd-template.md) ketika menyusun PRD untuk aplikasi **AI / Retrieval-Augmented Generation (RAG)** (chatbot berbasis dokumen, *knowledge search*, atau asisten internal dengan LLM + vector database).

---

## 1. Peran & Komponen Utama

| Peran | Hak Akses Utama |
| :--- | :--- |
| **End User** | Mengirim pertanyaan, melihat jawaban beserta sitasi sumber, memberi feedback (*thumbs up/down*) |
| **Knowledge Curator / Admin** | Mengunggah, memperbarui, dan menghapus dokumen sumber pada *knowledge base*, memantau status *ingestion* |
| **Platform Engineer** *(opsional)* | Mengatur versi prompt, parameter *chunking*/retrieval, batas biaya token, dan *eval suite* |

**Alur Utama Pipeline:**
- **Ingestion (Async Worker):** `Upload Dokumen -> Validasi MIME/Ukuran -> Extract Text -> Chunking + Metadata -> Generate Embedding -> Simpan ke Vector DB`
- **Query (Online):** `Pertanyaan User -> Filter ACL/Knowledge Base -> Hybrid/Vector Retrieval -> Rerank (opsional) -> Prompt Assembly -> LLM Streaming Response + Citations`

---

## 2. Rekomendasi Pembagian 4 Fase

- **Fase 1 - Ingestion & Vector Indexing Pipeline**: Upload dokumen (PDF/MD/DOCX), deduplikasi via `content_hash`, ekstraksi teks, *chunking* dengan metadata sumber (`page`, `section`), pembuatan embedding async via queue/worker, dan status progres (`QUEUED -> PROCESSING -> READY / FAILED`).
- **Fase 2 - Retrieval & Grounded Chat**: Endpoint Q&A/chat berbasis *streaming* (SSE/WebSocket), filter retrieval wajib berdasarkan hak akses/`knowledge_base_id`, jawaban wajib menyertakan sitasi chunk sumber, dan penolakan halusinasi (*"informasi tidak ditemukan"*) bila skor relevansi di bawah threshold.
- **Fase 3 - Feedback, Guardrails & Evaluasi**: Tombol feedback user, filter *prompt injection* / PII masking dasar, pencatatan `model_name` & versi prompt, serta *golden dataset* evaluasi (*retrieval recall*, *faithfulness/groundedness*).
- **Fase 4 - Governance, Quota & Cost Monitoring**: Multi-collection/ACL per tim, batas kuota token harian/bulanan per user atau tenant, pelacakan estimasi biaya per request, dan *reindex* otomatis saat model embedding berubah.

---

## 3. NFR, Guardrails & Error Codes Khusus AI/RAG

- **Latency & Streaming**: Time-To-First-Token (**TTFT**) <= 2.5s (p95); batas timeout upstream LLM <= 30s dengan *exponential backoff* untuk `429`/`5xx` sementara.
- **Kualitas Jawaban**: >= 90% klaim faktual pada *golden eval set* memiliki sitasi ke chunk yang benar-benar ada; jika similarity score < threshold, sistem tidak mengarang jawaban.
- **Token & Cost Budget**: Catat `input_tokens`, `output_tokens`, dan biaya dalam satuan integer presisi (`BIGINT` *micro-USD*, bukan `FLOAT`) pada setiap respons AI.
- **Data Privacy**: Pastikan kebijakan *zero data retention* / opt-out training dari provider LLM tertulis di Batasan (`CON-XX`).

| HTTP Status | Error Code | Kapan Terjadi |
| :--- | :--- | :--- |
| `415` | `UNSUPPORTED_DOCUMENT_TYPE` | Format/MIME file di luar whitelist (`pdf`, `md`, `txt`, `docx`) |
| `422` | `DOCUMENT_PROCESSING_FAILED` | File corrupt, terkunci password, atau hasil ekstraksi teks kosong |
| `429` | `TOKEN_BUDGET_EXCEEDED` | Pemakaian token user/tenant melewati kuota periode aktif |
| `504` | `LLM_PROVIDER_TIMEOUT` | Upstream API LLM/embedding melewati batas timeout |
| `200` *(flag)* | `INSUFFICIENT_CONTEXT` | Tidak ada chunk relevan di atas threshold; kembalikan jawaban *safe fallback* |

---

## 4. Minesweeper Traps (Wajib Dicek di Tahap 5)

- [ ] **Orphan / Stale Vectors**: Saat dokumen dihapus atau di-update, seluruh chunk lama wajib ikut terhapus (`ON DELETE CASCADE`) atau ditandai tidak aktif agar tidak terus muncul di hasil pencarian.
- [ ] **Retrieval ACL Leak**: Filter izin akses (`tenant_id`, `knowledge_base_id`, `visibility`) wajib dijalankan **sebelum/di dalam query vector search**, bukan menyaring setelah top-K diambil.
- [ ] **Embedding Dimension Lock**: Catat nama model & dimensi vektor secara eksplisit (misal `1536`); mengganti model embedding mewajibkan kolom/index baru dan proses *re-embed* penuh.
- [ ] **Asynchronous Ingestion**: Jangan proses parsing PDF & embedding di request HTTP sinkron; gunakan job queue dengan status `FAILED` + alasan error yang jelas.
- [ ] **Prompt Injection & Secret Isolation**: Perlakukan teks dari dokumen sebagai data tak tepercaya (*untrusted context*) — jangan pernah menaruh API key atau instruksi admin sensitif di prompt yang bisa diekstrak.

---

## 5. Snippet Skema Database Inti (PostgreSQL 16 + `pgvector`)

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE knowledge_bases (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_id        BIGINT NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    name            VARCHAR(150) NOT NULL,
    embedding_model VARCHAR(100) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_knowledge_bases_owner_id ON knowledge_bases(owner_id);

CREATE TABLE documents (
    id                BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    knowledge_base_id BIGINT NOT NULL REFERENCES knowledge_bases(id) ON DELETE CASCADE,
    title             VARCHAR(255) NOT NULL,
    source_uri        TEXT NOT NULL,
    mime_type         VARCHAR(100) NOT NULL,
    content_hash      CHAR(64) NOT NULL,
    ingestion_status  VARCHAR(24) NOT NULL DEFAULT 'QUEUED' CHECK (ingestion_status IN ('QUEUED', 'PROCESSING', 'READY', 'FAILED')),
    error_message     TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (knowledge_base_id, content_hash)
);
CREATE INDEX idx_documents_kb_status ON documents(knowledge_base_id, ingestion_status);

CREATE TABLE document_chunks (
    id                BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id       BIGINT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    knowledge_base_id BIGINT NOT NULL REFERENCES knowledge_bases(id) ON DELETE CASCADE,
    chunk_index       INTEGER NOT NULL CHECK (chunk_index >= 0),
    content           TEXT NOT NULL,
    metadata          JSONB NOT NULL DEFAULT '{}'::jsonb,
    embedding         vector(1536) NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (document_id, chunk_index)
);
CREATE INDEX idx_chunks_kb_id ON document_chunks(knowledge_base_id);
CREATE INDEX idx_chunks_embedding_hnsw ON document_chunks USING hnsw (embedding vector_cosine_ops);

CREATE TABLE chat_sessions (
    id                BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id           BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    knowledge_base_id BIGINT NOT NULL REFERENCES knowledge_bases(id) ON DELETE CASCADE,
    title             VARCHAR(200),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_chat_sessions_user_id ON chat_sessions(user_id);

CREATE TABLE chat_messages (
    id                     BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id             BIGINT NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role                   VARCHAR(16) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content                TEXT NOT NULL,
    citations              JSONB NOT NULL DEFAULT '[]'::jsonb,
    model_name             VARCHAR(100),
    prompt_version         VARCHAR(40),
    input_tokens           INTEGER NOT NULL DEFAULT 0 CHECK (input_tokens >= 0),
    output_tokens          INTEGER NOT NULL DEFAULT 0 CHECK (output_tokens >= 0),
    estimated_cost_microusd BIGINT NOT NULL DEFAULT 0 CHECK (estimated_cost_microusd >= 0),
    feedback_rating        SMALLINT CHECK (feedback_rating IN (-1, 1)),
    created_at             TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_chat_messages_session_created ON chat_messages(session_id, created_at ASC);
```
