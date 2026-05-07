from __future__ import annotations

import json
from pathlib import Path

import _bootstrap  # noqa: F401

from src import config
from src.document_loader import inspect_document, iter_source_files
from src.ocr import is_tesseract_available


def markdown_table(rows: list[dict]) -> str:
    headers = [
        "course",
        "file_name",
        "file_type",
        "unit_count",
        "native_read_units",
        "ocr_required_units",
        "low_text_units",
        "total_chars",
        "avg_chars_per_unit",
        "status",
        "error",
    ]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(header, "")).replace("|", "\\|") for header in headers) + " |")
    return "\n".join(lines)


def main() -> int:
    config.ensure_runtime_dirs()
    rows = [inspect_document(path) for path in iter_source_files()]

    report_path = config.REPORTS_DIR / "document_quality_report.md"
    report = [
        "# Document Quality Report",
        "",
        f"- Source directory: `{config.DATA_RAW_DIR}`",
        f"- Files inspected: {len(rows)}",
        f"- OCR fallback enabled: {config.ENABLE_OCR_FALLBACK}",
        f"- Tesseract available: {is_tesseract_available()}",
        "",
        markdown_table(rows),
        "",
    ]
    report_path.write_text("\n".join(report), encoding="utf-8")

    print(json.dumps(rows, ensure_ascii=False, indent=2))
    print(f"\nReport written to {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
