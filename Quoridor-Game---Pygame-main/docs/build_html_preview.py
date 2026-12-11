"""Render the report Markdown to a self-contained RTL HTML preview.

The DOCX deliverable is a ZIP package, so a plain text viewer shows its
internal XML instead of the formatted document. This script produces an
HTML rendering of the same Markdown source with embedded figures, which can
be opened in any browser (or in the workspace viewer) without Word.
"""
from __future__ import annotations

import base64
import re
from pathlib import Path

import markdown

BASE = Path(__file__).resolve().parent
MD = BASE / "report.md"
OUT = BASE / "Quoridor_Project_Report.html"

CSS = """
:root { --navy:#1F3A5F; --blue:#2E5C8A; --ink:#1B1B1B; --line:#D5DCE6; }
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin:0; padding:28px 22px 60px; background:#F4F6F9; color:var(--ink);
       font-family:"Arial","DejaVu Sans",sans-serif; font-size:15px; line-height:1.85; }
.page { max-width: 860px; margin: 0 auto; background:#FFFFFF; padding: 46px 52px 60px;
        border:1px solid var(--line); border-radius:6px; box-shadow:0 2px 10px rgba(20,35,60,.06); }
header.cover { border-bottom:3px solid var(--navy); padding-bottom:22px; margin-bottom:26px; }
header.cover .k { font-size:13px; letter-spacing:.06em; color:#5A6B85; font-weight:700; }
header.cover h1 { font-size:30px; color:var(--navy); margin:14px 0 8px; line-height:1.35; }
header.cover .sub { font-size:16px; color:#33445E; margin:0 0 16px; }
header.cover .meta { font-size:13px; color:#5A6B85; }
h1 { font-size:24px; color:var(--navy); margin:44px 0 14px; padding-bottom:8px;
     border-bottom:1px solid var(--line); page-break-after:avoid; }
h1:first-of-type { margin-top: 8px; }
h2 { font-size:19px; color:var(--blue); margin:32px 0 10px; page-break-after:avoid; }
h3 { font-size:16.5px; color:#24344C; margin:24px 0 8px; page-break-after:avoid; }
p { margin: 0 0 14px; }
ul, ol { margin: 0 0 16px; padding-right: 26px; }
li { margin-bottom: 6px; }
strong { color:#12233D; }
em { color:#2A3B55; }
hr { border:none; border-top:1px solid var(--line); margin:34px 0; }
table { border-collapse: collapse; width:100%; margin:18px 0 26px; font-size:13.5px;
        direction:ltr; }
thead th { background:var(--navy); color:#FFFFFF; font-weight:700; padding:9px 10px;
           border:1px solid var(--navy); text-align:center; }
tbody td { padding:8px 10px; border:1px solid var(--line); vertical-align:top; }
tbody tr:nth-child(even) td { background:#F7F9FC; }
tbody td:first-child { text-align:center; font-weight:600; }
code { font-family:"DejaVu Sans Mono",Consolas,monospace; font-size:13px; background:#EEF2F7;
       padding:1px 5px; border-radius:4px; direction:ltr; }
pre { background:#F3F5F9; border-left:4px solid var(--blue); padding:16px 18px; margin:18px 0 26px;
      overflow-x:auto; direction:ltr; text-align:left; }
pre code { background:none; padding:0; font-size:12.5px; line-height:1.6; }
figure { margin: 26px 0 30px; text-align:center; page-break-inside:avoid; }
figure img { max-width:100%; height:auto; border:1px solid var(--line); border-radius:4px; }
figcaption { font-size:13px; color:#4A5A75; margin-top:10px; line-height:1.6; }
blockquote { margin:16px 0; padding:10px 18px; border-left:3px solid var(--line);
             color:#44536B; background:#FAFBFD; }
a { color:var(--blue); text-decoration:none; }
@media print { body{background:#fff;padding:0} .page{box-shadow:none;border:none;padding:0;
            max-width:none} }
"""


def embed_images(html: str) -> str:
    """Replace relative figure references with inline base64 data URIs."""

    def repl(match: re.Match) -> str:
        tag, src = match.group(1), match.group(2)
        path = (BASE / src).resolve()
        if not path.exists():
            return match.group(0)
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'{tag} src="data:image/png;base64,{data}"'

    return re.sub(r'(<img\s[^>]*?)src="([^"]+)"', repl, html)


def main() -> None:
    text = MD.read_text(encoding="utf-8")
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
        extension_configs={"md_in_html": {}},
    )
    body = embed_images(body)
    doc = f"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Intelligent Quoridor Player — Project Report</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
<header class="cover">
  <div class="k">AI310 / CS361 — END-OF-SEMESTER PROJECT</div>
  <h1>Final Report</h1>
  <p class="sub">Intelligent Quoridor Player using Minimax, Alpha-Beta Pruning and Shortest-Path Heuristics</p>
  <p class="meta">Fall Semester 2026–2027 — 9×9 board — Python and Pygame</p>
</header>
{body}
</div>
</body>
</html>
"""
    OUT.write_text(doc, encoding="utf-8")
    print("wrote", OUT, f"({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
