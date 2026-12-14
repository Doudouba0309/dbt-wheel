# Databricks notebook source
# MAGIC %md
# MAGIC # dbt 1.13.1 wheelhouse — Git folder → UC volume setup
# MAGIC
# MAGIC This notebook is the human entry point. It takes the verified wheelhouse
# MAGIC from this Git folder, materializes it on a Unity Catalog volume, and proves
# MAGIC the volume is ready for the job environment.
# MAGIC
# MAGIC **It does not install anything on this cluster.**
# MAGIC
# MAGIC ## Before you start
# MAGIC
# MAGIC - [ ] This notebook was opened **from the Databricks Git folder** for
# MAGIC       `Doudouba0309/dbt-wheel` (branch `main` or tag `v1.13.5`).
# MAGIC - [ ] The cluster is **client.6.8 / environment version 6** (Python 3.12,
# MAGIC       glibc 2.39). The preflight checks this.
# MAGIC - [ ] The target volume exists, or you can create it.
# MAGIC - [ ] Your identity has `USE CATALOG`, `USE SCHEMA`, `READ VOLUME` and
# MAGIC       `WRITE VOLUME` on the volume.
# MAGIC - [ ] The **job run-as principal** has `USE CATALOG`, `USE SCHEMA` and
# MAGIC       `READ VOLUME`. It does not need Git-folder access.
# MAGIC
# MAGIC ## What it does
# MAGIC
# MAGIC 1. Resolves the Git folder root.
# MAGIC 2. Verifies the 45 wheels and the support files are present.
# MAGIC 3. Creates the volume if needed and checks write access.
# MAGIC 4. Copies the wheelhouse to the versioned volume path.
# MAGIC 5. Verifies every copied SHA-256 and writes
# MAGIC    `requirements-offline.txt`.
# MAGIC 6. Runs `preflight_volume.py` on the volume.
# MAGIC
# MAGIC **Run all cells.** If anything fails, stop at the first error; the message
# MAGIC names the path, file or permission.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1 — Point the notebook at the volume
# MAGIC
# MAGIC Set `volume_root` to a **new versioned path**:
# MAGIC
# MAGIC ```text
# MAGIC /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312
# MAGIC ```
# MAGIC
# MAGIC Leave `repo_root` blank; the notebook derives it from its own Git-folder
# MAGIC path. If auto-detection fails, paste the folder root, for example:
# MAGIC `/Workspace/Users/<you>/dbt-wheelhouse`.

# COMMAND ----------

import json
import platform
import sys
from pathlib import Path

dbutils.widgets.text(
    "volume_root",
    "/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312",
    "UC volume root",
)
dbutils.widgets.text("repo_root", "", "Git folder root (blank = auto-detect)")
dbutils.widgets.dropdown("create_volume", "yes", ["yes", "no"], "Create volume if missing")

volume_root = str(dbutils.widgets.get("volume_root")).strip()
repo_widget = str(dbutils.widgets.get("repo_root")).strip()
create_volume = str(dbutils.widgets.get("create_volume")).strip()

if not volume_root.startswith("/Volumes/"):
    raise ValueError(f"volume_root must start with /Volumes/: {volume_root!r}")
if "<" in volume_root or ">" in volume_root:
    raise ValueError("replace the <catalog>/<schema>/<volume> placeholders in volume_root")

def current_notebook_path() -> str:
    """Return the workspace path as a Python str.

    ``dbutils.notebook.getContext().notebookPath`` can expose a Java Option
    (``_option``) on some runtimes, which has no ``startswith``. The
    entry_point accessor with ``.get()`` returns the real string.
    """
    try:
        value = (
            dbutils.notebook.entry_point.getDbutils().notebook()
            .getContext().notebookPath().get()
        )
    except Exception:
        value = dbutils.notebook.getContext().notebookPath
        if hasattr(value, "get"):
            value = value.get()
    return str(value)


if repo_widget:
    repo_root = Path(repo_widget)
else:
    notebook_path = current_notebook_path()
    if not notebook_path.startswith("/"):
        notebook_path = "/" + notebook_path
    absolute = notebook_path if notebook_path.startswith("/Workspace") else "/Workspace" + notebook_path
    # .../dbt-wheelhouse/deploy/setup_volume -> .../dbt-wheelhouse
    repo_root = Path(absolute).parent.parent

print(f"Python:      {sys.version.split()[0]}")
print(f"Platform:    {platform.machine()} / {platform.platform()}")
print(f"Git folder:  {repo_root}")
print(f"Volume root: {volume_root}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 — Confirm the Git checkout
# MAGIC
# MAGIC This checks the file inventory **before** writing anything. The full
# MAGIC SHA-256 verification happens during the copy in step 4.

# COMMAND ----------

wheel_dir = repo_root / "wheelhouse"
sums_path = wheel_dir / "SHA256SUMS"
if not sums_path.is_file():
    raise FileNotFoundError(
        f"could not find {sums_path}; pass the Git folder root in the repo_root widget"
    )

wheels = sorted(wheel_dir.glob("*.whl"))
if len(wheels) != 45:
    raise RuntimeError(f"expected 45 wheels in {wheel_dir}, found {len(wheels)}")

required_support = [
    "manifest.json",
    "runtime-contract.json",
    "requirements.txt",
    "baseline-client-6.8.txt",
    "baseline-env6-official.txt",
    "probe_runtime.py",
    "preflight_volume.py",
    "HANDOFF.md",
    "DEPLOY-FROM-GIT.md",
]
missing = [name for name in required_support if not (repo_root / name).is_file()]
if missing:
    raise FileNotFoundError(f"missing support files in Git folder: {missing}")

info = json.loads((repo_root / "BUNDLE-INFO.json").read_text())
print(f"Wheels found:  {len(wheels)}")
print(f"Packages:      {info['packages']}")
print(f"Canonical tarball SHA-256: {info['canonical_tarball_sha256']}")
print("Git checkout inventory: OK")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 — Create and test the volume
# MAGIC
# MAGIC If `create_volume = yes`, the notebook runs `CREATE VOLUME IF NOT EXISTS`.
# MAGIC Creating a volume may require privileges you do not have; in that case the
# MAGIC notebook prints the SQL to run and continues to the write test.
# MAGIC
# MAGIC The write test is the real permission check:
# MAGIC `READ VOLUME` alone is not enough for this notebook.
# MAGIC
# MAGIC If you need to grant access, run this as a metastore/schema admin:
# MAGIC
# MAGIC ```sql
# MAGIC GRANT USE CATALOG ON CATALOG <catalog> TO `<setup-user>`;
# MAGIC GRANT USE SCHEMA  ON SCHEMA  <catalog>.<schema> TO `<setup-user>`;
# MAGIC GRANT READ VOLUME, WRITE VOLUME ON VOLUME <catalog>.<schema>.<volume>
# MAGIC   TO `<setup-user>`;
# MAGIC GRANT USE CATALOG ON CATALOG <catalog> TO `<job-principal>`;
# MAGIC GRANT USE SCHEMA  ON SCHEMA  <catalog>.<schema> TO `<job-principal>`;
# MAGIC GRANT READ VOLUME ON VOLUME <catalog>.<schema>.<volume>
# MAGIC   TO `<job-principal>`;
# MAGIC ```

# COMMAND ----------

parts = [part for part in volume_root.split("/") if part]
if len(parts) >= 4 and parts[0] == "Volumes":
    catalog, schema, volume = parts[1], parts[2], parts[3]
    if create_volume == "yes":
        try:
            spark.sql(
                f"CREATE VOLUME IF NOT EXISTS `{catalog}`.`{schema}`.`{volume}`"
            )
            print(f"Volume ensured: {catalog}.{schema}.{volume}")
        except Exception as exc:  # noqa: BLE001 - show the exact SQL to run
            print(f"Could not create volume: {type(exc).__name__}: {exc}")
            print("Ask a metastore admin to run:")
            print(f"  CREATE VOLUME IF NOT EXISTS `{catalog}`.`{schema}`.`{volume}`;")

Path(volume_root).mkdir(parents=True, exist_ok=True)

write_test = Path(volume_root) / ".dbt-wheelhouse-write-test"
try:
    write_test.write_text("ok", encoding="utf-8")
    write_test.unlink()
except Exception as exc:  # noqa: BLE001
    raise PermissionError(
        f"cannot write to {volume_root}. Grant READ VOLUME, WRITE VOLUME to the "
        f"setup identity and retry. Original error: {exc}"
    ) from exc

print(f"Volume is writable: {volume_root}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4 — Copy, verify and preflight
# MAGIC
# MAGIC This is the long step: it reads about 130 MB from the Git folder, writes it
# MAGIC to the volume, re-reads it to verify every SHA-256, writes
# MAGIC `requirements-offline.txt`, and runs the 141-check volume preflight.
# MAGIC
# MAGIC The preflight also checks Python 3.12, glibc 2.39 and the baseline
# MAGIC packages, so this cluster must be `client.6.8`.

# COMMAND ----------

sys.path.insert(0, str(repo_root / "deploy"))
from copy_wheelhouse import deploy  # noqa: E402

result = deploy(repo_root, Path(volume_root), run_preflight=True)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Troubleshooting
# MAGIC
# MAGIC | Symptom | Fix |
# MAGIC |---|---|
# MAGIC | `could not find .../wheelhouse/SHA256SUMS` | Set `repo_root` to the Git folder root, e.g. `/Workspace/Users/<you>/dbt-wheelhouse`. |
# MAGIC | `cannot write to /Volumes/...` | Grant `READ VOLUME, WRITE VOLUME` to the setup identity; confirm `USE CATALOG` and `USE SCHEMA`. |
# MAGIC | `Could not create volume` | Run the printed `CREATE VOLUME` SQL as a metastore admin, or create it in Catalog Explorer. |
# MAGIC | `sha256 mismatch` | The Git checkout is incomplete or was edited. Reset/pull the Git folder and rerun. |
# MAGIC | `preflight failed` with a baseline/version message | The setup cluster is not `client.6.8`; attach the notebook to environment version 6 and rerun. |
# MAGIC | `--find-links points at ... expected ...` | You edited `requirements-offline.txt`; delete it and rerun this notebook. |
# MAGIC | Job environment cannot install | The job principal lacks `READ VOLUME`, or the environment does not support offline requirements files. Do not fall back to an init script. |

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5 — What to do next
# MAGIC
# MAGIC The volume is ready. Do not change the job environment until preflight has
# MAGIC printed `PASS` above.

# COMMAND ----------

print("=" * 72)
print("SETUP COMPLETE")
print("=" * 72)
print("")
print("1. Job -> Environment -> base environment client.6.8")
print("2. Add this Requirements file dependency:")
print(f"   {result['requirements']}")
print("   (it already contains --no-index and --find-links; do not add flags)")
print("")
print("3. Attach the environment and run:")
print(f"   {repo_root}/deploy/verify_environment.py")
print("")
print("4. Then run dbt, for example:")
print("   python -m dbt.cli.main run --project-dir ... --profiles-dir ...")
print("")
print("The job run-as principal only needs READ VOLUME on this volume.")
print("Do not use %pip install or an init script; this design uses the job")
print("environment's offline requirements file.")
print("=" * 72)

dbutils.notebook.exit("PASS")

# COMMAND ----------
