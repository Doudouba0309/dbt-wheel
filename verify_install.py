#!/usr/bin/env python3
"""Post-install acceptance test, run inside the target Python 3.12 environment.

Checks every pinned distribution's installed version, imports the Python modules
that carry native code, and executes the experimental-parser binary. Exit code 0
means the wheelhouse actually loaded on this interpreter, not just that the
wheels unzip.
"""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
import sys
from importlib import import_module
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PINS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/req/pins.txt")
IMPORTS = [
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


def parse_pins(path: Path) -> dict[str, str]:
    pins = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        name, value = line.split("==", 1)
        pins[name.strip().lower().replace("_", "-")] = value.strip()
    return pins


def main() -> int:
    pins = parse_pins(PINS)
    failures: list[str] = []
    results = {"python": sys.version.split()[0], "libc": platform.libc_ver(), "packages": {}, "imports": {}}

    if not sys.version_info[:2] == (3, 12):
        failures.append(f"expected Python 3.12, found {sys.version.split()[0]}")
    if not 12 <= sys.version_info[1] <= 12:
        failures.append("unexpected interpreter")

    for name, expected in pins.items():
        try:
            installed = version(name)
        except PackageNotFoundError:
            installed = None
        results["packages"][name] = {"expected": expected, "installed": installed}
        if installed != expected:
            failures.append(f"{name}: expected {expected}, installed {installed}")

    for module in IMPORTS:
        try:
            import_module(module)
            results["imports"][module] = "ok"
        except Exception as exc:  # noqa: BLE001 - report the real import error
            results["imports"][module] = f"{type(exc).__name__}: {exc}"
            failures.append(f"import {module} failed: {type(exc).__name__}: {exc}")

    parser_bin = shutil.which("dbt-core-experimental-parser")
    results["parser_binary"] = parser_bin
    if parser_bin is None:
        failures.append("dbt-core-experimental-parser binary not on PATH")
    else:
        try:
            completed = subprocess.run(
                [parser_bin, "--help"], capture_output=True, text=True, timeout=60
            )
            results["parser_help_rc"] = completed.returncode
            results["parser_help_head"] = (completed.stdout or completed.stderr).splitlines()[:5]
            if completed.returncode != 0:
                failures.append(f"dbt-core-experimental-parser --help exited {completed.returncode}")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"failed to execute parser binary: {exc}")

    dbt_version = None
    try:
        dbt_version = version("dbt-core")
    except PackageNotFoundError:
        pass
    results["dbt_core"] = dbt_version
    if dbt_version is None:
        failures.append("dbt-core is not installed")

    results["ok"] = not failures
    results["failures"] = failures
    print(json.dumps(results, indent=2))
    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print(f"\nPASS: {len(pins)} pinned packages installed, {len(IMPORTS)} imports ok, "
          f"parser binary executable on Python {results['python']} / glibc {results['libc'][1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
