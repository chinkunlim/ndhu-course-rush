# ISSUE-006：東華選課系統登入按鈕在初選期間切換為 BtnLogin

- **狀態**：🟢 已根治 (Resolved)
- **發現日期**：2026-12-16
- **Agent**：`Antigravity`
- **任務**：`-`

## 1. 現象

auth.py 寫死點擊 #ContentPlaceHolder1_BtnLoginNew 導致登入逾時失敗

- **錯誤訊息**：TODO（貼上完整訊息或 log 片段）
- **重現步驟**：TODO
- **影響範圍**：TODO

## 2. 根本原因

選課系統首頁同時存在 #ContentPlaceHolder1_BtnLoginNew 與 #ContentPlaceHolder1_BtnLogin，不同開放階段會將其中一個設為不可見

## 3. 修正或規避方式

在 services/auth.py 新增 _click_login_button()，依序偵測並點擊目前可見的登入按鈕（相關程式碼註解加 `Refs: ISSUE-006`）

## 4. 防回歸

TODO: 對應的測試檔與測試名稱，確保不會再發生。
