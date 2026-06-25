---
name: Ops-Partner
sprint_score_real: 55%
pg_score_real: 60%
most_need_improve: 主動追 Founder 確認時間點而非等待,把「等對方」轉化為「設 follow-up deadline」
next_sprint_first_action: W02/1/12 立即確認法務可收件日期並寫進 plan,不等對方主動通知
---

## TL;DR（摘要）

**處境真分: 55% | 文字平權分: 67%**

| 軸 | 達成 | Score |
|---|---|---|
| 財務帳戶開立 | ✓ 開立完成 | pass ⚠️ easy |
| 首月入帳確認 | ✓ 1/8 確認 | pass |
| 合約範本草稿 | ✓ v1 定稿 | pass ⚠️ easy |
| 法務送審 | ✗ blocked on 法務時程 | fail |

**處境 weighted 說明:**
Ops-Partner 主軸 = 行政基礎建設。財務帳戶開立 + 合約草稿都達成,但法務送審是週末 deadline 未達(法務顧問無法 1/9 收件)。處境加重:法務送審是有外部依賴的 KVM,③ 類可控性,但 Ops 端也沒有提前設 follow-up 機制。55% 反映主軸多數到位但關鍵外鍊斷掉的真實狀況。

**最需改 1 件事:** 等對方節奏時,主動設 follow-up deadline — 本週法務顧問「本週五無法收件」應在知情當天(1/8)確認「那何時可以?」,而非在 daily 記錄 blocked 後沒有追蹤動作。

---

## JSONL 執行行為分析

*Script: `./scripts/pre-retro-stats.py 2026-01-05`，W01 window 1/5–1/11*

### 時段分布（TW 日，user / asst / total msgs）

| 日期 | 星期 | user | asst | total | 主要 session 主題 |
|------|------|------|------|-------|-------------------|
| 1/5 | 一 | 5 | 6 | 11 | Sprint 行政 task 拆解 + 帳戶開立流程確認 |
| 1/6 | 二 | 9 | 10 | 19 | 帳戶申請 + 合約範本初稿 |
| 1/7 | 三 | 8 | 9 | 17 | 合約條款研究 + 月付結構設計 |
| 1/8 | 四 | 7 | 8 | 15 | 合約定稿 + 法務顧問聯繫 |
| 1/9 | 五 | 0 | 0 | 0 | — 無 session — |
| 1/10 | 六 | 0 | 0 | 0 | — 無 session — |
| 1/11 | 日 | 0 | 0 | 0 | — 無 session — |
| **合計** | | **29** | **33** | **62** | |

### 主題分桶（per session 第一條 user msg 分桶）

| 桶 | 估算比例 | 典型 session 開頭 |
|----|---------|-----------------|
| 合約範本起草 + 修訂 | 38% | 「合約範本要怎麼寫月付條款…」 |
| 財務帳戶開立流程 | 25% | 「銀行帳戶申請需要什麼文件…」 |
| 法務流程研究 + 聯繫 | 20% | 「法務顧問怎麼送審,需要準備…」 |
| 跨人協作確認 | 12% | 「要問 Founder 月付還是專案制…」 |
| 行政記帳基準設定 | 5% | 「首月記帳基準怎麼設定…」 |

### Gap 對照

**Daily 寫了但 JSONL 無痕:**
- 1/8 daily 記「法務顧問表示 1/9 無法收件」,但 JSONL 無「確認替代法務」或「設 follow-up deadline」相關 session — blocked 知情後無任何後續行動留痕,凸顯 passive blocked 非主動轉換。

**JSONL 看出但 daily 沒寫的 pattern:**
- 1/9 起 JSONL 連續三天無任何 session — 法務 blocked 後工作流全停。daily 記「blocked」但行為上整個 Ops 進入等待模式,無主動追蹤 session 可佐證。
- 1/7 JSONL 有合約條款法務研究 session(17 msgs),但 1/7 daily 未提及法務條款研究細節 — 工具留痕比 daily 自報多,研究投入被低估。

---

## 分數 detail

### 嚴格 KVM binary(Ops-Partner own 的 KVM)
- KVM #5 財務帳戶開立: 0.5(開立完成但首月結算 1/31 才知道)
- KVM #6 合約範本法務 review: 0(草稿完成但法務未收件)
- 文字平權: 0.5/2 + partial = ~50%

### 加權進度
- 帳戶開立: 90%(開立完成,入帳確認,結算 1/31)
- 合約範本草稿: 80%(定稿完成,送審 blocked)
- 法務 review: 0%(未送出)
- 加權平均 ~57%

### 處境 weighting
- 行政基礎軸 weight 0.60 × 70%(帳戶 + 合約稿到位)= 42%
- 法務完成軸 weight 0.25 × 0%(送審未執行)= 0%
- 跨人協作軸 weight 0.15 × 85%(追 Founder 確認付款方式成功)= 12.75%
- **處境真分 ≈ 55%**

### ⚠️ Easy axis cope-out 警告
- 財務帳戶開立 pass = 標準行政流程,全自己控,⚠️ easy-axis
- 合約草稿 pass = 全自己控,⚠️ easy-axis
- 兩項 easy-axis pass 拉高文字平權分,真正有挑戰的是法務送審(外部依賴)= 未達

---

## 行為 pattern

1. **跨人追蹤主動:** 1/6 主動詢問 Founder 付款方式,1/7 取得確認後立即推進合約草稿。正向 cross-owner pattern。
2. **Blocked 後沒有追蹤動作:** 1/8 知道法務顧問 1/9 無法收件,daily 記錄 blocked 但沒有確認「何時可收件」或「是否換法務顧問」。passive blocked,需要轉為 active follow-up。
3. **三天 daily 全部更新:** 與 Dev-Partner 相同,出席率 100%,是強項。

---

## 建議 (W02)

1. 1/12 early:詢問法務顧問最快收件日,確認後寫進 W02 plan
2. 合約範本發給 Founder + Dev-Partner review:服務範圍定義可能影響技術側(API spec 範圍)
3. 首月帳目 1/31 結算:提前設 1/28 提醒,準備記帳資料

---

## 待大匯總 verify 的 hypothesis

- **H1:** Ops-Partner blocked 後被動等待的 pattern 是否也在其他 ③ 類可控性項目出現?需要大匯總對照 Founder 和 Dev-Partner 觀察(我端 evidence: 法務 blocked 後 daily 無追蹤動作記錄)。
- **H2:** 合約範本送審時機是否應該提前,不等法務顧問主動 — 如果有多家法務可選,是否早早備選?需要 Founder 決策(我端 evidence: 目前只有一位法務顧問,單點風險)。
