# Databricks notebook source
# MAGIC %md
# MAGIC # Verify the dbt wheelhouse job environment
# MAGIC
# MAGIC **Attach this notebook to the job environment** (the one configured with
# MAGIC `requirements-offline.txt`), then run all cells.
# MAGIC
# MAGIC It checks:
# MAGIC
# MAGIC - all 38 bundled packages are the exact pinned versions;
# MAGIC - all 101 dependency specifiers are satisfied;
# MAGIC - the native modules import;
# MAGIC - the `dbt-core-experimental-parser` binary executes;
# MAGIC - `dbt --version` works.
# MAGIC
# MAGIC Expected final line: `PASS: runtime contract satisfied`.

# COMMAND ----------

import subprocess
import sys
from pathlib import Path

dbutils.widgets.text(
    "volume_root",
    "/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312",
    "UC volume root",
)

volume_root = Path(dbutils.widgets.get("volume_root").strip())
if not str(volume_root).startswith("/Volumes/"):
    raise ValueError(f"volume_root must start with /Volumes/: {volume_root}")
if "<" in str(volume_root) or ">" in str(volume_root):
    raise ValueError("replace the <catalog>/<schema>/<volume> placeholders")

probe = volume_root / "probe_runtime.py"
contract = volume_root / "runtime-contract.json"
if not probe.is_file() or not contract.is_file():
    raise FileNotFoundError(
        f"missing probe_runtime.py or runtime-contract.json under {volume_root}; "
        "run deploy/setup_volume.py first"
    )

print(f"Python: {sys.version.split()[0]} on {sys.platform}")
print(f"Probe:  {probe}")
print("")

completed = subprocess.run(
    [sys.executable, str(probe), "--contract", str(contract), "--json", "/tmp/probe.json"],
    text=True,
)
if completed.returncode != 0:
    raise RuntimeError(f"runtime contract probe failed with exit {completed.returncode}")

print("")
print("dbt version:")
dbt = subprocess.run(
    [sys.executable, "-m", "dbt.cli.main", "--version"],
    capture_output=True,
    text=True,
    timeout=120,
)
print(dbt.stdout)
if dbt.stderr:
    print(dbt.stderr)
if dbt.returncode != 0:
    raise RuntimeError(f"dbt --version failed with exit {dbt.returncode}")

print("")
print("VERIFY PASS: the job environment is ready for dbt")
dbutils.notebook.exit("PASS")
