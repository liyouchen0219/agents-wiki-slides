# AI Agents 入門 LLM Wiki 與 HTML 教學簡報

交大 314515017 醫電所碩二 李宥辰

六篇官方資料經過實際擷取，由 Codex 整理來源摘要、六個概念頁，再依概念生成 11 頁教學簡報。讀者可由投影片的 Wiki 連結回到來源。

執行 `python ingest.py` 重新取得來源，再執行 `python check.py` 和 `python build.py`。擷取需要 requests 和 beautifulsoup4。raw/ 為本機擷取快取，公開成果提供原文連結、摘要、時間與 SHA256。

GitHub Pages 的 main /docs 提供 slides.html、wiki.html 與 workflow.html。LLM 整理由本次 Codex 對話完成，重建 HTML 使用既有 content.json。來源正文關鍵字檢查不等同於語意正確性，仍需閱讀原文。

先討論、後生成的主題選擇保存在 content.json 的 discussion。workflow.html 記錄實測及反思。開發規則見 AGENTS.md。
