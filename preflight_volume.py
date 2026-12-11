#!/usr/bin/env python3
"""Preflight the uploaded wheelhouse before configuring a job environment.

Run this on any cluster (or laptop) that can read the UC volume:

    python3 preflight_volume.py --root /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312

It catches the failures that otherwise only appear as a job-start error:

  * wrong volume path / missing files
  * missing or extra wheels, one architecture only
  * truncated uploads (SHA-256 mismatch)
  * a requirements file still containing ``__VOLUME_ROOT__``, pointing at the
    wrong directory, or missing ``--no-index`` / ``--find-links``
  * wrong Python version, machine, or glibc
  * missing baseline packages

``--skip-runtime`` checks only the files (useful on a laptop).
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import hashlib
import json
import platform
import re
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

try:  # pragma: no cover - packaging is present in the runtime baseline
    from packaging.specifiers import SpecifierSet
    from packaging.version import Version
except ImportError:  # pragma: no cover
    from pip._vendor.packaging.specifiers import SpecifierSet
    from pip._vendor.packaging.version import Version


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def glibc_version() -> str | None:
    try:
        libc = ctypes.CDLL(ctypes.util.find_library("c") or "libc.so.6")
        libc.gnu_get_libc_version.restype = ctypes.c_char_p
        return libc.gnu_get_libc_version().decode()
    except Exception:  # noqa: BLE001
        return None


def parse_pins(path: Path) -> dict[str, str]:
    pins = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        if "==" not in line:
            continue
        name, value = line.split("==", 1)
        pins[name.strip().lower().replace("_", "-")] = value.strip()
    return pins


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="versioned volume directory")
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--requirements", type=Path, default=None)
    parser.add_argument("--skip-runtime", action="store_true")
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args()

    root = args.root.resolve()
    manifest_path = args.manifest or root / "manifest.json"
    requirements_path = args.requirements or root / "requirements-offline.txt"
    failures: list[str] = []
    warnings: list[str] = []
    checks = 0

    def check(condition: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not condition:
            failures.append(message)

    print(f"Volume root: {root}")
    check(root.is_dir(), f"volume root does not exist: {root}")
    if failures:
        print("\n".join(f"FAIL {failure}" for failure in failures), file=sys.stderr)
        return 1

    check(manifest_path.is_file(), f"manifest missing: {manifest_path}")
    if not manifest_path.is_file():
        print("\n".join(f"FAIL {failure}" for failure in failures), file=sys.stderr)
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    platforms = manifest["target"]["platforms"]
    packages = manifest["packages"]

    expected: dict[str, dict] = {}
    for package in packages:
        for arch in platforms:
            record = package["wheels"][arch]
            expected[record["filename"]] = {**record, "package": package["name"], "arch": arch}
    check(len(expected) == manifest["counts"]["unique_wheels"],
          f"manifest expects {manifest['counts']['unique_wheels']} unique files, found records for {len(expected)}")

    wheel_dir = root / "wheelhouse"
    check(wheel_dir.is_dir(), f"wheelhouse directory missing: {wheel_dir}")
    if not wheel_dir.is_dir():
        print("\n".join(f"FAIL {failure}" for failure in failures), file=sys.stderr)
        return 1

    on_disk = {path.name for path in wheel_dir.glob("*.whl")}
    extra = sorted(on_disk - set(expected))
    missing = sorted(set(expected) - on_disk)
    check(not extra, f"unexpected wheels on volume: {extra[:10]}")
    check(not missing, f"missing wheels on volume: {missing[:10]}")
    check(len(on_disk) == 45, f"expected 45 wheel files, found {len(on_disk)}")

    hashes_ok = 0
    for filename, record in sorted(expected.items()):
        path = wheel_dir / filename
        if not path.is_file():
            continue
        if path.stat().st_size != record["size"]:
            failures.append(f"size mismatch {filename}: {path.stat().st_size} != {record['size']}")
        elif sha256(path) != record["sha256"]:
            failures.append(f"sha256 mismatch {filename}")
        else:
            hashes_ok += 1
    checks += 1
    check(hashes_ok == len(expected), f"only {hashes_ok}/{len(expected)} wheels passed size+sha256")

    # Both architectures present, and native packages differ per architecture.
    for package in packages:
        for arch in platforms:
            check((wheel_dir / package["wheels"][arch]["filename"]).is_file(),
                  f"missing {arch} wheel for {package['name']}")
        if package["kind"] == "native":
            filenames = {package["wheels"][arch]["filename"] for arch in platforms}
            check(len(filenames) == len(platforms),
                  f"{package['name']}: native wheels are not distinct per architecture")

    check(not list(wheel_dir.glob("*.tar.gz")), "sdist/tarball found in wheelhouse")
    check(not list(wheel_dir.glob("*.zip")), "zip found in wheelhouse")

    # Requirements file: this is what the environment actually parses.
    check(requirements_path.is_file(), f"requirements file missing: {requirements_path}")
    if requirements_path.is_file():
        raw = requirements_path.read_bytes()
        if raw[:3] == b"\xef\xbb\xbf":
            warnings.append("requirements file has a UTF-8 BOM (pip tolerates it, but strip it if possible)")
        text = raw.decode("utf-8", "replace")
        check("__VOLUME_ROOT__" not in text, "requirements file still contains the __VOLUME_ROOT__ placeholder")
        lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]
        check("--no-index" in lines, "requirements file is missing --no-index")
        find_links = [line for line in lines if line.startswith("--find-links")]
        check(bool(find_links), "requirements file is missing --find-links")
        if find_links:
            target = find_links[0].split(None, 1)[1].strip() if len(find_links[0].split(None, 1)) > 1 else ""
            expected_target = wheel_dir.resolve().as_posix().rstrip("/")
            actual_target = Path(target).resolve().as_posix().rstrip("/")
            check(actual_target == expected_target,
                  f"--find-links points at {actual_target!r}, expected {expected_target!r}")
        pins = parse_pins(requirements_path)
        check(len(pins) == len(packages), f"requirements pins {len(pins)}, expected {len(packages)}")
        for package in packages:
            check(pins.get(package["name"]) == package["version"],
                  f"requirements pin mismatch {package['name']}: {pins.get(package['name'])} != {package['version']}")

    # Support files the operator will need.
    for name in ("runtime-contract.json", "probe_runtime.py", "baseline-client-6.8.txt"):
        check((root / name).is_file(), f"support file missing: {root / name}")

    runtime_info = {}
    if not args.skip_runtime:
        glibc = glibc_version()
        machine = platform.machine().lower()
        arch = {"amd64": "x86_64", "arm64": "aarch64"}.get(machine, machine)
        runtime_info = {"python": sys.version.split()[0], "machine": arch, "glibc": glibc}
        check(sys.version_info[:2] == (3, 12), f"Python {sys.version.split()[0]} is not 3.12")
        check(arch in platforms, f"machine {arch} is not one of {platforms}")
        check(glibc is not None, "cannot determine glibc version")
        if glibc:
            check(tuple(int(part) for part in glibc.split(".")[:2]) >= (2, 28),
                  f"glibc {glibc} is below the 2.28 wheel floor")
        baseline_path = root / "baseline-client-6.8.txt"
        if baseline_path.is_file():
            for name, want in parse_pins(baseline_path).items():
                try:
                    have = version(name)
                except PackageNotFoundError:
                    have = None
                if have is None:
                    failures.append(f"baseline package missing: {name} (expected {want})")
                elif have != want:
                    warnings.append(f"baseline {name}: expected {want}, installed {have} (newer is fine)")

        # The real gate for baseline packages is the contract: a newer version is
        # fine, an older/missing one will make the environment install fail.
        contract_path = root / "runtime-contract.json"
        if contract_path.is_file():
            contract = json.loads(contract_path.read_text(encoding="utf-8"))
            bundled = set(contract.get("bundled", {}))
            for requirement in contract.get("requirements", []):
                child = requirement["child"]
                if child in bundled:
                    continue  # installed by the wheelhouse itself
                try:
                    have = version(child)
                except PackageNotFoundError:
                    have = None
                spec = requirement.get("specifier") or ""
                if have is None:
                    failures.append(f"baseline dependency missing: {child}{spec} (required by {requirement['parent']})")
                elif spec and not SpecifierSet(spec).contains(Version(have), prereleases=True):
                    failures.append(
                        f"baseline dependency too old: {child}{spec} (required by "
                        f"{requirement['parent']}, found {have})"
                    )

    report = {
        "ok": not failures,
        "root": str(root),
        "checks": checks,
        "failures": failures,
        "warnings": warnings,
        "wheel_count": len(on_disk),
        "runtime": runtime_info,
    }
    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"Wheels: {len(on_disk)} (hashes verified: {hashes_ok}/{len(expected)})")
    for warning in warnings:
        print(f"WARN {warning}")
    print("")
    if failures:
        print(f"FAIL: {len(failures)} problem(s)")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"PASS: volume preflight ({checks} checks) — ready for the job environment")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
