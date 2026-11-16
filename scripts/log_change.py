"""Append a credential-free, attributed entry to the shared project change log."""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def entry(*, author, assistant, summary, reason, files, validation):
    stamp = datetime.now(ZoneInfo("America/New_York")).isoformat(timespec="seconds")
    def one_line(value):
        return " ".join(value.split())
    return (
        f"\n## {stamp} — {author}\n\n"
        f"- Entry ID: {uuid4()}\n"
        f"- Assistant: {one_line(assistant)}\n"
        f"- Files: {', '.join(one_line(f) for f in files)}\n"
        f"- Change: {one_line(summary)}\n"
        f"- Reason: {one_line(reason)}\n"
        f"- Validation: {one_line(validation)}\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author", required=True, choices=["Mahir", "Mahika"])
    for field in ("assistant", "summary", "reason", "validation"):
        parser.add_argument(f"--{field}", required=True)
    parser.add_argument("--files", nargs="+", required=True)
    args = parser.parse_args()
    if any(not str(v).strip() for k, v in vars(args).items() if k != "files"):
        parser.error("Entry fields must not be empty")
    with (ROOT / "CHANGELOG.md").open("a", encoding="utf-8") as log:
        log.write(entry(**vars(args)))
    print("Appended change entry to CHANGELOG.md")


if __name__ == "__main__":
    main()
