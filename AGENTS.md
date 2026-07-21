# AGENTS.md

## Cursor Cloud specific instructions

This repo is a **Python 3 / Streamlit** construction quantity-takeoff ("metraj") web app.
The whole product is the single root `app.py`. The `mobile/` folder is an optional
Capacitor iOS/Android WebView shell that only loads the hosted site; it is **not** needed
to run or test the core product.

### Services

| Service | Required | How to run |
|---------|----------|------------|
| Streamlit app (`app.py`) | Yes | `.venv/bin/streamlit run app.py --server.enableCORS false --server.enableXsrfProtection false` (serves on `0.0.0.0:8501`) |
| Supabase (external SaaS) | No | Used for email login + credit persistence. The app gracefully falls back to an in-session local user (1 credit) when unreachable, so core DXF analysis works without it. |
| `mobile/` Capacitor shell | No | Distribution wrapper only; needs Node + Android Studio/Xcode. Not part of the core dev loop. |

### Non-obvious setup / run caveats

- **Dependencies live in a virtualenv at `.venv`** (Ubuntu is PEP 668 externally-managed, so
  installing into the system interpreter fails). Always invoke tools via `.venv/bin/...`.
  The update script creates/refreshes `.venv` from `requirements.txt`.
- **`.streamlit/secrets.toml` is required for the app to start** — `app.py` calls `st.stop()`
  if `st.secrets["supabase"]["url"]/["key"]` are missing. It is gitignored, so it is NOT in the
  repo. A committed root `secrets.toml` holds the values; recreate the startup file with
  `cp secrets.toml .streamlit/secrets.toml` if it is ever missing.
- **First `streamlit run` prompts for an onboarding email on the TTY** and blocks startup.
  Press Enter (send an empty line) to skip, or pre-create `~/.streamlit/credentials.toml`
  with an empty `[general]` `email = ""`.
- **No automated tests or linter are configured** (no `pyproject.toml`, ruff, flake8, or
  `test_*.py`). Use `.venv/bin/python -m py_compile app.py` as a basic syntax/sanity check.

### Hello-world / smoke test

Log in with any valid-looking email (e.g. `tester@example.com`), upload a DXF whose walls are
on a layer named `DUVAR` in the sidebar uploader, then click **📥 Analizi Başlat (1 Bilet)**.
The app renders a DXF preview and computes wall length + area. A quick sample DXF can be made
with `ezdxf` (add `LINE`s on layer `DUVAR`).
