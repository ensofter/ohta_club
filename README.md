# Охта Клуб

Eight-section pixel-art landing page with a test-only signup form. HTML/CSS/vanilla JavaScript/JSON, Flask and SQLite.

- `templates/`, `static/`, `content/`: page, assets and confirmed club content.
- `app.py`, `storage.py`: validated SQLite submissions, duplicate protection and no outbound notifications.
- `preview.py`: temporary loopback-only preview with a disposable database.
- `tests/test_app.py`, `tests/test_storage.py`: application and persistence checks.

Use fictitious test data only. This is not a live booking service; photos, prices and unconfirmed details are explicitly marked as unknown.

## Local development

Python3.12 in an isolated environment; pinned dependencies in `requirements.txt`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.txt
.venv/bin/python -B -m unittest tests.test_app tests.test_storage -v
.venv/bin/python -B preview.py
```

Open `http://127.0.0.1:8765/`. Stop with Ctrl-C; temporary test submissions are discarded. Do not expose this development server publicly.

Operational evidence, runtime snapshots, databases and credentials are not part of the reviewed Git export. System deployment is managed separately; pushing sources does not deploy or start the site.
