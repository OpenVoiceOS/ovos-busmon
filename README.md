# ovos-busmon
<!-- agent-hint
covers: what ovos-busmon is, how to install and start it, and the list of documentation pages
source: pyproject.toml, ovos_busmon/service.py, static/index.html, .github/workflows/pages.yml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

`ovos-busmon` is a web monitor for the [OpenVoiceOS](https://openvoiceos.org) messagebus.
It shows the bus messages as a log in a browser. You can filter the log, trace a session,
send a message and save a capture.

The monitor page is also online at
[openvoiceos.github.io/ovos-busmon](https://openvoiceos.github.io/ovos-busmon/). That copy
needs no install. It connects from your browser to `ws://localhost:8181/core`.

![The message log with category chips, filter fields and one row for each bus message](docs/img/flat-stream.png)

## Install

The web page files are in `static/`, outside the Python package. Install from a clone in
editable mode, so that the service can find them.

```bash
git clone https://github.com/OpenVoiceOS/ovos-busmon
cd ovos-busmon
uv venv
. .venv/bin/activate
uv pip install --prerelease=allow -e .
```

The `--prerelease=allow` option is necessary because `ovos-bus-client` 2.x has only
prereleases.

The PyPI package, `uv pip install --prerelease=allow ovos-busmon`, does not hold the web
page. Its service answers the `/api/` endpoints and returns 404 on `/`
([issue 65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)).

## Start the service

```bash
ovos-busmon
```

Open `http://127.0.0.1:8005` in a browser. The command takes no options. Environment
variables set the address, the port, the bus and the authentication
([Configuration](docs/configuration.md)).

The service needs a running messagebus. While the bus refuses the connection, the service
waits and does not answer HTTP requests. After a restart of the messagebus, restart the
service.

## Security

`ovos-busmon` can send any message onto the bus. Do not expose it to the public internet.

Authentication is off when `BUSMON_TOKEN`, `BUSMON_USERNAME` and `BUSMON_PASSWORD` are all
empty. Set `BUSMON_TOKEN`, or set `BUSMON_USERNAME` and `BUSMON_PASSWORD` together. The
`ovos-busmon` command does not start on a non-loopback address without authentication.

## Documentation

| Page | What you get there |
|---|---|
| [Tutorials](docs/tutorials.md) | Connect, find one interaction, send a message, save a capture |
| [Usage](docs/usage.md) | Each part of the web page |
| [Configuration](docs/configuration.md) | Environment variables, authentication, bus connection, Docker |
| [HTTP API](docs/http-api.md) | Endpoints, request bodies and the message record |
| [Troubleshooting](docs/troubleshooting.md) | Symptoms, causes and fixes |
| [OVOS technical manual: Watching the Bus](https://openvoiceos.github.io/beta-technical-manual/troubleshooting-bus/) | How to use the monitor to debug an OVOS device |

## License

MIT. See [LICENSE](LICENSE).

## Credits

Developed by [TigreGotico](https://tigregotico.pt) for [OpenVoiceOS](https://openvoiceos.org).

Funded by [NGI0 Commons Fund](https://nlnet.nl/project/OpenVoiceOS) / [NLnet](https://nlnet.nl)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429),
through the European Commission's [Next Generation Internet](https://ngi.eu) programme.
