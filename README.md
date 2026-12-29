# Verified Agent Handoff

**The next agent should receive the approved changes, not the entire history.**

A fictional library is migrating a label-printing workflow. Three agents have conflicting memories: the old label format, a newer supported format, and an unsupported future format. Sending only the newer format is still incomplete: the renderer depends on the format. The demo runs three independent checks before a second agent retrieves the handoff.

| Stage | Actual local result |
|---|---|
| ContextFirewall | Real deterministic check functions allow the supported format, reject the stale and unsupported records. |
| Memory-PR | Real Relate graph review blocks a partial format change with `stale-derivation`. Updating the renderer alongside the format passes. |
| Knolo | A skills-only V5 pack contains only the reviewed current values. A second process gets an actual stdio MCP result and exports a portable receipt. |
| Independent verification | `knolo receipt verify` returns `ok: true`, `integrity: record-and-replay`, `decision: allow`. `knolo receipt cite` binds the receipt to the image. A changed copy of the image is refused. |

This is a new reusable integration example, not a change to either project's core. All records and fixtures are original synthetic examples. The ContextFirewall stage uses the actual four check functions with LLM adjudication disabled, not the full Cognee ingestion or hosted API. Memory-PR uses a temporary disk-backed vault and its actual review engine; it does not open a real pull request. Knolo does not call a model, and the receiver is an MCP client harness rather than an LLM. A receipt verifies retrieved knowledge integrity and replay, not factual truth, approval authority, or real-world deployment safety.

## Run the reviewer demo

With Node 24, npm and Python 3.12 on Linux, install once and run from this checkout.
The reviewer command uses only the Python standard library and local npm packages.

```sh
npm ci --ignore-scripts --no-audit --no-fund
python3 review_demo.py --out ../handoff-run
```

Open the printed **local review.html**. Match its replay ID to the terminal, then
select **A valid receipt for an unrelated question**. The orchard query verifies
but returns zero hits for the library handoff. Compare **Fresh receiver, same
approved handoff** to see why the current label format and renderer pass together.
Expect two ALLOW and four HOLD decisions. Both outcomes are dry runs.

Each run needs a new directory. It contains the standalone viewer, `report.json`
with verify/cite outputs, and `fresh.receipt.json` and `unrelated.receipt.json`.
The command mounts the existing image, checks three receipts and runs nine tests
on these results before rendering. Producer observations and the retained receipt
come from `evidence/`. The repository's root viewer and `reviewer/` stay unchanged.
After an interrupted run choose another directory.

Optional Playwright check with an installed Chromium browser:

```sh
python3 browser_review_test.py --run-dir ../handoff-run --chromium /path/to/chromium
```

This compares the full embedded report with the run's JSON and saves desktop
and mobile screenshots in the run's `screens/` folder. Add `--inline` to test
HTML contents without testing file navigation.

## Inspect the evidence

- `evidence/review.json` — 1 of 3 candidate memories passed; partial change blocked; complete change allowed.
- `evidence/skills/library-label-handoff/SKILL.md` — the generated skills-only handoff.
- `evidence/skills.v5` and `evidence/policy.json` — the transferable image and its read/query policy.
- `evidence/handoff.receipt.json` — actual caller-redacted portable query receipt.
- `evidence/verify.json`, `evidence/cite.json` — CLI verification and citation outputs.
- `evidence/summary.json` — observed checks and both pins.

The tested image SHA-256 is `7f2e818ec4a7adb4234aefdd6774448e2e1c198c621245c548645db2952d7fae`; state root is `sha256-8a847c3f156452bcda0933c4bf8e651867a8b111c9492d99e0a5c33857dcbe2d`. Two independent runs built the same byte and state pins with different query receipt IDs; the retained receipt is the second run.

### Verify the retained evidence

Node 24.24.0, npm 11.21.3 tested. Initial dependency installation uses the public npm registry; subsequent commands use only local files.

```sh
npm ci --ignore-scripts --no-audit --no-fund
node_modules/.bin/knolo receipt verify evidence/handoff.receipt.json --pack evidence/skills.v5
node_modules/.bin/knolo receipt cite evidence/handoff.receipt.json --pack evidence/skills.v5
```

### Reproduce the complete handoff

Python 3.12.16 and Git 2.56 tested. Use an isolated working directory; clone the two MIT-licensed upstream projects at their verified commits, then install dependencies before running the offline demo. Never put actual agent memories, credentials, or customer data in this example.

```sh
git clone https://github.com/himanshu748/memory-pr.git ../memory-pr
git -C ../memory-pr checkout 578bb2bbbc2201d078b2c2ea5440c5c0f3c7b935
git clone https://github.com/himanshu748/ContextFirewall.git ../contextfirewall
git -C ../contextfirewall checkout cd59961aa7a4fe97e0e026cd4f2e02904f09dd9a
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock.txt
.venv/bin/pip install --no-deps ../memory-pr
npm ci --ignore-scripts --no-audit --no-fund
mkdir -p run-evidence
PYTHONPATH=../contextfirewall/backend .venv/bin/python producer.py run-evidence
.venv/bin/python receiver.py run-evidence
```

Use a new `run-evidence` directory each time. The producer stops if the approved candidate or graph verdict differs. The receiver starts Knolo with a fresh temporary home and copied image, checks the pin, verifies the real MCP hits exclude stale/unsupported content, records and verifies receipts, and tests rejection of a changed image. The demo has no application telemetry, cloud calls, model costs, published hubs, or deployment. Only dependencies were downloaded. On Windows, use the documented commands from a POSIX shell/WSL; native Windows execution has not been tested.

## Reviewer lab — a verified receipt is necessary, not sufficient

Open [review.html](review.html) directly from this checkout (no install, account, server, network request or model required). The standalone page is a **viewer of recorded real evidence, not a live verifier**. It displays six scenarios and exposes the complete archived and fresh receipts, CLI verify/cite outputs, actual replayed MCP hits, and recorded ContextFirewall and Memory-PR decisions.

The new receiver gate preserves the original skills-only image, policy, pin, receipt and producer records byte-for-byte. A new isolated local mount replays the approved query and obtains an unrelated, zero-hit query. Both newly exported caller-redacted receipts **really pass** local CLI verify/cite, as does the archived receipt. The retained and fresh intended query have identical result roots despite distinct receipt IDs. The unrelated receipt has a different question/result root, so the consumer must hold even though integrity passes.

| Scenario | Knolo receipt integrity | Local review |
|---|---|---|
| Complete supported format + renderer | PASS | ALLOW |
| New format + stale renderer | PASS | HOLD |
| Unsupported future format | PASS | HOLD |
| Missing renderer | PASS | HOLD |
| Coherent pair with unrelated zero-hit receipt | PASS | HOLD |
| Fresh intended query, same current facts | PASS | ALLOW |

The consumer checks exact question binding, actual returned byte ranges and state/plan/result roots, approved fixture text, ContextFirewall selection, Memory-PR dependency review and exact complete scope. The new proof runner re-verifies actual CLI receipts rather than trusting HTML or arbitrary caller-supplied verification claims. These are synthetic deterministic teaching cases, not real approval authority or a production security gate.

For a fresh run use [the reviewer demo](#run-the-reviewer-demo). The following
files describe the **archived snapshot**. Running `python3 -m unittest -v review_gate_test.py`
checks this snapshot. The lower-level `review_gate.py` and `render_review.py`
commands with no arguments overwrite the checked-in report files and viewer.

- [reviewer/report.json](reviewer/report.json): all actual CLI outputs, MCP hits and per-case decisions.
- [Fresh receipt](reviewer/fresh.receipt.json) · [Unrelated receipt](reviewer/unrelated.receipt.json): actual newly exported receipts for the same original pinned image.
- `review_gate_test.py`: nine tests, including all 18 combinations of six proposed handoffs and three actual receipts, cross-checks of exact pin and result-root, wrong CLI-result binding, mismatched byte ranges, wrong producer record and extra facts.
- Optional browser smoke: `python3 browser_review_test.py --chromium /path/to/chromium` with Playwright installed. It opens a local file, exercises all six cases on desktop/mobile and checks no network requests or page errors.

The original producer and receiver remain reproducible using the commands above. Fresh local Knolo replay and consumer tests do not independently re-run upstream producers unless the pinned Python dependencies are also installed and `producer.py` is run separately.

## Challenge context and acknowledgments

[Knolo Open-Source Challenge #294](https://github.com/HiveForensics-AI/knolo-core/issues/294), lane 3 (original reusable knowledge pack): this example combines ContextFirewall and Memory-PR with the published Knolo `@knolo/cli` 6.2.11, `@knolo/box` 0.1.2, `@knolo/mcp` 0.2.4. Transitive versions are locked in `package-lock.json`. The repository includes no copied upstream source code; the upstream libraries are installed separately under their own license terms, and no LLM provider is required. The original example is licensed under Apache-2.0. Development and verification were performed with AI coding assistance; the human entrant is responsible for submission and confirming licensing.
