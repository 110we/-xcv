#!/usr/bin/env python3
"""Download and normalize open Chinese language data for VANTHEX.

Only CC-CEDICT is downloaded by this first importer. Other datasets have
separate license and format requirements and are deliberately not bulk-fetched.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "zh" / "raw" / "downloads"
NORMALIZED_DIR = ROOT / "data" / "zh" / "normalized"
REPORTS_DIR = ROOT / "data" / "zh" / "reports"
CEDICT_URL = (
    "https://www.mdbg.net/chinese/export/cedict/"
    "cedict_1_0_ts_utf-8_mdbg.txt.gz"
)
CEDICT_ATTRIBUTION = (
    "CC-CEDICT, distributed by MDBG; contributors include the CC-CEDICT "
    "community. Licensed under CC BY-SA 4.0."
)
ENTRY_RE = re.compile(r"^(?P<trad>\S+)\s+(?P<simp>\S+)\s+\[(?P<pinyin>.*?)\]\s+/(?P<defs>.*)/$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_cedict(destination: Path = RAW_DIR / "cedict_1_0_ts_utf-8_mdbg.txt.gz") -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        CEDICT_URL,
        headers={"User-Agent": "VANTHEX-Chinese-Data-Importer/0.1"},
    )
    temporary = destination.with_suffix(destination.suffix + ".part")
    try:
        with urllib.request.urlopen(request, timeout=60) as response, temporary.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
        with gzip.open(temporary, "rb") as stream:
            stream.read(1)
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return {
        "source_id": "cc-cedict",
        "source_url": CEDICT_URL,
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "filename": destination.name,
        "sha256": sha256_file(destination),
        "license": "CC-BY-SA-4.0",
        "attribution": CEDICT_ATTRIBUTION,
    }


def parse_cedict_lines(lines: Iterable[str]) -> Iterator[dict]:
    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = ENTRY_RE.match(line)
        if not match:
            raise ValueError(f"Malformed CC-CEDICT record at line {line_number}")
        groups = match.groupdict()
        definitions = [item.strip() for item in groups["defs"].split("/") if item.strip()]
        if not definitions:
            raise ValueError(f"Empty definition at line {line_number}")
        identity = "\x1f".join(
            (groups["trad"], groups["simp"], groups["pinyin"], *definitions)
        )
        record_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()
        yield {
            "record_id": record_id,
            "source_id": "cc-cedict",
            "traditional": groups["trad"],
            "simplified": groups["simp"],
            "pinyin": groups["pinyin"],
            "definitions": definitions,
            "part_of_speech": [],
            "region": None,
            "license": "CC-BY-SA-4.0",
            "attribution": CEDICT_ATTRIBUTION,
        }


def import_cedict(archive: Path, output: Path = NORMALIZED_DIR / "cc-cedict.jsonl") -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".part")
    count = 0
    try:
        with gzip.open(archive, "rt", encoding="utf-8", errors="strict") as source:
            with temporary.open("w", encoding="utf-8", newline="\n") as target:
                for record in parse_cedict_lines(source):
                    target.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
                    count += 1
        temporary.replace(output)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    report = {
        "source_id": "cc-cedict",
        "input_file": archive.name,
        "input_sha256": sha256_file(archive),
        "output_file": str(output.relative_to(ROOT)),
        "record_count": count,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "license": "CC-BY-SA-4.0",
        "attribution": CEDICT_ATTRIBUTION,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / "cc-cedict-import.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("download-cedict", help="download the official CC-CEDICT gzip export")
    importer = subparsers.add_parser("import-cedict", help="normalize a downloaded CC-CEDICT gzip export")
    importer.add_argument("--input", type=Path, default=RAW_DIR / "cedict_1_0_ts_utf-8_mdbg.txt.gz")
    args = parser.parse_args(argv)
    try:
        if args.command == "download-cedict":
            result = download_cedict()
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            result = import_cedict(args.input)
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, urllib.error.URLError) as exc:
        print(f"数据导入失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
