# Contributing to PRD Generator Skill

Kontribusi sangat diterima untuk meningkatkan kualitas template PRD, checklist audit engineering, maupun validator otomatis.

## Struktur Perubahan Utama
- `skills/prd-generator/SKILL.md`: Alur kerja utama & aturan penulisan untuk AI agent.
- `skills/prd-generator/references/prd-template.md`: Master template 6 bab PRD.
- `skills/prd-generator/references/quality-checklist.md`: Checklist *Minesweeper Audit*.
- `skills/prd-generator/scripts/validate_prd.py`: Validator deterministik Python (zero-dependency).
- `examples/ecommerce-prd.md`: Contoh output PRD penuh sebagai acuan kualitas.

## Checklist Sebelum Mengirim Pull Request
1. Jika mengubah aturan di `SKILL.md` atau `prd-template.md`, pastikan contoh di `examples/ecommerce-prd.md` tetap sinkron.
2. Jalankan validator terhadap contoh PRD:
   ```bash
   python skills/prd-generator/scripts/validate_prd.py examples/ecommerce-prd.md
   ```
3. Pastikan file `SKILL.md` tetap memiliki YAML frontmatter yang valid (`name` dan `description`).
4. Jangan ubah struktur wajib **6 bab utama** (*Overview, Requirements, Core Features, User Flow, Architecture, Skema Database*) karena itu kontrak inti skill ini.
