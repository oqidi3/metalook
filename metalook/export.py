"""Exportar resultados a JSON, CSV o Markdown."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from . import TOOL_NAME, __version__


def _stamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_json(records: list[dict[str, Any]], path: Path, kind: str) -> Path:
    payload = {
        "tool": TOOL_NAME,
        "version": __version__,
        "kind": kind,
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "count": len(records),
        "results": records,
    }
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return path


def save_csv(records: list[dict[str, Any]], path: Path) -> Path:
    if not records:
        path.write_text("", encoding="utf-8")
        return path
    # Unificar claves
    keys: list[str] = []
    seen = set()
    for rec in records:
        for k in rec:
            if k not in seen:
                keys.append(k)
                seen.add(k)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        writer.writeheader()
        for rec in records:
            row = {
                k: (
                    ", ".join(v)
                    if isinstance(v, list)
                    else ("" if v is None else v)
                )
                for k, v in rec.items()
            }
            writer.writerow(row)
    return path


def save_md(records: list[dict[str, Any]], path: Path, kind: str) -> Path:
    lines = [
        f"# {TOOL_NAME} {__version__} — {kind}",
        "",
        f"Exportado: {datetime.now().isoformat(timespec='seconds')}",
        f"Resultados: {len(records)}",
        "",
    ]
    for i, rec in enumerate(records, 1):
        lines.append(f"## Resultado {i}")
        lines.append("")
        for k, v in rec.items():
            if isinstance(v, list):
                v = ", ".join(v) if v else "—"
            elif v is None or v == "":
                v = "—"
            lines.append(f"- **{k}:** {v}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def export_results(
    records: list[dict[str, Any]],
    kind: str,
    formats: list[str],
    base: str | None = None,
) -> list[Path]:
    if not records:
        return []
    base_name = base or f"metalook_{kind}_{_stamp()}"
    created: list[Path] = []
    for fmt in formats:
        fmt = fmt.strip().lower()
        if fmt == "json":
            created.append(save_json(records, Path(f"{base_name}.json"), kind))
        elif fmt == "csv":
            created.append(save_csv(records, Path(f"{base_name}.csv")))
        elif fmt in ("md", "markdown"):
            created.append(save_md(records, Path(f"{base_name}.md"), kind))
    return created
