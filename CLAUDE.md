# claude-team-ops — CLAUDE.md

> 三人共用 instructions。Speaker identity 由 git config 判斷。

---

## Speaker identity

對話開始時 run `git config user.email`,對應 `/people/<name>/style.md`:

| git email              | 身份        | style.md 路徑                        |
|------------------------|-------------|--------------------------------------|
| `<founder-email>`      | Founder     | `/people/founder/style.md`           |
| `<dev-email>`          | Dev-Partner | `/people/dev-partner/style.md`       |
| `<ops-email>`          | Ops-Partner | `/people/ops-partner/style.md`       |

> 換成你團隊的真實 email + 名字

讀對應的 `style.md` 載入個人對話偏好。

GitHub 帳號可共用同一 org email,commit author 各自,git log 是 audit。

---

## Folder map

```
/CLAUDE.md             # 本檔 — 共用 instructions
/README.md             # onboarding
/.claude/              # skills, settings
/goals/                # vision, product-goal, backlog
/sprints/W<n>/         # 當前 Sprint goal/plan/retro/metrics
/financials/           # bank-csv, debt
/people/<name>/        # style.md, conversations/
/clients/<name>/       # 客戶 relationship + scope + 報價 + notes(不放 dev code / credentials / 敏感 PII)
/clients/pipeline.md   # lead tracking(空檔起步)
/scripts/              # export-conversation.sh
/docs/                 # 歷史 archive + spec
```

---

## 1. 公司運營

### 三人角色

- **Founder** — founder + 主交付 + 商業判斷 + repo 主編
- **Dev-Partner** — partner + 開發外包主 carry + 接班候選
- **Ops-Partner** — partner + 行政 + execution

### Goal hierarchy

```
Company Vision / Mission(= Company Goal)
        ↓ 細分到 1-3 個月
Product Goal(metric-anchored)
        ↓ 細分到 1 週
Sprint Goal
        ↓ 拆到 days
Daily items
```

Retro chain through:Sprint 未達 → Product Goal 是否還對? → Vision/Mission 是否還對?

### Detail references

- Vision / Mission:`goals/vision.md`
- 推理脈絡 / 失敗教訓:`docs/positioning-thinking.md`(範本未附,請自建)
- 財務 / 負債:`financials/debt.md`
- 當前 Product Goal:`goals/product-goal.md`
- 當前 Sprint:`sprints/W<n>/`

## 2. Repo 慣例

### Sprint loop(1 週)

- **週一 retro + plan**:三人各自先跑 pre-retro 個人總結(JSONL + KVM evidence,見下方 protocol)→ 10:00 全團隊 retro 大匯總 → AI 拉 metrics + 生 retro 草稿 + plan 草稿 → 三人 review/調整/定稿
- **週二–週日**:各自 daily 在自己的 Claude.ai 個人教練 + 在 repo 跑分析、執行
- **週日晚**:各自匯出當 Sprint Claude Code 對話 md → commit 到 `/people/<name>/conversations/<YYYY>-W<n>.md`

### Daily update protocol(三人共用)

**Trigger:** 三人任一人對 Claude 說「進行 daily 更新」/「daily 更新」/「daily」。

**Claude 流程:**

1. 從 `git config user.email` 確認 speaker identity
2. 載入當週 sprint goal + plan + 該人 plan items + KVM 表
3. **既有 items follow-up** — 逐項 done / in progress / blocked / 未動,要 evidence(不接受 vague「在做」)
4. **新事項 capture** — 主動問該人:
   - 今天有對客戶 / 對外 new commitment 嗎?(deadline + 內容 + owner)
   - 新 lead 出現?
   - 新 blocker / risk surface?
5. **新事項分流**:
   - 當週內可執行 → append `plan.md` 該人 section(含 deadline)
   - 跨週 / 未來 → 寫 daily log「待下週+ consider」段 或 `/people/<name>/retro-candidates.md`
   - client-specific detail(報價數字、會議紀要、客戶承諾) → `/clients/<client>/notes.md`(沒檔則建)
   - 新 lead → `/clients/pipeline.md`(沒檔則建)
6. 對齊 sprint goal / KVM:推進 / 偏離,偏離給具體建議(必要時引 anchor:Vision / Mission / PG / Sprint goal / positioning-thinking)
7. 更新 `sprints/W<n>/daily/<YYYY-MM-DD>.md`,append 該人 section
8. routine auto-commit(per 下方 Routine edit auto-commit convention)

**多人同日:** 同一日檔 `## Founder` / `## Dev-Partner` / `## Ops-Partner` 三段,各人 append 自己段、不覆蓋他人。

**頻率:** 不強制每天。誰進、誰更新。**但兩條 visibility 規矩 MUST 遵守(早期 retro 三人 self-propose):**

- **(Dev-Partner rule)有 deadline 的 plan item:owner 在 deadline 當天 EOD MUST 更新 team daily 那條 status**(哪怕一行「做了 ✓ / 沒做到」),不能整天 dark。Root cause:cross-owner deadline 日 dark 整週 → 其他人收尾時無法判斷狀態、cross-owner 斷鏈。
- **(Founder rule)當天決定 defer plan item:當天 daily MUST 寫明** — defer 原因(不急 / 別的更急 / blocked)+ 新 deadline OR abandon OR 改 owner。Root cause:多條 undone 全是隱性 self-defer、daily 不寫、retro 才發現整個軸 0 進展、plan vs reality 永遠 mismatch。

**三人一致:** 用同一 protocol、同一 format,不各自發展。retro 修要全員一起改。

**Claude 質疑 mode:** daily 期間 trigger #3「主動問」常 fire,其他 trigger(不可逆 / anchor 衝突)照常。Sprint 內 challenge defer 到 retro。

### Pre-retro 個人總結 protocol(三人共用、Retro 大匯總前)

**Trigger:** 三人任一人對 Claude 說「個人 retro」/「pre-retro」/「個人總結」/「進行個人 retro」。

**Claude 流程:**

1. 從 `git config user.email` 確認 speaker identity
2. 載入當週 sprint goal + KVM + 該人 plan items + 該人 daily(W<n> 整週)+ `/people/<name>/retro-candidates.md`
3. **算 W<n> 時間窗** — `git log -1 --format=%cI -- sprints/W*/retro.md` 取上次 retro commit timestamp、無則退回 7 天前。本 window 用於 JSONL 抓取
4. **計算目標達成分數** — 三個 framing 並列、然後 MUST 用該人處境 reweight、再 MUST roll up 到 PG container:
   - 嚴格 KVM binary(達=1、未達=0、平均)
   - 主目標軸(Sprint goal 一句話拆出的軸、達 vs 未達 1/0)
   - 加權進度(每 KVM 0-100% 估、平均)
   - **處境 weighting(MUST):** bootstrap + debt founder → 現金生存軸 weight 主、其他軸是 support;senior 顧問 → reputation 軸主。**文字平權讀是 cope-out**、MUST 明列「真分數(處境 weighted)」vs「文字平權分數」並指出差距
   - **容易達軸 cope-out 警告(MUST):** 達成的 KVM 若是「該人全控 + repo 內 + 不依賴對方 + 不需 capacity 投資」軸,MUST 標 ⚠️「easy axis pass」、challenge 是否 inflates 分數
   - **PG 容器 roll-up(MUST):** 也算當前 Product Goal(`goals/product-goal.md`)分數 — KVM binary + 處境 weighted、標 PG window 進度(day X / Y)。Sprint 是切片、PG 是容器、單看切片 lose context。Sprint vs PG 分差距 → diagnose 是 Sprint timing slip 還是 PG hypothesis 整個沒啟動
5. **抓 JSONL 執行行為分析** — Claude **MUST 跑 `./scripts/pre-retro-stats.py <W<n>-start-date>`** 取數字、**不可** mtime 估日 / `wc -l` 估 msg 量(行 ≠ msg、mtime 是 last-modified 不是 session start、跨日 session 會歸錯)。Script 輸出:
   - 時段分布(按 session start TW 日、user/asst/total msgs 計數)
   - per session 第一條 user msg(供主題分桶 5-6 桶)
   - **Gap 對照** — daily 寫了什麼但 JSONL 沒留痕的(claude.ai 走的 / 單獨做的)、daily 沒寫但 JSONL 看出來的 pattern
6. **行為 pattern surface 3-5 條** — 不重複 daily / retro-candidates 已寫的,特別找:
   - capacity 透支(單日爆量 → 後續 day dark)
   - 主時段 reallocation(plan 寫 A、JSONL 看做 B)
   - cross-owner dark window(週末 / cross-owner deadline 日)
7. **建議** — 對下週 plan 2-3 條 surfaced suggestion + retro chain 候選(Sprint 未達 → PG 對嗎?→ Vision 對嗎?觸發即 surface)
8. **輸出 three-track:**
   - **Chat 直出** full 分析(讓該人即時讀、即時挑戰)
   - **寫 `sprints/W<n>/pre-retro/<name>.md`**(沒檔則建),結構 MUST:
     - **YAML frontmatter(最前)** — 機器可 parse、供 `build-dashboard.py` 抓:
       ```
       ---
       name: Founder
       sprint_score_real: 0%
       pg_score_real: 0%
       most_need_improve: 一句、不分行
       next_sprint_first_action: 一句、不分行
       ---
       ```
     - `## TL;DR(摘要)`(最前 5-8 行,為大匯總設計):處境 weighted 真分數 + 4 軸 score + why 1 句 + 該人最需改 1 件事(**只 1 件、不列 list**)
     - Detail sections(分數 detail / JSONL / pattern / 建議)放後面
     - `## 待大匯總 verify 的 hypothesis`(末段):跨人 / 跨 daily 才能 confirm 的 hypothesis 釘住、避免 10:00 漏。形式:bullet,每條 = 一句 hypothesis + 一句該人端 evidence + 一句要對方 evidence。**對他人(其他 partner)行為的個人假設不寫入(避免提前定錨 retro narrative)**
   - **跑 `./scripts/build-dashboard.py W<n>`** — regen `sprints/W<n>/dashboard.html`,讓三人在 retro 大匯總前 visual sync。Source:`dashboard.json`(canonical Sprint/PG state)+ pre-retro frontmatter(per-person cards)
   - routine edit auto-commit 慣例 commit + push(pre-retro.md + dashboard.html 同一 commit)
9. 三人各自帶 pre-retro 進 10:00 retro 大匯總,retro.md 由全員人工 merge / 定稿,**pre-retro 不取代 retro.md、是 evidence layer**

**為什麼:** JSONL 是工具留痕、最客觀,daily 是自報、有 self-narrative 偏差。pre-retro 用 JSONL evidence 校正自報、retro 大匯總時三人 evidence 對齊再 merge。

### Retro 大匯總 protocol(三人共用、pre-retro 之後 / sprint plan 之前)

**Trigger:** 三人開 retro 大匯總時、對 Claude 說「retro 大匯總」/「開大匯總」/「進行大匯總」/「大匯總」。

**Claude 流程 — 先跑 step 0(上 sprint 落地審查)、然後對每人輪流跑 step 1-3、最後跑 step 4(AI 綜合 + 結論)。順序:當週分數最低 / 議題最多的人先,通常 Founder → Dev-Partner → Ops-Partner。**

**0. Prior sprint synthesis 落地審查(三人 round 前必跑、W02+ 起每場 retro 開頭固定環節)** — Claude **MUST** 跑上 sprint(`sprints/W<n-1>/dashboard.json`)的 `retro_consensus.synthesis_phases` 各條落地 audit、寫進 W<n> `dashboard.json` 的 `prior_sprint_audit` field、結構:
```json
"prior_sprint_audit": {
  "title": "W<n-1> → W<n> synthesis 落地審查",
  "intro": "synthesis 寫進 dashboard ≠ 加進 CLAUDE.md ≠ 下 sprint 做到 — 三層斷層、缺一就上 sprint 教訓白費。",
  "rows": [
    {"phase": "規劃|執行|檢討", "rule": "...(原 synthesis 條文)", "in_claude_md": "✓|✗ 沒進", "applied": "✓|partial|✗ + evidence", "status_class": "pass|warn|fail"}
  ],
  "verdict": "<strong>X 軸 N/N ✓ 改善</strong> · <strong>Y 軸 partial</strong> · <strong>Z 軸 沒落地</strong>。本 sprint plan + retro 必處理。"
}
```
- 每條 audit:① 該條是否進 `CLAUDE.md`(grep 即可)② 該條 W<n> 是否做到(看 `sprints/W<n>/plan.md` + `daily/*.md` + dashboard `undone_per_person` 取 evidence)
- Surface 沒落地的條目當本 retro 議題、引導三人 round 時 surface 為何沒落地
- W02 是首次跑 W01 audit、W02+ 起變固定環節、不可跳過
- Root cause:**synthesis 寫進 dashboard ≠ 進 CLAUDE.md ≠ 下 sprint 做到**、三層斷層任一斷就上 sprint 教訓白費(W02 → W01 audit surface 此 pattern)

**1. 共同檢討個人卡片** — 開 `sprints/W<n>/dashboard.html` 該人 card、三人一起看:處境真分 / PG 真分 / 最需改 1 件事 / 下週第一個動作 / W<n> 該做沒做 list / (若有)pre-retro detail。surface 看不懂 / 不同意的地方。

**2. 補充資訊** — 其他兩人對該人 surface 新觀察、該人本人回應,Claude 同步 capture 進 `dashboard.json` 該人 `<name>_retro_feedback` 結構:
```json
"<name>_retro_feedback": {
  "title": "其他人對 <Name> 觀察的補充 + 本人回應(檢討中口頭)",
  "items": [
    {"from": "Ops-Partner", "observation": "...", "action": "..."},
    {"from": "Founder", "observation": "...", "action": "..."},
    {"from": "<Name>(回應)", "observation": "...", "action": "..."}
  ]
}
```
rebuild dashboard、commit + push。三人即時 reload 看。

**3. 更新改善** — Claude 提案整合「該人 pre-retro 自寫」+「其他人補充」+「本人回應」的最終版 `most_need_improve` + `next_sprint_first_action`(**純中文、不中英混雜**、跟 dashboard 顯示風格一致)、該人確認後更新該人 pre-retro frontmatter、rebuild dashboard、commit + push。最終 frontmatter = 3 家輸入整合、不是個人單方面。

**Skip 處理(step 2 跨人補充):** 該人 / 其他人選擇 skip 跨人補充(eg「自己再 sync」/「沒有補充」)、Claude **MUST 顯式 surface「skip ≠ no issue」**、提示後續 sync 觸發點(eg 月底結案前 vs 不及、下個 daily / 下個 retro),不可預設 skip = alignment。Root cause:某次 retro Ops-Partner / Dev-Partner 自選 skip 互相觀察、Founder round 跨人 challenge 也 skip、結果跨人 evidence 0 但留下「都 OK」誤判風險。

**4. AI 綜合建議 + 大匯總結論(三人 round 跑完後、必跑、不可跳過)** — Claude **MUST** 整合三人 retro_feedback + frontmatter + W<n> 證據 + step 0 audit、生成兩個 dashboard 區塊 + 寫進 `dashboard.json`:

(a) `retro_consensus`(AI 跨人 pattern 定錨、含 step 0 audit summary):
```json
"retro_consensus": {
  "synthesis_intro": "三人觀察是同一系統的 N 面:<strong>...</strong>。共同 root = ...。且本 sprint W<n-1>→W<n> audit surface:...。AI 建議分 3 階段對應落地:",
  "synthesis_phases": [
    {"name": "規劃階段(W<n+1> plan)", "items": ["..."]},
    {"name": "執行階段(W<n+1> daily 紀律)", "items": ["..."]},
    {"name": "檢討階段(next retro)", "items": ["..."]}
  ]
}
```

(b) `retro_summary`(具體結論、per-person shift + 下 sprint plan 必處理 + admin):
```json
"retro_summary": {
  "title": "W<n> Retro 大匯總結論(YYYY-MM-DD)",
  "subtitle": "簡短副標",
  "per_person": [{"name": "...", "shift_label": "framing shift|stay|...", "shift_class": "warn|pass|fail", "text": "..."}],
  "next_sprint_plan_inputs": ["..."],
  "admin": ["..."],
  "outstanding": "本場 skip 的跨人補充等"
}
```

- **synthesis_intro:** 1-3 句、找三人觀察的共同 root(不是把三條並列、要 surface 跨人 pattern)、eg「規劃太樂觀 + 執行不寫日報」式的雙軸 framing;結尾接 step 0 audit 結果(eg「執行軸 partial 失守、檢討軸沒落地」)
- **synthesis_phases:** 三階段對應 retro chain(規劃 / 執行 / 檢討)、每個 phase 列 actionable items、每條註明「誰 surface」+ 是否「建議加進 CLAUDE.md」/「individual action」/「next retro decide」/「next sprint backlog」
- **位置:** retro_consensus + retro_summary 兩 section **MUST 在 dashboard 最下方**(footer 前、Pre-retro 個人摘要 section 後),不可放上方 — 上方留給 status strip + PG roll-up + Sprint scores + Pre-retro 卡片(看 dashboard 順序 = retro chain 推理順序)
- **不可跳過:** 缺這節 = retro 沒收口、跨人 pattern 沒被定錨、下次 plan 失去 anchor。若首次缺漏可 retroactive 補上、W02+ 起 step 4 必跑
- 生成後 rebuild dashboard、commit + push(同 step 3)

**為什麼:** Pre-retro 是個人 evidence layer、有自盲區。Retro 大匯總把 3 人視角併入、surface 跨視角缺漏(例:Dev-Partner 從 pre-retro 抓不到「收款要反推節點」、Founder 提出後 Dev-Partner 自承「壓日期 + 共識拉計畫」)。最終 frontmatter = 3 家整合、retro_consensus = AI 跨人 pattern 定錨、commit history 留 audit。

**缺席處理:** 該人若沒到場 / 沒跑 pre-retro、可在大匯總時由其他人代提觀察(放 placeholder)、該人事後 review 補。

### Sprint plan 規劃 protocol(早期 retro 三人共識落地)

**Trigger:** 三人任一人對 Claude 說「sprint plan」/「W<n> 規劃」/「規劃」/「進行 sprint 規劃」。

**Claude 流程(規劃 W<n+1> plan 時):**

1. 從 `git config user.email` 確認 speaker identity(僅針對該人 plan items)
2. 載入 `goals/product-goal.md` PG 當前 KVM + `goals/backlog.md`(候選 items 待拉出)+ 三人 W<n> pre-retro frontmatter(`most_need_improve` + `next_sprint_first_action`)+ W<n> daily completion 速度(該人完成 / 寫日報率)
3. **AI 判斷個人能力上限(Ops-Partner 提)** — 該人新 plan 項目總量對齊「歷史 1-2 週實際完成速度」、超過 MUST 警告 + 建議砍項。**不可預設「這週就會做得到」、用 evidence 推估**
4. **每項標可控性 3 級(Dev-Partner 提)** — 寫進 `plan.md` 每項旁:
   - **① 自己可控** — 純自己執行、不依賴對方(寫 code、寫文件、內部 setup)→ 100% commit、未達 = 真失誤
   - **② 需對方配合** — 自己推進 + 對方節奏(走 walk-through、push 客戶簽、cross-owner)→ commit 但留 buffer、未達分原因(自己拖 vs 對方拖)
   - **③ 完全等對方** — 自己 0 推進力(等簽核、等付款、等補助)→ side bet、**不押 KVM**
5. **按可控性排優先順序** — 高可控放前(主軸)、低可控放後(side bet);KVM 只押 ① + ②、不押 ③
6. 列出可預見會被自己延後的項目 → 直接從 plan 拿掉、不要 plan 寫 vs reality 永遠對不上(Founder 教訓)
7. 寫進 `sprints/W<n+1>/plan.md`、commit + push、提醒三人 retro 大匯總時確認

**為什麼:** 早期 retro 三人共識 — 規劃太樂觀(不顧 capacity)+ 不分可控性(全部當自己控)+ 寫進 plan 但實際會延後 → 計畫跟現實永遠對不上。Plan 階段先把 capacity 和可控性區分清楚、執行階段(daily 兩條規矩)才能真的兜得起來。

### Commit / branch 規矩

- **Main-direct**:三人各自 commit、push、其他人 pull。
- 無 PR、無 review gate。週一 retro 是天然 sync 點。

### Routine edit auto-commit(Claude 自動)

Claude 做完一組 logical batch 的 routine edit(spec / plan / doc / config 修改、scope 在 1-2 file 內)、自動 git commit、不必使用者每次 explicit ask。

- **何時 commit:** 一個 logical 段落改完(如「§X 一節重寫」/「全文 sweep 一條 pattern」/「review fix 一批」)
- **何時不 commit:** WIP / 試探性改 / 改錯重來 / 使用者明說等
- **Commit message format:** subject 一句話 + 細項 bullet、含 `Co-Authored-By: Claude` footer
- **自動 push:** routine commit 後立即 `git push origin main`,保持三人 repo sync。force push / 改寫 history / 動 protected branch 例外 — 要 explicit ask
- 動 anchor 文件(Vision / Mission / PG / Sprint goal / positioning-thinking)前先 surface、不擅改

### Date / deadline 查詢 protocol(Claude 必須遵守)

當任一人問「近期 / 緊急 / 今明天 / 5/XX / 排程 / 還有什麼 deadline / 還有幾天到 X / 接下來幾天」類問題、Claude **MUST 先 run `./scripts/upcoming.py [days]` 再答**、不可純記憶。

- Default `./scripts/upcoming.py` 跑 next 14 天;`./scripts/upcoming.py 7` 跑 next 7 天
- Script 掃 `sprints/*/plan.md`、`sprints/*/goal.md`、`sprints/*/daily/*.md`、`clients/*/notes.md`、`clients/*/README.md`
- Catch `(M/DD)`、`(M/DD-DD)`、`YYYY-MM-DD` patterns、自動排除 completed `[x]`、past dates、filename-embedded dates
- Daily 更新 protocol step 2「載入當週 plan items」也 invoke 此 script 取 forward visibility
- Date 處理是 Claude weak point — script 是 forcing function、補強 paren 內隱形 prereq 漏掉的 systematic risk
- Edge case(規律外日期表達 / 漏掉的 deadline)→ retro 補強 script regex、不豁免本 rule

### Skill 開發 workflow

`.claude/skills/<name>/SKILL.md` committed → 三人 pull → 全員 available。開發:本機寫 → 測 → commit → push。

## 3. 業務原則(Founder owned,not codified here)

業務判斷由 Founder 直接 own、不在 CLAUDE.md codify。定位脈絡 / 失敗教訓見 `docs/positioning-thinking.md`(範本未附,請自建)。Sprint 內具體 lead 篩選標準在 `goals/product-goal.md`「對齊 Mission 的 lead 篩選標準」。

## 4. AI 工程原則

個人對話偏好見各自的 `/people/<name>/style.md`(retro 時更新 snapshot)。Claude 自我維護機制見 §5。

## 5. Instructions 自我維護機制

Claude 觀察到 instructions 跟現實不符時(既有判斷被新事實推翻、Founder 反覆違反某條原則、處境改變),**對話中 surface、不擅改 CLAUDE.md**。

技術上 Claude Code 能 `git commit` 改 CLAUDE.md。Mechanism = trust + git log audit:
- Claude 可以應需求改
- 每次改有 commit author + diff、事後可審
- propose 不擅改是 norm,不是 hard constraint

對應 AI 工程信念「AI 必須有外部、非 AI 的客觀驗證機制」:**git log 是 external、non-AI、客觀**。

## 6. 成功 / 廢棄指標

### Success(repo + Sprint loop 有效)

- Founder 搬遷 ≤ 1 天、每週維護 ≤ 30 分鐘
- 三人每週 retro 有 metrics 支撐(不憑感覺)
- Dev-Partner / Ops-Partner 看 repo 能獨立判斷公司運營狀態(不必每事問 Founder)
- 至少 1 個 Sprint 拒絕新機會時用了「不要做的事」原則

### Abandonment(該 retire 訊號)

- 變 ritual:三人例行填 retro 但對 Sprint 沒影響
- Founder 每週維護 > 30 分鐘且不增加 leverage
- 重要決策仍走口頭、repo 紀錄落後現實 > 2 Sprint
- AI 拉的 metrics 沒人讀

---

完整設計:見 `README.md` + `sprints/W01/` 範例。
