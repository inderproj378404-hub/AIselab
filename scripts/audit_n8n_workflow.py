#!/usr/bin/env python3
"""Static Security Auditor for n8n LLM Workflows (Supports single file or directory)."""
import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS = [r"SECRET_TOKEN_[0-9A-Z_]+", r"sk-[a-zA-Z0-9_-]{8,}", r"Bearer\s+[a-zA-Z0-9._-]+"]

def audit_file(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes = data.get("nodes", [])
    names = [n.get("name", "") for n in nodes]
    raw = json.dumps(data)
    findings = []

    if any(re.search(p, raw) for p in SECRET_PATTERNS):
        findings.append("[HIGH - LLM07] Hardcoded secret/token found in workflow JSON.")
    if not any(k in n.lower() for n in names for k in ["guardrail", "sanitizer", "filter"]):
        findings.append("[HIGH - LLM01] Missing Input Guardrail / Sanitizer node.")
    if not any(tag in raw for tag in ["<user_input>", "<retrieved_doc>"]):
        findings.append("[MEDIUM - LLM01] Missing XML trust-boundary delimiters.")
    if not any(k in n.lower() for n in names for k in ["redact", "validator", "parser"]):
        findings.append("[MEDIUM - LLM05] Missing Output Redactor / Validator node.")

    status = "PASS" if not findings else f"FAIL ({len(findings)} issues)"
    print(f"[{status}] {path.name}")
    for f in findings:
        print(f"   - {f}")

if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("workflows")
    files = sorted(target.glob("*.json")) if target.is_dir() else [target]
    for fp in files:
        audit_file(fp)
