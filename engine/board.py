"""Reads a storyboard and reports every mistake in plain words, before anything slow runs."""
import difflib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRESETS = json.loads((ROOT / "presets/presets.json").read_text(encoding="utf-8"))
FORMATS = {"wide": (1920, 1080), "reel": (1080, 1920), "short": (1920, 1080), "podcast": (1920, 1080)}

# Scene types: field -> (kind, required, smallest, largest). List limits are for wide video; reels get REEL_MAX.
TYPES = {
    "title": {"sub": ("text", False)},
    "statement": {"text": ("text", True)},
    "number": {"value": ("number", True), "label": ("text", True), "prefix": ("text", False), "unit": ("text", False),
               "from": ("number", False)},
    "points": {"items": ("items", True, 1, 6)},
    "flow": {"steps": ("items", True, 2, 6)},
    "decision": {"question": ("text", True), "yes": ("branch", True, 1, 6), "no": ("branch", True, 1, 6)},
    "timeline": {"events": ("events", True, 2, 7)},
    "compare": {"left": ("panel", True, 1, 7), "right": ("panel", True, 1, 7), "verdict": ("text", False)},
    "table": {"columns": ("texts", True, 2, 6), "rows": ("rows", True, 1, 8), "highlight": ("number", False)},
    "bars": {"labels": ("texts", True, 2, 8), "values": ("positive", True, 2, 8), "unit": ("text", False),
             "prefix": ("text", False), "highlight": ("text", False)},
    "line": {"labels": ("texts", True, 2, 12), "values": ("numbers", True, 2, 12), "unit": ("text", False),
             "prefix": ("text", False)},
    "race": {"labels": ("texts", True, 2, 12), "series": ("series", True, 2, 7), "unit": ("text", False),
             "highlight": ("text", False)},
    "share": {"labels": ("texts", True, 2, 6), "values": ("positive", True, 2, 6), "unit": ("text", False),
              "highlight": ("text", False)},
    "radar": {"labels": ("texts", True, 3, 8), "series": ("series", True, 1, 3), "max": ("number", False)},
    "quote": {"text": ("text", True), "by": ("text", False)},
    "talk": {},
    "bars3d": {"labels": ("texts", True, 2, 7), "values": ("positive", True, 2, 7), "unit": ("text", False),
               "highlight": ("text", False)},
    "gates3d": {"steps": ("items", True, 2, 5), "stop": ("number", False)},
    "balance3d": {"left": ("weight", True), "right": ("weight", True), "verdict": ("text", False)},
    "custom": {"module": ("text", True), "data": ("any", False), "items": ("texts", False, 1, 40)},
}
COMMON = {"type", "title", "kicker", "narration", "hold", "source", "note", "cues"}
BOARD = {"title", "format", "style", "brand", "badge", "scenes", "speakers", "engine", "social", "lights", "fallback_voice", "about"}
LINE = {"text", "voice", "tone", "say", "take", "pause", "audio", "tempo"}
REEL_MAX = {"points": 5, "flow": 5, "timeline": 5, "table": 7, "bars": 6, "line": 7, "race": 6, "bars3d": 5, "gates3d": 4}
TEXTS = ("title", "kicker", "source", "note")
FIGURES = {"number", "bars", "line", "race", "share", "radar", "bars3d", "table"}


class BoardError(Exception):
    """All problems found in a storyboard."""


def check_line(here, line, say):
    for k in ("say", "audio"):
        if k in line and not (isinstance(line[k], str) and line[k].strip()):
            say(f'{here}: "{k}" must be text in quotes.')
    for k, low in (("pause", 0), ("tempo", .5)):
        if k in line and not (is_number(line[k]) and low <= line[k] <= (2 if k == "tempo" else 60)):
            say(f'{here}: "{k}" must be a plain number from {low} to {2 if k == "tempo" else 60}.')
    if "take" in line and not (isinstance(line["take"], int) and is_number(line["take"]) and line["take"] > 0):
        say(f'{here}: "take" must be a whole number, 1 or more.')


def check_extras(where, scene, say, warn):
    """Fields that any scene may have, and values that are well formed but make no sense."""
    for k in TEXTS:
        if k in scene and not isinstance(scene[k], str):
            say(f'{where}: "{k}" must be text in quotes.')
    if "hold" in scene and not (is_number(scene["hold"]) and scene["hold"] >= 0):
        say(f'{where}: "hold" must be a plain number of seconds, for example 1.5.')
    if "cues" in scene and not (isinstance(scene["cues"], list) and all(c is None or (is_number(c) and c >= 0) for c in scene["cues"])):
        say(f'{where}: "cues" must be a list of seconds, for example [0.5, null, 4].')
    for k, things, what in (("stop", "steps", "gate"), ("highlight", "rows", "row")):
        if k in scene and isinstance(scene.get(things), list) and is_number(scene[k]) and not (scene[k] in range(1, len(scene[things]) + 1)):
            say(f'{where}: "{k}" is {scene[k]}, but must be the number of a {what}, from 1 to {len(scene[things])}.')
    values = scene.get("values")
    if scene["type"] == "share" and scene.get("unit") == "%" and isinstance(values, list) and all(map(is_number, values)) and abs(sum(values) - 100) > .11:
        warn(f"{where}: the shares add up to {round(sum(values), 2):g}%, not 100%. Check the figures.")


def near(word, options):
    hit = difflib.get_close_matches(str(word), [str(o) for o in options], 1, .55)
    return f' Did you mean "{hit[0]}"?' if hit else f" Choose from: {', '.join(sorted(map(str, options)))}."


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def label_of(item):
    return item if isinstance(item, str) else item.get("label", "")


def check_field(where, name, spec, value, scene, say):
    kind, low, high = spec[0], (spec[2] if len(spec) > 2 else 0), (spec[3] if len(spec) > 3 else 10 ** 6)
    at = f'{where}: "{name}"'

    def many(v, what):
        if not isinstance(v, list):
            say(f"{at} must be a list of {what}, in square brackets.")
            return False
        if not low <= len(v) <= high:
            say(f"{at} has {len(v)} entries; this scene fits {low} to {high}. Split it into two scenes or cut some.")
        return True

    if kind == "text" and not (isinstance(value, str) and value.strip()):
        say(f"{at} must be text in quotes.")
    elif kind == "number" and not is_number(value):
        say(f"{at} must be a plain number, for example 12.5 (put % or $ in \"unit\" or \"prefix\").")
    elif kind == "texts" and many(value, "short texts"):
        [say(f"{at} entry {i + 1} must be text in quotes.") for i, v in enumerate(value) if not isinstance(v, str)]
    elif kind in ("numbers", "positive") and many(value, "numbers"):
        for i, v in enumerate(value):
            if not is_number(v):
                say(f'{at} entry {i + 1} is {json.dumps(v)}. Use a plain number and put the sign in "unit".')
            elif kind == "positive" and v < 0:
                say(f'{at} entry {i + 1} is negative. Use a "line" scene for values below zero.')
    elif kind == "items" and many(value, "texts"):
        for i, v in enumerate(value):
            if not (isinstance(v, str) and v.strip()) and not (isinstance(v, dict) and v.get("label") and not set(v) - {"label", "note"}):
                say(f'{at} entry {i + 1} must be text, or {{"label": "...", "note": "..."}}.')
    elif kind == "events" and many(value, "events"):
        for i, v in enumerate(value):
            if not isinstance(v, dict) or not v.get("when") or not v.get("label") or set(v) - {"when", "label", "note", "flag"}:
                say(f'{at} entry {i + 1} must look like {{"when": "10:15", "label": "..."}} (optional: "note", "flag": true).')
    elif kind in ("branch", "panel"):
        head, body = ("label", "items") if kind == "branch" else ("heading", "rows")
        if not isinstance(value, dict) or not value.get(head) or not isinstance(value.get(body), list):
            say(f'{at} must look like {{"{head}": "...", "{body}": ["...", "..."]}}.')
        elif not low <= len(value[body]) <= high:
            say(f'{at} has {len(value[body])} {body}; this scene fits {low} to {high}.')
    elif kind == "weight" and not (isinstance(value, dict) and value.get("label") and value.get("value") and is_number(value.get("weight", 0))):
        say(f'{at} must look like {{"label": "Client", "value": "10,000 shares", "weight": 10}}.')
    elif kind == "rows" and many(value, "rows"):
        for i, row in enumerate(value):
            if not isinstance(row, list) or len(row) != len(scene.get("columns", [])):
                say(f'{at} row {i + 1} needs {len(scene.get("columns", []))} cells, one for each column.')
    elif kind == "series" and many(value, 'series such as {"name": "...", "values": [...]}'):
        for i, s in enumerate(value):
            if not isinstance(s, dict) or not s.get("name") or not isinstance(s.get("values"), list) or not all(map(is_number, s["values"])):
                say(f'{at} entry {i + 1} must look like {{"name": "...", "values": [1, 2, 3]}}.')
            elif len(s["values"]) != len(scene.get("labels", [])):
                say(f'{at} "{s["name"]}" has {len(s["values"])} values for {len(scene.get("labels", []))} labels.')


def load(path):
    """Returns (board, warnings) or raises BoardError listing everything to fix."""
    path = Path(path)
    if not path.exists():
        raise BoardError(f"There is no file {path}.{near(path.name, [p.name for p in path.parent.glob('*.json')]) if path.parent.exists() else ''}")
    try:
        board = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise BoardError(f"{path.name} is not valid JSON at line {e.lineno}, column {e.colno}: {e.msg}. "
                         "Usual causes: a missing comma, a comma after the last entry, or curly quotes.")
    errors, warnings = [], []
    say = errors.append
    if not isinstance(board, dict):
        raise BoardError("The storyboard must start with { and hold \"scenes\".")
    for k in set(board) - BOARD:
        say(f'Top level: "{k}" is not a field.{near(k, BOARD)}')
    fmt = board.setdefault("format", "wide")
    if fmt not in FORMATS:
        say(f'"format" is "{fmt}".{near(fmt, FORMATS)}')
        fmt = "wide"
    style = board.setdefault("style", "corporate")
    if style in PRESETS["merged_styles"]:
        board["style"] = PRESETS["merged_styles"][style]
        warnings.append(f'Style "{style}" is now part of "{board["style"]}", which is used instead.')
    elif style not in PRESETS["styles"]:
        say(f'"style" is "{style}".{near(style, PRESETS["styles"])}')
    if board.get("engine") and board["engine"] not in ("chatterbox", "kokoro", "windows", "silent"):
        say(f'"engine" is "{board["engine"]}".{near(board["engine"], ("chatterbox", "kokoro", "windows", "silent"))}')
    for k in ("title", "brand", "badge"):
        if k in board and not isinstance(board[k], str):
            say(f'Top level: "{k}" must be text in quotes.')
    for k in ("lights", "social"):
        if k in board and not isinstance(board[k], bool):
            say(f'Top level: "{k}" must be true or false, without quotes.')
    voices = [v for v in PRESETS["voices"] if v != "me"]
    if "fallback_voice" in board and board["fallback_voice"] not in voices:
        say(f'"fallback_voice" is "{board["fallback_voice"]}".{near(board["fallback_voice"], voices)}')
    names = board.get("speakers", {})
    if not isinstance(names, dict) or not all(isinstance(v, str) for v in names.values()):
        say('"speakers" must look like {"am_michael": "Michael"}.')
    scenes = board.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise BoardError("\n".join(errors + ['"scenes" must be a list with at least one scene.']))
    for n, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            say(f"Scene {n} must be a {{ }} block.")
            continue
        kind = scene.setdefault("type", "talk" if fmt == "podcast" else "")
        where = f'Scene {n} ({kind or "no type"})'
        if kind not in TYPES:
            say(f'Scene {n}: "type" is "{kind}".{near(kind, TYPES)}')
            continue
        fields = TYPES[kind]
        for k in set(scene) - COMMON - set(fields):
            say(f'{where}: "{k}" is not a field of this scene.{near(k, set(fields) | COMMON)}')
        if kind not in ("statement", "quote", "talk", "custom", "number") and not scene.get("title"):
            say(f'{where}: "title" is missing.')
        for name, spec in fields.items():
            if name not in scene:
                if spec[1]:
                    say(f'{where}: "{name}" is missing.')
                continue
            if fmt == "reel" and kind in REEL_MAX and len(spec) > 3 and spec[3] > REEL_MAX[kind]:
                spec = (*spec[:3], REEL_MAX[kind])
            check_field(where, name, spec, scene[name], scene, say)
        check_extras(where, scene, say, warnings.append)
        if isinstance(scene.get("labels"), list) and isinstance(scene.get("values"), list) and len(scene["labels"]) != len(scene["values"]):
            say(f'{where}: {len(scene["labels"])} labels but {len(scene["values"])} values. They must match.')
        names = scene.get("labels", []) + [s.get("name") for s in scene.get("series", []) if isinstance(s, dict)] if isinstance(scene.get("labels"), list) else []
        if kind != "table" and scene.get("highlight") and scene["highlight"] not in names:
            say(f'{where}: "highlight" is "{scene["highlight"]}", which is not one of the labels.{near(scene["highlight"], names)}')
        if kind == "custom" and scene.get("module") and not (ROOT / str(scene["module"])).exists():
            say(f'{where}: there is no file {scene["module"]} (the path starts from the kit folder).')
        if kind in FIGURES and not (scene.get("source") or board.get("badge")):
            warnings.append(f'{where}: shows figures with no "source" and no board "badge". Say where they come from, or label them illustrative.')
        lines = scene.get("narration", [])
        if isinstance(lines, (str, dict)):
            lines = scene["narration"] = [{"text": lines} if isinstance(lines, str) else lines]
        if fmt == "podcast" and not lines:
            say(f'{where}: a podcast scene needs "narration".')
        for i, line in enumerate(lines, 1):
            if isinstance(line, str):
                line = lines[i - 1] = {"text": line}
            here = f"{where}, line {i}"
            if not isinstance(line, dict) or not str(line.get("text", "")).strip():
                say(f'{here}: "text" is missing.')
                continue
            for k in set(line) - LINE:
                say(f'{here}: "{k}" is not a field.{near(k, LINE)}')
            check_line(here, line, say)
            if line.get("voice") and line["voice"] not in PRESETS["voices"]:
                say(f'{here}: voice "{line["voice"]}" is unknown.{near(line["voice"], PRESETS["voices"])}')
            if line.get("tone") and line["tone"] not in PRESETS["tones"]:
                say(f'{here}: tone "{line["tone"]}" is unknown.{near(line["tone"], PRESETS["tones"])}')
            if line.get("audio") and isinstance(line["audio"], str) and not (ROOT / line["audio"]).exists():
                say(f'{here}: there is no recording {line["audio"]} (the path starts from the kit folder).')
            if len(line["text"].split()) > 60:
                warnings.append(f"{here}: {len(line['text'].split())} words in one line. Split it: long lines sound flat and take longer to redo.")
            if re.search(r"\d{4,}|\d,\d{3}", str(line.get("say") or line["text"])):
                warnings.append(f'{here}: has a long number. Add "say" with the number in words so the voice reads it correctly.')
    if errors:
        raise BoardError("\n".join(errors))
    return board, warnings


def labels(scene):
    """The things a scene reveals one by one, in order. Their timing follows the narration."""
    kind = scene["type"]
    if kind in ("points", "custom"):
        return [label_of(i) for i in scene.get("items", [])]
    if kind in ("flow", "gates3d"):
        return [label_of(i) for i in scene["steps"]]
    if kind == "decision":
        return [scene["question"], scene["yes"]["label"], *scene["yes"]["items"], scene["no"]["label"], *scene["no"]["items"]]
    if kind == "timeline":
        return [e["label"] for e in scene["events"]]
    if kind == "compare":
        return [scene["left"]["heading"], scene["right"]["heading"]] + ([scene["verdict"]] if scene.get("verdict") else [])
    if kind == "balance3d":
        return [scene["left"]["label"], scene["right"]["label"]] + ([scene["verdict"]] if scene.get("verdict") else [])
    if kind == "table":
        return [" ".join(map(str, r)) for r in scene["rows"]]
    if kind == "radar":
        return [s["name"] for s in scene["series"]]
    if kind in ("bars", "line", "share", "bars3d"):
        return list(scene["labels"])
    return []
