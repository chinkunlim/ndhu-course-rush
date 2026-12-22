# ISSUE-006：東華選課系統登入按鈕在初選期間切換為 BtnLogin

- **狀態**：🟢 已根治 (Resolved)
- **發現日期**：2026-12-16
- **Agent**：`Antigravity`
- **任務**：`-`

## 1. 現象

auth.py 寫死點擊 #ContentPlaceHolder1_BtnLoginNew 導致登入逾時失敗

- **錯誤訊息**：`playwright._impl._errors.TimeoutError: Locator.click: Timeout 30000ms exceeded. waiting for locator("#ContentPlaceHolder1_BtnLoginNew") ... element is not visible`
- **重現步驟**：於大三初選期間（2026-12-16）執行 `uv run ndhu-course-rush --query-only --headless --non-interactive` 登入 `course_sele.aspx`。
- **影響範圍**：`src/ndhu_course_rush/services/auth.py` 的 `perform_login()` 無法登入選課系統。

## 2. 根本原因

選課系統首頁同時存在 #ContentPlaceHolder1_BtnLoginNew 與 #ContentPlaceHolder1_BtnLogin，不同開放階段會將其中一個設為不可見

## 3. 修正或規避方式

在 services/auth.py 新增 _click_login_button()，依序偵測並點擊目前可見的登入按鈕（相關程式碼註解加 `Refs: ISSUE-006`）

## 4. 防回歸

- 測試檔：[tests/test_auth.py](../../tests/test_auth.py)
- 測試案例：`AuthServiceTest.test_perform_login_uses_visible_btn_login_when_btn_login_new_hidden`、`test_perform_login_uses_btn_login_new_when_visible`、`test_perform_login_raises_when_no_login_button_visible`
