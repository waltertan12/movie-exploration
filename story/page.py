"""Write the single-file, offline story-path page. Usage: write_page(data, Path("out.html"))."""
import json
import re
from pathlib import Path

TEMPLATE = Path(__file__).with_name("page.template.html")


def _json_for_script(data: dict) -> str:
    # "<" as < keeps "</script>", "<!--" and friends inert inside the script tag.
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def write_page(data: dict, out: Path, template: Path = TEMPLATE) -> None:
    from plotly.offline import get_plotlyjs

    values = {"PLOTLY": get_plotlyjs(), "DATA": _json_for_script(data)}
    # Hosts can reject a literal U+FFFD as broken text. Plotly has one, and the escape means the same in JS and JSON.
    values = {k: v.replace("\ufffd", "\\ufffd") for k, v in values.items()}
    # One pass, so text inside the data or the library is never treated as a placeholder.
    html = re.sub(r"/\*@(PLOTLY|DATA)@\*/", lambda m: values[m.group(1)], template.read_text("utf-8"))
    Path(out).write_text(html, "utf-8")
