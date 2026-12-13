# Python compatibility

Use Python 3.12 for the [local setup](QUICKSTART.md). With the [pinned dependencies](requirements.txt), all 93 tests passed on Python 3.12.16. Other versions need separate validation.

| Environment | Version | Evidence |
| --- | --- | --- |
| Local test run | 3.12.16 | 93 tests passed with 50% statement coverage in `src` |
| GitHub Actions | 3.10 | [CI configuration](.github/workflows/ci.yml) |
| Legacy runtime file | 3.10.14 | [runtime.txt](runtime.txt) |

The hosted app's Python version is configured in the deployment settings. Check the build logs to confirm which interpreter ran.

## Checking another version

Create a fresh virtual environment with the interpreter you want to test. Activate it and run the following commands from the project root.

```bash
python --version
python -m pip install -r requirements.txt
python -m pip check
python -m pytest tests --cov=src
```

The automated suite uses mocks. For a live check, run `python -m streamlit run app.py` with credentials configured and compare the two paths in [Sample runs](samples/README.md).

[Deployment guide](DEPLOYMENT.md) · [Project overview](README.md)
