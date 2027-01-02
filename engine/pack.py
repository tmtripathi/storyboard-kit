"""Puts a whole HTML film into one .html file: styles, scripts, fonts, pictures and voices.

The film's folder is not changed, so keep editing there and pack again. The one file needs no server,
no internet and no other files.
"""
import base64, json, os, re, shutil, subprocess, tempfile
from pathlib import Path

import tools

WEB = Path(__file__).resolve().parent / "web"
MIME = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4", ".aac": "audio/aac", ".ogg": "audio/ogg",
        ".mp4": "video/mp4", ".webm": "video/webm", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml", ".woff": "font/woff", ".woff2": "font/woff2",
        ".ttf": "font/ttf", ".otf": "font/otf", ".json": "application/json", ".glb": "model/gltf-binary",
        ".vtt": "text/vtt", ".srt": "text/plain", ".csv": "text/csv"}
SKIP = {"export", "frames", "node_modules"}  # what the kit itself writes beside a film

# Runs before the film's own scripts. When they ask for "audio/x.mp3", they get the copy held in this file.
SHIM = """(() => {
"use strict";
const held = window.KIT_ASSETS = %s;
const find = u => typeof u === "string" && held[u.split(/[?#]/)[0].replace(/^(\\.\\/)+/, "")] || u;
for (const kind of [HTMLMediaElement, HTMLImageElement, HTMLSourceElement]) {
  const d = Object.getOwnPropertyDescriptor(kind.prototype, "src");
  Object.defineProperty(kind.prototype, "src", { ...d, set(v) { d.set.call(this, find(v)); } });
}
const Sound = window.Audio;
window.Audio = function (src) { const a = new Sound(); if (src !== undefined) a.src = src; return a; };
window.Audio.prototype = Sound.prototype;
const attr = Element.prototype.setAttribute;
Element.prototype.setAttribute = function (n, v) { return attr.call(this, n, n === "src" || n === "href" || n === "poster" ? find(String(v)) : v); };
const get = window.fetch.bind(window);
window.fetch = (u, o) => get(find(u), o);
})();"""


def data_uri(data, suffix):
    return f"data:{MIME.get(suffix, 'application/octet-stream')};base64,{base64.b64encode(data).decode()}"


def script(code, attributes=""):
    return f"<script{attributes}>" + re.sub(r"</(script)", r"<\\/\1", code, flags=re.I) + "</script>"


class Packer:
    def __init__(self, folder):
        self.folder, self.modules, self.code, self.missing = folder, {}, [], []

    def local(self, ref, base=None):
        """The file a relative address points at, or None for web, data and missing addresses."""
        ref = ref.strip().split("?")[0].split("#")[0]
        if not ref or re.match(r"[a-z][a-z0-9+.-]*:|//|/", ref, re.I):
            return None
        path = ((base or self.folder) / ref).resolve()
        if path.is_file() and path.is_relative_to(self.folder):
            return path
        self.missing.append(ref)
        return None

    def css(self, text, base):
        def put(m):
            path = self.local(m.group(2), base)
            return f'url("{data_uri(path.read_bytes(), path.suffix.lower())}")' if path else m.group(0)
        return re.sub(r"url\(\s*(['\"]?)([^)'\"]+)\1\s*\)", put, text)

    def module(self, path):
        """Registers a JavaScript module and returns the name other modules now import it by."""
        name = "kit:" + path.relative_to(self.folder).as_posix()
        if name not in self.modules:
            self.modules[name] = ""  # modules may import each other
            code = self.imports(path.read_text(encoding="utf-8"), path.parent, r"from\s*|import\s*\(\s*|import\s+")
            self.code.append(code)
            self.modules[name] = "data:text/javascript;base64," + base64.b64encode(code.encode()).decode()
        return name

    def imports(self, code, base, before):
        def put(m):
            path = self.local(m.group(3), base)
            return f"{m.group(1)}{m.group(2)}{self.module(path)}{m.group(2)}" if path else m.group(0)
        return re.sub(rf"((?:{before}))([\"'])(\.{{1,2}}/[^\"'\n]+)\2", put, code)

    def tags(self, html):
        """Inlines the page in one pass, so that what has just been put in is not read again."""
        named = {}  # the page's own import map

        def attribute(tag, name):
            m = re.search(rf"\s{name}\s*=\s*([\"'])(.*?)\1", tag, re.I | re.S)
            return m.group(2) if m else None

        late = []

        def put(m):
            if m.group("script") is not None:
                head, body = m.group("script"), m.group("body")
                kind, src = (attribute(head, "type") or "").lower(), attribute(head, "src")
                if kind == "importmap":
                    named.update(json.loads(body).get("imports", {}))
                    return ""
                if src is not None:
                    if src.split("?")[0].endswith("export-button.js"):
                        return ""  # it needs the studio, which a packed film does not have
                    path = self.local(src)
                    if not path:
                        return m.group(0)
                    if kind == "module":
                        return script(f'import "{self.module(path)}";', ' type="module"')
                    body = path.read_text(encoding="utf-8")
                before = r"from\s*|import\s*\(\s*|import\s+" if kind == "module" else r"import\s*\(\s*"
                if kind in ("", "module", "text/javascript"):
                    body = self.imports(body, self.folder, before)
                    self.code.append(body)
                tag = script(body, f' type="{kind}"' if kind else "")
                if re.search(r"\sdefer\b", head, re.I):  # inline scripts cannot wait, so put it last
                    late.append(tag)
                    return ""
                return tag
            tag = m.group("tag")
            if tag.lower().startswith("<link"):
                path = self.local(attribute(tag, "href") or "")
                if not path:
                    return tag
                if (attribute(tag, "rel") or "").lower() == "stylesheet":
                    return f"<style>{self.css(path.read_text(encoding='utf-8'), path.parent)}</style>"
                return tag.replace(attribute(tag, "href"), data_uri(path.read_bytes(), path.suffix.lower()))
            for name in ("src", "poster"):
                ref = attribute(tag, name)
                path = ref and self.local(ref)
                if path:
                    tag = tag.replace(ref, data_uri(path.read_bytes(), path.suffix.lower()))
            return tag

        html = re.sub(r"<script\b(?P<script>[^>]*)>(?P<body>.*?)</script\s*>|(?P<tag><(?:link|img|audio|video|source)\b[^>]*>)",
                      put, html, flags=re.I | re.S)
        html = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + self.css(m.group(2), self.folder) + m.group(3), html, flags=re.I | re.S)
        for spec, ref in named.items():
            path = self.local(ref)
            if path:
                named[spec] = self.modules[self.module(path)]
        return html, named, "".join(late)

    def assets(self, page_text):
        """Every sound, picture or data file the film's code names."""
        text = page_text + "\n".join(self.code)
        held, left = {}, []
        for path in sorted(self.folder.rglob("*")):
            parts = path.relative_to(self.folder).parts
            if not path.is_file() or path.suffix.lower() not in MIME or any(p in SKIP or p.startswith(".") for p in parts):
                continue
            key = "/".join(parts)
            if path.name not in text:
                if path.suffix.lower() in (".mp3", ".wav", ".m4a", ".mp4"):
                    left.append(key)
                continue
            data, suffix = path.read_bytes(), path.suffix.lower()
            if suffix == ".wav" and len(data) > 200_000:  # a long recording is much smaller as MP3
                with tempfile.TemporaryDirectory() as work:
                    small = Path(work) / "small.mp3"
                    tools.ffmpeg("-v", "error", "-i", path, "-b:a", "128k", small)
                    data, suffix = small.read_bytes(), ".mp3"
            held[key] = data_uri(data, suffix)
        return held, left


def default_out(folder, page, html):
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    slug = re.sub(r"[^a-z0-9]+", "-", (title.group(1) if title else "").lower()).strip("-")
    slug = slug or (folder.name if page == "index.html" else Path(page).stem)
    # A storyboard's build folder is already output; a hand-made film keeps what it makes in export/.
    return (folder if (folder / "timing.json").is_file() else folder / "export") / f"{slug}.html"


def check(packed):
    """Opens the one file on its own, in an empty folder, and reports anything it still needs or cannot play."""
    browser = tools.browser()
    if not browser or not (tools.ROOT / "node_modules/puppeteer-core").is_dir():
        return None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as alone:
        copy = Path(alone) / "film.html"
        shutil.copy(packed, copy)
        job = Path(alone) / "job.json"
        job.write_text(json.dumps(dict(browser=str(browser), page=copy.as_uri())), encoding="utf-8")
        done = subprocess.run([str(tools.program("node")), str(tools.ROOT / "engine/packcheck.mjs"), str(job)], cwd=tools.ROOT,
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    if done.returncode:
        return [f"the check itself failed: {done.stderr.strip()[-400:]}"]
    return json.loads(done.stdout.strip().splitlines()[-1])


def pack(target, out=None, checked=True):
    """Writes the one-file film. Returns page, mb, assets, left_out and problems (None: not checked)."""
    from export import film_page
    folder, page = film_page(target)
    source = (folder / page).read_text(encoding="utf-8")
    out = Path(out).resolve() if out else default_out(folder, page, source)
    if out == folder / page:
        raise ValueError("The packed file would replace the film's own page. Give it another name.")

    packer = Packer(folder)
    html, named, late = packer.tags(source)
    held, left = packer.assets(source)

    first = ""
    if held:
        first += script(SHIM % json.dumps(held))
    imports = {**packer.modules, **named}
    if imports:
        first += script(json.dumps({"imports": imports}), ' type="importmap"')
    charset = re.search(r"<meta\s+charset[^>]*>", html, re.I)
    if charset:  # the browser must meet the character set before anything long
        html = html[:charset.end()] + first + html[charset.end():]
    else:
        head = re.search(r"<head[^>]*>|<html[^>]*>|<!doctype[^>]*>", html, re.I)
        at = head.end() if head else 0
        html = html[:at] + '<meta charset="utf-8">' + first + html[at:]

    if "window.KitReady" in source and 'id="player"' not in source:  # storyboard pages have no controls of their own
        late += script((WEB / "player.js").read_text(encoding="utf-8"))
    end = html.lower().rfind("</body>")
    html = html[:end] + late + html[end:] if end >= 0 else html + late

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    if (folder / "timing.json").is_file():
        left = []  # a storyboard plays one mixed track, so its separate lines are meant to stay out
    return dict(page=str(out), mb=round(out.stat().st_size / 1e6, 1), assets=len(held), left_out=left,
                problems=check(out) if checked else None)


def report(made):
    """What to tell the person."""
    lines = [f"one file: {made['page']}  ({made['mb']} MB, {made['assets']} recordings and pictures inside)"]
    if made["left_out"]:
        lines.append(f"note: {len(made['left_out'])} recordings in the folder are not used by the film and were left out")
    if made["problems"] is None:
        lines.append("note: not checked in a browser (run setup.ps1). Open the file and play it once.")
    elif made["problems"]:
        lines += ["PROBLEMS in the one file:"] + [f"  - {p}" for p in made["problems"][:12]]
    else:
        lines.append("checked on its own in a browser: nothing else needed, every recording loads")
    return "\n".join(f"  {line}" for line in lines)
