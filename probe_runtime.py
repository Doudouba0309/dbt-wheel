#!/usr/bin/env python3
"""Runtime acceptance probe for the dbt wheelhouse.

Run this *after* the job environment installed the wheelhouse:

    python3 probe_runtime.py --json probe.json

It reads ``runtime-contract.json`` (shipped next to this script), which records:

  * the exact 38 bundled versions, and
  * every active dependency specifier (101 edges) that the closure audit
    resolved, including baseline packages.

That is stricter about the things that matter than comparing a baseline list by
hand, and it does **not** fail just because the runtime ships a newer version of
a baseline package (for example cryptography 46.0.3 instead of 41.0.7).

Optional baseline files are reported as warnings; pass ``--exact-baseline`` only
if you deliberately want byte-for-byte version equality.
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import json
import platform
import shutil
import subprocess
import sys
from importlib import import_module
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

try:  # pragma: no cover - packaging is in the runtime baseline
    from packaging.specifiers import SpecifierSet
    from packaging.version import Version
except ImportError:  # pragma: no cover
    from pip._vendor.packaging.specifiers import SpecifierSet
    from pip._vendor.packaging.version import Version

BUNDLED_IMPORTS = [
    "dbt.version",
    "dbt.cli.main",
    "dbt.adapters.databricks",
    "dbt.adapters.spark",
    "databricks.sql",
    "pydantic",
    "pydantic_core",
    "lz4.frame",
    "msgpack",
    "rapidfuzz.fuzz",
    "thrift.protocol",
    "dbt_extractor",
]
BASELINE_IMPORTS = [
    "google.auth",
    "databricks.sdk",
    "pandas",
    "pyarrow",
    "cryptography",
    "jsonschema",
    "jinja2",
    "requests",
    "numpy",
]


def parse_pins(path: Path) -> dict[str, str]:
    pins = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        name, value = line.split("==", 1)
        pins[name.strip().lower().replace("_", "-")] = value.strip()
    return pins


def glibc_version() -> str | None:
    try:
        libc = ctypes.CDLL(ctypes.util.find_library("c") or "libc.so.6")
        libc.gnu_get_libc_version.restype = ctypes.c_char_p
        decoded = libc.gnu_get_libc_version().decode()
        return decoded
    except Exception:  # noqa: BLE001 - non-glibc runtime
        return None


def installed(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def check_contract(contract: dict) -> tuple[list[dict], list[str], dict[str, str]]:
    failures: list[str] = []
    bundled_rows: list[dict] = []
    bundled = contract["bundled"]

    for name, want in bundled.items():
        have = installed(name)
        status = "ok" if have == want else ("missing" if have is None else "mismatch")
        bundled_rows.append({"name": name, "expected": want, "installed": have, "status": status})
        if status != "ok":
            failures.append(f"bundled {name}: expected {want}, installed {have}")

    dependency_rows: list[dict] = []
    seen_failures: set[str] = set()
    for requirement in contract["requirements"]:
        child = requirement["child"]
        have = installed(child)
        spec = requirement["specifier"] or ""
        if have is None:
            key = f"missing dependency {child} (required by {requirement['parent']})"
            if key not in seen_failures:
                failures.append(key)
                seen_failures.add(key)
            dependency_rows.append(
                {"child": child, "parent": requirement["parent"], "specifier": spec,
                 "installed": None, "status": "missing"}
            )
            continue
        ok = not spec or SpecifierSet(spec).contains(Version(have), prereleases=True)
        if not ok:
            key = (
                f"dependency {child}{spec} required by {requirement['parent']} "
                f"is not satisfied by installed {have}"
            )
            if key not in seen_failures:
                failures.append(key)
                seen_failures.add(key)
        dependency_rows.append(
            {"child": child, "parent": requirement["parent"], "specifier": spec,
             "installed": have, "status": "ok" if ok else "mismatch"}
        )

    return bundled_rows, dependency_rows, failures


def check_baseline(path: Path, exact: bool) -> tuple[list[dict], list[str], list[str]]:
    rows: list[dict] = []
    failures: list[str] = []
    warnings: list[str] = []
    for name, want in parse_pins(path).items():
        have = installed(name)
        status = "ok" if have == want else ("missing" if have is None else "mismatch")
        rows.append({"name": name, "expected": want, "installed": have, "status": status})
        if have is None:
            failures.append(f"baseline package missing: {name} (expected {want})")
        elif have != want:
            message = f"baseline {name}: expected {want}, installed {have} (newer/different is normally fine)"
            (failures if exact else warnings).append(message)
    return rows, failures, warnings


def find_parser() -> Path | None:
    beside_python = Path(sys.executable).with_name("dbt-core-experimental-parser")
    if beside_python.is_file():
        return beside_python
    found = shutil.which("dbt-core-experimental-parser")
    return Path(found) if found else None


def check_imports(modules: list[str]) -> tuple[dict[str, str], list[str]]:
    results: dict[str, str] = {}
    failures: list[str] = []
    for module in modules:
        try:
            import_module(module)
            results[module] = "ok"
        except Exception as exc:  # noqa: BLE001 - report the real import error
            results[module] = f"{type(exc).__name__}: {exc}"
            failures.append(f"import {module} failed: {type(exc).__name__}: {exc}")
    return results, failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--contract", type=Path, default=Path(__file__).with_name("runtime-contract.json"),
        help="runtime-contract.json shipped with the bundle",
    )
    parser.add_argument("--baseline", type=Path, default=None, help="optional baseline file for reporting")
    parser.add_argument("--exact-baseline", action="store_true", help="fail on baseline version differences")
    parser.add_argument("--skip-parser", action="store_true", help="do not execute the parser binary")
    parser.add_argument("--skip-platform", action="store_true", help="skip Python/glibc/machine checks (laptop use)")
    parser.add_argument("--json", type=Path, default=None)
    parser.add_argument("--strict", action="store_true", help="accepted for compatibility; contract failures always fail")
    args = parser.parse_args()

    if not args.contract.is_file():
        print(f"ERROR: runtime contract not found: {args.contract}", file=sys.stderr)
        print("Ship runtime-contract.json next to probe_runtime.py on the volume.", file=sys.stderr)
        return 1
    contract = json.loads(args.contract.read_text(encoding="utf-8"))
    target = contract.get("target", {})
    expected_python = ".".join(target.get("python_version", "3.12").split(".")[:2])
    glibc = glibc_version()
    machine = platform.machine().lower()
    arch = {"amd64": "x86_64", "arm64": "aarch64"}.get(machine, machine)

    runtime = {
        "python": sys.version.split()[0],
        "python_short": f"{sys.version_info.major}.{sys.version_info.minor}",
        "machine": arch,
        "platform": platform.platform(),
        "glibc": glibc,
        "expected_python": expected_python,
        "expected_glibc": target.get("glibc", [2, 39]),
    }

    failures: list[str] = []
    warnings: list[str] = []
    if not args.skip_platform:
        if runtime["python_short"] != expected_python:
            failures.append(f"Python {runtime['python_short']} != required {expected_python}")
        if glibc is None:
            failures.append("cannot determine glibc version (is this a glibc Linux runtime?)")
        else:
            glibc_tuple = tuple(int(part) for part in glibc.split(".")[:2])
            if glibc_tuple < (2, 28):
                failures.append(f"glibc {glibc} is below the 2.28 wheel floor")
            elif glibc_tuple < tuple(target.get("glibc", [2, 39])):
                warnings.append(f"glibc {glibc} is below the target {target.get('glibc')} but above the wheel floor")
        if arch not in ("x86_64", "aarch64"):
            failures.append(f"unsupported machine {arch}; bundle is x86_64/aarch64 only")

    bundled_rows, dependency_rows, contract_failures = check_contract(contract)
    failures.extend(contract_failures)

    baseline_rows: list[dict] = []
    baseline_path = args.baseline
    if baseline_path is None:
        for candidate in ("baseline-client-6.8.txt", "baseline-env6-official.txt"):
            path = Path(__file__).with_name(candidate)
            if path.is_file():
                baseline_path = path
                break
    if baseline_path and baseline_path.is_file():
        rows, base_failures, base_warnings = check_baseline(baseline_path, args.exact_baseline)
        baseline_rows = rows
        failures.extend(base_failures)
        warnings.extend(base_warnings)
    elif baseline_path:
        warnings.append(f"baseline file not found: {baseline_path}")

    imports, import_failures = check_imports(BUNDLED_IMPORTS + BASELINE_IMPORTS)
    failures.extend(import_failures)

    parser_path = find_parser()
    parser_result = {"path": str(parser_path) if parser_path else None, "returncode": None}
    if args.skip_parser:
        parser_result["skipped"] = True
    elif parser_path is None:
        failures.append("dbt-core-experimental-parser binary not found next to Python or on PATH")
    else:
        try:
            completed = subprocess.run([str(parser_path), "--help"], capture_output=True, text=True, timeout=60)
            parser_result["returncode"] = completed.returncode
            parser_result["head"] = (completed.stdout or completed.stderr).splitlines()[:3]
            if completed.returncode != 0:
                failures.append(f"dbt-core-experimental-parser --help exited {completed.returncode}")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"failed to execute parser binary: {exc}")

    report = {
        "ok": not failures,
        "runtime": runtime,
        "contract": str(args.contract),
        "bundled": bundled_rows,
        "dependencies": dependency_rows,
        "baseline": baseline_rows,
        "imports": imports,
        "parser": parser_result,
        "warnings": warnings,
        "failures": failures,
    }

    print(f"Runtime: Python {runtime['python']} on {arch}, glibc {glibc}")
    print(f"Contract: {args.contract} ({len(bundled_rows)} bundled, {len(dependency_rows)} dependency edges)")
    if baseline_rows:
        print(f"Baseline: {len(baseline_rows)} packages from {baseline_path} (informational)")
    print("")
    print("| package | expected | installed | status |")
    print("|---|---|---|---|")
    for row in bundled_rows:
        mark = "OK" if row["status"] == "ok" else f"**{row['status'].upper()}**"
        print(f"| `{row['name']}` | {row['expected']} | {row['installed']} | {mark} |")
    print("")
    if warnings:
        print("Warnings:")
        for warning in warnings:
            print(f"- {warning}")
        print("")
    for module, result in imports.items():
        print(f"- import {module}: {result}")

    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"\nWrote {args.json}")

    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print("\nPASS: runtime contract satisfied (38 bundled packages, all dependency specifiers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
