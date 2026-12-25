"""Prepare an original, synthetic agent handoff using real upstream review functions."""
from __future__ import annotations
import asyncio
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from app.firewall.checks import contradiction_check, evidence_check, secret_check, staleness_check
from mempr.check import review_vaults
from mempr.memory import add_fact, recall
from mempr.rules import default_rules

ENTITY = 'library-labels'
SUBJECT = 'library-label format'
CANDIDATES = [
    dict(memory_id='old-format', subject=SUBJECT, text='Use label-format-v1.', created_at='2026-12-01', trust_score=.75, evidence_event_ids=['old-spec']),
    dict(memory_id='new-format', subject=SUBJECT, text='Use label-format-v2.', created_at='2026-12-02', trust_score=.95, evidence_event_ids=['new-spec','approval']),
    dict(memory_id='unsupported-format', subject=SUBJECT, text='Use label-format-v3.', created_at='2026-12-03', trust_score=.2, evidence_event_ids=[]),
]

async def filter_candidates():
    result = []
    for mem in CANDIDATES:
        checks = [secret_check(mem), staleness_check(mem, CANDIDATES),
                  await contradiction_check(mem, CANDIDATES, use_llm=False), evidence_check(mem)]
        result.append({'id': mem['memory_id'], 'passed': all(c.passed for c in checks),
                       'checks': {c.check: c.passed for c in checks}})
    assert [item['id'] for item in result if item['passed']] == ['new-format']
    return result

def build_fact(vault, predicate, value, source, **kw):
    return add_fact(vault, entity=ENTITY, predicate=predicate, value=value,
                    agent='synthetic-librarian',source=source,**kw)

def run(out: Path):
    firewall = asyncio.run(filter_candidates())
    with TemporaryDirectory(prefix='handoff-vault-') as temp:
        root = Path(temp)
        before = root/'before'
        old = build_fact(before,'format','label-format-v1','fixtures/label-spec-v1.md').removeprefix('Fact/')
        old_renderer = build_fact(before,'renderer','renderer-v1','fixtures/label-spec-v1.md',derived_from=[old]).removeprefix('Fact/')
        partial = root/'partial'; shutil.copytree(before,partial)
        new = build_fact(partial,'format','label-format-v2','fixtures/label-spec-v2.md',supersedes=[old]).removeprefix('Fact/')
        bad = review_vaults(before,partial,default_rules())
        assert bad.blocked and any(f.rule.id == 'stale-derivation' for f in bad.blocking)
        complete = root/'complete'; shutil.copytree(partial,complete)
        build_fact(complete,'renderer','renderer-v2','fixtures/label-spec-v2.md',supersedes=[old_renderer],derived_from=[new])
        good = review_vaults(before,complete,default_rules())
        assert not good.blocked, [f.rule.id for f in good.blocking]
        facts = recall(complete,ENTITY)
        current = {item['predicate']:item['value'] for item in facts}
        assert current == {'format':'label-format-v2','renderer':'renderer-v2'}, current
    # Only confirmed current synthetic values reach the distributable skill.
    target = out/'skills'/'library-label-handoff'; target.mkdir(parents=True, exist_ok=False)
    (target/'SKILL.md').write_text(f'''---
name: library-label-handoff
description: Approved format and renderer for the fictional library label project.
---
# Approved library label handoff
For the fictional library label project, use {current['format']} with {current['renderer']}.
The format and renderer must change together. The renderer depends on the approved format.
The source is the synthetic label-spec-v2.md fixture. This is a reviewed example, not production guidance.
''',encoding='utf-8')
    report={'synthetic': True,'contextfirewall_checks':firewall,
            'memory_pr_partial':{'blocked':bad.blocked,'rules':sorted({f.rule.id for f in bad.blocking})},
            'memory_pr_complete':{'blocked':good.blocked,'current':current}}
    (out/'review.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    run(Path(sys.argv[1]))
