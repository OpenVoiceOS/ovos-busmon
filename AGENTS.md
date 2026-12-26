# AGENTS.md

`ovos-busmon` is a web monitor for the OpenVoiceOS messagebus: one static web page, and a
FastAPI service that connects the page to the bus.

## Map

| Path | Content |
|---|---|
| `ovos_busmon/service.py` | Service, bus connection, authentication, `/api/` endpoints, console script `ovos-busmon` |
| `ovos_busmon/buffer.py` | `CapturedMessage` record and the ring buffer |
| `ovos_busmon/filters.py` | Glob filter on message types, used by its tests only |
| `ovos_busmon/version.py` | Version, written by the release workflows |
| `static/index.html` | The full web page: transports, filters, inject, session, chat, export |
| `tests/` | API, buffer, filter and bus client tests, with no real bus |
| `docs/` | User documentation. `docs/check_examples.py` compares its tables with the source |
| `Dockerfile`, `docker-compose.yaml` | Container build |
| `busmon.py` | Single-file monitor outside the package |

`static/` is outside the package, so only an editable install serves the web page.
The page links `docs/tutorials.md` on the `dev` branch. Keep that file name.

## Commands

Set up:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[dev]'
```

Tests, as `.github/workflows/build-tests.yml` runs them (`tests` path, `dev` extra):

```bash
.venv/bin/python -m pytest tests -v
```

Lint, as `.github/workflows/lint.yml` runs it:

```bash
ruff check . --exclude _gh_automations
```

Docs check:

```bash
python3 docs/check_examples.py
```

## Rules that the tests enforce

- Authentication is off when no token, user name or password is set (`test_auth_off_by_default`).
- A non-loopback bind without authentication exits with status 2 (`test_require_auth_or_exit`).
- A send on a disconnected bus returns 503 and emits nothing (`test_send_503_when_bus_not_connected`).
- A frame with no session stays without a session (`test_capture_session_no_fabrication_for_sessionless_frame`).
- A full client queue drops its oldest item and keeps the client (`test_slow_sse_consumer_is_not_dropped`).
- A session that a chat request declares is sent as declared (`test_chat_honors_client_declared_session`).
- The service prefers `AsyncMessageBusClient` and falls back to the threaded client (`tests/test_bus_compat.py`).

## Workflows

`release_workflow.yml` publishes an alpha after each merge into `dev`. Do not edit
`version.py` by hand. `pages.yml` publishes `static/` to GitHub Pages when a push to `dev`
changes it.
