# claude-team-ops

**一套用 Claude Code 經營小團隊營運的「作業系統」範本。**

> A Claude Code-native operating system for running a small team's company ops.

三人(Founder / Dev-Partner / Ops-Partner)共用同一個 repo 作為公司的單一 source of truth：目標管理、週 Sprint 循環、個人 daily、retro 與 dashboard。Claude Code 是自動化引擎——讀 `CLAUDE.md` 後就知道流程，不用額外設定。

---

## 1. 這是什麼

`clone → 填 email → 開 claude` 就能跑一套完整的小型團隊營運流程：

- **目標層級**：Vision → Product Goal → Sprint → Daily
- **週 Sprint 循環**：週一 retro+plan、平日 daily、週日匯出對話
- **Retro chain**：Sprint 未達 → PG 對嗎？→ Vision 對嗎？
- **可控性 3 級規劃**：每個 plan item 標 ①/②/③ 控制程度，避免把等對方的事算進自己的 KVM
- **JSONL evidence**：pre-retro 用 Claude Code 留存的對話紀錄校正自報，不讓主觀敘事偏差影響 retro

---

## 2. 核心方法論

### Goal hierarchy

```
Company Vision / Mission
        ↓ 1–3 個月
Product Goal（metric-anchored KVM 表）
        ↓ 1 週
Sprint Goal
        ↓ 天
Daily items
```

Retro chain 往上觸發：Sprint 未達 → 先問 Product Goal 還對嗎 → 再問 Vision 還對嗎。避免低頭執行而方向早已偏移。

---

### Sprint loop（1 週）

| 時間 | 動作 |
|------|------|
| **週一上午** | 三人各自先跑 pre-retro → 10:00 全團隊 retro 大匯總 → AI 生 retro.md + plan 草稿 → 三人 review 定稿 |
| **週二–週六** | 各自 daily：說「daily」Claude 自動 follow-up 既有 items + capture 新事項 |
| **週日晚** | 各自匯出當 Sprint Claude Code 對話 → commit 到 `people/<name>/conversations/` |

---

### Daily protocol 重點

說「**daily**」即觸發：

1. Claude 確認你的 git email → 找對應 style.md
2. 逐項 follow-up：done / in-progress / blocked / 未動（要 evidence，不接受 vague「在做」）
3. 主動問：今天有對外 new commitment？新 lead？新 blocker？
4. 新事項分流：當週執行 → plan.md；跨週 → retro-candidates.md；client detail → clients/<client>/notes.md

**兩條能見度規矩（不可打破）：**

- **Deadline 當天 EOD MUST 更新狀態**（哪怕一行「做了 ✓ / 沒做到」），不能 dark。
- **當天決定 defer 必須寫明原因 + 新 deadline / abandon / 改 owner**，隱性 defer = retro 才發現整軸 0 進展。

---

### Pre-retro protocol 重點

說「**個人 retro**」即觸發：

- Claude 跑 `scripts/pre-retro-stats.py` 分析你這週的 Claude Code JSONL 對話紀錄（session 時段、主題分桶）
- 計算三種達成分數：KVM binary / 主目標軸 / 加權進度，再用**你的處境 reweight**（bootstrap founder 現金軸最重、以此類推）
- 警告「easy axis pass」：全自控的 repo-only 項目 ≠ 真正有市場動作
- Roll-up 到 Product Goal container：Sprint 是切片，PG 才是容器
- 輸出 pre-retro.md（YAML frontmatter 供 build-dashboard.py 解析）+ 重建 dashboard.html

---

### Retro 大匯總 protocol 重點

說「**大匯總**」即觸發：

1. **Step 0**：先審查上週 synthesis 是否真的落地（寫進 dashboard ≠ 進 CLAUDE.md ≠ 下週做到——三層斷層）
2. **Step 1–3**：逐人過個人卡片 → 其他兩人補充觀察 → 整合最終版 `most_need_improve` + `next_sprint_first_action`
3. **Step 4（必跑，不可跳過）**：AI 跨人 pattern 定錨 → 生 `retro_consensus`（規劃 / 執行 / 檢討三階段 actionable items）+ `retro_summary`

---

### 可控性 3 級規劃

Sprint plan 時每個 item 必須標等級：

| 等級 | 定義 | KVM 是否押注 |
|------|------|-------------|
| **① 自己可控** | 純自己執行，不依賴他人（寫 code、寫文件、內部 setup） | 100% commit，未達 = 真失誤 |
| **② 需對方配合** | 自己推進 + 對方節奏（walk-through、push 客戶簽、cross-owner） | 可押，未達要分「自己拖 vs 對方拖」 |
| **③ 完全等對方** | 自己 0 推進力（等簽核、等付款、等補助） | **不押 KVM**，列為 side bet |

高可控項目放前（主軸），低可控放後。可預見會自己延後的 → 直接從 plan 移除，不讓 plan vs reality 永遠對不上。

---

## 3. 快速開始

```bash
# 1. Clone
git clone https://github.com/NatChung/claude-team-ops.git
cd claude-team-ops

# 2. 填你的團隊 email（各自在自己的機器上設）
git config user.email <your-email>
git config user.name "<Your Name>"

# 3. 改 CLAUDE.md 的 Speaker identity 表
#    把 <founder-email> / <dev-email> / <ops-email> 換成真實 email + 名字
$EDITOR CLAUDE.md

# 4. 填自己的 style.md（可先空白）
$EDITOR people/founder/style.md   # 或 dev-partner / ops-partner

# 5. 開 Claude Code
claude
```

Claude Code 啟動後自動讀 `CLAUDE.md`，說「daily」就能跑第一個 daily update。

---

## 4. Folder map

| 目錄 / 檔 | 用途 |
|-----------|------|
| `CLAUDE.md` | 共用 instructions，所有 Claude Code session 自動讀 |
| `goals/` | vision.md（北極星）、product-goal.md（當前 1–3 月 PG）、backlog.md |
| `sprints/W<n>/` | 當週 goal / plan / daily / pre-retro / retro / dashboard.json / dashboard.html |
| `people/<role>/` | style.md（個人對話偏好）、conversations/（Claude Code 對話匯出） |
| `clients/<name>/` | 客戶關係、scope、報價、notes（不放 dev code / credentials / 敏感 PII） |
| `clients/pipeline.md` | Lead tracking |
| `financials/` | bank-csv、debt.md |
| `scripts/` | build-dashboard.py、pre-retro-stats.py、upcoming.py、upcoming-hook.sh、export-conversation.sh 等 |
| `.claude/` | skills/、settings.json（hooks） |
| `docs/` | 歷史 archive、spec |

---

## 5. 範例 Sprint 導覽

`sprints/W01/` 是一個完整的虛構示範 Sprint，可以按照以下順序讀懂整套流程：

```
sprints/W01/
├── goal.md          # Sprint goal + KVM 表（含可控性標記與處境 weight 說明）
├── plan.md          # 三人 plan items（含可控性等級）
├── daily/
│   ├── 2026-01-06.md   # Founder daily
│   ├── 2026-01-07.md   # Dev-Partner daily
│   └── 2026-01-08.md   # 多人同日 daily
├── pre-retro/
│   ├── founder.md      # pre-retro 個人分析（含 YAML frontmatter）
│   ├── dev-partner.md
│   └── ops-partner.md
├── retro.md         # 大匯總定稿
├── dashboard.json   # canonical Sprint/PG state（build-dashboard.py 的 source）
└── dashboard.html   # 視覺化 dashboard（可直接用瀏覽器開）
```

**重新產出 dashboard：**

```bash
python3 scripts/build-dashboard.py W01
# → 覆寫 sprints/W01/dashboard.html
```

**建議閱讀順序：**

1. `goal.md`：了解本週目標 + KVM 可控性設計
2. `plan.md`：看三人如何把 goal 拆成具體 items
3. `daily/`：看 daily protocol 如何 follow-up items + capture 新事項
4. `pre-retro/`：看 JSONL 分析如何校正自報、三種達成分數如何計算
5. `retro.md`：看大匯總如何整合三人視角 + AI 跨人 pattern
6. `dashboard.html`：用瀏覽器開，看 visual sync 的樣子

---

## 6. Skills + Hooks

### `upcoming` skill

```
/upcoming        # 列 next 14 天 date-marked items
/upcoming 7      # 列 next 7 天
/upcoming 30     # 30 天 planning view
```

掃描範圍：`sprints/*/plan.md`、`sprints/*/goal.md`、`sprints/*/daily/*.md`、`clients/*/notes.md`、`clients/*/README.md`。

自動排除：`[x]` 已完成項目、過去日期、filename-embedded 日期。

---

### `upcoming-hook`（自動）

`.claude/settings.json` 裡的 `UserPromptSubmit` hook：每次送出 prompt 時自動執行 `scripts/upcoming-hook.sh`，把近期 deadline punch list inject 進 Claude context——尤其對「今天 / 明天 / 緊急 / deadline / M/DD」類問題自動有 forward visibility。

**首次啟用（pull 後一次性）：**

1. `git pull`
2. 若 Claude Code session 已在跑，restart 一次（或 `/hooks` UI reload settings）
3. 第一次可能出現「allow new hook?」提示 → 按允許

---

### 新增自己的 skill

1. 在 `.claude/skills/<name>/SKILL.md` 寫（YAML frontmatter + body）
2. 本機測（Claude 根據 description 自動 match 或 `/name` 觸發）
3. `git commit && git push`
4. 三人 `git pull` + restart → 全員可用

---

## 7. 慣例 + 免責

### 慣例

- **Main-direct**：三人各自 commit 到 main、push、其他人 pull。無 PR、無 review gate。週一 retro 是天然 sync 點。
- **全透明**：repo 內無加密區。個人私下對話留各自 Claude.ai Project，不進 repo。
- **Auto-commit**：Claude 做完一組 logical batch edit 後自動 commit，不用每次手動 ask。

### 免責聲明

**本 repo 所有範例內容（`sprints/W01/` 的 sprint、`goals/` 的目標、`financials/` 的數字、`clients/` 的客戶名稱）皆為虛構，僅供示範方法論，不代表任何真實公司、專案或財務狀況。**

All example content in this repository (sprint data, goals, financials, client names) is entirely fictional and exists solely to demonstrate the methodology.

---

## 8. 授權 / License

MIT — 見 [LICENSE](./LICENSE)。

免費使用、修改、分發。不附任何保證。

---

> **成功指標**：搬遷 ≤ 1 天、每週維護 ≤ 30 分鐘、三人都能獨立判斷公司運營狀態。
>
> **廢棄訊號**：三人例行填 retro 但對 Sprint 沒影響 / Founder 維護 > 30 分鐘且不增加 leverage / 重要決策仍走口頭、repo 落後現實 > 2 Sprint。
