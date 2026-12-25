# ROADMAP — ndhu-course-rush

> 編號固定不重用：需求 `R-NN`、待辦 `#NN`。項目不刪除，只改狀態；放棄或被取代要寫原因。
> 狀態：`待辦`／`進行中`／`待你測試`／`完成`／`放棄`／`被取代`（放棄與被取代要在備註寫原因或取代它的編號）。
> Agent 每完成一步就更新狀態；`agentctl status --brief` 開工時會顯示進行中與待你測試的項目。
> 類別「核心」的項目沒有結束前，`agentctl finish` 列為未完成。

| 編號 | 類別 | 項目 | 狀態 | 來源 | 備註 |
|---|---|---|---|---|---|
| R-01 | 維運 | 更新到 v3.14.1 後 agentctl check 未通過（專案自己的程式）：code-review-guard：🚨 [CRITICAL] src/ndhu_course_rush/entrypoints/cli.py:L82 ➔ [Except] 空的 except（只有 pass）：至少用 logger.warning 記錄原因。 [RULE-SEC-007]（共 8 項） | 被取代 | update_all v3.14.1 | 被 R-02 取代（update_all v3.14.3，問題相同；母版之前每次更新都會重複新增，已在母版 v3.14.4 修正） |
| R-02 | 維運 | 更新到 v3.14.3 後 agentctl check 未通過（專案自己的程式）：code-review-guard：🚨 [CRITICAL] src/ndhu_course_rush/entrypoints/cli.py:L82 ➔ [Except] 空的 except（只有 pass）：至少用 logger.warning 記錄原因。 [RULE-SEC-007]（共 8 項） | 完成 | update_all v3.14.3 | 2026-12-23：a45a331 修正後，更新到 v3.17.2 時 agentctl check 全部通過 |
| R-03 | 維運 | 更新到 v3.26.1 後 agentctl check 未通過（專案自己的程式）：kickoff：❌ kickoff：還沒有啟動計畫（SPEC-023、ADR-024）。執行 python3 scripts/agentctl.py plan "<專案名> 啟動計畫" --kickoff，從全部角色寫現況診斷與要求，再請使用者確認 | 待辦 | update_all v3.26.1 | |

## 待辦（#NN）

> 比需求小的工作項目。完成後改狀態，不刪除。

| 編號 | 項目 | 狀態 | 關聯 | 備註 |
|---|---|---|---|---|

## 待你測試

（需要使用者親自驗收的項目列在這裡，驗收後把上表狀態改成 `完成`。）
