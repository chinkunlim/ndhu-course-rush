# ISSUE-007：查詢預排課程未等待 PostBack 完成且誤計表頭包裝列

- **狀態**：🟢 已根治 (Resolved)
- **發現日期**：2026-12-16
- **Agent**：`Antigravity`
- **任務**：`-`

## 1. 現象

query_and_parse_courses 按下查詢預排課程後未等待 AJAX PostBack 回應即讀取表格，導致有時只抓到 0 或 1 門課，且 tr:has(td) 會誤含表頭包裝列

- **錯誤訊息**：`Course table loaded with 1 rows`（實際上有 9 門預排課程），或表格僅讀取到內嵌表頭列 `['課程代碼\t課程名稱\t...']`。
- **重現步驟**：登入後於 `course_sele.aspx` 點擊 `#ContentPlaceHolder1_Button7`（「查詢預排課程」），在 AJAX PostBack 回應前立即讀取 `#ContentPlaceHolder1_grd_subjs tr:has(td)`。
- **影響範圍**：`src/ndhu_course_rush/services/parser.py` 漏抓預排課程，且 `src/ndhu_course_rush/services/selector.py` 點擊列索引對齊有誤。

## 2. 根本原因

#ContentPlaceHolder1_grd_subjs 在查詢前即存在一個包含表頭的 tr:has(td)，導致 wait_for 立刻通過而不等 PostBack 回應

## 3. 修正或規避方式

點擊 #ContentPlaceHolder1_Button7 時改用 page.expect_response 等待 POST 回應，並將 parser.py 與 selector.py 的列選擇器統一為 tr:has(td:nth-child(2) a)（相關程式碼註解加 `Refs: ISSUE-007`）

## 4. 防回歸

- 測試檔：[tests/test_parser.py](../../tests/test_parser.py)
- 測試案例：`ParserTest.test_query_and_parse_courses_waits_for_postback_and_course_rows`、`ParserTest.test_write_courses_markdown_preserves_existing_priorities`
