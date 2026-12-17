# 專案維護說明

入口文件為 [README.md](README.md)，交接資料位於 [Docs/Handoff.md](Docs/Handoff.md)。

## 工作範圍

- 使用 Unreal Engine 5.8，保留 `Content/Maps/` 與各關藍圖之間的引用。
- 佈景與遊戲邏輯分開管理。替換佈景時保留出生點、入口與關卡管理器。
- 商城素材由各成員依授權取得。避免修改或重新散布未獲授權的素材。
- 以 [驗證報告](Docs/QA.md) 記錄實際執行過的測試和限制。修改邏輯後可執行 `Tools/verify.py` 與 `Test-Travel.ps1`。
- 不提交 `Saved/`、`Intermediate/`、`DerivedDataCache/` 等本機產物。大型 Unreal 資產使用 Git LFS。
- 只有取得使用者明確授權後才推送 GitHub。

