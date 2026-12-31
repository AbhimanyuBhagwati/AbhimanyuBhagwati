#!/usr/bin/env python3
"""Draw the name plates that stand in front of the buildings, one PNG each, with a headless Chrome.

  python3 town/signs.py OUT_DIR

The lettering is DIN, which comes with macOS. The plates copy the plinth at the top of the page: ink, on a rust base.
"""
import html
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import words

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rows = "".join(
        f'<div class="s" id="{k}"><b>{html.escape(k)}</b><i>{html.escape(v[1])}</i></div><br>' for k, v in words.PLACES.items())
    page = out / "signs.html"
    page.write_text(f"""<!doctype html><meta charset="utf-8"><style>
body {{ margin: 20px; background: #C8562B }}
.s {{ display: inline-block; margin: 0 0 30px; padding: 17px 34px 13px; background: #222C3A; color: #fff; text-align: center; border-bottom: 9px solid #C8562B }}
b {{ display: block; font: 700 60px/58px "DIN Condensed"; letter-spacing: .012em }}
i {{ display: block; font: 700 32px/40px "DIN Alternate"; color: #D9DEE3; font-style: normal }}
</style>{rows}""", encoding="utf-8")
    job = {"chrome": CHROME, "width": 1400, "height": 900,
           "steps": [{"goto": page.as_uri()}, {"wait": 300}]
           + [{"shot": str(out / f"{k}.png"), "selector": f'[id="{k}"]'} for k in words.PLACES]}
    (out / "job.json").write_text(json.dumps(job))
    subprocess.run(["node", str(HERE / "chrome.mjs"), str(out / "job.json")], check=True, stdout=subprocess.DEVNULL)
    print(len(words.PLACES), "signs")


main()
