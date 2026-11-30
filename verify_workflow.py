"""Run the publication gate against valid and deliberately broken inputs."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
from check import validate

ROOT = Path(__file__).resolve().parent


def main():
    content = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
    sources = json.loads((ROOT / 'sources.json').read_text(encoding='utf-8'))
    draft = deepcopy(content)
    draft['slides'][3]['concepts'] = ['toolz']
    draft_errors = validate(draft, sources)
    assert draft_errors == ['投影片 4 缺少有效概念'], draft_errors
    draft['slides'][3]['concepts'] = content['slides'][3]['concepts']
    errors_after_fix = validate(draft, sources)
    assert not errors_after_fix, errors_after_fix

    concepts = {c['id']: c for c in draft['concepts']}
    ids = {sid for cid in draft['slides'][3]['concepts']
           for sid in concepts[cid]['sources']}
    assert ids == {'S03', 'S04'}, ids
    report = {
        'tested_at': datetime.now().astimezone().isoformat(timespec='seconds'),
        'kind': 'controlled input test',
        'slide': 4,
        'test_value': ['toolz'],
        'rejected_before_render': draft_errors,
        'corrected_concepts': draft['slides'][3]['concepts'],
        'sources_reached': sorted(ids),
        'errors_after_fix': errors_after_fix,
    }
    path = ROOT / 'execution-log.json'
    log = json.loads(path.read_text(encoding='utf-8'))
    log['slide_reference_test'] = report
    path.write_text(json.dumps(log, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
