# TrueRecall Memory Search (OpenClaw Skill)

**TrueRecall** 是一個為 OpenClaw 打造的「外掛級長期記憶大腦」。它由兩個模組緊密結合成：
1. **背景記憶紀錄器 (Watcher)**：隨時監聽你與 AI 的對話，化為 Embedding 向量存入資料庫。
2. **記憶讀取技能 (Skill)**：賦予 OpenClaw `q_search.py` 的超能力，讓它能隨時透過語意搜尋回憶過去跟你聊過的事情。

## 💡 推薦架構：NAS + Windows (Hybrid Architecture)

我們強烈推薦 **「NAS 記憶庫 + Windows 本地運算」** 的混合架構，達成完美的效能與容量平衡。

*   **大腦儲存區 (NAS - 例如 AS1102TL)**：
    使用 Docker 運行 [Qdrant](https://qdrant.tech/) 向量資料庫（僅需 極少 RAM），全天候 24/7 儲存與守護你的所有長期對話數據。
*   **算力與應用區 (Windows 本地)**：
    在你的本地電腦運行 OpenClaw、Ollama (處理 Embedding 向量轉換)、以及本技能的 **Watcher 背景程式**。

---

## 🛠️ 安裝與設定教學

### 步驟 1：部署你的 Qdrant (NAS 端)
在你的 NAS (或遠端伺服器) 上透過 Docker 啟用 Qdrant：
```bash
docker run -p 6333:6333 -p 6334:6334 \
    -v $(pwd)/qdrant_storage:/qdrant/storage:z \
    qdrant/qdrant
```

### 步驟 2：個人化設定與隱私保護 (Windows 端)
為了避免你的 NAS IP 或個人位址被推送到 Git 公開 Repo，本技能支援 **「本地設定檔」** 模式：

1.  在技能根目錄下找到 (或手動建立) `local_config.json`。
2.  填入你的私有設定：
    ```json
    {
      "qdrant_url": "http://192.168.0.111:6333",
      "ollama_url": "http://127.0.0.1:11434",
      "user_id": "你的名稱"
    }
    ```
3.  **隱私安全**：專案內建的 `.gitignore` 已經幫你排除了這個檔案，所以你可以放心地修改，它永遠不會被 `git push` 出去。

*(註：如果沒有 `local_config.json`，系統會自動使用腳本內的預設值。)*

### 步驟 3：建立資料庫索引 (提升效能)
這個系統支援多 Agent 隔離，但為了搜尋速度，我們需要建立 Payload 索引。
如果你有安裝 Git Bash 或 WSL，請執行：
```bash
./scripts/create_indexes.sh
```

### 步驟 4：啟動背景記憶守護進程
雙擊執行資料夾內的 `start_watcher.bat`。
這個腳本會自動尋找你 `.openclaw/agents/` 下所有的 Agent，並為它們各自啟動一個背景監聽器！
請把這個黑色視窗縮小，**不要關閉它**。

---

## 🤖 給 OpenClaw (給 AI 的說明)

一旦你將這個資料夾放在 `~/.openclaw/workspace/skills/` 下，OpenClaw 就會自動載入它！

**AI 會知道怎麼用嗎？**
完全不用擔心。這個技能自帶了專用的 `SKILL.md`，它會明白地告訴 OpenClaw 在面臨「以前說過的話」、「過去的紀錄」、「回憶上下文」等需求時，自動呼叫 `q_search.py` 腳本。

不僅如此，升級後的 `q_search.py` 具備了 **語意向量搜索 (Semantic Search)** 能力！即使你打字沒有剛好命中關鍵字，只要「意思相近」，它就能幫你把記憶翻找出來。

---

## 🔄 工具指令說明 (Tools & Scripts)

| 腳本檔案 | 說明 |
| :--- | :--- |
| `start_watcher.bat` | 一鍵啟動所有 Agent 的背景紀錄器 (Windows 用)。 |
| `scripts/q_search.py` | OpenClaw 呼叫的主力技能腳本（支援 `--agent` 過濾）。 |
| `scripts/realtime_qdrant_watcher.py` | 記憶紀錄器的核心引擎，會把 Markdown 轉換成向量。 |
| `scripts/backfill_memory.py` | 如果你有「安裝這個腳本之前」的對話檔案，可以用它手動匯入 NAS。 |
| `scripts/create_indexes.sh` | 建立跨 Agent 過濾的 Qdrant 高效索引。 |
