#!/usr/bin/env python3
"""Parse and measure mermaid figures with the real mermaid in a headless browser.

    python -I mermaid_render.py PAGE.html|PAGE.md ...  [--background #FFFFFF]

Every figure is parsed, rendered the way the worst host does it (dark theme on a light page) and the
contrast of each label against what is painted behind it is measured. Exit code: 0 when every figure
parses and every label reads at 4.5:1 or more, 1 on a finding, 2 when the check could not run.
Needs a Chromium browser (CHROME_PATH, or Chrome or Edge in a usual place) and mermaid.min.js
(MERMAID_JS, or node_modules next to scripts/mermaid/package.json). Standard library only.
"""
import argparse
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I does not add the script folder
import mermaid_gate as gate  # noqa: E402
from mermaid_gate import contrast  # noqa: E402

BUNDLED = HERE / "mermaid" / "node_modules" / "mermaid" / "dist" / "mermaid.min.js"
BROWSERS = ("chrome", "google-chrome", "chromium", "chromium-browser", "msedge", "microsoft-edge")
APP_PATHS = ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")
MAC_PATHS = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
             "/Applications/Chromium.app/Contents/MacOS/Chromium")

HARNESS = r"""<!doctype html><meta charset="utf-8">
<style>body { margin: 0; background: __BG__; font: 16px sans-serif; } * { pointer-events: auto !important; }</style>
<div id="figures"></div><pre id="result"></pre>
<script src="__MERMAID__"></script>
<script>
const sources = __SOURCES__;
const rgba = s => { const n = (s.match(/[\d.]+/g) || []).map(Number); return n.length < 3 ? null : [n[0], n[1], n[2], n.length > 3 ? n[3] : 1]; };
const opacity = el => { let o = 1; for (; el && el.nodeType === 1; el = el.parentElement) o *= Number(getComputedStyle(el).opacity); return o; };
const SHAPES = ["rect", "circle", "ellipse", "polygon", "path"];
function paint(el, x, y) {
  const css = getComputedStyle(el);
  if (el.namespaceURI === "http://www.w3.org/2000/svg" && el.tagName !== "svg") {
    if (!SHAPES.includes(el.tagName)) return null;
    const c = rgba(css.fill);
    return c && [c[0], c[1], c[2], c[3] * Number(css.fillOpacity) * opacity(el)];
  }
  const c = rgba(css.backgroundColor);
  return c && [c[0], c[1], c[2], c[3] * opacity(el)];
}
function behind(owner, x, y) {
  let color = [0, 0, 0], left = 1;
  for (const el of document.elementsFromPoint(x, y)) {
    if (el === owner && el.namespaceURI === "http://www.w3.org/2000/svg") continue;  // its fill is the glyph color
    const c = paint(el, x, y);
    if (!c || !c[3]) continue;
    color = color.map((v, i) => v + left * c[3] * c[i]);
    left *= 1 - c[3];
    if (left < 0.01) break;
  }
  const page = rgba(getComputedStyle(document.body).backgroundColor);
  return color.map((v, i) => Math.round(v + left * page[i]));
}
function measure(box) {
  const out = [], walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
  for (let node; (node = walk.nextNode());) {
    const owner = node.parentElement;
    if (!node.textContent.trim() || owner.closest("style, title, desc")) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    owner.scrollIntoView({ block: "center", inline: "center" });
    const r = range.getClientRects()[0];
    if (!r || !r.width) continue;
    const css = getComputedStyle(owner);
    const fg = rgba(owner.namespaceURI === "http://www.w3.org/2000/svg" ? css.fill : css.color);
    const alpha = fg ? fg[3] * opacity(owner) : 0;
    if (!alpha) continue;
    // a sequence number sits on a circle drawn by a marker, which hit testing cannot see
    const marker = owner.closest(".sequenceNumber") && box.querySelector('marker[id$="sequencenumber"] circle');
    const bg = marker ? rgba(getComputedStyle(marker).fill).slice(0, 3) : behind(owner, r.left + r.width / 2, r.top + r.height / 2);
    out.push({ text: node.textContent.trim().slice(0, 40), fg: [fg[0], fg[1], fg[2], alpha], bg });
  }
  return out;
}
(async () => {
  mermaid.initialize({ startOnLoad: false, theme: "dark", securityLevel: "strict" });
  const results = [];
  for (const [i, src] of sources.entries()) {
    const item = { error: null, texts: [] };
    try {
      await mermaid.parse(src);
      const box = document.createElement("div");
      document.getElementById("figures").append(box);
      box.innerHTML = (await mermaid.render("fig" + i, src)).svg;
      item.texts = measure(box);
      box.remove();
    } catch (e) { item.error = String((e && e.message) || e).slice(0, 200); }
    results.push(item);
  }
  document.getElementById("result").textContent = JSON.stringify(results);
})();
</script>
"""


class RenderError(Exception):
    pass


def find_mermaid_js():
    path = os.environ.get("MERMAID_JS") or str(BUNDLED)
    return path if os.path.isfile(path) else None


def find_browser():
    if os.environ.get("CHROME_PATH"):
        return os.environ["CHROME_PATH"] if os.path.isfile(os.environ["CHROME_PATH"]) else None
    for name in BROWSERS:
        if shutil.which(name):
            return shutil.which(name)
    roots = [os.environ.get(v) for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    candidates = [os.path.join(r, p) for r in roots if r for p in APP_PATHS] + list(MAC_PATHS)
    return next((p for p in candidates if os.path.isfile(p)), None)


def render(sources, mermaid_js, browser, background="#FFFFFF", timeout=180):
    """One {"error", "texts"} per source, from mermaid running in the headless browser."""
    if not re.fullmatch(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?", background):
        raise RenderError(f"background must be a hex color, not {background!r}")
    page = (HARNESS.replace("__BG__", background)
            .replace("__MERMAID__", html.escape(pathlib.Path(mermaid_js).resolve().as_uri()))
            .replace("__SOURCES__", json.dumps(sources).replace("<", "\\u003c")))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        harness = pathlib.Path(tmp) / "harness.html"
        harness.write_text(page, encoding="utf-8")
        cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--allow-file-access-from-files",
               f"--user-data-dir={tmp}/profile", "--window-size=1600,2000", "--virtual-time-budget=60000",
               "--dump-dom", harness.as_uri()]
        try:
            done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                  timeout=timeout)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise RenderError(f"browser failed: {e}") from e
    found = re.search(r'<pre id="result">(.+?)</pre>', done.stdout, re.S)
    if not found:
        raise RenderError(f"browser gave no result (exit {done.returncode}): {done.stderr.strip()[-300:]}")
    return json.loads(html.unescape(found.group(1)))


def judge(results, contrast_check=False):
    """Blocking findings: a figure that does not parse, and, when asked, a label under 4.5:1."""
    found = []
    for n, item in enumerate(results, 1):
        if item["error"]:
            found.append(gate.Finding(n, "block", f"does not parse: {' '.join(item['error'].split())}"))
            continue
        if not contrast_check:
            continue
        low = []
        for t in item["texts"]:
            fg, bg, alpha = t["fg"][:3], t["bg"], t["fg"][3]
            seen = [alpha * f + (1 - alpha) * b for f, b in zip(fg, bg)]
            ratio = contrast(seen, bg)
            if ratio < gate.MIN_CONTRAST:
                low.append((ratio, t["text"]))
        if low:
            ratio, text = min(low)
            found.append(gate.Finding(n, "block", f"label contrast {ratio:.1f}:1 on '{text}', limit "
                                                  f"{gate.MIN_CONTRAST}:1 ({len(low)} labels under it)"))
    return found


def check(text, path="", contrast_check=True, background="#FFFFFF"):
    """(findings, reason the check did not run or None) for the figures of one page."""
    sources = [src for src, _ in gate.blocks(text, path)]
    if not sources:
        return [], None
    mermaid_js, browser = find_mermaid_js(), find_browser()
    if not mermaid_js or not browser:
        missing = "mermaid.min.js (set MERMAID_JS)" if not mermaid_js else "a Chromium browser (set CHROME_PATH)"
        return [], f"needs {missing}"
    return judge(render(sources, mermaid_js, browser, background), contrast_check), None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Parse mermaid figures and measure label contrast in a browser.")
    ap.add_argument("pages", nargs="+")
    ap.add_argument("--background", default="#FFFFFF", help="page color behind the figures")
    args = ap.parse_args(argv)
    code = 0
    for p in args.pages:
        try:
            found, skipped = check(pathlib.Path(p).read_text(encoding="utf-8"), p, background=args.background)
        except RenderError as e:
            found, skipped = [], str(e)
        if skipped:
            print(f"error: {p}: check not run: {skipped}", file=sys.stderr)
            return 2
        for f in found:
            print(f"{p}: {f}")
        print(f"{p}: {'failed' if found else 'ok'}")
        code = 1 if found else code
    return code


if __name__ == "__main__":
    sys.exit(main())
