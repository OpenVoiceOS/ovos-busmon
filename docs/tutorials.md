# Tutorials
<!-- agent-hint
covers: step-by-step tasks in the web page, for a first-time user
source: static/index.html, ovos_busmon/service.py
generated: no
verify: python3 docs/check_examples.py
see: usage.md, troubleshooting.md
-->

This page shows the main tasks, one after the other. The [Usage](usage.md) page describes
each control.

The web page has two connection modes. In **direct mode**, the browser connects to the
messagebus. In **service mode**, the page comes from the `ovos-busmon` service, and the
service connects to the bus.

## 1. Connect the page to a bus

1. Open the monitor page. Use
   [the online copy](https://openvoiceos.github.io/ovos-busmon/) or `static/index.html` from
   a clone of the repository.
2. Open **Direct WebSocket connection settings**.
3. Set **Host**, **Port** and **Path**. The values at the start are `localhost`, `8181` and
   `/core`.
4. Click **Connect**.

The address of the page can hold the same three values:

```
https://openvoiceos.github.io/ovos-busmon/?host=localhost&port=8181&path=/core
```

A value in the address has priority over the field in the panel.

The OVOS messagebus listens on `127.0.0.1` by default. From a different computer, forward
the port first, and keep `localhost` as the host:

```bash
ssh -L 8181:localhost:8181 <user>@<device>
```

A browser can block a `ws://` connection from an `https://` page. In that case, open
`static/index.html` from a clone of the repository.

## 2. Use the service

1. Install and start the service ([README](../README.md#install)).
2. Open `http://127.0.0.1:8005`.
3. Look at the badge next to the title. It shows `SSE (service)`.

The page loads the messages that the service holds, then shows each message that arrives.

## 3. Find one interaction

1. Speak to your assistant.
2. Read the status line above the toolbar. It shows states such as **Heard**,
   **Speaking** or **Didn't understand**.
3. Click the **speech** chip. The log shows the speech messages only.
4. Click **Clear**.
5. Click the session id in one row. The log shows that session only.
6. Click **Group by session**. Messages with the same `context.ident` or
   `context.utterance_id` go into one group. A message without these values goes into the
   group of its session.
7. Click a row. It opens a set of buttons.
8. Click **message.data**, **message.context** or **session** to read the JSON.

While a row is open, incoming messages do not move the log. Close the row to continue.

## 4. Send a message

This action changes what your device does.

1. Open **Inject a message onto the bus**.
2. Select `speak` in the **Preset** list. The type and the data fields fill.
3. Change the `utterance` text.
4. Click **Send message**.

The text `✓ sent` shows next to the button, and the message shows in the log.

To send a captured message again, open its row and click **Resend**. To change it first,
click **Edit & send**.

## 5. Chat with the assistant

The chat panel works in service mode only.

1. Click **Chat**.
2. Type a sentence, for example `what time is it`.
3. Click **Send**.
4. Click **trace** below your sentence to see the bus messages of that turn.

The reply of the assistant shows in the panel. To chat as a different device, set
`site_id` or `lang` in the **Session** panel first.

## 6. Save a capture

Open the **Tools** menu and select one item:

- **Export JSONL** writes one message on each line.
- **Export JSON** writes one JSON array.
- **Save offline copy** writes the page and its messages into one HTML file. That file shows
  the capture and does not connect to a bus.

---
[Home](index.md) · [Next →](usage.md)
