# Troubleshooting
<!-- agent-hint
covers: symptoms, causes and fixes for the service and the web page
source: ovos_busmon/service.py, static/index.html, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, usage.md
-->

Find your symptom in a heading. Each entry gives the cause and the fix.

## The service returns 404 on the start page

**Cause.** The install is not editable. The package does not hold the files of `static/`
([issue 65](https://github.com/OpenVoiceOS/ovos-busmon/issues/65)).

**Fix.** Install from a clone with `-e` ([README](../README.md#install)).

## The service runs but the browser gets no connection

**Cause.** The messagebus refuses the connection. The service waits for the bus before it
listens for HTTP requests.

**Fix.** Start the messagebus. Check `OVOS_BUS_HOST` and `OVOS_BUS_PORT`.

## A red banner says that the assistant bus is not reachable

**Cause.** The service lost its bus connection, or the bus rejected the first connection. A
wrong `websocket.route` can cause a rejection. In both cases the service does not connect
again, although the banner says that it retries.

**Fix.** Correct the setting and restart `ovos-busmon`.

## The service does not start on a LAN address

**Cause.** `BUSMON_HOST` is not a loopback address, and no authentication is set.

**Fix.** Set `BUSMON_TOKEN`, or bind `127.0.0.1`.

## Authentication failed

**Symptom.** An `/api/` request returns 401, or the badge shows `Auth failed — check token`.

**Cause.** The token is wrong or absent. With `BUSMON_USERNAME` and `BUSMON_PASSWORD` only,
the web page sends no token.

**Fix.** Set `BUSMON_TOKEN`. Open the page with `?token=<token>` in the address. That value
replaces the token that the browser keeps.

## The badge shows an SSE error

**Cause.** The page lost its connection to the service.

**Fix.** Check that `ovos-busmon` runs. The browser connects again on its own.

## Direct mode cannot connect

**Symptom.** The badge shows `WS error` or `WS closed — reconnecting in 3s…`.

**Cause and fix.** Check each item:

1. The messagebus runs.
2. The messagebus listens on an address that the browser can reach. The default is
   `127.0.0.1`. For a different computer, forward the port
   ([Tutorials](tutorials.md#1-connect-the-page-to-a-bus)).
3. The **Host**, **Port** and **Path** fields are correct. A `?host=`, `?port=` or `?path=`
   value in the address has priority over the field.
4. The page does not come from an `https://` address. A browser can block a `ws://`
   connection from such a page. Open `static/index.html` from a clone.

## A saved offline copy gets no messages

**Cause.** This is the function of the copy. It shows the capture that you saved and never
connects to a bus.

**Fix.** For live messages, open `static/index.html` or the online copy.

## A message is missing from the log

Check each item:

1. **Pause** is off.
2. The **all** chip is active and the filter fields are empty. **Clear** does both.
3. The type field takes the full type. `speak` does not match `ovos.utterance.speak`. Use
   `*speak`.
4. The type is not muted. Click **Show noise**.
5. No row is open. An open row holds the log still.
6. In service mode, a marked legacy copy does not show
   ([Usage](usage.md#what-service-mode-changes)).

## The chat gets no reply

**Cause.** No `speak` or `ovos.utterance.speak` with the session id of the chat arrived in
30 seconds. A skill that uses a screen or media can give no spoken reply. An utterance that
no intent matches (`ovos.intent.unmatched`) can also give no spoken reply.

**Fix.** Click **trace** below the turn, or filter the log by the session id. The panel shows
the session id below the text field.

## A send fails

| Text | Cause |
|---|---|
| `✗ message type is required` | The type field is empty |
| `✗ invalid data JSON` | The data field is not valid JSON |
| `✗ invalid context JSON` | The context field is not valid JSON |
| `✗ WebSocket not connected` | Direct mode has no open connection |
| `✗ Bus unavailable: messagebus not connected` | The service has no bus connection |

---
[← HTTP API](http-api.md) · [Home](index.md)
