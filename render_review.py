"""Generate a single offline HTML review report from the actual replay artifact."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
data=json.loads((HERE/"reviewer/report.json").read_text(encoding="utf-8"))
template=(HERE/"reviewer_template.html").read_text(encoding="utf-8")
assert template.count("__DATA__")==1
payload=json.dumps(data,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
(HERE/"review.html").write_text(template.replace("__DATA__",payload),encoding="utf-8")
