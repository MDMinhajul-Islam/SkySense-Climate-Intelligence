"""Download and validate the official Kaggle dataset file.

The dataset-wide endpoint currently may return an empty ZIP; the file-specific
endpoint returns the CSV directly. Existing valid raw data is never overwritten
unless ``--force`` is supplied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = (
    "https://www.kaggle.com/api/v1/datasets/download/"
    "nelgiriyewithana/global-weather-repository/GlobalWeatherRepository.csv"
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/raw/GlobalWeatherRepository.csv"))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists() and args.output.stat().st_size > 1_000_000 and not args.force:
        print(f"Using existing {args.output}")
    else:
        tmp = args.output.with_suffix(".download")
        urllib.request.urlretrieve(URL, tmp)
        if tmp.stat().st_size < 1_000_000 or tmp.read_bytes()[:8] != b"country,":
            tmp.unlink(missing_ok=True)
            raise RuntimeError("Kaggle response was not a valid GlobalWeatherRepository CSV")
        tmp.replace(args.output)
    manifest = {
        "dataset": "nelgiriyewithana/global-weather-repository",
        "source_url": URL,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "file": args.output.name,
        "bytes": args.output.stat().st_size,
        "sha256": sha256(args.output),
    }
    Path("data/raw/dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
