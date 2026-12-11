#!/usr/bin/env python3
"""Download the dbt wheelhouse directly on the company laptop.

Use this instead of emailing 123 MiB of binary parts when the laptop can reach
pypi.org / files.pythonhosted.org / github.com:

    python3 bootstrap_wheelhouse.py --dest wheelhouse

It reads ``wheel-manifest.json`` (45 files with URL + SHA-256), downloads each
wheel, verifies size and SHA-256, and writes ``wheelhouse/SHA256SUMS``. Nothing
is installed; this only recreates the directory you upload to the volume.

Requires Python 3.8+ and internet. If the laptop cannot reach those hosts, use
the pre-split email parts instead.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

USER_AGENT = "dbt-wheelhouse-bootstrap/1.0"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, destination: Path, expected_sha256: str, size: int, retries: int) -> Path:
    last: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=180) as response:
                data = response.read()
            if len(data) != size:
                raise RuntimeError(f"size {len(data)} != expected {size}")
            actual = hashlib.sha256(data).hexdigest()
            if actual != expected_sha256:
                raise RuntimeError(f"sha256 {actual} != expected {expected_sha256}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            return destination
        except (urllib.error.URLError, TimeoutError, OSError, RuntimeError) as exc:
            last = exc
            if attempt < retries:
                time.sleep(2 ** (attempt - 1))
    raise RuntimeError(f"{destination.name}: {last}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("wheel-manifest.json"))
    parser.add_argument("--dest", type=Path, default=Path("wheelhouse"))
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--retries", type=int, default=4)
    args = parser.parse_args()

    if not args.manifest.is_file():
        print(f"ERROR: manifest not found: {args.manifest}", file=sys.stderr)
        return 1
    entries = json.loads(args.manifest.read_text(encoding="utf-8"))
    if len(entries) != 45:
        print(f"ERROR: manifest has {len(entries)} entries, expected 45", file=sys.stderr)
        return 1

    args.dest.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    already = 0
    fetched = 0

    def ensure(entry: dict) -> tuple[str, str]:
        destination = args.dest / entry["filename"]
        if destination.is_file():
            if destination.stat().st_size == entry["size"] and sha256_file(destination) == entry["sha256"]:
                return ("cached", entry["filename"])
        download(entry["url"], destination, entry["sha256"], entry["size"], args.retries)
        return ("downloaded", entry["filename"])

    print(f"Downloading {len(entries)} wheels ({sum(e['size'] for e in entries) / 1e6:.1f} MB) to {args.dest}")
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {pool.submit(ensure, entry): entry for entry in entries}
        for index, future in enumerate(as_completed(futures), 1):
            entry = futures[future]
            try:
                status, filename = future.result()
            except Exception as exc:  # noqa: BLE001
                failures.append(f"{entry['filename']}: {exc}")
                print(f"[{index:02d}/{len(entries)}] FAIL {entry['filename']}: {exc}", file=sys.stderr)
                continue
            if status == "cached":
                already += 1
            else:
                fetched += 1
            print(f"[{index:02d}/{len(entries)}] {status:10} {filename}")

    expected = {entry["filename"]: entry for entry in entries}
    on_disk = {path.name for path in args.dest.glob("*.whl")}
    missing = sorted(set(expected) - on_disk)
    if missing:
        failures.append(f"missing files: {missing}")
    for filename, entry in expected.items():
        path = args.dest / filename
        if path.is_file() and sha256_file(path) != entry["sha256"]:
            failures.append(f"hash mismatch after download: {filename}")

    sums = "".join(f"{entry['sha256']}  {entry['filename']}\n" for entry in entries)
    (args.dest / "SHA256SUMS").write_text(sums, encoding="utf-8")

    print(f"\nDownloaded {fetched}, already valid {already}, files {len(on_disk)}/{len(entries)}")
    if failures:
        print("FAILURES:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print(f"PASS: wheelhouse ready at {args.dest.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
