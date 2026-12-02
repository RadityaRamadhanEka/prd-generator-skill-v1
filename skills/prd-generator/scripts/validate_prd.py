#!/usr/bin/env python3
"""Deterministic validator for engineering-grade PRD markdown documents."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Tuple

REQUIRED_SECTIONS: List[Tuple[str, str]] = [
    ("1. Overview", r"^##\s+1\.\s+Overview\b"),
    ("2. Requirements", r"^##\s+2\.\s+Requirements\b"),
    ("3. Core Features", r"^##\s+3\.\s+Core\s+Features\b"),
    ("4. User Flow", r"^##\s+4\.\s+User\s+Flow\b"),
    ("5. Architecture", r"^##\s+5\.\s+Architecture\b"),
    ("6. Skema Database", r"^##\s+6\.\s+Skema\s+Database\b"),
]

PLACEHOLDER_PATTERNS: List[Tuple[str, str]] = [
    ("Unfilled [...] ellipsis", r"\[\.\.\.\]"),
    ("Placeholder date YYYY-MM-DD", r"\bYYYY-MM-DD\b"),
    ("Unresolved TBD marker", r"\bTBD\b"),
    ("Unresolved TODO marker", r"\bTODO\b"),
    ("Unfilled template bracket", r"\[(?:Nama\s+[^\]]+|Peran\s*\d*[^\]]*|Backend\s*/\s*Frontend[^\]]*|Jelaskan\s+[^\]]+|Siapa\s+mereka|Aksi\s+utama|Daftar\s+[^\]]+|Ringkasan\s+[^\]]+|X|Y|N)\]"),
]

MONEY_COL_RE = re.compile(
    r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s+(?:FLOAT\d*|DOUBLE(?:\s+PRECISION)?|REAL)\b",
    re.IGNORECASE,
)
MONEY_NAME_RE = re.compile(
    r"(?:price|amount|total|subtotal|fee|discount|ongkir|shipping_cost|tax|balance|nominal)",
    re.IGNORECASE,
)
NON_TZ_TIMESTAMP_RE = re.compile(
    r"\bTIMESTAMP(?!\s+WITH\s+TIME\s+ZONE)\b",
    re.IGNORECASE,
)
MERMAID_HTML_RE = re.compile(r"<(?:br|b|i|strong|em|span|div|p)\b[^>]*>", re.IGNORECASE)
MERMAID_UNQUOTED_PAREN_RE = re.compile(r'\b[A-Za-z0-9_-]+\[([^"\[\]\(\)][^\[\]]*\([^\[\]]*\)[^\[\]]*)\]')


@dataclass
class Issue:
    severity: str  # "ERROR" or "WARNING"
    category: str
    line: int
    message: str


def extract_fenced_blocks(lines: List[str], lang: str) -> List[Tuple[int, List[Tuple[int, str]]]]:
    """Return list of (start_line, [(line_no, text), ...]) for fenced blocks matching lang."""
    blocks: List[Tuple[int, List[Tuple[int, str]]]] = []
    in_block = False
    current_lang = ""
    start_line = 0
    buf: List[Tuple[int, str]] = []

    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not in_block:
            if stripped.startswith("```"):
                current_lang = stripped[3:].strip().lower()
                if current_lang == lang.lower():
                    in_block = True
                    start_line = idx
                    buf = []
                else:
                    in_block = True
                    current_lang = "__other__"
        else:
            if stripped.startswith("```"):
                if current_lang == lang.lower():
                    blocks.append((start_line, buf))
                in_block = False
                current_lang = ""
                buf = []
            elif current_lang == lang.lower():
                buf.append((idx, raw))
    return blocks


def check_sections(lines: List[str], issues: List[Issue]) -> None:
    """Verify all 6 mandatory sections exist in order."""
    found_positions: List[Tuple[str, int]] = []
    for name, pattern in REQUIRED_SECTIONS:
        regex = re.compile(pattern, re.IGNORECASE)
        matched_line = None
        for idx, line in enumerate(lines, start=1):
            if regex.match(line.strip()):
                matched_line = idx
                break
        if matched_line is None:
            issues.append(Issue("ERROR", "Structure", 1, f"Missing mandatory section: '## {name}'."))
        else:
            found_positions.append((name, matched_line))

    for i in range(1, len(found_positions)):
        prev_name, prev_line = found_positions[i - 1]
        curr_name, curr_line = found_positions[i]
        if curr_line < prev_line:
            issues.append(
                Issue(
                    "ERROR",
                    "Structure",
                    curr_line,
                    f"Section '{curr_name}' appears before '{prev_name}' (line {prev_line}).",
                )
            )


def check_placeholders(lines: List[str], issues: List[Issue]) -> None:
    """Detect leftover template placeholders outside fenced code blocks."""
    in_code = False
    for idx, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for label, pattern in PLACEHOLDER_PATTERNS:
            if re.search(pattern, line):
                issues.append(Issue("ERROR", "Placeholder", idx, f"{label} found: {line.strip()[:80]}"))


def check_sql_blocks(lines: List[str], issues: List[Issue]) -> None:
    """Audit SQL DDL blocks for precision, UTC timestamps, and FK ON DELETE policies."""
    sql_blocks = extract_fenced_blocks(lines, "sql")
    if not sql_blocks:
        issues.append(Issue("WARNING", "Database", 1, "No ```sql DDL block found in Section 6."))
        return

    for _, block_lines in sql_blocks:
        joined_clauses: List[Tuple[int, str]] = []
        buf = ""
        buf_line = 0

        for line_no, text in block_lines:
            stripped = text.strip()
            if not stripped or stripped.startswith("--"):
                continue

            # Money precision check
            money_match = MONEY_COL_RE.match(stripped)
            if money_match and MONEY_NAME_RE.search(money_match.group(1)):
                issues.append(
                    Issue(
                        "ERROR",
                        "Database",
                        line_no,
                        f"Column '{money_match.group(1)}' uses FLOAT/DOUBLE/REAL; use DECIMAL(15,2) or BIGINT.",
                    )
                )

            # Timestamp UTC check
            if NON_TZ_TIMESTAMP_RE.search(stripped):
                issues.append(
                    Issue(
                        "ERROR",
                        "Database",
                        line_no,
                        "Use TIMESTAMPTZ (or TIMESTAMP WITH TIME ZONE) instead of bare TIMESTAMP.",
                    )
                )

            # Accumulate comma/semicolon-separated DDL clauses for multi-line FK checks
            if not buf:
                buf_line = line_no
            buf = f"{buf} {stripped}".strip()
            if stripped.endswith(",") or stripped.endswith(";") or stripped.endswith(");"):
                joined_clauses.append((buf_line, buf))
                buf = ""

        if buf:
            joined_clauses.append((buf_line, buf))

        for clause_line, clause in joined_clauses:
            if re.search(r"\bREFERENCES\b", clause, re.IGNORECASE):
                if not re.search(r"\bON\s+DELETE\b", clause, re.IGNORECASE):
                    issues.append(
                        Issue(
                            "ERROR",
                            "Database",
                            clause_line,
                            f"Foreign key missing explicit ON DELETE policy: {clause[:90]}",
                        )
                    )


def check_mermaid_blocks(lines: List[str], issues: List[Issue]) -> None:
    """Check Mermaid diagrams for HTML tags and risky unquoted parentheses."""
    mermaid_blocks = extract_fenced_blocks(lines, "mermaid")
    if not mermaid_blocks:
        issues.append(Issue("WARNING", "Diagrams", 1, "No ```mermaid diagram blocks found."))
        return

    for _, block_lines in mermaid_blocks:
        diagram_type = ""
        for line_no, text in block_lines:
            stripped = text.strip()
            if not stripped:
                continue
            if not diagram_type:
                diagram_type = stripped.lower()
                continue

            if MERMAID_HTML_RE.search(stripped):
                issues.append(
                    Issue(
                        "ERROR",
                        "Mermaid",
                        line_no,
                        "HTML tags (<br>, <b>, etc.) are disallowed in Mermaid labels.",
                    )
                )

            if diagram_type.startswith(("flowchart", "graph")):
                if MERMAID_UNQUOTED_PAREN_RE.search(stripped):
                    issues.append(
                        Issue(
                            "WARNING",
                            "Mermaid",
                            line_no,
                            'Wrap Mermaid node labels containing parentheses in double quotes, e.g. A["Label (Info)"].',
                        )
                    )


def check_traceability_and_scope(content: str, issues: List[Issue]) -> None:
    """Verify FR/NFR/CON/Feature IDs and Three-Sided Scope Matrix presence."""
    fr_ids = re.findall(r"\bFR-\d+\b", content)
    nfr_ids = re.findall(r"\bNFR-\d+\b", content)
    con_ids = re.findall(r"\bCON-\d+\b", content)
    feat_ids = re.findall(r"\bF\d+-\d+\b", content)

    if not fr_ids:
        issues.append(Issue("ERROR", "Traceability", 1, "No Functional Requirement IDs (FR-XX) found."))
    if not nfr_ids:
        issues.append(Issue("ERROR", "Traceability", 1, "No Non-Functional Requirement IDs (NFR-XX) found."))
    if not con_ids:
        issues.append(Issue("WARNING", "Traceability", 1, "No Constraint IDs (CON-XX) found."))
    if not feat_ids:
        issues.append(Issue("WARNING", "Traceability", 1, "No Phased Feature IDs (e.g. F1-01) found."))

    for fr in sorted(set(fr_ids)):
        if fr_ids.count(fr) < 2:
            issues.append(
                Issue(
                    "WARNING",
                    "Traceability",
                    1,
                    f"{fr} appears only once; verify it is mapped in Core Features / User Flow.",
                )
            )

    for marker in ("DO", "SKIPPED-FOR-NOW", "WON'T-DO"):
        if marker not in content:
            issues.append(
                Issue(
                    "WARNING",
                    "Scope",
                    1,
                    f"Three-Sided Scope Matrix marker '{marker}' not found.",
                )
            )


def validate_file(path: Path) -> List[Issue]:
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    issues: List[Issue] = []

    check_sections(lines, issues)
    check_placeholders(lines, issues)
    check_sql_blocks(lines, issues)
    check_mermaid_blocks(lines, issues)
    check_traceability_and_scope(content, issues)
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate PRD markdown against engineering standards.")
    parser.add_argument("prd_path", type=Path, help="Path to the PRD markdown file.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures (exit code 1).")
    parser.add_argument("--json", action="store_true", help="Output validation report as JSON.")
    args = parser.parse_args()

    if not args.prd_path.is_file():
        print(f"Error: File not found: {args.prd_path}", file=sys.stderr)
        return 1

    issues = validate_file(args.prd_path)
    errors = [i for i in issues if i.severity == "ERROR"]
    warnings = [i for i in issues if i.severity == "WARNING"]

    if args.json:
        payload = {
            "file": str(args.prd_path),
            "errors": len(errors),
            "warnings": len(warnings),
            "passed": len(errors) == 0 and (not args.strict or len(warnings) == 0),
            "issues": [asdict(i) for i in issues],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"PRD Audit: {args.prd_path}")
        print(f"Summary  : {len(errors)} error(s), {len(warnings)} warning(s)")
        for issue in issues:
            print(f"  [{issue.severity}] line {issue.line} ({issue.category}): {issue.message}")
        if not issues:
            print("  PASS: All structural, SQL, Mermaid, and traceability checks passed.")

    if errors:
        return 1
    if args.strict and warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
