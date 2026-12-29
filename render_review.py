"""Generate a standalone viewer for a recorded replay."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render(report, output, *, source):
    data = json.loads(report.read_text(encoding="utf-8"))
    template = (HERE / "reviewer_template.html").read_text(encoding="utf-8")
    assert template.count("__DATA__") == template.count("__SOURCE__") == 1
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    output.write_text(template.replace("__SOURCE__", source).replace("__DATA__", payload), encoding="utf-8")


if __name__ == "__main__":
    render(HERE / "reviewer/report.json", HERE / "review.html", source="Repository snapshot")
