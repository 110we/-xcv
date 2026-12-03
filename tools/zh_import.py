#!/usr/bin/env python3
"""Download and normalize open Chinese language data for VANTHEX.

Importers in this module intentionally preserve source provenance and avoid
mixing fields from datasets with different licenses.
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
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator, Mapping

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "zh" / "raw" / "downloads"
NORMALIZED_DIR = ROOT / "data" / "zh" / "normalized"
REPORTS_DIR = ROOT / "data" / "zh" / "reports"
CEDICT_URL = "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz"
UNIHAN_URL = "https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip"
HSK_REVISION = "7ac65bf1a6387d35f1ade478906172a19311c7f9"
CEDICT_ATTRIBUTION = (
    "CC-CEDICT, distributed by MDBG; contributors include the CC-CEDICT "
    "community. Licensed under CC BY-SA 4.0."
)
HSK_ATTRIBUTION = (
    "Complete HSK Vocabulary by Yanis Zafirópulos (Dr.Kameleon), "
    "MIT License; source repository and revision are recorded in the import report."
)
ENTRY_RE = re.compile(r"^(?P<trad>\S+)\s+(?P<simp>\S+)\s+\[(?P<pinyin>.*?)\]\s+/(?P<defs>.*)/$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(url: str, destination: Path) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "VANTHEX-Chinese-Data-Importer/0.2"})
    temporary = destination.with_suffix(destination.suffix + ".part")
    try:
        with urllib.request.urlopen(request, timeout=90) as response, temporary.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return {
        "source_url": url,
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "filename": destination.name,
        "sha256": sha256_file(destination),
    }


def write_report(name: str, report: dict) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    destination = REPORTS_DIR / f"{name}-import.json"
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return destination


def download_cedict(destination: Path = RAW_DIR / "cedict_1_0_ts_utf-8_mdbg.txt.gz") -> dict:
    result = download_file(CEDICT_URL, destination)
    with gzip.open(destination, "rb") as stream:
        stream.read(1)
    result.update({
        "source_id": "cc-cedict",
        "license": "CC-BY-SA-4.0",
        "attribution": CEDICT_ATTRIBUTION,
    })
    return result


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
        identity = "\x1f".join((groups["trad"], groups["simp"], groups["pinyin"], *definitions))
        yield {
            "record_id": hashlib.sha256(identity.encode("utf-8")).hexdigest(),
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


def import_cedict(
    archive: Path = RAW_DIR / "cedict_1_0_ts_utf-8_mdbg.txt.gz",
    output: Path = NORMALIZED_DIR / "cc-cedict.jsonl",
) -> dict:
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
    write_report("cc-cedict", report)
    return report


def parse_unihan_files(files: Iterable[tuple[str, Iterable[str]]]) -> Iterator[dict]:
    characters: dict[str, dict] = {}
    for filename, lines in files:
        for line_number, raw_line in enumerate(lines, start=1):
            line = raw_line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            fields = line.split("\t", 2)
            if len(fields) != 3:
                raise ValueError(f"Malformed Unihan row in {filename}:{line_number}")
            codepoint_field, property_name, value = fields
            codepoint_parts = codepoint_field.split(maxsplit=1)
            if not codepoint_parts or not codepoint_parts[0].startswith("U+"):
                raise ValueError(f"Invalid Unihan code point in {filename}:{line_number}")
            codepoint = codepoint_parts[0]
            try:
                character = chr(int(codepoint[2:], 16))
            except ValueError as exc:
                raise ValueError(f"Invalid Unihan code point in {filename}:{line_number}") from exc
            row = characters.setdefault(codepoint, {
                "record_id": codepoint,
                "source_id": "unihan-ucd",
                "codepoint": codepoint,
                "character": character,
                "properties": {},
                "license": "Unicode-3.0",
                "attribution": "Unicode, Inc. — Unicode Character Database / Unihan",
            })
            row["properties"][property_name] = value
    for codepoint in sorted(characters, key=lambda item: int(item[2:], 16)):
        yield characters[codepoint]


def import_unihan(
    archive: Path = RAW_DIR / "Unihan.zip",
    output: Path = NORMALIZED_DIR / "unihan.jsonl",
) -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".part")
    count = 0
    try:
        with zipfile.ZipFile(archive) as bundle:
            names = sorted(
                name for name in bundle.namelist()
                if name.startswith("Unihan_") and name.endswith(".txt")
            )
            if not names:
                raise ValueError("No Unihan_*.txt data files found in archive")
            with temporary.open("w", encoding="utf-8", newline="\n") as target:
                file_streams = (
                    (name, bundle.open(name).read().decode("utf-8").splitlines())
                    for name in names
                )
                for record in parse_unihan_files(file_streams):
                    target.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
                    count += 1
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    temporary.replace(output)
    report = {
        "source_id": "unihan-ucd",
        "input_file": archive.name,
        "input_sha256": sha256_file(archive),
        "output_file": str(output.relative_to(ROOT)),
        "record_count": count,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "license": "Unicode-3.0",
        "data_files": names,
        "attribution": "Unicode, Inc. — Unicode Character Database / Unihan",
    }
    write_report("unihan", report)
    return report


def normalize_hsk_entries(entries: Iterable[dict]) -> Iterator[dict]:
    for entry in entries:
        word = entry.get("simplified")
        levels = entry.get("level", [])
        if not isinstance(word, str) or not word:
            raise ValueError("HSK entry is missing a simplified headword")
        if not isinstance(levels, list) or not all(isinstance(level, str) for level in levels):
            raise ValueError(f"Invalid HSK level list for {word}")
        identity = word + "\x1f" + "\x1f".join(levels)
        # Only curriculum membership is imported here. Dictionary definitions,
        # pinyin, frequency and POS are excluded because their upstream fields
        # combine several independently licensed datasets.
        yield {
            "record_id": hashlib.sha256(identity.encode("utf-8")).hexdigest(),
            "source_id": "complete-hsk-vocabulary",
            "text": word,
            "levels": levels,
            "license": "MIT",
            "attribution": HSK_ATTRIBUTION,
            "source_version": HSK_REVISION,
        }


def import_hsk(
    source: Path = ROOT / "data" / "zh" / "raw" / "hsk-vocabulary" / "complete.json",
    output: Path = NORMALIZED_DIR / "hsk-membership.jsonl",
) -> dict:
    entries = json.loads(source.read_text(encoding="utf-8"))
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".part")
    count = 0
    try:
        with temporary.open("w", encoding="utf-8", newline="\n") as target:
            for record in normalize_hsk_entries(entries):
                target.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
                count += 1
        temporary.replace(output)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    report = {
        "source_id": "complete-hsk-vocabulary",
        "input_file": str(source.relative_to(ROOT)),
        "input_sha256": sha256_file(source),
        "output_file": str(output.relative_to(ROOT)),
        "record_count": count,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "license": "MIT",
        "source_version": HSK_REVISION,
        "attribution": HSK_ATTRIBUTION,
        "excluded_fields": ["forms[].meanings", "forms[].transcriptions", "frequency", "radical", "pos"],
    }
    write_report("hsk-membership", report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("download-cedict", help="download official CC-CEDICT gzip export")
    subparsers.add_parser("import-cedict", help="normalize the downloaded CC-CEDICT export")
    subparsers.add_parser("download-unihan", help="download the official Unicode UCD Unihan archive")
    subparsers.add_parser("import-unihan", help="normalize all Unihan property text files")
    subparsers.add_parser("import-hsk", help="import HSK curriculum membership only")
    args = parser.parse_args(argv)
    try:
        if args.command == "download-cedict":
            result = download_cedict()
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "import-cedict":
            result = import_cedict()
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "download-unihan":
            result = download_file(UNIHAN_URL, RAW_DIR / "Unihan.zip")
            result.update({"source_id": "unihan-ucd", "license": "Unicode-3.0"})
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "import-unihan":
            print(json.dumps(import_unihan(), ensure_ascii=False, indent=2))
        else:
            print(json.dumps(import_hsk(), ensure_ascii=False, indent=2))
    except (OSError, ValueError, urllib.error.URLError, zipfile.BadZipFile) as exc:
        print(f"数据导入失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
