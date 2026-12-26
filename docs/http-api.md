# HTTP API
<!-- agent-hint
covers: the endpoints of the service, their parameters, request bodies and message record
source: ovos_busmon/service.py, ovos_busmon/buffer.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page is for a script that reads or sends bus messages through the service. When
[authentication](configuration.md#authentication) is set, each endpoint needs it.

## Endpoints

| Endpoint | What it does |
|---|---|
| `GET /api/status` | Returns the state of the service |
| `GET /api/messages` | Returns messages from the service buffer |
| `GET /api/stream` | Sends each message that arrives, as server-sent events |
| `GET /api/export` | Downloads the service buffer as `bus_messages.jsonl` |
| `POST /api/send` | Sends one message onto the bus |
| `POST /api/chat` | Sends a text utterance onto the bus |

## Status

| Field | Content |
|---|---|
| `version` | Version of `ovos-busmon` |
| `buffered` | Number of messages in the buffer |
| `buffer_capacity` | Value of `BUFFER_SIZE` |
| `bus_host` | Value of `OVOS_BUS_HOST` |
| `bus_port` | Value of `OVOS_BUS_PORT` |
| `bus_connected` | `true` while the service has a bus connection |
| `last_bus_event_at` | Time of the latest captured message, or `null` |

## Message record

`/api/messages`, `/api/stream` and `/api/export` give each message with these fields:

| Field | Content |
|---|---|
| `id` | Number that increases with each message |
| `timestamp` | UTC time at which the service got the message |
| `type` | Message type |
| `session` | Session id, or `null` when the message declares no session |
| `session_data` | Session object, as `ovos-bus-client` builds it |
| `source` | `context.source` |
| `destination` | `context.destination`. A list becomes text with commas |
| `context` | The other keys of the context |
| `data` | Message data |

The service skips a frame that it cannot parse. For the difference between `session_data`
and the frame, see [What service mode changes](usage.md#what-service-mode-changes).

## Read messages

`/api/messages` takes two query parameters:

- `since_id`: only messages with a larger `id`. The default is `0`.
- `limit`: a number from 1 to 10000.

`limit` keeps the latest matches, not the oldest. A script that polls with `since_id` and
`limit` can miss messages. Do not set `limit` in such a script. The script still misses messages when more than `BUFFER_SIZE` messages arrive between two polls.

```bash
curl -s 'http://127.0.0.1:8005/api/messages?limit=10'
```

Each live stream client has a queue of 500 messages. When the queue is full, the service
removes the oldest message of that queue.

## Send a message

| Body field | Default | Content |
|---|---|---|
| `type` | required | Message type |
| `data` | `{}` | Message data |
| `context` | `{}` | Message context |

```bash
curl -s -X POST http://127.0.0.1:8005/api/send \
  -H 'Content-Type: application/json' \
  -d '{"type": "speak", "data": {"utterance": "hello world", "lang": "en-US"}}'
```

The answer has status 202 and the body `{"ok": true}`.

`ovos-bus-client` adds the default session of the service when `context` has no `session`.
It also sends a legacy copy of a topic that has a legacy name.

## Send an utterance

| Body field | Default | Content |
|---|---|---|
| `utterance` | required | Text of the user |
| `lang` | `en-us` | Language tag |
| `session_id` | required | Session of the conversation |
| `session` | none | Session object that replaces the one that the service builds |

The service sends `recognizer_loop:utterance` with `utterances` and `lang` in `data`. The
context has `source` `ovos-busmon-chat` and a `session`. Use one `session_id` for all turns
of a conversation.

Without a `session` object, the service builds one from `session_id` and `lang`, with no
`pipeline`, so the core uses its own pipeline. The other session fields come from the
configuration of the computer that runs the service.

With a `session` object, the service adds `session_id` and `lang` only when the object does
not have them. A `lang` in the object has priority over the `lang` of the body.

## Errors

| Status | Cause |
|---|---|
| 401 | No valid token or password |
| 422 | A body or a parameter is not valid, or `utterance` or `session_id` is empty |
| 500 | The service cannot build the chat message |
| 503 | The service has no bus connection, or the send took more than 10 seconds |

Status 202 does not prove that the bus got the message. When the connection closes during a
send, the service writes the error to its log and still answers 202.

---
[← Configuration](configuration.md) · [Home](index.md) · [Next →](troubleshooting.md)
