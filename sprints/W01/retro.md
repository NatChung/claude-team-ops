# W01 Retro — 2026-01-12（週一）

Sprint: 2026-01-05 – 2026-01-11
參與: Founder / Dev-Partner / Ops-Partner

---

## Step 0: Prior Sprint Audit

W01 是首個有完整記錄的 Sprint,無上 Sprint synthesis 可審查。本環節作為範例結構預留。W02 retro 起正式啟用 prior sprint audit 環節。

---

## Step 1–3: 三人 round

### Founder

**處境真分: 40% | PG 真分: 25%**

主軸 Cash 未達:Client-A demo 執行成功但意向書未取得(1/15 前給回應),Lead pipeline 2 個 (目標 3 個)。

**三人互相觀察:**
- Dev-Partner → Founder: defer Client-B 有寫明,但 1/10 的 defer 後續沒有在 daily 驗收。
- Ops-Partner → Founder: Client-A demo 結果 1/8 有當天寫,但 1/7 的 defer 是 1/8 才看到,行政方向一天不確定。
- Founder 本人回應: 兩點成立。承諾 W02 起 defer 後的原 deadline 日必須有驗收紀錄,Client 進展當天 daily 不隔日補。

**最終 most_need_improve:** 每次 defer 當天附新 deadline,Client 接觸有進展當天寫 daily,不隔日補。
**下週第一個動作:** W02/1/12 daily 第一條:寫出 Client-B 資格審查結論(1/10 defer 後的真實狀態)。

---

### Dev-Partner

**處境真分: 65% | PG 真分: 80%**

Demo v0.1 完成是主要達成項;API spec defer 至 W02;1/7 defer 隔天才在 daily 寫明是改善點。

**三人互相觀察:**
- Founder → Dev-Partner: 1/6 demo 很順,1/7 defer API spec 後沒有立即說明,等到 1/8 才補寫。技術面強,溝通時效是改善點。
- Ops-Partner → Dev-Partner: 三天都有 daily,習慣良好,繼續保持。無其他 concern。
- Dev-Partner 本人回應: 1/7 defer 確實漏寫當天,會改進。API spec W02/1/13 前完成並加進 plan。

**最終 most_need_improve:** defer 當天立即在 daily 寫明,不等隔天補,確保跨人資訊同步即時。
**下週第一個動作:** W02/1/12 plan 第一條:API spec 寫進計畫並標 deadline 1/13。

---

### Ops-Partner

**處境真分: 55% | PG 真分: 60%**

財務帳戶 + 合約草稿達成;法務送審 blocked;跨人追蹤主動但 blocked 後被動等待。

**三人互相觀察:**
- Founder → Ops-Partner: 1/6 主動追付款方式確認很好,有推進感。法務 blocked 後若能主動問「何時可以」會更完整。
- Dev-Partner → Ops-Partner: 本週 daily 出席最穩定,行政執行力強。Skip 互相補充(Dev-Partner 選擇 skip,**注意:skip ≠ no issue,Dev-Partner 與 Ops-Partner 之間的觀察留給 W02 第一個 daily 補上**)。
- Ops-Partner 本人回應: blocked 後被動是真實問題。W02 起凡遇 blocked,當天追蹤「何時可以」並寫進 daily。

**最終 most_need_improve:** 主動追 Founder 確認時間點而非等待,把「等對方」轉化為「設 follow-up deadline」。
**下週第一個動作:** W02/1/12 立即確認法務可收件日期並寫進 plan,不等對方主動通知。

---

## Step 4: AI 綜合建議

**跨人 pattern:** 三人觀察的共同 root 是執行紀律初建期的**資訊斷鏈問題**:Founder defer 不即時、Dev-Partner 通知延一天、Ops-Partner blocked 後沒追蹤 — 三條症狀都是「知道了但沒有當天把資訊傳給其他人」。這不是個人紀律問題,而是跨人資訊同步的 protocol 還沒形成習慣。

**規劃階段 (W02 plan):**
- Founder defer 規矩 2.0:defer 原 deadline 日 MUST 在 daily 驗收(不只寫 defer 當天,也要在 deadline 日 confirm 執行了沒)
- Dev-Partner:API spec 加進 W02 plan,deadline 1/13
- Ops-Partner:法務確認日加進 W02 plan 第一項

**執行階段 (W02 daily 紀律):**
- Blocked 後當天追蹤「何時可以」並記錄在 daily
- Client 接觸進展當天寫 daily,不隔日補
- defer 通知:當天寫 daily,不隔天補

**檢討階段 (W02 retro):**
- W02 retro 開頭:三人紀律達成率 review(defer 有無 deadline 日驗收,blocked 有無當天追蹤)
- Client-A 1/15 回應:若仍無意向書,retro chain Cash KVM → PG hypothesis → 是否重評

---

## 結論

W01 是首週,主要收穫:
1. Demo 執行能力已驗證
2. 行政基礎(帳戶 + 合約草稿)到位
3. 跨人資訊同步 protocol 需要 W02 強化

**未達主軸:** Cash KVM(新合約)W01 未達,是 PG 最大風險。W02 必須有 Client-A 意向書確認或新 lead 推進。

**Outstanding:** Dev-Partner 與 Ops-Partner 互相觀察 skip — W02 第一個 daily 補上,勿預設無問題。
