# dbt 1.13.1 on Databricks client.6.8 — offline wheel handoff

Generated **2026-12-11T03:32:41Z** from `dbt-wheelhouse/` on Darwin arm64 (build host Python 3.12.14). No wheel was compiled for this handoff; every binary was published by the upstream project.

## 1. Summary

| item | value |
|---|---|
| Root package | `dbt-databricks==1.13.1` |
| Runtime target | Databricks Runtime client.6.8 (Ubuntu 24.04, glibc 2.39) |
| Interpreter | CPython 3.12.3 (`cp312`) |
| Architectures | x86_64, aarch64 |
| Wheel files | 45 (31 pure packages, 7 platform-specific) |
| Wheelhouse size | 130.1 MB on disk (72.5 MB per platform) |
| Max glibc required by any wheel | 2.28 (target has 2.39) |
| Closure audit | 38 packages, 101 edges, 0 missing, 0 conflicts; env6 cross-check PASS |
| Static verification | 888 checks, 0 failed — **PASS** |
| Linux install/import test | PASS x86_64, PASS aarch64 |
| Bundle | `dbt-1.13.1-cp312-manylinux_2_28-wheelhouse.tar.gz` (SHA-256 in the adjacent `.sha256` sidecar and `dist/SHA256SUMS`) |

## 2. New Wheels To Provide

These are the only wheels that must be added to the runtime. Pure wheels are shared by both architectures; platform wheels are supplied per architecture. Full artifact names and SHA-256 values are in Appendix A.

| Package | Version | Type | Parent | Override / note | Artifacts |
|---|---|---|---|---|---|
| `agate` | 1.9.1 | pure | dbt-adapters, dbt-common, dbt-core |  | `agate-1.9.1-py2.py3-none-any.whl` |
| `certifi` | 2026.11.20 | pure | dbt-databricks | Pinned upgrade; replaces the runtime certifi. Reference build recorded base 2026.10.19. | `certifi-2026.11.20-py3-none-any.whl` |
| `click` | 8.5.1 | pure | dbt-core, dbt-databricks | Pinned upgrade; replaces the runtime click. Reference build recorded base 8.2.1. | `click-8.5.1-py3-none-any.whl` |
| `colorama` | 0.4.6 | pure | dbt-common |  | `colorama-0.4.6-py2.py3-none-any.whl` |
| `daff` | 1.4.2 | pure | dbt-core |  | `daff-1.4.2-py3-none-any.whl` |
| `databricks-sql-connector` | 4.9.0 | pure | dbt-databricks |  | `databricks_sql_connector-4.9.0-py3-none-any.whl` |
| `dbt-adapters` | 1.24.6 | pure | dbt-core, dbt-databricks, dbt-spark |  | `dbt_adapters-1.24.6-py3-none-any.whl` |
| `dbt-common` | 1.38.0 | pure | dbt-adapters, dbt-core, dbt-databricks, dbt-spark |  | `dbt_common-1.38.0-py3-none-any.whl` |
| `dbt-core` | 1.12.7 | pure | dbt-databricks, dbt-spark |  | `dbt_core-1.12.7-py3-none-any.whl` |
| `dbt-core-experimental-parser` | 2.0.15 | native | dbt-core | GitHub release asset (not on PyPI); see §4. | **x86_64**: `dbt_core_experimental_parser-2.0.15-py3-none-manylinux_2_28_x86_64.whl`<br>**aarch64**: `dbt_core_experimental_parser-2.0.15-py3-none-manylinux_2_28_aarch64.whl` |
| `dbt-databricks` | 1.13.1 | pure | (root) |  | `dbt_databricks-1.13.1-py3-none-any.whl` |
| `dbt-extractor` | 0.6.0 | native | dbt-core |  | **x86_64**: `dbt_extractor-0.6.0-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl`<br>**aarch64**: `dbt_extractor-0.6.0-cp39-abi3-manylinux_2_17_aarch64.manylinux2014_aarch64.whl` |
| `dbt-protos` | 1.0.615 | pure | dbt-adapters, dbt-common, dbt-core |  | `dbt_protos-1.0.615-py3-none-any.whl` |
| `dbt-spark` | 1.10.3 | pure | dbt-databricks |  | `dbt_spark-1.10.3-py3-none-any.whl` |
| `deepdiff` | 8.6.2 | pure | dbt-common |  | `deepdiff-8.6.2-py3-none-any.whl` |
| `et-xmlfile` | 2.0.0 | pure | openpyxl |  | `et_xmlfile-2.0.0-py3-none-any.whl` |
| `leather` | 0.4.1 | pure | agate |  | `leather-0.4.1-py3-none-any.whl` |
| `lz4` | 4.4.5 | native | databricks-sql-connector |  | **x86_64**: `lz4-4.4.5-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl`<br>**aarch64**: `lz4-4.4.5-cp312-cp312-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl` |
| `mashumaro` | 3.17 | pure | dbt-adapters, dbt-common, dbt-core |  | `mashumaro-3.17-py3-none-any.whl` |
| `metricflow` | 0.214.0 | pure | dbt-core |  | `metricflow-0.214.0-py3-none-any.whl` |
| `more-itertools` | 10.8.0 | pure | metricflow |  | `more_itertools-10.8.0-py3-none-any.whl` |
| `msgpack` | 1.2.4 | native | mashumaro |  | **x86_64**: `msgpack-1.2.4-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl`<br>**aarch64**: `msgpack-1.2.4-cp312-cp312-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl` |
| `networkx` | 3.7 | pure | dbt-core |  | `networkx-3.7-py3-none-any.whl` |
| `openpyxl` | 3.1.5 | pure | databricks-sql-connector |  | `openpyxl-3.1.5-py2.py3-none-any.whl` |
| `orderly-set` | 5.5.0 | pure | deepdiff |  | `orderly_set-5.5.0-py3-none-any.whl` |
| `parsedatetime` | 2.6 | pure | agate |  | `parsedatetime-2.6-py3-none-any.whl` |
| `pybreaker` | 1.4.1 | pure | databricks-sql-connector |  | `pybreaker-1.4.1-py3-none-any.whl` |
| `pydantic` | 2.12.5 | pure | dbt-core, dbt-databricks, metricflow | Downgrade required by dbt-databricks (pydantic<2.13). Reference build recorded runtime base 2.13.3. | `pydantic-2.12.5-py3-none-any.whl` |
| `pydantic-core` | 2.41.5 | native | pydantic | pydantic 2.12.5 requires exactly 2.41.5; replaces runtime core 2.46.3. | **x86_64**: `pydantic_core-2.41.5-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl`<br>**aarch64**: `pydantic_core-2.41.5-cp312-cp312-manylinux_2_17_aarch64.manylinux2014_aarch64.whl` |
| `python-slugify` | 9.2.1 | pure | agate |  | `python_slugify-9.2.1-py3-none-any.whl` |
| `pytimeparse` | 1.1.10 | pure | agate |  | `pytimeparse-1.1.10-py3-none-any.whl` |
| `rapidfuzz` | 3.14.7 | native | metricflow |  | **x86_64**: `rapidfuzz-3.14.7-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl`<br>**aarch64**: `rapidfuzz-3.14.7-cp312-cp312-manylinux_2_26_aarch64.manylinux_2_28_aarch64.whl` |
| `snowplow-tracker` | 1.1.0 | pure | dbt-core |  | `snowplow_tracker-1.1.0-py3-none-any.whl` |
| `sqlglot` | 30.40.0 | pure | metricflow |  | `sqlglot-30.40.0-py3-none-any.whl` |
| `sqlparams` | 6.2.0 | pure | dbt-spark |  | `sqlparams-6.2.0-py3-none-any.whl` |
| `tabulate` | 0.10.0 | pure | metricflow |  | `tabulate-0.10.0-py3-none-any.whl` |
| `text-unidecode` | 1.3 | pure | python-slugify |  | `text_unidecode-1.3-py2.py3-none-any.whl` |
| `thrift` | 0.25.0 | native | databricks-sql-connector |  | **x86_64**: `thrift-0.25.0-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl`<br>**aarch64**: `thrift-0.25.0-cp312-cp312-manylinux2014_aarch64.manylinux_2_17_aarch64.whl` |

**38 packages, 45 wheel files.** The wheelhouse is flat: keep both architectures in the same `--find-links` directory and pip will select by tag.

## 3. Baseline (Already Satisfied by the Runtime)

The following packages are **not** in the bundle; they are assumed to come from the Databricks Runtime client.6.8 image (reference list from the supplied handoff). The closure audit resolves against these versions and cross-checks the public environment-version-6 manifest.

annotated-types 0.7.0, attrs 25.4.0, babel 2.16.0, cffi 2.0.0, charset-normalizer 3.4.4, cryptography 41.0.7, databricks-sdk 0.122.0, google-auth 2.53.0, idna 3.11, importlib-metadata 8.7.0, isodate 0.7.2, jinja2 3.1.6, jsonschema 4.25.0, jsonschema-specifications 2025.9.1, markupsafe 3.0.2, numpy 2.3.4, oauthlib 3.2.2, opentelemetry-api 1.42.1, packaging 24.0, pandas 2.3.3, pathspec 0.12.1, protobuf 6.33.5, pyarrow 21.0.0, pyasn1 0.6.1, pyasn1-modules 0.4.2, pycparser 2.23, pyjwt 2.7.0, python-dateutil 2.9.0.post0, python-dotenv 1.2.2, pytz 2026.5, pyyaml 6.0.1, referencing 0.37.0, requests 2.32.5, rpds-py 0.28.0, six 1.16.0, sqlparse 0.5.5, typing-extensions 4.15.0, typing-inspection 0.4.2, tzdata 2026.5, urllib3 2.5.0, zipp 3.23.0.

> **Verify this list on client.6.8 before rollout.** The shipped `probe_runtime.py` checks the stronger contract: the 38 bundled versions are exact and all 101 dependency specifiers are satisfied. Baseline version differences are reported as warnings, not failures, because a newer runtime package is normally fine. Use `--exact-baseline` only when you deliberately want version-for-version equality. `certifi`, `click`, `pydantic` and `pydantic-core` are deliberately overridden, so the runtime's versions of those four are irrelevant once the environment installs the wheelhouse.

> **Cross-check.** The public *environment version 6* manifest ([Microsoft Learn](https://learn.microsoft.com/en-sg/azure/databricks/release-notes/serverless/environment-version/six)) lists 7 different versions: cryptography 41.0.7→46.0.3, packaging 24.0→25.0, pyjwt 2.7.0→2.10.1, pytz 2026.5→2025.2, pyyaml 6.0.1→6.0.3, six 1.16.0→1.17.0, tzdata 2026.5→2026.2. The closure audit passes against **both** sets — every bundled specifier is still satisfied — so the pins are safe on either image revision. The contract probe does not depend on which baseline list is current; pass a baseline file only if you want exact-version reporting.

## 4. Critical Notes / Caveats

1. **Nothing is compiled and nothing is installed on Databricks.** All seven platform-specific packages already publish Linux wheels: `dbt-extractor` is `cp39-abi3`; `lz4`, `msgpack`, `pydantic-core`, `rapidfuzz` and `thrift` are `cp312`; `dbt-core-experimental-parser` is a `py3-none-manylinux_2_28` wheel containing a standalone Rust binary. No sdist is present in the wheelhouse.

2. **`dbt-core-experimental-parser` is special.** PyPI publishes only an sdist. Its PEP 517 backend downloads a prebuilt wheel from the dbt GitHub release `v2.0.15` and verifies it against the `_dbt_sa_build/assets.json` embedded in that sdist. This build does the same thing offline-safe: it verifies the sdist against PyPI, extracts `assets.json`, downloads `manylinux_2_28_x86_64` and `manylinux_2_28_aarch64`, and verifies both SHA-256 values. The wheel is ~176 MB uncompressed, which dominates the bundle size (about 107 MB of the 130 MB total).

3. **pydantic must be downgraded.** `dbt-databricks 1.13.1` declares `pydantic>=1.10.0,<2.13.0`; `pydantic 2.12.5` requires exactly `pydantic-core==2.41.5`. If client.6.8 ships a newer pair, the job environment must install these two wheels over it. No other baseline package conflicts with the pins.

4. **certifi and click are upgrades.** `dbt-databricks` requires `certifi>=2026.10.23` and `click>=8.2.0,<9`; the pins are `certifi 2026.11.20` and `click 8.5.1`. The reference build recorded runtime bases of 2026.10.19 and 8.2.1, so both must be replaced. Confirm on client.6.8.

5. **glibc compatibility is comfortable.** Every native wheel requires glibc <= 2.28 (`rapidfuzz` is the highest, `manylinux_2_28`); client.6.8 has glibc 2.39. The same wheelhouse also works on the glibc 2.28 serverless image.

6. **Python 3.12 only.** The wheelhouse contains `cp312` and `cp39-abi3` wheels plus pure wheels. Python 3.12.3 is ABI-compatible with all of them; a 3.13 runtime would not be.

7. **Both architectures must stay together.** `dbt-extractor`, `lz4`, `msgpack`, `pydantic-core`, `rapidfuzz`, `thrift` and the experimental parser have distinct `x86_64`/`aarch64` wheels. Keeping them in one `--find-links` directory is intentional and lets one UC volume serve both cluster shapes.

8. **The experimental parser binary is not importable Python.** It is installed by pip into the environment's `bin/` as `dbt-core-experimental-parser`; the smoke test executes `--help`. Do not try to `import` it.

9. **`dbt --version` noise is expected.** The CLI performs an update check against PyPI when network is available; it reports `dbt-core 1.12.8` and a `dbt-spark` update, but the pins are intentional: `1.12.7` is the requested version and `dbt-databricks 1.13.1` caps `dbt-spark<1.11.0`, so `1.10.3` is the highest allowed. On an offline cluster the check is a no-op or a short warning; it does not affect execution.

## 5. Builder Instructions

The build host needs Python 3.12 and network access to `pypi.org` and `github.com`; it does **not** need Linux, Docker, or a compiler. Wheels are selected from package metadata by tag, downloaded, and verified against PyPI's published SHA-256.

```bash
cd dbt-wheelhouse
./build.sh                     # resolve + audit + verify + handoff + package

# individual stages
python3 tools/resolve_wheels.py          # download wheelhouse/ + reports/wheels.json
python3 tools/audit_closure.py --check   # dependency closure, fail on gaps
python3 tools/verify_wheelhouse.py       # 888 integrity checks
python3 tools/gen_handoff.py             # this document
python3 tools/package_dist.py            # dist/ tarball + sidecars
```

`resolve_wheels.py --refresh` re-creates the wheelhouse from the pins. The build is deterministic for the pinned versions because PyPI artifacts are immutable; `reports/wheels.json` records every URL and hash used.

Linux install test (optional, needs Docker):

```bash
test/docker_smoke.sh aarch64
test/docker_smoke.sh x86_64
```

The test uses the official `python:3.12.3-slim` image (glibc 2.36, older than client.6.8), installs the 41 baseline pins from PyPI, then installs the wheelhouse with `--no-index --find-links`, runs `pip check`, `dbt --version`, the parser binary and an import matrix.

## 6. Deferred Deployment Inputs

- UC volume catalog / schema / volume: **to be confirmed** (placeholder `<catalog>/<schema>/<volume>`).
- dbt project folder location: **deferred**.
- SQL warehouse vs cluster for `dbt` execution: **deferred**.
- Service principal and volume permissions: **deferred**.
- Final confirmation that the target image is exactly `client.6.8` / glibc 2.39 / Python 3.12.3: **run `preflight_volume.py` then `probe_runtime.py`**.

## 7. Security Approval Checklist

- [x] No `pip install` or wheel build on Databricks compute.
- [x] Every PyPI wheel's SHA-256 matches the PyPI JSON digest at build time.
- [x] The parser wheel's SHA-256 matches the `assets.json` embedded in the PyPI sdist; the sdist itself was verified against PyPI.
- [x] Wheelhouse contains no sdist (0 `.tar.gz`, 0 `.zip`).
- [x] Every wheel is pure (`any`) or a `cp312` / `cp39-abi3` manylinux wheel for x86_64 / aarch64.
- [x] No wheel requires glibc newer than 2.28; both architectures present.
- [x] Closure audit: 0 missing dependencies, 0 version conflicts, 0 orphaned pins.
- [x] Every zip opens and every dist-info name/version matches the pin (888 checks, 0 failures).
- [x] Linux install + import test: PASS (x86_64 PASS, aarch64 PASS).
- [ ] Volume preflight passed (`preflight_volume.py`) and runtime contract passed (`probe_runtime.py`).
- [ ] Wheelhouse uploaded to UC volume; path and tarball hash recorded in change ticket.
- [ ] Organization malware/scanner policy applied to the uploaded artifacts.

## 8. Verification Evidence

| report | result |
|---|---|
| `reports/verify.md` | 888 checks, 0 failures |
| `reports/closure-audit.md` | 0 missing, 0 conflicts, 0 orphans |
| `reports/docker-smoke-x86_64.log` | PASS on Python 3.12.3, glibc 2.36 |
| `reports/docker-smoke-aarch64.log` | PASS on Python 3.12.3, glibc 2.36 |

The Linux smoke test installs the baseline first, then the wheelhouse with no index, so it also proves that no wheel is missing from the bundle and that the baseline satisfies every active requirement.

## 9. Deploy And Use

Suggested UC layout (replace the placeholder):

```text
/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/
├── wheelhouse/                  # the 45 .whl files + SHA256SUMS
├── requirements.txt             # 38 pins
├── baseline-client-6.8.txt      # 41 runtime packages (not installed)
├── baseline-env6-official.txt   # public env-6 cross-check list
├── manifest.json                # machine-readable inventory + hashes
├── runtime-contract.json        # exact pins + all dependency specifiers
├── requirements-offline.txt     # --no-index/--find-links + 38 pins
├── HANDOFF.md                   # this document
├── preflight_volume.py          # checks the uploaded volume before rollout
└── probe_runtime.py             # checks the installed environment
```

Upload the wheelhouse (the tarball is for archival/hand-off; the directory is what pip reads):

```bash
cd dbt-wheelhouse
VOL=/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312
databricks fs cp -r ./wheelhouse "dbfs:$VOL/wheelhouse"
for f in HANDOFF.md manifest.json requirements.txt requirements-offline.txt \
         baseline-client-6.8.txt baseline-env6-official.txt \
         probe_runtime.py preflight_volume.py runtime-contract.json; do
  databricks fs cp "./$f" "dbfs:$VOL/$f"
done
```

`requirements-offline.txt` is generated in step 6 of `DEPLOY-GUIDE.md`; do not upload the `__VOLUME_ROOT__` template.

The job's run-as principal needs `USE CATALOG`, `USE SCHEMA` and `READ VOLUME` on the volume. Run the preflight **before** configuring the environment:

```bash
python /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/preflight_volume.py --root /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312
```

Then, in the job/task **Environment** pane, use one of these two equivalent forms:

**Option A (recommended).** Add the requirements file that carries the pip options:

```text
/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/requirements-offline.txt
```

**Option B.** Add the pip options and the plain pin file separately:

```text
--no-index --find-links /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/wheelhouse
/Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/requirements.txt
```

Do not use both forms at once; that duplicates the dependency set.

Equivalent local check (do this on a laptop, never on the cluster):

```bash
pip download --no-deps --no-index --find-links /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/wheelhouse -r requirements.txt \
    --only-binary=:all: --platform manylinux_2_28_x86_64 --python-version 3.12 \
    --implementation cp --abi cp312 -d /tmp/check
```

After the environment installs, confirm the installed runtime:

```bash
python /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/probe_runtime.py --contract /Volumes/<catalog>/<schema>/<volume>/dbt/1.13.1/py312/runtime-contract.json
```

`probe_runtime.py` checks the 38 exact pins and all 101 dependency specifiers. Pass `--baseline ... --exact-baseline` only for strict version reporting.


Never run `pip install` against PyPI from the cluster and never run a build backend on Databricks compute; the job environment must consume only this volume.

## 10. Change Control

To bump a pin: edit `requirements/pins.txt`, run `./build.sh`, review the diff of `reports/wheels.json` and this document, and publish a new tarball + hash. Never edit `wheelhouse/` by hand and never delete a wheel from the volume in place; upload a new versioned directory (`dbt/<version>/py312/`) and switch the environment path.

## Appendix A — Full artifact list

| # | package | version | arch | filename | size | SHA-256 |
|---|---|---|---|---|---|---|
| 1 | `agate` | 1.9.1 | any | `agate-1.9.1-py2.py3-none-any.whl` | 95.1 kB | `1cf329510b3dde07c4ad1740b7587c9c679abc3dcd92bb1107eabc10c2e03c50` |
| 2 | `certifi` | 2026.11.20 | any | `certifi-2026.11.20-py3-none-any.whl` | 127.9 kB | `7422df25243767b9877031a2248cb14d09ddac9beee846f4cef3d5c9191d488f` |
| 3 | `click` | 8.5.1 | any | `click-8.5.1-py3-none-any.whl` | 126.2 kB | `8bb5376d2006950386f8c6427613334a2acadc5f559cb80e638d00b4df957e37` |
| 4 | `colorama` | 0.4.6 | any | `colorama-0.4.6-py2.py3-none-any.whl` | 25.3 kB | `4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6` |
| 5 | `daff` | 1.4.2 | any | `daff-1.4.2-py3-none-any.whl` | 144.9 kB | `88981a21d065e4378b5c4bd40b975dbfdea9b7ff540071f3bb5e20cc8b3590b5` |
| 6 | `databricks-sql-connector` | 4.9.0 | any | `databricks_sql_connector-4.9.0-py3-none-any.whl` | 273.2 kB | `3b96fe42a392150ef62e1c5b27c678a1f4c200a061f2cf7a13380b411a457425` |
| 7 | `dbt-adapters` | 1.24.6 | any | `dbt_adapters-1.24.6-py3-none-any.whl` | 177.5 kB | `5cee7c1020e52ea4823f40e9ec4f848f67709ec61c4b11298f4146a3173156b5` |
| 8 | `dbt-common` | 1.38.0 | any | `dbt_common-1.38.0-py3-none-any.whl` | 88.5 kB | `1646e5384a8e317fa63890e60e41ca50dd4c5a89e02ad9a141c184d4b672b696` |
| 9 | `dbt-core` | 1.12.7 | any | `dbt_core-1.12.7-py3-none-any.whl` | 1.1 MB | `9e83a113858310b09bc3af336f1cf1afe2f49c115d86a46f89473ab0e81b9c01` |
| 10 | `dbt-core-experimental-parser` | 2.0.15 | x86_64 | `dbt_core_experimental_parser-2.0.15-py3-none-manylinux_2_28_x86_64.whl` | 56.3 MB | `7a97a11b2c927e69daa7e563f3d60bf2336555c76e7f8fa95c9306ab8a1dae19` |
| 11 | `dbt-core-experimental-parser` | 2.0.15 | aarch64 | `dbt_core_experimental_parser-2.0.15-py3-none-manylinux_2_28_aarch64.whl` | 51.6 MB | `465c2d50b949bcad826b344f3111338c2b3df63e8d510098104a5542ce9afa6f` |
| 12 | `dbt-databricks` | 1.13.1 | any | `dbt_databricks-1.13.1-py3-none-any.whl` | 209.1 kB | `70630eab576771925bd95be8364f2db938392210a7db1d533bdcd41b7d837f24` |
| 13 | `dbt-extractor` | 0.6.0 | x86_64 | `dbt_extractor-0.6.0-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl` | 442.7 kB | `aecfa43f7e6f139e76d47e4e1d7b189655ae19a8cf697686230bacb89a94ae74` |
| 14 | `dbt-extractor` | 0.6.0 | aarch64 | `dbt_extractor-0.6.0-cp39-abi3-manylinux_2_17_aarch64.manylinux2014_aarch64.whl` | 435.1 kB | `af451633390ac19669d3bde6c79822e657d32f5d903b3388bb00d56333fd52d5` |
| 15 | `dbt-protos` | 1.0.615 | any | `dbt_protos-1.0.615-py3-none-any.whl` | 303.0 kB | `86a2237841b2b4b1f282d0dec6919ae6540544318cfd2d63239c961d49d0f195` |
| 16 | `dbt-spark` | 1.10.3 | any | `dbt_spark-1.10.3-py3-none-any.whl` | 51.5 kB | `1906f4cb507c931c4988ea6074603769da7466788b53483546e3abf6eabbf04d` |
| 17 | `deepdiff` | 8.6.2 | any | `deepdiff-8.6.2-py3-none-any.whl` | 92.0 kB | `4d22034a866c3928303a9332c279362f714192d9305bac17c498720d095fd1b4` |
| 18 | `et-xmlfile` | 2.0.0 | any | `et_xmlfile-2.0.0-py3-none-any.whl` | 18.1 kB | `7a91720bc756843502c3b7504c77b8fe44217c85c537d85037f0f536151b2caa` |
| 19 | `leather` | 0.4.1 | any | `leather-0.4.1-py3-none-any.whl` | 30.3 kB | `ec61cba1ca3ccb96ed90e38b116fc58757d97d352171006b3288c47ce3fbd183` |
| 20 | `lz4` | 4.4.5 | x86_64 | `lz4-4.4.5-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl` | 1.4 MB | `24092635f47538b392c4eaeff14c7270d2c8e806bf4be2a6446a378591c5e69e` |
| 21 | `lz4` | 4.4.5 | aarch64 | `lz4-4.4.5-cp312-cp312-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl` | 1.3 MB | `2c3ea562c3af274264444819ae9b14dbbf1ab070aff214a05e97db6896c7597e` |
| 22 | `mashumaro` | 3.17 | any | `mashumaro-3.17-py3-none-any.whl` | 94.2 kB | `3964e2c804f62de9e4c58fb985de71dcd716f9507cc18374b1bd5c4f1a1b879b` |
| 23 | `metricflow` | 0.214.0 | any | `metricflow-0.214.0-py3-none-any.whl` | 1.0 MB | `d5d33ef49a0d0d7dbc8ad9529bad7105849e2579168b77d9a73e641bd7a26833` |
| 24 | `more-itertools` | 10.8.0 | any | `more_itertools-10.8.0-py3-none-any.whl` | 69.7 kB | `52d4362373dcf7c52546bc4af9a86ee7c4579df9a8dc268be0a2f949d376cc9b` |
| 25 | `msgpack` | 1.2.4 | x86_64 | `msgpack-1.2.4-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl` | 475.7 kB | `c4d5bbdbea8f5669b3a734d6c226772804fb120848f99cbe63a0ddee63b049c9` |
| 26 | `msgpack` | 1.2.4 | aarch64 | `msgpack-1.2.4-cp312-cp312-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl` | 461.1 kB | `9ca1e78106675f2aed07dc37b842ce19be70010ab22c5c5c04688f0840d48539` |
| 27 | `networkx` | 3.7 | any | `networkx-3.7-py3-none-any.whl` | 2.1 MB | `e3fd2c13a7814cee3746340d8d7f8598a67f16a58bf47fb7f8793fab6efca1b0` |
| 28 | `openpyxl` | 3.1.5 | any | `openpyxl-3.1.5-py2.py3-none-any.whl` | 250.9 kB | `5282c12b107bffeef825f4617dc029afaf41d0ea60823bbb665ef3079dc79de2` |
| 29 | `orderly-set` | 5.5.0 | any | `orderly_set-5.5.0-py3-none-any.whl` | 13.1 kB | `46f0b801948e98f427b412fcabb831677194c05c3b699b80de260374baa0b1e7` |
| 30 | `parsedatetime` | 2.6 | any | `parsedatetime-2.6-py3-none-any.whl` | 42.5 kB | `cb96edd7016872f58479e35879294258c71437195760746faffedb692aef000b` |
| 31 | `pybreaker` | 1.4.1 | any | `pybreaker-1.4.1-py3-none-any.whl` | 12.9 kB | `b4dab4a05195b7f2a64a6c1a6c4ba7a96534ef56ea7210e6bcb59f28897160e0` |
| 32 | `pydantic` | 2.12.5 | any | `pydantic-2.12.5-py3-none-any.whl` | 463.6 kB | `e561593fccf61e8a20fc46dfc2dfe075b8be7d0188df33f221ad1f0139180f9d` |
| 33 | `pydantic-core` | 2.41.5 | x86_64 | `pydantic_core-2.41.5-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl` | 2.1 MB | `eceb81a8d74f9267ef4081e246ffd6d129da5d87e37a77c9bde550cb04870c1c` |
| 34 | `pydantic-core` | 2.41.5 | aarch64 | `pydantic_core-2.41.5-cp312-cp312-manylinux_2_17_aarch64.manylinux2014_aarch64.whl` | 1.9 MB | `e96cea19e34778f8d59fe40775a7a574d95816eb150850a85a7a4c8f4b94ac69` |
| 35 | `python-slugify` | 9.2.1 | any | `python_slugify-9.2.1-py3-none-any.whl` | 17.6 kB | `e8632a79ae1acda22ce0fc0d57e996dcd996fcb8fab6e4bfdf94c60ad7bfa0d8` |
| 36 | `pytimeparse` | 1.1.10 | any | `pytimeparse-1.1.10-py3-none-any.whl` | 10.7 kB | `a9f9117a02eaa32efd268e70af29bc3ec1e84f473d3edef6d9809b36793b1c5d` |
| 37 | `rapidfuzz` | 3.14.7 | x86_64 | `rapidfuzz-3.14.7-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl` | 3.2 MB | `0dab0fd94a80613a9f3f5425e1f3dd4e0227c95deba776d64c1d4a7ac749bd45` |
| 38 | `rapidfuzz` | 3.14.7 | aarch64 | `rapidfuzz-3.14.7-cp312-cp312-manylinux_2_26_aarch64.manylinux_2_28_aarch64.whl` | 1.4 MB | `79ce2d95c03af7b7eb188451d24d63ec808c667813ee02c1ae51fba1e17a05b9` |
| 39 | `snowplow-tracker` | 1.1.0 | any | `snowplow_tracker-1.1.0-py3-none-any.whl` | 44.1 kB | `24ea32ddac9cca547421bf9ab162f5f33c00711c6ef118ad5f78093cee962224` |
| 40 | `sqlglot` | 30.40.0 | any | `sqlglot-30.40.0-py3-none-any.whl` | 878.4 kB | `508b8a662e360206b1c5559fba2576f081603a54248db888b623f4d8f89b5617` |
| 41 | `sqlparams` | 6.2.0 | any | `sqlparams-6.2.0-py3-none-any.whl` | 17.6 kB | `63b32ed9051bdc52e7e8b38bc4f78aed51796cdd9135e730f4c6a7db1048dedf` |
| 42 | `tabulate` | 0.10.0 | any | `tabulate-0.10.0-py3-none-any.whl` | 39.8 kB | `f0b0622e567335c8fabaaa659f1b33bcb6ddfe2e496071b743aa113f8774f2d3` |
| 43 | `text-unidecode` | 1.3 | any | `text_unidecode-1.3-py2.py3-none-any.whl` | 78.2 kB | `1311f10e8b895935241623731c2ba64f4c455287888b18189350b67134a822e8` |
| 44 | `thrift` | 0.25.0 | x86_64 | `thrift-0.25.0-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` | 560.4 kB | `436b8d1ad069a90b18ca1d745f2a2fc9b70329317ba77eb67ff28e82de186930` |
| 45 | `thrift` | 0.25.0 | aarch64 | `thrift-0.25.0-cp312-cp312-manylinux2014_aarch64.manylinux_2_17_aarch64.whl` | 549.9 kB | `4ba6f27475c453df37cdf5f57b5937cf175d166d2a10dc5273d2a47d22c4329d` |

## Appendix B — Overrides at a glance

| package | pin | reference runtime base | why |
|---|---|---|---|
| `certifi` | 2026.11.20 | 2026.10.19 | Pinned upgrade; replaces the runtime certifi. Reference build recorded base 2026.10.19. |
| `click` | 8.5.1 | 8.2.1 | Pinned upgrade; replaces the runtime click. Reference build recorded base 8.2.1. |
| `pydantic` | 2.12.5 | 2.13.3 | Downgrade required by dbt-databricks (pydantic<2.13). Reference build recorded runtime base 2.13.3. |
| `pydantic-core` | 2.41.5 | 2.46.3 | pydantic 2.12.5 requires exactly 2.41.5; replaces runtime core 2.46.3. |

## Appendix C — Source provenance

| package | source |
|---|---|
| 37 PyPI packages | `https://pypi.org/pypi/<name>/<version>/json`, wheel downloaded from `files.pythonhosted.org`, SHA-256 checked |
| `dbt-core-experimental-parser` | PyPI sdist (SHA-256 checked) → embedded `assets.json` → `https://github.com/dbt-labs/dbt/releases/download/v2.0.15/`, SHA-256 checked |

---

Bundle id: `dbt-databricks-1.13.1-cp312-manylinux_2_28`. Machine-readable inventory: `reports/wheels.json`.

