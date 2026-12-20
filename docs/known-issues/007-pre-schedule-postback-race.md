# ISSUE-007：查詢預排課程未等待 PostBack 完成且誤計表頭包裝列

- **狀態**：🟢 已根治 (Resolved)
- **發現日期**：2026-12-16
- **Agent**：`Antigravity`
- **任務**：`-`

## 1. 現象

query_and_parse_courses 按下查詢預排課程後未等待 AJAX PostBack 回應即讀取表格，導致有時只抓到 0 或 1 門課，且 tr:has(td) 會誤含表頭包裝列

- **錯誤訊息**：TODO（貼上完整訊息或 log 片段）
- **重現步驟**：TODO
- **影響範圍**：TODO

## 2. 根本原因

#ContentPlaceHolder1_grd_subjs 在查詢前即存在一個包含表頭的 tr:has(td)，導致 wait_for 立刻通過而不等 PostBack 回應

## 3. 修正或規避方式

點擊 #ContentPlaceHolder1_Button7 時改用 page.expect_response 等待 POST 回應，並將 parser.py 與 selector.py 的列選擇器統一為 tr:has(td:nth-child(2) a)（相關程式碼註解加 `Refs: ISSUE-007`）

## 4. 防回歸

TODO: 對應的測試檔與測試名稱，確保不會再發生。
