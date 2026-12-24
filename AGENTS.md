# ovos-PHAL

The host service of the OVOS Platform/Hardware Abstraction Layer. It loads PHAL plugins from two plugin manager groups, `opm.phal` and `opm.phal.admin`. The package is not a plugin itself.

## Map

| Path | Content |
|---|---|
| `ovos_PHAL/service.py` | `PHAL`: configuration, user plugin load rules, status, installer |
| `ovos_PHAL/admin.py` | `AdminPHAL`: admin plugin load rules, `main` of `ovos_PHAL_admin` |
| `ovos_PHAL/__main__.py` | `main` of `ovos_PHAL` |
| `ovos_PHAL/detection.py` | Deprecated I2C probes |
| `ovos_PHAL/version.py` | Version block, written by the release workflows |
| `pyproject.toml` | Dependencies, plugin extras, console scripts |
| `test/unittests/test_service.py` | Load rules of `PHAL`, with `FakeBus` and mock plugins |
| `docs/` | User and API pages, start at `docs/index.md` |
| `Dockerfile` | Image recipe |

## Setup and test

The tests are those of `.github/workflows/build-tests.yml`. It installs the package with the `test` extra and runs pytest on `test`.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test -v
```

`.github/workflows/coverage.yml` runs the same tests with coverage of `ovos_PHAL`.

`.github/workflows/lint.yml` runs ruff and actionlint. The ruff result is a report, and it does not fail the job. An actionlint finding in a file of `.github/workflows` fails the job.

```bash
ruff check
```

Check the pages against the source:

```bash
python3 docs/check_examples.py
```

## Rules

- `test_service.py` requires these `PHAL.load_plugins` results. A plugin with a block in `PHAL.admin` or with `"enabled": false` does not load. A plugin that its validator rejects does not load.

Keep the pages and the source in step:

- Change the plugin extras in `pyproject.toml` and the table in `docs/plugins.md` together. `docs/check_examples.py` compares them.
- The same script compares the constructor arguments, service names, status queries and configuration keys.
- Do not edit `ovos_PHAL/version.py`. `.github/workflows/release_workflow.yml` increments the version and publishes an alpha after a merge to `dev`. A merge that changes only documentation publishes no alpha. A merged pull request of `allcontributors[bot]` or `pre-commit-ci[bot]` publishes no alpha.
- Open a pull request against `dev`.
