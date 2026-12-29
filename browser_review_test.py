"""Optional real local Chromium smoke check. Requires Playwright; no web calls."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--chromium",default="/tmp/chromium")
p.add_argument("--inline", action="store_true", help="Test HTML contents without file navigation")
p.add_argument("--run-dir", type=Path, help="Directory created by review_demo.py")
p.add_argument("--out",type=Path)
args=p.parse_args()
directory = args.run_dir.resolve() if args.run_dir else here / "reviewer"
html = (directory if args.run_dir else here) / "review.html"
report = json.loads((directory / "report.json").read_text(encoding="utf-8"))
args.out = args.out or directory / "screens"
args.out.mkdir(parents=True,exist_ok=True)
expected={"complete":"ALLOW","partial":"HOLD","future":"HOLD","missing-renderer":"HOLD","wrong-query":"HOLD","fresh":"ALLOW"}
with sync_playwright() as pw:
    for name,view in [("desktop",{"width":1440,"height":1000}),("mobile",{"width":390,"height":844})]:
        browser=pw.chromium.launch(executable_path=args.chromium,args=["--no-sandbox","--disable-gpu","--single-process"])
        page=browser.new_page(viewport=view,is_mobile=name=="mobile",has_touch=name=="mobile")
        errors=[]; requests=[];page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda r:requests.append(r.url))
        if args.inline:
            page.set_content(html.read_text(encoding="utf-8"))
        else:
            page.goto(html.as_uri())
        assert page.evaluate("D") == report, "Viewer differs from selected report.json"
        if args.run_dir:
            assert page.locator("#run-id").inner_text() == report["proofs"]["fresh"]["bundle"]["receipt"]["receiptId"]
        assert page.locator("#scenario-verdict").inner_text()=="ALLOW"
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        for case,verdict in expected.items():
            page.locator('button[data-id="'+case+'"]').click()
            assert page.locator("#scenario-verdict").inner_text()==verdict
            assert page.locator("#checks li").count()==6
        page.locator('button[data-id="wrong-query"]').click()
        assert "Knolo integrity" in page.locator("#checks").inner_text()
        assert "Question binding" in page.locator("#scenario-summary").inner_text()
        page.locator('details').first.locator("summary").click()
        assert 'orchard rainfall telescope' in page.locator("#receipt").inner_text()
        page.screenshot(path=str(args.out/(name+"-hold.png")),full_page=True)
        page.locator('button[data-id="complete"]').click()
        page.screenshot(path=str(args.out/(name+"-allow.png")),full_page=True)
        assert not errors,errors
        assert all(x.startswith("file:") for x in requests),requests
        print(name+": all 6 scenario verdicts, real receipt detail, layout, zero page errors, no network requests")
        browser.close()
