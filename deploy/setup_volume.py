# Databricks notebook source
# MAGIC %md
# MAGIC # dbt wheelhouse: Git folder -> UC volume
# MAGIC
# MAGIC Run this notebook from the Git folder. It copies `wheelhouse/` and the
# MAGIC support files from the Git checkout into a versioned UC volume, verifies
# MAGIC every SHA-256, writes `requirements-offline.txt`, and runs the volume
# MAGIC preflight. It does not install anything on the cluster.

# COMMAND ----------

import json
import sys
from pathlib import Path

dbutils.widgets.text("volume_root", "/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312", "UC volume root")
dbutils.widgets.text("repo_root", "", "Git folder root (blank = auto-detect)")

volume_root = dbutils.widgets.get("volume_root").strip()
repo_widget = dbutils.widgets.get("repo_root").strip()

if not volume_root.startswith("/Volumes/"):
    raise ValueError(f"volume_root must start with /Volumes/: {volume_root!r}")
if "<" in volume_root or ">" in volume_root:
    raise ValueError("replace the <catalog>/<schema>/<volume> placeholders in volume_root")

if repo_widget:
    repo_root = Path(repo_widget)
else:
    notebook_path = dbutils.notebook.getContext().notebookPath
    if not notebook_path.startswith("/"):
        notebook_path = "/" + notebook_path
    absolute = notebook_path if notebook_path.startswith("/Workspace") else "/Workspace" + notebook_path
    # .../dbt-wheelhouse/deploy/setup_volume -> .../dbt-wheelhouse
    repo_root = Path(absolute).parent.parent

if not (repo_root / "wheelhouse" / "SHA256SUMS").is_file():
    raise FileNotFoundError(
        f"could not find wheelhouse/SHA256SUMS under {repo_root}; "
        "pass the Git folder root in the repo_root widget"
    )

sys.path.insert(0, str(repo_root / "deploy"))
from copy_wheelhouse import deploy  # noqa: E402

result = deploy(repo_root, Path(volume_root), run_preflight=True)
print("\nNext step: point the job Environment at:")
print(f"  {result['requirements']}")
dbutils.notebook.exit("PASS")
