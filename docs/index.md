# ovos-busmon documentation
<!-- agent-hint
covers: entry point of the documentation and the reading order of the pages
source: static/index.html, ovos_busmon/service.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

`ovos-busmon` shows what an OpenVoiceOS device does, one bus message at a time, in a web page.

![The message log: a status line, category chips, filter fields and rows for one voice interaction](img/flat-stream.png)

## Quickstart without an install

1. On the computer that runs the messagebus, open
   [openvoiceos.github.io/ovos-busmon](https://openvoiceos.github.io/ovos-busmon/).
2. Look at the badge next to the title. `WS → ws://localhost:8181/core` shows that the page
   is connected.
3. Speak to your assistant. The messages show in the log.

The service gives more: a chat panel, an HTTP API and a capture that stays after a page
reload. See the [README](../README.md) for the install.

## Pages

| Page | What you get there |
|---|---|
| [Tutorials](tutorials.md) | Connect, find one interaction, send a message, save a capture |
| [Usage](usage.md) | Each part of the web page |
| [Configuration](configuration.md) | Environment variables, authentication, bus connection, Docker |
| [HTTP API](http-api.md) | Endpoints, request bodies and the message record |
| [Troubleshooting](troubleshooting.md) | Symptoms, causes and fixes |
