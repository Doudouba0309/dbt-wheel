# dbt 1.13.1 — offline wheelhouse for Databricks client.6.8

Transfer mirror of a verified, hash-locked wheelhouse for
`dbt-databricks==1.13.1` on **Python 3.12.3**, Linux **x86_64** and
**aarch64**, glibc 2.39 (`client.6.8`). It also works on the glibc 2.28
serverless image.

**Using a Databricks Git folder?** Follow
[DEPLOY-FROM-GIT.md](DEPLOY-FROM-GIT.md): create a Git folder from this repo,
run `deploy/setup_volume.py`, and point the job environment at the UC volume.
No laptop, email or Databricks CLI is required. The clone/upload instructions
below are the laptop fallback.

The wheel files are the authoritative content; `wheelhouse/SHA256SUMS` is the
integrity check. The canonical tarball hash in `BUNDLE-INFO.json` refers to the
archived tarball, not to this checkout.

## Clone and verify

No Git on the laptop? Use **Code → Download ZIP** on the GitHub page (or
`https://github.com/Doudouba0309/dbt-wheel/archive/refs/tags/v1.13.4.zip`),
unzip it, rename the folder to `dbt-wheelhouse`, and run the same hash check
from that directory.

macOS / Linux:

```bash
git clone https://github.com/Doudouba0309/dbt-wheel.git dbt-wheelhouse
cd dbt-wheelhouse
(cd wheelhouse && shasum -a 256 -c SHA256SUMS)   # Linux: sha256sum -c SHA256SUMS
```

Windows PowerShell:

```powershell
git clone https://github.com/Doudouba0309/dbt-wheel.git dbt-wheelhouse
cd dbt-wheelhouse
Get-Content wheelhouse\SHA256SUMS | ForEach-Object {
  $h, $f = $_ -split '\s+', 2
  if ((Get-FileHash "wheelhouse\$f" -Algorithm SHA256).Hash.ToLower() -ne $h) {
    Write-Error "BAD $f"
  }
}
```

You should see 45 `OK` lines. Do not upload if any line fails.

## Upload and configure

The Databricks-native runbook is
[DEPLOY-FROM-GIT.md](DEPLOY-FROM-GIT.md). The laptop fallback is
[DEPLOY-GUIDE.md](DEPLOY-GUIDE.md). The short version of the fallback:

```bash
VOL="/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312"
databricks fs mkdirs "dbfs:$VOL"
databricks fs cp -r ./wheelhouse "dbfs:$VOL/wheelhouse"
```

Upload the support files (`manifest.json`, `runtime-contract.json`,
`requirements.txt`, `baseline-*.txt`, `preflight_volume.py`,
`probe_runtime.py`) next to `wheelhouse/`.

Generate the offline requirements file on the laptop:

```bash
{
  echo "--no-index"
  echo "--find-links $VOL/wheelhouse"
  cat requirements.txt
} > requirements-offline.txt
```

Then:

1. Run `preflight_volume.py --root "$VOL"` on a cluster that can read the
   volume; wait for `PASS`.
2. In the job **Environment** pane, add
   `$VOL/requirements-offline.txt` as the requirements file (it carries
   `--no-index` and `--find-links`).
3. After the environment installs, run
   `probe_runtime.py --contract "$VOL/runtime-contract.json"`.
4. Only then run dbt.

## Contents

| Path | Purpose |
|---|---|
| `wheelhouse/` | 45 wheels + `SHA256SUMS` |
| `manifest.json` | machine-readable inventory, per-wheel hashes |
| `runtime-contract.json` | exact 38 pins + 101 dependency specifiers |
| `requirements.txt` | 38 pins |
| `requirements-offline.template.txt` | template with `__VOLUME_ROOT__` |
| `baseline-client-6.8.txt` | reference runtime baseline |
| `baseline-env6-official.txt` | public env-6 cross-check |
| `preflight_volume.py` | checks the uploaded volume before the job |
| `probe_runtime.py` | checks the installed environment |
| `bootstrap_wheelhouse.py` + `wheel-manifest.json` | optional laptop downloader |
| `deploy/setup_volume.py` | guided Git-folder → UC volume setup notebook |
| `deploy/verify_environment.py` | post-install environment verification notebook |
| `deploy/copy_wheelhouse.py` | stdlib copy/verify implementation |
| `HANDOFF.md`, `DEPLOY-GUIDE.md`, `DEPLOY-FROM-GIT.md` | full documentation |

## Notes

- No secrets are in this repo; all wheels are public upstream artifacts.
- Do not add `requirements-offline.txt` with a real volume path; it is
  generated per environment and ignored by `.gitignore`.
- This is intentionally **not** an init-script bundle. Use the job/serverless
  environment dependency mechanism; see `DEPLOY-GUIDE.md` §8.
- Repository visibility is public. If company policy requires private, change
  visibility in GitHub settings before uploading company-specific files; this
  repo contains only public packages and no credentials.
