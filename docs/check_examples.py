#!/usr/bin/env python3
"""Compare the tables of README.md and docs/ with the source. Standard library only."""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVICE = (ROOT / "ovos_busmon/service.py").read_text(encoding="utf-8")
BUFFER = (ROOT / "ovos_busmon/buffer.py").read_text(encoding="utf-8")
PAGE = (ROOT / "static/index.html").read_text(encoding="utf-8")
TREE = ast.parse(SERVICE)
failures = []


def doc(name):
    return (ROOT / "docs" / name).read_text(encoding="utf-8")


def section(name, heading):
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |^---$|\Z)", doc(name), re.M | re.S)
    if not match:
        sys.exit(f"{name}: no section '{heading}'")
    return match.group(1)


def rows(name, heading, index=0):
    """Cells of the body rows of table number `index` in a section."""
    tables = re.findall(r"(?:^\|.*\n)+", section(name, heading), re.M)
    return [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in tables[index].splitlines()[2:]]


def plain(cell):
    return cell.strip("`*")


def compare(label, documented, source):
    if documented != source:
        failures.append(f"{label}\n  docs:   {documented}\n  source: {source}")
    else:
        print(f"ok  {label}: {len(source)} item(s)")


def function(name):
    return next(n for n in ast.walk(TREE)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


def js(start, end):
    begin = PAGE.index(start)
    return PAGE[begin:PAGE.index(end, begin)]


# environment variables and defaults
env = dict(re.findall(r'os\.getenv\("(\w+)", "([^"]*)"\)', SERVICE))
compare("environment variables",
        {plain(r[0]): "" if r[1] == "(empty)" else plain(r[1])
         for r in rows("configuration.md", "Environment variables")},
        env)

# endpoints
compare("endpoints",
        sorted(plain(r[0]) for r in rows("http-api.md", "Endpoints")),
        sorted(f"{m.upper()} {p}" for m, p in re.findall(r'@app\.(get|post)\("([^"]+)"', SERVICE)))

# status fields
status = next(n.value for n in ast.walk(function("api_status")) if isinstance(n, ast.Return))
compare("status fields", [plain(r[0]) for r in rows("http-api.md", "Status")],
        [k.value for k in status.keys])

# message record fields
record = re.search(r"def to_dict.*?return \{(.*?)\}", BUFFER, re.S).group(1)
compare("record fields", [plain(r[0]) for r in rows("http-api.md", "Message record")],
        re.findall(r'"(\w+)":', record))


# request bodies
def model(name):
    cls = next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == name)
    out = {}
    for field in cls.body:
        if isinstance(field, ast.AnnAssign):
            value = None if field.value is None else ast.literal_eval(field.value)
            required = field.value is None
            out[field.target.id] = ("required" if required else
                                    "none" if value is None else
                                    "{}" if value == {} else value)
    return out


for heading, name in (("Send a message", "SendRequest"), ("Send an utterance", "ChatRequest")):
    compare(f"{name} body", {plain(r[0]): plain(r[1]) for r in rows("http-api.md", heading)}, model(name))

# muted patterns
globs = re.findall(r"'([^']+)'", js("const NOISE_GLOBS", "];"))
compare("muted patterns", re.findall(r"^- `([^`]+)`", section("usage.md", "Muted messages"), re.M), globs)

# categories, in the order that the page tests them
classify = re.sub(r"^\s*//.*$", "", js("let cat;", "function correlationKey"), flags=re.M)
chips = dict(re.findall(r'data-cat="(\w+)".*?(?:</span>)?(\w+) <span class="count"', PAGE))
source = []
for condition, category in re.findall(r"if \((.*?)\) cat = '(\w+)';", classify, re.S):
    if category != "other":
        source.append((chips[category], sorted(re.findall(r"'([^']+)'", condition))))
compare("categories",
        [(r[0], sorted(re.findall(r"`([^`]+)`", r[1]))) for r in rows("usage.md", "Categories")],
        source)

# status line states
now = js("function updateNow", "function copyMsg")
states = dict((cat, text) for cat, text in re.findall(
    r"cat === '(\w+)'\)\s*\{ cls = '\w+';\s*text = [\"'](.+?)[\"'];", now))
compare("status line states",
        {r[1]: plain(r[0]) for r in rows("usage.md", "Status line")
         if r[1] in chips.values()},
        {chips[cat]: text for cat, text in states.items()})

# badges
badge_source = {"SSE (service)", "SSE error — reconnecting…", "Auth failed — check token",
                "WS → <url>", "WS error", "WS closed — reconnecting in 3s…",
                "Offline snapshot · <n> messages"}
compare("badges", sorted(plain(r[0]) for r in rows("usage.md", "Connection modes")), sorted(badge_source))
for badge in badge_source:
    needle = badge.replace("<url>", "' + url").replace("<n>", "${messages.length}")
    if needle not in PAGE:
        failures.append(f"badge text not in the page: {badge}")

# keyboard shortcuts
keys = js("// ─── Keyboard shortcuts", "// ─── Startup")
compare("keyboard shortcuts",
        sorted(plain(r[0]) for r in rows("usage.md", "Keyboard")),
        sorted(set(re.findall(r"e\.key === '([^']+)'", keys))))

# inject presets
presets = {}
for key, data in re.findall(r"'([\w.:]+)': \{type: '[\w.:]+', data: (\{.*?\})\},?\n", js("const INJECT_PRESETS", "};")):
    text = re.sub(r"(\w+):", r'"\1":', data).replace("'", '"')
    presets[key] = json.loads(text)
compare("inject presets",
        {plain(r[0]): json.loads(plain(r[1])) for r in rows("usage.md", "Inject panel")},
        presets)

# session editor fields
build = js("function buildSession", "const _SESS_KNOWN")
compare("session fields",
        [plain(r[0]) for r in rows("usage.md", "Session editor") if r[0] != "Advanced"],
        re.findall(r"s\.(\w+)\s*=", build))


# limits
def number(pattern, text):
    return int(re.search(pattern, text).group(1))


buffer_size = number(r"DEFAULT_MAX_BUFFER = (\d+)", PAGE)
queue_size = number(r"asyncio\.Queue\(maxsize=(\d+)\)", SERVICE)
reply_ms = number(r"CHAT_REPLY_TIMEOUT_MS = (\d+)", PAGE)
reconnect_ms = number(r"setTimeout\(connectWS, (\d+)\)", PAGE)
poll_ms = number(r"setInterval\(pollBusStatus, (\d+)\)", PAGE)
limits = {
    "Page buffer, **Keep N msgs**": f"{buffer_size} messages",
    "Service buffer, `BUFFER_SIZE`": f"{env['BUFFER_SIZE']} messages",
    "Queue of one live stream client": f"{queue_size} messages",
    "Wait for a chat reply": f"{reply_ms // 1000} seconds",
    "Wait before a direct mode reconnect": f"{reconnect_ms // 1000} seconds",
    "Interval of the bus check for the red banner": f"{poll_ms // 1000} seconds",
}
compare("limits", dict(rows("usage.md", "Limits")), limits)

# the refusal text of the command
guard = next(n for n in ast.walk(function("_require_auth_or_exit"))
             if isinstance(n, ast.JoinedStr))
text = "".join(part.value if isinstance(part, ast.Constant) else "'0.0.0.0'" for part in guard.values)
compare("refusal text", re.search(r"^```\n(ERROR:.*?)\n```", doc("configuration.md"), re.M).group(1), text)

# every page names this script
pages = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
compare("verify lines", [p.name for p in pages if "verify: python3 docs/check_examples.py" not in p.read_text("utf-8")], [])

for failure in failures:
    print("FAIL " + failure)
sys.exit(1 if failures else 0)
