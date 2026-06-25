---
name: Founder
sprint_score_real: 40%
pg_score_real: 25%
most_need_improve: 每次 defer 當天附新 deadline,Client 接觸有進展當天寫 daily,不隔日補
next_sprint_first_action: W02/1/12 daily 第一條:寫出 Client-B 資格審查結論(1/10 defer 後的真實狀態)
---

## TL;DR（摘要）

**處境真分: 40% | 文字平權分: 67%**

| 軸 | 達成 | Score |
|---|---|---|
| Cash 生存(主軸) | ✗ 未達 | 0% |
| Lead 漏斗 | 部分 | 50% |
| Dev 交付 | ✓(非 Founder 主軸) | pass |
| Ops 行政 | ✓(非 Founder 主軸) | pass |

**處境 weighted 說明:**
Bootstrap 階段 → Cash 軸 weight 最高(>50%)。Cash 軸 0% + Lead 漏斗 50% = 處境真分 ~40%。文字平權讀 4 軸 binary 是 67%(4 軸 2.67/4)= cope-out,不反映創業者現金生存主軸失守的嚴重性。

**最需改 1 件事:** defer 規矩 — W01 出現 2 次 defer(Client-B 1/8 defer + 1/8 再 defer 至 1/10),每次都有寫明,但「defer 到 1/10」後 1/10 沒有 daily 記錄實際狀況。defer 鏈路斷掉。W02 MUST 在 defer 原 deadline 日驗收是否真的做了。

---

## JSONL 執行行為分析

*Script: `./scripts/pre-retro-stats.py 2026-01-05`，W01 window 1/5–1/11*

### 時段分布（TW 日，user / asst / total msgs）

| 日期 | 星期 | user | asst | total | 主要 session 主題 |
|------|------|------|------|-------|-------------------|
| 1/5 | 一 | 5 | 6 | 11 | Sprint W01 kick-off / plan 確認 |
| 1/6 | 二 | 8 | 9 | 17 | Client-B lead 研究 + demo 準備預備 |
| 1/7 | 三 | 12 | 13 | 25 | demo 簡報起草 + slide 內容討論 |
| 1/8 | 四 | 10 | 11 | 21 | Client-A demo debrief + pipeline 更新 |
| 1/9 | 五 | 4 | 4 | 8 | 輕量 follow-up / 等待中 |
| 1/10 | 六 | 0 | 0 | 0 | — 無 session — |
| 1/11 | 日 | 0 | 0 | 0 | — 無 session — |
| **合計** | | **39** | **43** | **82** | |

### 主題分桶（per session 第一條 user msg 分桶）

| 桶 | 估算比例 | 典型 session 開頭 |
|----|---------|-----------------|
| Demo 簡報準備 | 35% | 「我要準備 Client-A 的 demo slide…」 |
| Client-A 接觸 + debrief | 25% | 「今天 demo 做完了,對方說…」 |
| Lead 研究 + pipeline 管理 | 20% | 「Client-B 的公司背景怎麼查…」 |
| Sprint tracking / 規劃 | 12% | 「W01 plan 確認,今週要做…」 |
| Client-B 資格審查 | 8% | 「Client-B 的需求符合我們嗎…」 |

### Gap 對照

**Daily 寫了但 JSONL 無痕:**
- 1/10 daily 說 Client-B defer 已處理,但 **JSONL 無 1/10 session** — 純紙面 defer、無工具留痕。defer 鏈路在 1/10 驗收環節完全斷掉,行為上等於未執行驗收。
- 1/9 有少量 session(8 msgs)但無實質推進,且無 daily 記錄 — 精力低谷日無跨人通知。

**JSONL 看出但 daily 沒寫的 pattern:**
- 1/7 是全週最高密度日(25 msgs),主要在 demo 簡報大幅修改;但 daily 1/7 只記「完成初稿共 12 張」— 自報低估當日工作量與 pivot 程度。
- 1/8 post-demo session 中約 30% 是 Client-A feature 需求評估(非計畫內) — 新議題已在工具層出現,但 daily 未標記為「新事項」。

---

## 分數 detail

### 嚴格 KVM binary
- KVM #1 新合約: 0 (主軸未達)
- KVM #2 Lead pipeline ≥3: 0 (當前 2 個,差 1)
- 文字平權: 2/6 KVM Founder 直接 own → 0/2 = 0%

### 主目標軸
- Sprint goal「取得首個付費客戶意向確認」→ 未達(意向書未取得,Client-A 1/15 前給回應)

### 加權進度(Founder 直接 own 的 KVM)
- 新合約: 0%(未達)
- Lead pipeline: 67%(2/3 個)
- 加權平均 ~33%

### 處境 weighting(最終)
- Cash 軸(#1 合約)weight 0.55 × 0% = 0
- Lead 軸(#2)weight 0.30 × 67% = 20%
- 其他軸(support)weight 0.15 × 100% = 15%
- **處境真分 ≈ 35–40%**

### ⚠️ Easy axis cope-out 警告
- Dev 交付(pass)= 非 Founder 直接 own → 不計入 Founder 真分
- Ops 行政(partial)= 非 Founder 直接 own → 不計入 Founder 真分
- 若文字平權讀 4 軸,67% 嚴重 inflate Founder 實際表現

---

## 行為 pattern

1. **Demo 優先 reallocation:** W01/1/7 Founder 把 Client-B 資格審查 defer 換成準備 demo 簡報。決策合理(Cash 軸主軸),但造成 Client-B 審查堆到 W02。
2. **Defer 鏈路完整性:** 兩次 defer 都有寫明原因 + 新 deadline(正向執行 Founder rule)。但 defer 後 deadline 日無 daily 驗收是 gap。
3. **Client 進展 daily 時效:** Client-A demo 結果(1/8)當天有寫,但 1/7 defer 通知稍晚(隔天才看到),造成 Ops-Partner 等待方向。

---

## 建議 (W02)

1. Client-B 1/10 deadline → W02/1/12 retro 前先確認 1/10 的真實狀態
2. Client-A 1/15 deadline → 每日追蹤,不要等對方主動
3. 新 lead 識別:公司 Y 退出後 pipeline 缺口,W02 MUST 補 1 個合格 lead

---

## 待大匯總 verify 的 hypothesis

- **H1:** Founder defer 規矩 W01 雖然執行了(每次都寫原因 + 新 deadline),但 defer 後的 deadline 驗收環節缺失 — 假設是 protocol 不完整,而不是紀律問題。需要大匯總確認 Dev-Partner / Ops-Partner 是否有同樣觀察(我端 evidence: defer 後無驗收日記錄)。
- **H2:** Client-A 1/15 回應 deadline 是本週最大不確定性 — 若對方延遲或婉拒,Cash KVM W02 也會失守。需要大匯總討論 W02 plan 是否需要 contingency(我端 evidence: demo 正面但對方未給意向書)。
