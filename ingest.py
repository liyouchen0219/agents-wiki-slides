import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup
from check import usable_source

ROOT = Path(__file__).resolve().parent
SOURCES = [
    ('S01', 'Anthropic · Building effective agents', 'https://www.anthropic.com/research/building-effective-agents', '工作流程、代理與評估修訂'),
    ('S02', 'Hugging Face · What is an Agent?', 'https://huggingface.co/learn/agents-course/en/unit1/what-are-agents', '模型、目標與行動'),
    ('S03', 'Hugging Face · Agent cycle', 'https://huggingface.co/learn/agents-course/en/unit1/agent-steps-and-structure', '規劃行動觀察循環'),
    ('S04', 'Hugging Face · Tools', 'https://huggingface.co/learn/agents-course/en/unit1/tools', '工具說明與外部執行'),
    ('S05', 'LangGraph · Workflows and agents', 'https://docs.langchain.com/oss/python/langgraph/workflows-agents', '路由與評估迴圈'),
    ('S06', 'LangGraph · Interrupts', 'https://docs.langchain.com/oss/python/langgraph/interrupts', '中斷、狀態與人工確認'),
]

def fetch(source, get=requests.get):
    sid, title, url, topic = source
    attempts = []
    for _ in range(3):
        try:
            response = get(url, timeout=8)
            soup = BeautifulSoup(response.content, 'html.parser')
            main = soup.find('article') or soup.find('main') or soup.body
            if main:
                for item in main.select('script,style,nav'):
                    item.decompose()
            text = main.get_text('\n', strip=True) if main else ''
            accepted = usable_source(sid, response.status_code, text)
            attempts.append(dict(status=response.status_code, chars=len(text), accepted=accepted))
            if accepted:
                break
        except requests.RequestException as exc:
            attempts.append(dict(error=type(exc).__name__, accepted=False))
    else:
        raise ValueError(f'{sid}: no usable response after three attempts: {attempts}')
    return dict(id=sid, title=title, url=url, topic=topic,
                status=response.status_code, chars=len(text), attempts=attempts,
                sha256=hashlib.sha256(response.content).hexdigest(),
                fetched_at=datetime.now(timezone.utc).isoformat()), text

def ingest():
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(fetch, SOURCES))
    (ROOT / 'raw').mkdir(exist_ok=True)
    for record, text in results:
        (ROOT / 'raw' / (record['id'] + '.txt')).write_text(text, encoding='utf-8')
    return [record for record, _ in results]

if __name__ == '__main__':
    records = ingest()
    (ROOT / 'sources.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps([{'id':r['id'],'status':r['status'],'chars':r['chars']} for r in records]))
