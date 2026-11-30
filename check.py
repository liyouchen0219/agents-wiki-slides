import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
EXPECTED = {'S01':'workflow','S02':'agent','S03':'observation','S04':'tool','S05':'workflow','S06':'interrupt'}

def usable_source(sid, status, text):
    return status == 200 and len(text) >= 300 and EXPECTED[sid] in text.lower()

def validate(data, sources):
    errors = []
    source_ids = {s['id'] for s in sources}
    concepts = {c['id']: c for c in data['concepts']}
    if len(source_ids) < 5:
        errors.append('至少五篇成功來源')
    for s in sources:
        raw = ROOT / 'raw' / (s['id']+'.txt')
        text = raw.read_text(encoding='utf-8') if raw.exists() else ''
        if not usable_source(s['id'], s['status'], text):
            errors.append('正文檢查失敗 '+s['id'])
    for c in concepts.values():
        if not c['sources'] or not set(c['sources']) <= source_ids:
            errors.append('概念缺少有效來源 '+c['id'])
        if not set(c['related']) <= concepts.keys():
            errors.append('概念連結無效 '+c['id'])
    for i,s in enumerate(data['slides'],1):
        if not s['concepts'] or not set(s['concepts']) <= concepts.keys():
            errors.append(f'投影片 {i} 缺少有效概念')
    return errors

if __name__ == '__main__':
    data = json.loads((ROOT/'content.json').read_text(encoding='utf-8'))
    sources = json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))
    errors = validate(data,sources)
    record = dict(time=datetime.now(timezone.utc).isoformat(),sources=len(sources),concepts=len(data['concepts']),slides=len(data['slides']),errors=errors)
    (ROOT/'checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(record,ensure_ascii=False))
    raise SystemExit(bool(errors))
