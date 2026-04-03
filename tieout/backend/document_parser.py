"""
Document parser for TieOut - extracts structured financial data from Excel files.

Primary path: openpyxl for deterministic Excel parsing (no hallucinated numbers).
Fallback: Claude Vision for scanned documents or images.
"""

from __future__ import annotations

import io
from typing import Any

import openpyxl


def parse_excel(file_bytes: bytes, filename: str) -> dict[str, Any]:
    """
    Parse an Excel file and extract all sheets as structured data.

    Returns a dict with:
    - filename: original filename
    - sheets: list of {name, headers, rows} for each sheet
    - raw_text: flattened text representation for LLM consumption
    """
    wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
    sheets = []
    raw_lines: list[str] = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows_data: list[list[Any]] = []
        headers: list[str] = []

        for row_idx, row in enumerate(ws.iter_rows(values_only=True)):
            # Convert all values, handling None
            cleaned = []
            for cell in row:
                if cell is None:
                    cleaned.append("")
                elif isinstance(cell, (int, float)):
                    cleaned.append(cell)
                else:
                    cleaned.append(str(cell).strip())

            # Skip fully empty rows
            if all(c == "" or c == 0 for c in cleaned):
                continue

            if row_idx == 0:
                headers = [str(c) for c in cleaned]
            rows_data.append(cleaned)

        sheets.append({
            "name": sheet_name,
            "headers": headers,
            "rows": rows_data,
        })

        # Build readable text for LLM
        raw_lines.append(f"\n=== Sheet: {sheet_name} ===")
        for row in rows_data:
            line_parts = []
            for cell in row:
                if isinstance(cell, float):
                    # Format numbers with commas for readability
                    if cell == int(cell):
                        line_parts.append(f"{int(cell):,}")
                    else:
                        line_parts.append(f"{cell:,.2f}")
                elif isinstance(cell, int):
                    line_parts.append(f"{cell:,}")
                else:
                    line_parts.append(str(cell))
            raw_lines.append(" | ".join(line_parts))

    wb.close()

    return {
        "filename": filename,
        "sheets": sheets,
        "raw_text": "\n".join(raw_lines),
    }


def extract_key_values(parsed: dict[str, Any]) -> dict[str, float]:
    """
    Extract key financial values from parsed Excel data.

    Looks for common financial line items and their associated values.
    Returns a flat dict of {label: amount}.
    """
    key_values: dict[str, float] = {}

    for sheet in parsed["sheets"]:
        for row in sheet["rows"]:
            if len(row) < 2:
                continue

            label = str(row[0]).strip().lower() if row[0] else ""
            if not label:
                continue

            # Find the first numeric value in the row
            for cell in row[1:]:
                if isinstance(cell, (int, float)) and cell != 0:
                    key_values[label] = float(cell)
                    break

    return key_values
