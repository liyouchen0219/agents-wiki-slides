import json
from html import escape as h
from pathlib import Path
from check import validate

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs'
OUT.mkdir(exist_ok=True)
DATA=json.loads((ROOT/'content.json').read_text(encoding='utf-8'))
SOURCES=json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))
assert not validate(DATA,SOURCES)
C={c['id']:c for c in DATA['concepts']}

def shell(title,body,extra=''):
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)}</title><link rel="stylesheet" href="style.css"></head><body><header><a href="index.html">AI Agents 入門</a><nav><a href="slides.html">教學簡報</a><a href="wiki.html">LLM Wiki</a><a href="workflow.html">流程與實測</a></nav></header>{body}{extra}<footer>交大 314515017 醫電所碩二 李宥辰 · Codex 協助整理，來源可逐項查核</footer></body></html>'''

def write(name,title,body,extra=''):
    (OUT/name).write_text(shell(title,body,extra),encoding='utf-8')

def refs(ids):
    return ' '.join(f'<a href="source-{sid}.html">{sid}</a>' for sid in ids)

summary={
'S01':'本文用固定流程與模型動態決策區分兩類系統，介紹 routing、orchestrator-worker 和 evaluator-optimizer。也提醒工具描述、回饋與停止條件的重要性。本文發表於 2024 年，取其設計觀念，工具細節以當前文件核對。',
'S02':'Agent 結合模型決策與行動能力，朝目標執行任務。教材把工具與環境互動作為基本構件，也提到不同 Agent 的自主程度可以不同。',
'S03':'每輪包含決策、行動與觀察。工具回傳的結果進入後續輸入，讓系統修正下一步。教材用天氣查詢示範完整循環。',
'S04':'工具是外部函式或服務，需向模型描述用途與參數。模型產生呼叫後，執行環境負責實際運算並回傳觀察。',
'S05':'文件以程式範例說明工作流程、路由、平行處理與 evaluator-optimizer 迴圈。檢查結果可以決定結束或重新生成。',
'S06':'interrupt 可暫停流程並保存狀態，等待外部輸入後恢復。恢復時節點會從開頭重新執行，因此前段副作用需注意重複執行。'}

write('index.html','AI Agents 入門', '''<main class="home"><p class="eyebrow">LLM Wiki 教學專案</p><h1>AI 如何決定<br>下一步？</h1><p class="lead">從工具、觀察與回饋開始，理解 AI Agents 的基本設計。</p><p><a class="button" href="slides.html">開始 11 頁教學簡報 ↗</a></p><div class="grid"><a class="tile" href="wiki.html"><h2>六篇資料，六個概念</h2><p>摘要、相關概念與原始來源互相連結。</p></a><a class="tile" href="workflow.html"><h2>看流程與實際檢查</h2><p>從先討論到 ingest、查詢、審查與發布。</p></a></div></main>''')

cards=''.join(f'<article class="tile"><h2><a href="concept-{c["id"]}.html">{h(c["title"])}</a></h2><p>{h(c["text"])}</p><p>來源 {refs(c["sources"])}</p></article>' for c in C.values())
table=''.join(f'<tr><td><a href="source-{s["id"]}.html">{s["id"]}</a></td><td>{h(s["title"])}</td><td>{s["status"]}</td><td>{s["chars"]:,}</td></tr>' for s in SOURCES)
write('wiki.html','LLM Wiki 概念索引',f'<main><p class="eyebrow">持續整理的知識庫</p><h1>AI Agents Wiki</h1><p class="lead">六篇官方來源先整理為摘要，再合併成六個互相連結的概念。</p><div class="grid">{cards}</div><h2>來源匯入清單</h2><div class="table"><table><tr><th>ID</th><th>官方資料</th><th>HTTP</th><th>正文長度</th></tr>{table}</table></div><p>擷取時間與雜湊保存在各來源頁，原始擷取文字留在本機 raw/，可用 ingest.py 重新取得。查詢只使用已匯入的概念與來源摘要。</p><form id="search"><label for="q">查詢 Wiki 概念</label><input id="q" placeholder="例如 工具、停止、Reflection"><button>查詢</button></form><div id="results" aria-live="polite"></div><p>此處以關鍵字搜尋已整理的 Wiki，LLM 的摘要與教學整合在本次 Codex 對話完成。</p></main>', '<script src="wiki-search.js"></script>')

for c in C.values():
    slides=[str(i) for i,s in enumerate(DATA['slides'],1) if c['id'] in s['concepts']]
    related=' '.join(f'<a href="concept-{x}.html">{h(C[x]["title"])}</a>' for x in c['related'])
    write('concept-'+c['id']+'.html',c['title'],f'<main class="reading"><p class="eyebrow">Wiki 概念</p><h1>{h(c["title"])}</h1><p class="lead">{h(c["text"])}</p><h2>自編教學例子</h2><p>{h(c["example"])}</p><h2>證據來源</h2><p>{refs(c["sources"])}</p><h2>相關概念</h2><p>{related}</p><h2>使用這個概念的投影片</h2><p>{"、".join(slides)}</p><a href="wiki.html">返回 Wiki 索引</a></main>')

for s in SOURCES:
    back=' '.join(f'<a href="concept-{c["id"]}.html">{h(c["title"])}</a>' for c in C.values() if s['id'] in c['sources'])
    write('source-'+s['id']+'.html',s['title'],f'<main class="reading"><p class="eyebrow">來源摘要 {s["id"]}</p><h1>{h(s["title"])}</h1><p class="lead">{h(summary[s["id"]])}</p><p><a href="{h(s["url"])}">開啟官方原文 ↗</a></p><h2>Ingest 紀錄</h2><p>HTTP {s["status"]}，正文 {s["chars"]:,} 字元</p><p>UTC {h(s["fetched_at"])}</p><p class="hash">SHA256 {s["sha256"]}</p><h2>使用此來源的概念</h2><p>{back}</p><a href="wiki.html">返回 Wiki 索引</a></main>')

def blocks(labels):
    return '<div class="flow">'+''.join('<span>'+h(label)+'</span>' for label in labels)+'</div>'

visuals={
'cover':'<div class="orbit"><b>目標</b><b>模型決策</b><b>工具與環境</b><b>觀察回饋</b></div>',
'compare':'<div class="grid"><div class="tile"><h2>固定流程</h2><p>開發者定義主要路徑</p></div><div class="tile"><h2>動態決策</h2><p>模型依觀察選下一步</p></div></div>',
'cycle':blocks(['目標','選擇行動','執行工具','觀察結果','完成或再一輪']),
'tool':blocks(['工具名稱與參數','外部程式執行','結果或錯誤']),
'reflection':blocks(['草稿','來源與標準檢查','具體意見','修訂或停止']),
'plan':blocks(['教學目標','拆解子任務','執行與補查']),
 'three': """<div id="agent-demo" class="tile">
<h2>試走一輪：誰負責執行工具？</h2>
<p>教學模擬。觀察決定下一步，最多兩輪查詢。</p>
<label for="demo-route">選擇情境</label>
<select id="demo-route"><option value="retry">第二輪找到教材</option><option value="stop">第二輪仍缺資料</option></select>
<div class="demo-controls"><button data-advance>執行下一步</button><button data-reset>重來</button></div>
<ol aria-live="polite"></ol>
<p>依據 <a href="source-S03.html">S03 行動循環</a>、<a href="source-S04.html">S04 工具教材</a></p>
</div>""",
'stop':blocks(['成功 → 完成','需決策 → 暫停','兩輪失敗 → 待補']),
'provenance':blocks(['S01–S06 來源','六個 Wiki 概念','11 張投影片']),
'quiz':'''<div class="quiz"><details><summary>工具由哪個部分執行？</summary><p>外部執行環境。模型提出呼叫，程式回傳觀察。</p></details><details><summary>來源不足時，檢查要移到哪裡？</summary><p>在寫入 Wiki 之前檢查來源正文，在產生簡報大綱之前檢查概念引用。</p></details><details><summary>兩輪檢查仍失敗怎麼辦？</summary><p>停止並標記待補，保留錯誤紀錄，避免無限重試。</p></details></div>'''
}
sections=[]
for i,s in enumerate(DATA['slides'],1):
    points=''.join('<li>'+h(p)+'</li>' for p in s['points'])
    links=' '.join(f'<a href="concept-{x}.html">{h(C[x]["title"])}</a>' for x in s['concepts'])
    sections.append(f'<section class="slide" id="s{i}" aria-label="第 {i} 頁"><div class="slide-head"><span>{i:02d} / 11</span><span>AI Agents 入門</span></div><h1>{h(s["title"])}</h1><p class="lead">{h(s["lead"])}</p><div class="slide-content"><ul>{points}</ul>{visuals[s["visual"]]}</div><p class="citation">Wiki 依據　{links}</p></section>')
write('slides.html','AI Agents 入門教學簡報','<main class="deck">'+''.join(sections)+'</main><div class="controls"><button id="prev">上一頁</button><output id="position" aria-live="polite"></output><button id="next">下一頁</button></div>','<script src="slides.js"></script><script src="agent-demo.js"></script>')

graph = """
<ol class="workflow-steps">
<li><b>討論</b>　確認主題、初學者需求與教學目標。</li>
<li><b>逐篇擷取與正文檢查</b>　通過才寫入快取。失敗回到擷取，三次不通過即停止。</li>
<li><b>整理並查詢 Wiki</b>　產出來源摘要和概念頁，由教學問題找對應概念。</li>
<li><b>核對大綱與引用</b>　引用無效時，退回查詢 Wiki 或修訂該頁草稿，重新檢查。</li>
<li><b>建置 HTML 與驗收</b>　檢查通過才建置。若瀏覽操作有誤，修正後重建。</li>
</ol>"""
mapping=''.join(f'<tr><td>{i}</td><td>{h(s["title"])}</td><td>{", ".join(s["concepts"])}</td><td>{refs(sorted(set(sid for x in s["concepts"] for sid in C[x]["sources"])))}</td></tr>' for i,s in enumerate(DATA['slides'],1))
write('workflow.html','流程、實測與反思',f'''<main><p class="eyebrow">2026/11/30 驗證紀錄</p><h1>從來源到教學</h1><h2>先討論，後生成</h2><p>先討論主題、對象與資料範圍，選定 AI Agents 入門後才建立概念頁與簡報。讀者設定為初學者，目標是理解行動循環、三種設計與停止條件。</p>{graph}<h2>重複與退回路徑</h2><p>逐篇來源執行取得與正文檢查。失敗時最多重試兩次或改用可讀的官方資料。每個概念都經過來源覆蓋檢查，缺少來源則回到查詢或補資料。逐張檢查投影片是否連到有效概念，缺漏就修訂。HTML 最後檢查換頁、版面與引用連結。</p><h2>實際執行紀錄</h2><table><tr><th>節點</th><th>觀察結果</th></tr><tr><td>來源取得</td><td>六篇 AI Agents 官方來源重新擷取成功，均為 HTTP 200，並通過正文檢查。</td></tr><tr><td>Wiki ingest</td><td>六份正文、六份來源摘要、六個概念頁，含時間、正文長度與 SHA256。</td></tr><tr><td>概念檢查</td><td>六個概念都有有效來源，相關概念 ID 均存在。</td></tr><tr><td>投影片對應</td><td>11 / 11 張都有概念 ID，六篇來源都能由概念追溯。</td></tr></table><p>瀏覽測試通過 11 頁按鈕換頁、左右鍵、三個 Wiki 查詢及 390px 手機寬度，瀏覽器 JavaScript 錯誤為 0。<a href="https://github.com/liyouchen0219/agents-wiki-slides/blob/main/execution-log.json">查看本次執行紀錄</a></p><h2>反思與 workflow 調整</h2><p>最需要防錯的是「來源取得」節點。我用 S04（工具教材）做受控測試：第一次模擬 HTTP 200 但只回傳 7 個字元，檢查拒絕後重試，第二次用已擷取的正式正文通過。另一個案例連續三次收到短正文，流程停止。真實六篇重抓皆成功，因此只以受控測試說明故障路徑。</p><p>原本在讀取後的檢查程式才確認關鍵字，現在把 HTTP、正文長度與主題關鍵字一起放進擷取迴圈，在寫入快取和整理 Wiki 前執行。建置前再檢查 Wiki 概念及來源引用。HTTP 200 與關鍵字只驗證擷取可用性，摘要是否忠實仍由 Codex 對照原文審查。此流程由 Codex 做來源整合，Python 做規則檢查與 HTML 輸出，網站本身使用已整理好的 Wiki。</p><h2>引用錯誤復現與修訂</h2>
<p>用第 4 頁的草稿副本測試。將概念 ID 改為不存在的 toolz，建置前檢查回報「投影片 4 缺少有效概念」。恢復 tools、loop 後重跑，錯誤為 0，且可追溯 S03 與 S04。此案例是刻意放入錯誤的測試，正式投影片使用正確引用。</p>
<p><a href="slides.html#s7">開啟第 7 頁互動案例</a>，可以操作「找到教材」與「達到查詢上限」兩條路徑。</p>
<h2>本次 Wiki 查詢</h2><p>問題一「Agent 和固定流程如何區分？」查 agent，對應 S01、S02。問題二「誰執行工具？」查 tools 與 loop，對應 S03、S04。問題三「何時暫停？」查 safety，對應 S01、S06。三個查詢結果用來安排第 2、4、8 張。</p><h2>Wiki 與投影片對應</h2><div class="table"><table><tr><th>頁</th><th>主題</th><th>概念 ID</th><th>來源</th></tr>{mapping}</table></div><h2>AI 使用說明</h2><p>OpenAI Codex 協助討論、讀取來源、整理 Wiki、撰寫簡報、檢查與發布。教學情境為自編例子，來源摘要為轉述。工具欄位與文件版本可能更新，可由各來源頁回查原文。</p></main>''')

(OUT/'wiki-search.js').write_text('const concepts='+json.dumps(DATA['concepts'],ensure_ascii=False)+''';document.getElementById('search').addEventListener('submit',e=>{e.preventDefault();let q=document.getElementById('q').value.trim().toLowerCase();let list=concepts.filter(c=>(c.title+c.text+c.id).toLowerCase().includes(q));let box=document.getElementById('results');box.replaceChildren();for(let c of list){let p=document.createElement('p'),a=document.createElement('a');a.href='concept-'+c.id+'.html';a.textContent=c.title;p.append(a);box.append(p)}if(!list.length)box.textContent='沒有符合的概念，請換個關鍵字。'});''',encoding='utf-8')
(OUT/'slides.js').write_text('''const slides=[...document.querySelectorAll('.slide')];let current=0;function show(n){current=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,i)=>s.hidden=i!==current);document.getElementById('position').textContent=(current+1)+' / '+slides.length;document.getElementById('prev').disabled=current===0;document.getElementById('next').disabled=current===slides.length-1;history.replaceState(null,'','#s'+(current+1))}document.getElementById('prev').onclick=()=>show(current-1);document.getElementById('next').onclick=()=>show(current+1);document.addEventListener('keydown',e=>{if(['INPUT','TEXTAREA','SUMMARY','BUTTON','A'].includes(document.activeElement.tagName))return;if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();show(current+1)}if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();show(current-1)}});show((parseInt(location.hash.slice(2))||1)-1);''',encoding='utf-8')
(OUT/'.nojekyll').touch()
print('Built 11 slides, 6 concepts, 6 source summaries and workflow')
