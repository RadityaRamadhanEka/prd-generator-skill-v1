# Hasil Eksplorasi GitHub: PRD Generator Skills & Frameworks

Dokumentasi ini merangkum hasil riset repositori open-source di GitHub terkait `SKILL.md` / framework pembuatan PRD yang disesuaikan untuk kebutuhan **Software Engineer**.

---

## 1. Perbandingan Repositori terhadap Kebutuhan 6 Bab

Kebutuhan minimum yang dievaluasi:
1. **Overview**
2. **Requirements** (Persyaratan Fungsional, Non-Fungsional, Batasan)
3. **Core Features** (bertahap per fase)
4. **User Flow** (multi-peran + urutan rilis sesuai fase)
5. **Architecture** (gambaran sistem)
6. **Skema Database**

| Repositori GitHub | 1. Overview | 2. FR, NFR & Batasan | 3. Core Features (Fase) | 4. User Flow | 5. Architecture | 6. Skema DB | Catatan Utama |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| [scalershare/prd-generator](https://github.com/scalershare/prd-generator) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | Workflow 6 tahap, Minesweeper audit, pencegahan jebakan teknis |
| [nizaalkhot/skills](https://github.com/nizaalkhot/skills) | ✅ | ✅ | ✅ | ✅ | ➕ | ➕ | Memecah `PRD.md`, `ARCHITECTURE.md`, `DATABASE.md`, `SECURITY.md` |
| [luongnv89/skills](https://github.com/luongnv89/skills) | ✅ | ✅ | ✅ | ✅ | ➕ | ➕ | Pipeline `product-planner`: `prd-generator` → `tad-generator` → `tasks-generator` |
| [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | ✅ | ✅ | ✅ | ✅ | ➕ | ➕ | Framework multi-agent (PM, BA, Architect, Dev, QA) |
| [github/spec-kit](https://github.com/github/spec-kit) | ✅ | ✅ | ✅ | 🟡 | ➕ | ➕ | Spec-Driven Development resmi GitHub (`Specify` → `Plan` → `Tasks`) |
| [nandanosql/prd_generator_skill](https://github.com/nandanosql/prd_generator_skill) | ✅ | 🟡 | ✅ | ✅ | ✅ | 🟡 | "Golden Template" 6 bab + Mermaid diagram |
| [ghostyfrig/create-prd-skill](https://github.com/ghostyfrig/create-prd-skill) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 14 bab B2B detail (data model & UML), basis referensi berbahasa Mandarin |
| [luv-jeri/projects-prd-generator](https://github.com/luv-jeri/projects-prd-generator) | ✅ | ✅ | ✅ | 🟡 | 🟡 | ❌ | Fail-closed validation & Three-Sided Scope Matrix |
| [kaosensei/claude-plugin-prd-generator](https://github.com/kaosensei/claude-plugin-prd-generator) | ✅ | ✅ | 🟡 | 🟡 | ❌ | ❌ | Socratic 5 dimensi, BDD acceptance criteria, Assumptions Register |
| [dredozubov/prd-generator](https://github.com/dredozubov/prd-generator) | ✅ | 🟡 | ✅ | 🟡 | ✅ | ❌ | Plugin `/create-prd` ringkas dengan MVP & implementation phases |
| [snarktank/ai-dev-tasks](https://github.com/snarktank/ai-dev-tasks) | ✅ | 🟡 | 🟡 | 🟡 | ❌ | ❌ | Ringan untuk PM/task breakdown awal, tanpa arsitektur & DB |

> `✅` Ada di dokumen PRD · `➕` Ada via companion skill/tahap lanjutan · `🟡` Parsial · `❌` Tidak ada

---

## 2. Pola Terbaik yang Diadopsi ke Custom Skill Ini

1. **Dari `scalershare/prd-generator`**:
   - **6-Stage Structured Workflow & Minesweeper Audit**: Pemeriksaan jebakan developer sebelum coding (kebijakan `ON DELETE` pada Foreign Key, larangan `FLOAT/DOUBLE` untuk nominal uang, penyeragaman timezone UTC, *race condition* stok, dan *idempotency*).
2. **Dari `nizaalkhot/skills` (`system-architect`) & `luongnv89/skills`**:
   - **ID Traceability**: Penggunaan kode unik `FR-*`, `NFR-*`, `CON-*`, `F*-*`, `ARCH-*`, `DB-*` agar fitur, alur, API, dan tabel database saling terverifikasi.
   - **Split Spec Mode**: Opsi memisah output menjadi `specs/PRD.md`, `specs/ARCHITECTURE.md`, dan `specs/DATABASE.md` untuk proyek skala besar.
3. **Dari `luv-jeri/projects-prd-generator`**:
   - **Three-Sided Scope Matrix**: Pemisahan tegas antara `DO`, `SKIPPED-FOR-NOW`, dan `WON'T-DO` untuk mencegah *scope creep*.
4. **Dari `nandanosql/prd_generator_skill` & `kaosensei/claude-plugin-prd-generator`**:
   - **Mermaid-First Diagrams**: Diagram alur pengguna (`flowchart`), arsitektur sistem, dan ERD (`erDiagram`).
   - **BDD Acceptance Criteria (`Given / When / Then`)** dan **Assumptions Register & Open Questions**.
