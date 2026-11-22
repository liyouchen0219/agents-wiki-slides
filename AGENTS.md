# AI Agents 入門 Wiki

先討論題目、讀者與教學目標，再 ingest 原始資料。使用者在討論中選定 AI Agents 入門。

raw/ 存放擷取文字，sources.json 記錄來源、時間與 SHA256。content.json 是 Codex 閱讀來源後整理的概念與投影片。docs/ 是網站成果。build.py 產生頁面與對應表，check.py 驗證引用和來源擷取。

新增來源時先檢查 HTTP、正文長度與預期關鍵字，失敗來源不可納入計數。每個概念必須含 sources 和 related，每張投影片必須含 concepts。推論和自編教學案例要標明。避免把固定流程誤寫為完全自主 Agent。

查詢 Wiki 時先挑概念 ID，再讀相關來源摘要，最後產生含引用的答案。修訂時回寫概念與變更紀錄。發布前執行 python check.py 及 python build.py，另檢查桌機、手機和鍵盤換頁。來源失敗最多重試兩輪，仍失敗則換來源或停止。內容審查最多兩輪，保留未解決項目。

本專案的 LLM 整理由本次 Codex 對話執行。Python 負責擷取、檢查與輸出 HTML。瀏覽網站與重建 HTML 不會再次呼叫模型。
