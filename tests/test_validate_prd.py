"""Unit tests for skills/prd-generator/scripts/validate_prd.py."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "skills" / "prd-generator" / "scripts" / "validate_prd.py"
VALID_PRD = REPO_ROOT / "examples" / "ecommerce-prd.md"
BROKEN_PRD = REPO_ROOT / "tests" / "fixtures" / "prd-broken.md"

_spec = importlib.util.spec_from_file_location("validate_prd", SCRIPT_PATH)
assert _spec is not None and _spec.loader is not None
validate_prd = importlib.util.module_from_spec(_spec)
sys.modules["validate_prd"] = validate_prd
_spec.loader.exec_module(validate_prd)


class TestValidatePRD(unittest.TestCase):
    def test_valid_example_passes_strictly(self) -> None:
        issues = validate_prd.validate_file(VALID_PRD)
        self.assertEqual(issues, [], f"Expected no issues, got: {issues}")

    def test_broken_fixture_detects_all_rule_categories(self) -> None:
        issues = validate_prd.validate_file(BROKEN_PRD)
        errors = [i for i in issues if i.severity == "ERROR"]
        warnings = [i for i in issues if i.severity == "WARNING"]

        error_messages = "\n".join(i.message for i in errors)
        warning_messages = "\n".join(i.message for i in warnings)

        # Structure order
        self.assertIn("appears before", error_messages)
        # Placeholders
        self.assertIn("TBD", error_messages)
        self.assertIn("[...]", error_messages)
        # SQL traps
        self.assertIn("FLOAT/DOUBLE/REAL", error_messages)
        self.assertIn("TIMESTAMPTZ", error_messages)
        self.assertIn("ON DELETE", error_messages)
        # Mermaid HTML
        self.assertIn("HTML tags", error_messages)
        # Missing NFR
        self.assertIn("NFR-XX", error_messages)

        # Warnings
        self.assertIn("double quotes", warning_messages)
        self.assertIn("CON-XX", warning_messages)
        self.assertIn("FR-01", warning_messages)
        self.assertIn("SKIPPED-FOR-NOW", warning_messages)
        self.assertIn("WON'T-DO", warning_messages)

    def test_multiline_foreign_key_with_on_delete_is_accepted(self) -> None:
        sql_doc = """# PRD Test
## 1. Overview
Ringkasan singkat.
## 2. Requirements
- `FR-01`: Fitur contoh.
- `NFR-01`: Latency <= 200ms.
- `CON-01`: PostgreSQL 16.
Scope: DO, SKIPPED-FOR-NOW, WON'T-DO.
## 3. Core Features
- `F1-01`: Maps to `FR-01`.
## 4. User Flow
```mermaid
flowchart TD
    A["Mulai (Web)"] --> B["Selesai"]
```
## 5. Architecture
Modular monolith.
## 6. Skema Database
```sql
CREATE TABLE order_items (
    id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    amount_idr BIGINT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_order
        FOREIGN KEY (order_id)
        REFERENCES orders(id)
        ON DELETE RESTRICT
);
```
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "multiline.md"
            path.write_text(sql_doc, encoding="utf-8")
            issues = validate_prd.validate_file(path)
            self.assertEqual(issues, [], f"Unexpected issues: {issues}")

    def test_cli_json_and_exit_codes(self) -> None:
        ok_proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), str(VALID_PRD), "--strict", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok_proc.returncode, 0, ok_proc.stderr)
        ok_data = json.loads(ok_proc.stdout)
        self.assertTrue(ok_data["passed"])
        self.assertEqual(ok_data["errors"], 0)
        self.assertEqual(ok_data["warnings"], 0)

        bad_proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), str(BROKEN_PRD), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(bad_proc.returncode, 1)
        bad_data = json.loads(bad_proc.stdout)
        self.assertFalse(bad_data["passed"])
        self.assertGreaterEqual(bad_data["errors"], 1)

    def test_strict_fails_on_warnings_only(self) -> None:
        warn_only_doc = """# PRD Warn Only
## 1. Overview
Ringkasan.
## 2. Requirements
- `FR-01`: Fitur contoh.
- `NFR-01`: Uptime >= 99.9%.
## 3. Core Features
- `F1-01`: Maps to `FR-01`.
## 4. User Flow
```mermaid
flowchart TD
    A["Mulai"] --> B["Selesai"]
```
## 5. Architecture
Modular monolith.
## 6. Skema Database
```sql
CREATE TABLE items (
    id BIGINT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "warn_only.md"
            path.write_text(warn_only_doc, encoding="utf-8")

            normal_proc = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(normal_proc.returncode, 0)

            strict_proc = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(path), "--strict"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(strict_proc.returncode, 1)


if __name__ == "__main__":
    unittest.main()
