# Usage
<!-- agent-hint
covers: reference for each part of the web page, its limits and its two connection modes
source: static/index.html, ovos_busmon/service.py, ovos_busmon/buffer.py
generated: no
verify: python3 docs/check_examples.py
see: tutorials.md, http-api.md
-->

This page describes each part of the web page. Read it to find what a control does.

## Connection modes

At load, the page asks its own address for `api/status`. An answer selects service mode.
No service selects direct mode. A 401 answer shows an authentication error.

| Badge | Meaning |
|---|---|
| `SSE (service)` | Service mode, connected to the service |
| `SSE error — reconnecting…` | Service mode, the page lost the service |
| `Auth failed — check token` | The service refused the token |
| `WS → <url>` | Direct mode, connected to the bus |
| `WS error` | Direct mode, the WebSocket failed |
| `WS closed — reconnecting in 3s…` | Direct mode, the connection closed |
| `Offline snapshot · <n> messages` | A saved offline copy |

In service mode, a red banner shows when the service has no connection to the messagebus.

## Status line

The line above the toolbar shows the latest step of the assistant. It looks back over the
latest 40 messages for one that belongs to a category.

| State | Category of that message |
|---|---|
| **Waiting for the bus…** | The page holds no message |
| **Heard** | heard |
| **Thinking** | intents |
| **Working** | skills |
| **Speaking** | speech |
| **Didn't understand** | errors |
| **Live** | None of the categories |

The state **Didn't understand** shows for each message of the errors category, not only for
an intent failure.

## The log

Each row is one message: time, type, one detail, session id, source and destination. The
color of the left edge shows the category.

![Desktop: the log](img/flat-stream.png)

![Mobile: the log](img/flat-stream-mobile.png)

Rows that follow each other become one row with a **×N** count. This occurs only when type,
session, source, destination and data are all equal. The `context` is not compared. The row
shows the latest message of the run.

### An open row

Click a row, or focus it and press `Enter` or `Space`. The row opens these controls:

- **Copy JSON** copies the message record to the clipboard. The button does nothing when the
  browser gives the page no clipboard access.
- **Resend** sends the message onto the bus again, with its data, context and session.
- **Edit & send** loads the message into the inject panel.
- **Load session** loads the session of the message into the Session editor. A message with
  no session has no such button.
- **message.data**, **message.context** and **session** show each part as JSON.

While a row is open, incoming messages do not redraw the log. The status bar says
`collapse the open message to resume the live view`.

![Desktop: an open row](img/message-detail.png)

![Mobile: an open row](img/message-detail-mobile.png)

## Categories

Each message type goes into one category. The page tests the categories from the top of
this table. The first match wins. The match ignores letter case.

| Chip | The message type |
|---|---|
| errors | contains `error`, `failure` or `exception` |
| heard | is `recognizer_loop:utterance` |
| speech | contains `speak`, `audio` or `tts` |
| intents | contains `intent`, `padatious`, `adapt` or `common_query`, or starts with `ovos.pipeline` |
| skills | starts with `skill`, or contains `.activate`, `mycroft.skill` or `handler` |

The chip **all** shows each category, and the messages that match none. Each chip shows the
count of its messages in the page buffer, muted messages included.

The topic `ovos.utterance.handle` is not in the heard category. The topic
`ovos.intent.unmatched` is in the intents category, not in the errors category.

![Desktop: the speech chip filters the log](img/filter-speak.png)

![Mobile: the speech chip filters the log](img/filter-speak-mobile.png)

## Muted messages

Some message types arrive very often. The log hides the types that match these patterns:

- `ovos.phal.sensor`
- `ovos.phal.sensor.*`
- `*.sync`
- `enclosure.mouth.*`
- `enclosure.eyes.*`
- `ovos.phal.nm.*`
- `mycroft.mic.*`
- `ovos.ipc.*`

**Show noise** shows them, with their count. Text in the type field also shows the muted
messages that match it. A message that you send can be muted, for example
`mycroft.mic.listen`.

## Filters

The filters hide rows. They do not remove messages from the buffer.

| Field | Match |
|---|---|
| Type | The full message type. `*` matches any text and `?` matches one character. Letter case is ignored |
| Search content | A part of the type, data, context, session id, source or destination |
| Session, Source, Destination | A part of that field. Letter case is ignored |
| Order | `newest` or `oldest` first, in the flat view |

Click a type, session id, source or destination in a row to filter by that value. Click the
same value again to remove the filter. Each active filter shows as a tag above the log.
**Clear** removes all filters and selects the **all** chip.

## Pause and the Tools menu

**Pause** stops the redraw for incoming messages. The page continues to keep them. A change
of a filter redraws the log with them. **Resume** starts the live view again.

The **Tools** menu holds these items:

| Item | Effect |
|---|---|
| Export JSONL | Writes `bus_messages.jsonl` |
| Export JSON | Writes `bus_messages.json` |
| Save offline copy | Writes `ovos-busmon.html`, the page with its messages |
| Clear buffer | Removes all messages from the page, after a confirmation |
| Pause on filter match | Pauses when an incoming message matches all the filters and the chip that you set |
| Keep N msgs | Sets the size of the page buffer |

With **Pause on filter match**, the matched message stays in the buffer. The log shows it
at the next redraw, for example after **Resume**. Set a filter or a chip first.

In direct mode, the exports hold the page buffer. In service mode, **Export JSONL** and
**Export JSON** hold the service buffer. **Clear buffer** does not clear the service buffer,
so a page reload loads the messages again.

A saved offline copy shows its messages and never connects to a bus.

## Keyboard

The shortcuts `/`, `p` and `g` do not work while a text field, a list or a button has the
focus. `Escape` closes the open panels wherever the focus is.

| Key | Action |
|---|---|
| `/` | Focus the search field |
| `p` | Pause or resume |
| `g` | Switch between the flat view and the grouped view |
| `Escape` | Close the Tools menu, the inject panel and the Session panel. When all three are closed, leave a text field |

The **◐** button switches between the light and the dark theme. The browser keeps the
choice.

## Group by session

**Group by session** puts the messages into groups. The group of a message is the first of
these values that it has: `context.ident`, `context.utterance_id`, the session id. A message
with none of them goes into the `ungrouped` group.

The header of a group shows the value, the first utterance or the first type, the count and
the time range. The `ungrouped` group shows `(no session) — misc traffic` in place of the
utterance or the type. Each group starts open.

![Desktop: the grouped view](img/timeline-view.png)

![Mobile: the grouped view](img/timeline-view-mobile.png)

## Inject panel

The panel sends one message: a type, a `data` JSON object and a `context` JSON object. In
service mode, the page posts to `/api/send`. In direct mode, it writes to the WebSocket.

| Preset | `data` |
|---|---|
| `speak` | `{"utterance": "hello world", "lang": "en-US"}` |
| `recognizer_loop:utterance` | `{"utterances": ["what time is it"], "lang": "en-US"}` |
| `mycroft.mic.listen` | `{}` |
| `mycroft.mic.mute` | `{}` |
| `mycroft.stop` | `{}` |
| `ovos.session.update` | `{}` |

Select **attach the Session below** to put the session of the Session editor into
`context.session`.

![Desktop: the inject panel and the Session editor](img/inject-panel.png)

![Mobile: the inject panel and the Session editor](img/inject-panel-mobile.png)

## Session editor

An OVOS client declares its session in each message, in `context.session`. The editor
builds that object for the inject panel and the chat panel.

| Field | Content |
|---|---|
| `session_id` | Any text |
| `lang` | A list of fixed language tags |
| `site_id` | Any text |
| `system_unit` | `metric` or `imperial` |
| `pipeline` | Matcher ids, separated by commas |
| Advanced | A raw JSON object that goes on top of the fields above |

For a language tag that is not in the list, write `lang` in **Advanced**. **Load session**
fills the editor from a message. It keeps `lang` only when the list holds that exact tag.

## Chat panel

The panel works in service mode only. Each browser tab has one session id, which starts
with `busmon-chat-`. The tab keeps it after a reload. When the Session editor has a value,
the chat sends that session.

The chat sends `lang` `en-US`, unless the Session editor sets a different `lang`.

| Message in the chat session | What the panel shows |
|---|---|
| `speak` or `ovos.utterance.speak` | The utterance, as a reply |
| `complete_intent_failure` | `No response (complete_intent_failure)` |
| `mycroft.skill.handler.complete`, with no reply before it | `(handled — no spoken reply)` |
| None of them in the time limit, or before you send the next turn of that session | `no spoken reply received (the turn may have used a screen or media)` |

A core that sends `ovos.intent.unmatched` sends `complete_intent_failure` only as a marked
legacy copy. The service does not show that copy
([What service mode changes](#what-service-mode-changes)). The panel then shows the text of
the time limit.

The **trace** control below a turn lists the messages of that session since you sent the
turn. The list stops at the time when you sent the next turn of that session. It compares
the clock of the browser with the time stamps of the service. When the two clocks differ,
the list can miss messages.

![Desktop: the chat panel](img/chat-panel.png)

![Mobile: the chat panel](img/chat-panel-mobile.png)

## What service mode changes

Service mode does not show the frames exactly as they are on the bus:

- `ovos-bus-client` sends a legacy copy of some topics and marks it. The service does not
  show a marked copy.
- The `session` part of a row is built by `ovos-bus-client`. It fills absent fields from the
  configuration of the computer that runs the service.
- For the `default` session, the `session` part shows the default session of the service,
  not the object in the frame.
- **Resend** sends the `session` part that the row shows.

Use direct mode to see each frame and its session object as they are on the bus.

## Limits

| Limit | Value |
|---|---|
| Page buffer, **Keep N msgs** | 5000 messages |
| Service buffer, `BUFFER_SIZE` | 2000 messages |
| Queue of one live stream client | 500 messages |
| Wait for a chat reply | 30 seconds |
| Wait before a direct mode reconnect | 3 seconds |
| Interval of the bus check for the red banner | 5 seconds |

Each buffer and queue removes the oldest message first. The status bar shows the count of
messages that the page removed.

---
[← Tutorials](tutorials.md) · [Home](index.md) · [Next →](configuration.md)
