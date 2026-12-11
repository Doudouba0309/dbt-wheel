# dbt 1.13.1 wheelhouse — laptop/email fallback (UC volume → job)

> **Using a Databricks Git folder?** Stop here and follow
> [DEPLOY-FROM-GIT.md](DEPLOY-FROM-GIT.md). This guide is the laptop/email
> fallback for environments where Git folders or GitHub access are unavailable.

**Target:** Databricks Runtime `client.6.8` (Ubuntu 24.04, glibc 2.39),
Python 3.12.3, Linux `x86_64` and `aarch64`.

**Bundle:** 45 wheels, 130.1 MB on disk (123 MiB tarball).
**Final tarball SHA-256:**
`35581ca117a59283df0055ea637255dc6096ae1898b95b7da37cf596c21120a3`

> Rule of thumb: email only the split transport files. Never email the 123 MiB
> tarball as one attachment, and never upload the tarball to the cluster and
> extract it there. The laptop builds the directory; the volume stores the
> directory.

### Transfer options (in order of reliability)

1. **Git clone (preferred)** — the verified wheelhouse is mirrored at
   `https://github.com/Doudouba0309/dbt-wheel.git`. Clone it on the laptop,
   verify `wheelhouse/SHA256SUMS`, then upload. No email size limits and Git
   verifies object integrity. No Git installed? Use **Code → Download ZIP** on
   the repo page (or `.../archive/refs/tags/v1.13.1.zip`), unzip and rename the
   folder to `dbt-wheelhouse`, then run the same hash check. This skips sections 1–3 below.
2. **Company OneDrive/SharePoint/Drive** — put the 123 MiB tarball there and
   download it on the laptop. One file, no splitting, no line-ending risk.
   Use this if Git is blocked but Drive is allowed.
3. **Email the 13 `.bin` parts** — the offline fallback documented below. Gmail
   blocks `.tar.gz` and `.zip` attachments, but `.bin` is not on its blocklist
   (this exact rename was verified in a previous transfer). If your gateway
   blocks `.bin`, use option 1 or 2.
If all of those are blocked, the bundle also includes `bootstrap_wheelhouse.py`
and `wheel-manifest.json` for a laptop with Python 3 that can reach
PyPI/GitHub; that path recreates the wheelhouse without a 123 MiB email.

### Git clone route

```bash
git clone https://github.com/Doudouba0309/dbt-wheel.git dbt-wheelhouse
cd dbt-wheelhouse
(cd wheelhouse && shasum -a 256 -c SHA256SUMS)   # Linux: sha256sum -c SHA256SUMS
```

On Windows PowerShell use the same clone and verify with:

```powershell
Get-Content wheelhouse\SHA256SUMS | ForEach-Object {
  $h, $f = $_ -split '\s+', 2
  if ((Get-FileHash "wheelhouse\$f" -Algorithm SHA256).Hash.ToLower() -ne $h) {
    Write-Error "BAD $f"
  }
}
```

The repository contains the same 45 wheels, `manifest.json`,
`runtime-contract.json`, the baseline files, `preflight_volume.py` and
`probe_runtime.py`. Continue at section 4 (CLI), section 5 (volume), then
generate `requirements-offline.txt` in section 6. The canonical tarball hash
`35581ca117a59283df0055ea637255dc6096ae1898b95b7da37cf596c21120a3`
refers to the archived tarball, not to the Git checkout; the wheel hashes in
`wheelhouse/SHA256SUMS` are the authoritative check here.

---

## 1. Prepare the email parts (offline path; already done here)

The 123 MiB tarball is split into 13 parts of 10 MiB in:

`/Users/liamia/Documents/deepseek-harness/default-workspace/dbt-wheelhouse/dist/email/`

```
dbt-wheelhouse-part01.bin  ...  dbt-wheelhouse-part13.bin
parts.sha256
```

Each 10 MiB binary becomes about 13.3 MiB when base64-encoded by email, which
fits the usual 20–25 MiB corporate attachment limit. `part13.bin` is 3.0 MiB.

Also keep these small files ready:

* `dist/email/parts.sha256` — hashes for each email part
* `dist/requirements-offline.template.txt` — the pip requirements file with
  `--no-index` / `--find-links` (see step 6)
* `dist/dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz.sha256` — the final hash

If you ever need to recreate the parts:

```bash
cd dbt-wheelhouse
python3 - <<'PY'
import hashlib
from pathlib import Path
src = Path("dist/dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz")
data = src.read_bytes()
chunk = 10 * 1024 * 1024
out = Path("dist/email")
out.mkdir(exist_ok=True)
parts = []
for i, start in enumerate(range(0, len(data), chunk), 1):
    blob = data[start:start+chunk]
    path = out / f"dbt-wheelhouse-part{i:02d}.bin"
    path.write_bytes(blob)
    parts.append((path.name, hashlib.sha256(blob).hexdigest()))
(out / "parts.sha256").write_text(
    "".join(f"{digest}  {name}\n" for name, digest in parts)
)
PY
```

---

## 2. Send the email

Send **13 separate emails** (one part each), plus the small files in the first
email:

| email | attachment | subject |
|---|---|---|
| 1 | `dbt-wheelhouse-part01.bin` + `parts.sha256` + `requirements-offline.template.txt` | `dbt wheelhouse 1/13` |
| 2 | `dbt-wheelhouse-part02.bin` | `dbt wheelhouse 2/13` |
| … | … | … |
| 13 | `dbt-wheelhouse-part13.bin` | `dbt wheelhouse 13/13` |

Notes:

* Do **not** zip the `.bin` parts; they are already the split archive and zipping
  saves nothing.
* Do **not** rename them if you can avoid it, because `parts.sha256` refers to
  these exact filenames.
* Gmail's blocklist covers `.tar.gz`, `.tgz`, `.zip` and compressed payloads
  inside archives; `.bin` is allowed. If your corporate gateway blocks `.bin`
  anyway, use OneDrive/SharePoint/Drive for the single tarball.
* 13 emails is deliberate: each raw part is 10 MiB, about 13.3 MiB after email
  base64 encoding, which stays under a 20–25 MiB mailbox limit. If your gateway
  enforces a 10 MB message limit, use OneDrive/SharePoint/Drive instead of
  splitting into 20+ emails.
* The body can be empty. Put the file size and the final SHA-256 in email 1 so
  the recipient can sanity-check before downloading everything.

---

## 3. Reassemble and verify on the company laptop

Put all 13 `.bin` files and `parts.sha256` in one folder, for example
`~/Downloads/dbt-wheelhouse` (macOS) or `%USERPROFILE%\Downloads\dbt-wheelhouse`
(Windows).

### macOS / Linux

```bash
cd ~/Downloads/dbt-wheelhouse
shasum -a 256 -c parts.sha256          # every part must say OK

cat dbt-wheelhouse-part*.bin > dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz
shasum -a 256 dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz
```

The last command must print:

```
35581ca117a59283df0055ea637255dc6096ae1898b95b7da37cf596c21120a3
```

### Windows (PowerShell)

```powershell
cd "$HOME\Downloads\dbt-wheelhouse"

# 1. verify each part
Get-Content parts.sha256 | ForEach-Object {
    $h, $f = $_ -split '\s+', 2
    $actual = (Get-FileHash $f -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $h) { Write-Host "BAD $f" -ForegroundColor Red }
    else { Write-Host "OK  $f" }
}

# 2. join them in filename order
$out = [IO.File]::Create("$PWD\dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz")
Get-ChildItem dbt-wheelhouse-part*.bin | Sort-Object Name | ForEach-Object {
    $in = [IO.File]::OpenRead($_.FullName)
    $in.CopyTo($out)
    $in.Close()
}
$out.Close()

# 3. verify the full tarball
(Get-FileHash dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz -Algorithm SHA256).Hash.ToLower()
```

The printed hash must equal the value above. If a part failed, re-download only
that email; do not concatenate a bad part.

### Extract

macOS / Linux:

```bash
mkdir -p dbt-wheelhouse
tar -xzf dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz -C dbt-wheelhouse
cd dbt-wheelhouse
```

Windows 10/11 has `tar` built in:

```powershell
mkdir dbt-wheelhouse
tar -xzf dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz -C dbt-wheelhouse
cd dbt-wheelhouse
```

If `tar` is unavailable, use 7-Zip → “Extract here”. Do not double-click the
tarball and extract only one file.

### Verify the wheel files

macOS / Linux:

```bash
(cd wheelhouse && shasum -a 256 -c SHA256SUMS)
ls wheelhouse/*.whl | wc -l        # must be 45
```

Windows PowerShell:

```powershell
$bad = 0
Get-Content wheelhouse\SHA256SUMS | ForEach-Object {
    $h, $f = $_ -split '\s+', 2
    $actual = (Get-FileHash "wheelhouse\$f" -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $h) { Write-Host "BAD $f" -ForegroundColor Red; $bad++ }
}
if ($bad -eq 0) { "All 45 wheels OK" }
(Get-ChildItem wheelhouse\*.whl).Count
```

You should now have:

```
dbt-wheelhouse/
├── wheelhouse/                 # 45 .whl + SHA256SUMS
├── HANDOFF.md
├── README.md
├── manifest.json
├── requirements.txt
├── baseline-client-6.8.txt
├── baseline-env6-official.txt
├── probe_runtime.py
└── ...
```

---

## 4. Install and authenticate the Databricks CLI

Use Databricks CLI **v0.205 or newer** (older versions do not handle Unity
Catalog volume paths well).

```bash
databricks --version
```

If it is missing or old, install it from
<https://docs.databricks.com/aws/en/dev-tools/cli/install>.

Authenticate against the workspace that owns the target volume:

```bash
databricks auth login --host https://<workspace>.cloud.databricks.com
```

or, if your CLI uses token configuration:

```bash
databricks configure --token
```

Confirm:

```bash
databricks current-user me
```

If you cannot install the CLI (locked-down laptop), the fallback is
**Catalog Explorer → the volume → Upload**. Upload the 45 files from
`wheelhouse/` plus the small support files. The CLI is strongly preferred for
45 files and the 56 MB parser wheel; the browser path works but is slower.

---

## 5. Create the volume and target folder

Run this once in a SQL warehouse or notebook (replace the names):

```sql
CREATE VOLUME IF NOT EXISTS <catalog>.<schema>.<volume>;
```

Grant read access to the principal that will run the job:

```sql
GRANT USE CATALOG ON CATALOG <catalog> TO `<service-principal-or-user>`;
GRANT USE SCHEMA  ON SCHEMA  <catalog>.<schema> TO `<service-principal-or-user>`;
GRANT READ VOLUME ON VOLUME <catalog>.<schema>.<volume> TO `<service-principal-or-user>`;
```

Set the target path on the laptop.

macOS / Linux:

```bash
VOL="/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312"
```

Windows PowerShell:

```powershell
$VOL = "/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312"
```

Create the versioned directory (the CLI creates parents):

```bash
databricks fs mkdirs "dbfs:$VOL"
```

If a previous upload left a partial `wheelhouse/`, remove it first:

```bash
databricks fs rm -r "dbfs:$VOL/wheelhouse"
```

---

## 6. Build the offline requirements file for your path

The environment must see `--no-index` and `--find-links` pointing at the volume.
The simplest reliable way is a requirements file that contains those options.

macOS / Linux:

```bash
cd ~/Downloads/dbt-wheelhouse
{
  echo "--no-index"
  echo "--find-links $VOL/wheelhouse"
  cat requirements.txt
} > requirements-offline.txt
```

Windows PowerShell — use .NET so the file is UTF-8 **without a BOM** and keeps
LF newlines:

```powershell
cd "$HOME\Downloads\dbt-wheelhouse"
$text = "--no-index`n--find-links $VOL/wheelhouse`n" + (Get-Content requirements.txt -Raw)
[IO.File]::WriteAllText("$PWD\requirements-offline.txt", $text,
    (New-Object System.Text.UTF8Encoding($false)))
```

Do not create this file with Notepad, `Out-File`, or plain `Set-Content`
without `-Encoding`; those can add a BOM or UTF-16. Pip happens to tolerate
both, but a clean file avoids one more variable. Verify the first three bytes
are `45 45 110` (`--n`), not `239 187 191` (BOM).

Check the first lines:

```text
--no-index
--find-links /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/wheelhouse

agate==1.9.1
certifi==2026.11.20
...
```

The `dist/requirements-offline.template.txt` attachment already has this shape; replace
`__VOLUME_ROOT__` with `$VOL` if you prefer to use it:

macOS: `sed "s|__VOLUME_ROOT__|$VOL|" requirements-offline.template.txt > requirements-offline.txt`
Windows: `(Get-Content requirements-offline.template.txt) -replace '__VOLUME_ROOT__', $VOL | Set-Content requirements-offline.txt`

---

## 7. Upload the wheelhouse and support files

Upload the **directory**, not the tarball. Keep the flat layout: both
architectures must be in the same `wheelhouse/` directory.

`$VOL/wheelhouse` must not exist before this command (create only `$VOL` in
step 5). If a failed attempt already created it, remove it first with
`databricks fs rm -r "dbfs:$VOL/wheelhouse"`; otherwise `cp -r` may create a
nested `wheelhouse/wheelhouse` and the environment will not find the wheels.

macOS / Linux:

```bash
databricks fs cp -r ./wheelhouse "dbfs:$VOL/wheelhouse"
databricks fs cp ./HANDOFF.md                  "dbfs:$VOL/HANDOFF.md"
databricks fs cp ./manifest.json               "dbfs:$VOL/manifest.json"
databricks fs cp ./requirements.txt            "dbfs:$VOL/requirements.txt"
databricks fs cp ./requirements-offline.txt    "dbfs:$VOL/requirements-offline.txt"
databricks fs cp ./baseline-client-6.8.txt     "dbfs:$VOL/baseline-client-6.8.txt"
databricks fs cp ./baseline-env6-official.txt  "dbfs:$VOL/baseline-env6-official.txt"
databricks fs cp ./probe_runtime.py            "dbfs:$VOL/probe_runtime.py"
databricks fs cp ./preflight_volume.py         "dbfs:$VOL/preflight_volume.py"
databricks fs cp ./runtime-contract.json       "dbfs:$VOL/runtime-contract.json"
```

Windows PowerShell: same commands with `$VOL`, e.g.

```powershell
databricks fs cp -r .\wheelhouse "dbfs:$VOL/wheelhouse"
foreach ($f in @(
  "HANDOFF.md", "manifest.json", "requirements.txt",
  "requirements-offline.txt", "baseline-client-6.8.txt",
  "baseline-env6-official.txt", "probe_runtime.py",
  "preflight_volume.py", "runtime-contract.json"
)) {
  databricks fs cp ".\$f" "dbfs:$VOL/$f"
}
```

Verify the upload.

macOS / Linux:

```bash
databricks fs ls "dbfs:$VOL/wheelhouse" | grep -c '\.whl$'   # 45
databricks fs ls "dbfs:$VOL" | head
databricks fs ls "dbfs:$VOL/wheelhouse" | grep experimental_parser
```

Windows PowerShell:

```powershell
(databricks fs ls "dbfs:$VOL/wheelhouse" | Select-String '\.whl$').Count   # 45
databricks fs ls "dbfs:$VOL" | Select-Object -First 10
databricks fs ls "dbfs:$VOL/wheelhouse" | Select-String 'experimental_parser'
```

Optional integrity check: download the parser wheel back and compare its hash.

```bash
databricks fs cp "dbfs:$VOL/wheelhouse/dbt_core_experimental_parser-2.0.15-py3-none-manylinux_2_28_x86_64.whl" /tmp/parser.whl
shasum -a 256 /tmp/parser.whl
```

Use the hash for that file from `wheelhouse/SHA256SUMS`.

### 7b. Preflight the volume before touching the job environment

This is the step that prevents blind debugging. Run it **before** configuring
the environment, on a cluster/notebook that can read the volume:

```python
import subprocess, sys

VOL = "/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312"
subprocess.run(
    [sys.executable, f"{VOL}/preflight_volume.py", "--root", VOL, "--json", "/tmp/preflight.json"],
    check=True,
)
```

Run it as the same identity the job uses, or at minimum grant that identity
read access. A preflight as your user does not prove the job's service principal
can read the volume.

It verifies:

- all 45 wheels exist, with correct sizes and SHA-256;
- both architectures are present and native wheels differ;
- no sdist/tarball is in `wheelhouse/`;
- `requirements-offline.txt` has `--no-index`, the correct `--find-links`
  path, no `__VOLUME_ROOT__` placeholder, and exactly the 38 pins;
- `runtime-contract.json`, `manifest.json`, `probe_runtime.py` and the baseline
  file are present;
- Python 3.12, machine, and glibc are right, and baseline packages exist.

If the volume is already mounted on the laptop, you can run the file-only part
with `--skip-runtime`. Do not create the job environment until this prints
`PASS: volume preflight`.

---

## 8. Point the job environment at the volume

> **Prerequisite:** this plan uses a Databricks **job/serverless environment**
> that accepts an offline requirements file. It is deliberately not an init-script
> bundle. If your compute only supports init scripts, stop here — forcing this
> wheelhouse through an init script reintroduces the line-ending, permission and
> self-check failures this design avoids.

In the Databricks job UI:

1. Open the job → **Environment**.
2. Select the base environment that matches `client.6.8` (environment version 6
   / Python 3.12.3 / Ubuntu 24.04).
3. Add a dependency of type **Requirements file** and enter:

   ```text
   /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/requirements-offline.txt
   ```

   The file already carries `--no-index` and `--find-links`, so the environment
   never contacts PyPI.

4. If your UI exposes a separate **Pip options** field instead, use:

   ```text
   --no-index --find-links /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/wheelhouse
   ```

   and add `/Volumes/.../requirements.txt` as the requirements file.

5. Do **not** add both the offline requirements file and the pip flags: that
   duplicates the dependency set. Choose one method.
6. Do **not** use `%pip install` in the notebook and do not run a build backend
   on the cluster.

The environment installs at job start, before the task command runs. If the
job previously used a different environment, start a new run (or refresh the
environment) rather than relying on a cached dependency set.

---

## 9. Validate the installed environment on the cluster

Create a notebook (or a Python task) attached to the job environment and run:

```python
import subprocess, sys

VOL = "/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312"

# 1. exact bundled pins + every dependency specifier
subprocess.run(
    [sys.executable, f"{VOL}/probe_runtime.py",
     "--contract", f"{VOL}/runtime-contract.json",
     "--json", "/tmp/probe.json"],
    check=True,
)

# 2. dbt must import and run from the environment
print(sys.version)
out = subprocess.run(
    [sys.executable, "-m", "dbt.cli.main", "--version"],
    capture_output=True, text=True,
)
print(out.stdout)
print(out.stderr)
```

Expected:

* `probe_runtime.py` prints
  `PASS: runtime contract satisfied (38 bundled packages, all dependency specifiers)`.
* `dbt-core 1.12.7` and `databricks 1.13.1`.
* It may print a PyPI update warning; that is normal and harmless offline.
* Baseline differences are **warnings**, not failures. A newer runtime package
  such as `cryptography 46.0.3` is fine as long as every specifier is satisfied.
  Add `--baseline .../baseline-client-6.8.txt --exact-baseline` only if you
  deliberately want version-for-version equality.

If `probe_runtime.py` fails, read the table it prints: it names the exact
package and the expected/installed version. If the environment itself fails to
start, run `preflight_volume.py` again and check the job's environment log; do
not guess from the init-script playbook.

---

## 10. Run dbt

Once step 9 passes, run dbt with the project mounted or copied to the volume or
a Repo:

```bash
dbt debug --project-dir /Volumes/.../dbt-project --profiles-dir /Volumes/.../dbt-profiles
dbt run   --project-dir /Volumes/.../dbt-project --profiles-dir /Volumes/.../dbt-profiles
```

Or from a notebook:

```python
import subprocess, sys
subprocess.run(
    [sys.executable, "-m", "dbt.cli.main", "run",
     "--project-dir", "/Volumes/.../dbt-project",
     "--profiles-dir", "/Volumes/.../dbt-profiles",
     "--target-path", "/tmp/dbt-target",
     "--log-path", "/tmp/dbt-logs"],
    check=True,
)
```

Add `--target-path /tmp/dbt-target --log-path /tmp/dbt-logs` whenever the dbt
project lives on a read-only or shared volume; dbt otherwise writes `target/`
and `logs/` next to the project.

Supply Databricks credentials through the job's secret-backed environment
variables (`DATABRICKS_HOST`, `DATABRICKS_TOKEN`) or the auth method already used
by your `dbt-databricks` profile. Do not put a token in the wheelhouse or in a
notebook.

---

## 11. Troubleshooting

| symptom | cause | fix |
|---|---|---|
| `part13` fails `shasum` | mail corrupted one attachment | re-send only that part; re-check `parts.sha256` |
| `tar: Unrecognized archive format` | parts joined out of order or missing a part | join `part01..part13` in order; verify full hash |
| `No matching distribution found for dbt-core-experimental-parser` | the parser wheels are missing from the volume | re-upload both `dbt_core_experimental_parser-*.whl` files |
| `No matching distribution found for <anything>` | wheel missing or wrong architecture | `databricks fs ls .../wheelhouse`; confirm the file names contain `x86_64`/`aarch64` |
| `ImportError: lib...GLIBC_2.xx not found` | wrong-architecture or non-manylinux wheel | rebuild/re-upload; all bundle wheels require glibc ≤ 2.28 |
| `ModuleNotFoundError: pydantic_core` | runtime pydantic was not replaced | confirm the environment installs the bundle **over** the base; `pip show pydantic pydantic-core` should show 2.12.5 / 2.41.5 |
| `dbt: command not found` | PATH not exported in `%sh` | use `sys.executable -m dbt.cli.main` or a Python task |
| `Permission denied` on the parser binary | extracted manually without exec bit | reinstall the wheel with pip; do not copy the unzipped binary by hand |
| email rejects `.bin` | gateway policy | use OneDrive/SharePoint/Drive for the tarball; do not rename to `.exe` |
| environment still hits PyPI | requirements file missing `--no-index` | open the uploaded file and confirm the first two lines |
| volume upload slow for 56 MB | normal | upload once; the wheelhouse is 130 MB total |
| `preflight_volume.py` says `requirements file missing` | `requirements-offline.txt` was not uploaded | generate it again in §6 and upload it |
| `--find-links points at ... expected ...` | volume path typo, or `requirements-offline.txt` generated for another path | regenerate the file with the exact `$VOL`; no trailing slash |
| `sha256 mismatch` on a wheel | truncated upload or interrupted transfer | re-upload that one wheel; verify the local copy first |
| `baseline package missing` in preflight | the cluster image is not the expected environment | check the base environment/version before changing the bundle |
| `baseline dependency too old` in preflight | a runtime package is older than a bundled wheel requires | add that package (at a suitable version) to `pins.txt` and rebuild, or use the correct base environment |
| job environment start fails | dependency resolution or volume permission | read the job environment log; run `preflight_volume.py`; confirm job run-as principal has `USE CATALOG`/`USE SCHEMA`/`READ VOLUME` |

---

## 12. Security checks before you call it done

* [ ] Full tarball hash equals `35581ca117a59283df0055ea637255dc6096ae1898b95b7da37cf596c21120a3`.
* [ ] All 45 wheel hashes pass `wheelhouse/SHA256SUMS`.
* [ ] `databricks fs ls .../wheelhouse` shows 45 `.whl` files + `SHA256SUMS`.
* [ ] Environment uses `--no-index` and the volume path, not PyPI.
* [ ] `probe_runtime.py --strict` passes on the actual image.
* [ ] The volume path and tarball hash are recorded in the change ticket.
* [ ] The parser binary is executed once (`dbt-core-experimental-parser --help`)
      to prove it loads on the target architecture.

The detailed package table, caveats and per-wheel hashes are in `HANDOFF.md`.
