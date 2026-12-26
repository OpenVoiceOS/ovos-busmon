# Configuration
<!-- agent-hint
covers: environment variables, the .env file, the bus connection, authentication and Docker
source: ovos_busmon/service.py, Dockerfile, docker-compose.yaml
generated: no
verify: python3 docs/check_examples.py
see: http-api.md, troubleshooting.md
-->

This page lists what you can set on the `ovos-busmon` service. The service reads no
command-line options.

## Environment variables

| Variable | Default | Effect |
|---|---|---|
| `OVOS_BUS_HOST` | `localhost` | Host of the OVOS messagebus |
| `OVOS_BUS_PORT` | `8181` | Port of the OVOS messagebus |
| `BUSMON_HOST` | `127.0.0.1` | Address on which the service listens |
| `BUSMON_PORT` | `8005` | Port on which the service listens |
| `BUSMON_TOKEN` | (empty) | Shared secret for the `/api/` endpoints |
| `BUSMON_USERNAME` | (empty) | User name for HTTP Basic authentication |
| `BUSMON_PASSWORD` | (empty) | Password for HTTP Basic authentication |
| `BUFFER_SIZE` | `2000` | Number of messages that the service keeps |

The service also reads a `.env` file. The search starts in the directory of the
`ovos_busmon` package and goes up through its parent directories. It does not start in the
current directory. With the editable install, use the `.env` file at the root of the clone.
A variable of the environment has priority over the file.

The `.env` file in the repository sets `USERNAME` and `PASSWORD`. The service does not read
these two names, and they do not turn authentication on.

## Bus connection

The service connects to the messagebus with `ovos-bus-client`.

- The host and the port come from `OVOS_BUS_HOST` and `OVOS_BUS_PORT`. The service does not
  use `websocket.host` or `websocket.port` from `mycroft.conf`.
- The path and TLS come from `websocket.route` and `websocket.ssl` in `mycroft.conf`. The
  defaults are `/core` and `false`.

While the bus refuses the connection, the service tries again every 5 seconds and does not
answer HTTP requests. After a restart of the messagebus, restart the service.

## Authentication

With no variable set, each endpoint is open. Set one of these:

- `BUSMON_TOKEN`. A client sends it as `?token=` in the address, or as
  `Authorization: Bearer <token>`.
- `BUSMON_USERNAME` and `BUSMON_PASSWORD`. A client sends them with HTTP Basic
  authentication.

The web page sends a token. It has no fields for a user name and a password, so use
`BUSMON_TOKEN` for the web page. Open the page one time with the token in the address:

```
http://127.0.0.1:8005/?token=<token>
```

The page keeps the token in the local storage of the browser.

The web page files need no authentication. The `/api/` endpoints need it.

## Network exposure

The `ovos-busmon` command treats `127.0.0.1`, `localhost` and `::1` as loopback. For each
other value of `BUSMON_HOST`, it needs authentication. Without it, the command prints this
text and exits with status 2:

```
ERROR: refusing to bind non-loopback host '0.0.0.0' without authentication. Set BUSMON_TOKEN (recommended) or BUSMON_USERNAME/BUSMON_PASSWORD, or bind a loopback address.
```

The service has no TLS. A token in the address can stay in the history of the browser and in
the logs of a proxy. Do not expose the service to the public internet.

## Docker

The repository has a `Dockerfile` and a `docker-compose.yaml`.

```bash
docker compose up --build
```

Know these facts before you use them:

- The image serves the HTTP API and not the web page. The package in the image does not
  hold the page files ([issue 65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)).
- The image sets `BUSMON_HOST` to `0.0.0.0`. A container with no authentication variable
  stops at the start.
- The compose file sets the user name `ovos` and the password `ovos`. Change them.
- The compose file publishes the port on `127.0.0.1:8005` only.
- The compose file sets `OVOS_BUS_HOST` to `host.docker.internal`, the gateway address of
  the host. A messagebus that listens on `127.0.0.1` only does not accept that connection
  on Linux. The service then answers no HTTP request.

---
[← Usage](usage.md) · [Home](index.md) · [Next →](http-api.md)
