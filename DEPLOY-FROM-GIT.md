# Deploy dbt from a Databricks Git folder

This is the Databricks-native path: **no company laptop, no email, no
Databricks CLI upload, no init script**.

```
GitHub repo
   │  Git folder clone
   ▼
Databricks Git folder  ── setup notebook ──►  UC volume
                                                │
                                                ▼
                                      job Environment (--no-index)
                                                │
                                                ▼
                                             dbt task
```

The Git folder is the source of truth and gives you reviewable, versioned
changes. The UC volume is the artifact store the job environment already knows
how to install from. The setup notebook copies and verifies the wheelhouse; it
does not install anything on the cluster.

**Target:** Databricks Runtime `client.6.8` / environment version 6, Ubuntu
24.04, glibc 2.39, Python 3.12.3, x86_64 and aarch64.

**Repository:** <https://github.com/Doudouba0309/dbt-wheel> — branch `main`, tag
`v1.13.3` (the tag contains this runbook and the setup notebook).

---

## Prerequisites

- Git folders are enabled in the workspace, and you can create one.
- A Unity Catalog volume exists (or you can create it).
- You have `USE CATALOG`, `USE SCHEMA`, `READ VOLUME`, `WRITE VOLUME` on the
  volume for the **setup notebook** identity.
- The **job run-as principal** has `USE CATALOG`, `USE SCHEMA`, `READ VOLUME`
  on the volume. It does **not** need access to the Git folder.
- The job uses a job/serverless environment that can install from an offline
  requirements file. If your compute only supports init scripts, stop here; this
  design intentionally does not use init scripts.

Repository size is about 130 MB; the largest wheel is 54 MB. Databricks does not
limit repository size, working branches are limited to 1 GB, and individual
workspace files to 500 MB, so this is inside the limits. The UI will not
preview files over 10 MB, but the setup notebook can read them normally.

---

## Step 1 — Create the Databricks Git folder

1. In the workspace, choose **Create → Git folder**.
2. Git repository URL:

   ```text
   https://github.com/Doudouba0309/dbt-wheel.git
   ```

3. Folder name: `dbt-wheelhouse`.
4. Branch: `main` (or select tag `v1.13.3` if your Git folder UI offers tags).
5. Create the folder and wait for the clone. The repo is public, so no Git
   credentials are needed.

Confirm the checkout contains:

```text
dbt-wheelhouse/
├── wheelhouse/                 # 45 .whl + SHA256SUMS
├── deploy/setup_volume.py      # the notebook you will run
├── deploy/copy_wheelhouse.py   # its stdlib-only implementation
├── requirements.txt
├── manifest.json
└── runtime-contract.json
```

Do not try to open the 54 MB parser wheel in the editor; the UI preview is
limited to 10 MB. The setup notebook verifies it.

---

## Step 2 — Create the volume and grants

Run this once in a SQL warehouse or notebook, replacing the names:

```sql
CREATE VOLUME IF NOT EXISTS <catalog>.<schema>.<volume>;

GRANT USE CATALOG ON CATALOG <catalog> TO `<setup-user>`;
GRANT USE SCHEMA  ON SCHEMA  <catalog>.<schema> TO `<setup-user>`;
GRANT READ VOLUME, WRITE VOLUME ON VOLUME <catalog>.<schema>.<volume>
  TO `<setup-user>`;

GRANT USE CATALOG ON CATALOG <catalog> TO `<job-principal>`;
GRANT USE SCHEMA  ON SCHEMA  <catalog>.<schema> TO `<job-principal>`;
GRANT READ VOLUME ON VOLUME <catalog>.<schema>.<volume>
  TO `<job-principal>`;
```

The setup identity needs write access; the job identity only needs read.
`<job-principal>` is the service principal or user the job runs as, not
necessarily you.

Set the versioned target path used everywhere below:

```text
/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312
```

Use a new path for each dbt/pin version; do not overwrite a path that a running
job is using.

---

## Step 3 — Run the setup notebook

1. Open `deploy/setup_volume.py` from the Git folder.
2. Attach it to a **client.6.8 / environment version 6** serverless or classic
   cluster that can read `/Workspace` and write `/Volumes`. The setup notebook
   runs the full preflight, which checks Python 3.12, glibc 2.39 and every
   baseline package; an older cluster will fail those checks even though the
   file copy itself would work.
3. Set the widget:

   ```text
   volume_root = /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312
   repo_root   = (leave blank to auto-detect)
   ```

4. **Run all.**

The notebook:

- verifies all 45 wheels in the Git checkout against `wheelhouse/SHA256SUMS`;
- copies the wheels and support files to the volume;
- verifies every copied file's SHA-256 again;
- writes `/Volumes/.../requirements-offline.txt` with `--no-index` and
  `--find-links .../wheelhouse` plus the 38 pins;
- runs `preflight_volume.py` on the volume.

Expected tail:

```text
DEPLOY RESULT: {...}
...
PASS: volume preflight (141 checks) — ready for the job environment
PASS
```

If auto-detection fails, the notebook raises a clear error. Paste the Git folder
root into the `repo_root` widget, for example:

```text
/Workspace/Users/<you>/dbt-wheelhouse
```

Do not proceed to the job environment until preflight prints `PASS`.

---

## Step 4 — Point the job environment at the volume

In the job → **Environment**:

1. Choose the base environment that matches `client.6.8` (environment version 6
   / Python 3.12.3 / Ubuntu 24.04).
2. Add a **Requirements file** dependency:

   ```text
   /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/requirements-offline.txt
   ```

3. Do not add separate `--find-links` flags; the file already contains
   `--no-index` and `--find-links`.
4. Do not use `%pip install` and do not run a build backend on the cluster.

The environment installs at task start, before the dbt command.

---

## Step 5 — Validate the installed environment

Create a notebook attached to that job environment and run:

```python
import subprocess, sys

VOL = "/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312"

subprocess.run(
    [sys.executable, f"{VOL}/probe_runtime.py",
     "--contract", f"{VOL}/runtime-contract.json",
     "--json", "/tmp/probe.json"],
    check=True,
)

print(sys.version)
out = subprocess.run(
    [sys.executable, "-m", "dbt.cli.main", "--version"],
    capture_output=True, text=True,
)
print(out.stdout)
print(out.stderr)
```

Expected:

```text
PASS: runtime contract satisfied (38 bundled packages, all dependency specifiers)
```

and `dbt-core 1.12.7`, `databricks 1.13.1`. The CLI may print a PyPI update
warning; it is harmless offline.

If this fails, the output names the exact package or specifier. Do not guess;
send that line.

---

## Step 6 — Run dbt

The project can live in the Git folder or a workspace folder. Run:

```bash
dbt debug --project-dir /Workspace/.../dbt-project --profiles-dir /Workspace/.../dbt-profiles
dbt run   --project-dir /Workspace/.../dbt-project --profiles-dir /Workspace/.../dbt-profiles
```

If the project is on a read-only/shared path, add:

```text
--target-path /tmp/dbt-target --log-path /tmp/dbt-logs
```

Use the auth method your `dbt-databricks` profile already uses (OAuth service
principal or a token from a secret scope). Do not put credentials in the
wheelhouse or the Git repo.

---

## Updating the wheelhouse

1. In the Git folder, **Pull** the new commit/tag.
2. Rerun `deploy/setup_volume.py` with a **new versioned path**, for example
   `/Volumes/.../dbt/1.13.2/py312`.
3. Point the job environment at the new `requirements-offline.txt`.
4. Run the contract probe, then the dbt job.

The setup notebook is idempotent for the same path: it overwrites files,
removes stale wheels from that `wheelhouse/` directory, and re-verifies hashes.

---

## Troubleshooting

| symptom | cause | fix |
|---|---|---|
| Git folder clone is slow or times out | 130 MB repo with a 54 MB binary | wait/retry; the branch limit is 1 GB and the file is under the 500 MB workspace limit. Use the ZIP fallback from the repo if needed. |
| Wheel not visible in the editor | UI preview limit is 10 MB | expected; the setup notebook reads it |
| `could not find wheelhouse/SHA256SUMS` | Git folder root was not detected | pass `repo_root` widget, e.g. `/Workspace/Users/<you>/dbt-wheelhouse` |
| `Permission denied` writing the volume | setup identity lacks `WRITE VOLUME` | grant `READ VOLUME, WRITE VOLUME` to the setup identity |
| `--find-links points at ... expected ...` | volume path typo | use the exact `volume_root`; no trailing slash |
| `sha256 mismatch` | incomplete copy or modified Git checkout | rerun the setup notebook; check Git folder status |
| baseline dependency too old | the setup/job image is older than the bundle requires | use the correct client.6.8 environment version, or rebuild the bundle with that baseline |
| environment install fails | requirements path or volume grants | run preflight again; confirm the job principal has `READ VOLUME` |
| job environment only supports init scripts | wrong deployment mode | stop; this design requires offline environment dependencies, not init scripts |

## Why this design

- **No file transfer problem:** GitHub carries the bytes; the Git folder is a
  normal workspace checkout.
- **No laptop/CLI:** the setup notebook does the copy and verification inside
  Databricks.
- **The job principal needs only the volume:** it never reads the Git folder.
- **No init scripts:** avoids the CRLF/BOM and self-check failures entirely.
- **Preflight before environment creation:** path, file-set, hash, requirements
  and baseline problems are caught before an opaque job-start failure.
- **Contract probe after install:** verifies all 38 exact pins and 101
  dependency specifiers.

The laptop/email fallback is still documented in `DEPLOY-GUIDE.md`; use it only
if Git folders are unavailable or blocked.
