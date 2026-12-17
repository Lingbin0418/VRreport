# CLAUDE.md

## 專案結構
- 專案結構、各關卡位置、操作與驗證方式，請讀 [README.md](README.md)。
- 從 `hub` 分支以來的所有調整（含舊路徑 → 新路徑對照），請讀 [Docs/CHANGES_FROM_HUB.md](Docs/CHANGES_FROM_HUB.md)。

## 規則
- **Fab／商城素材不能用 AI 讀取或修改**：`Content/Fab/`、`Content/LP_RocksandCliffs/`、`Content/VoxelWinter/`、`Content/Fantastic_Village_Pack/`，以及其他從 Fab 取得的素材。
- 地圖只讀取、修改遊戲邏輯 actor（符文、管理器、提示板、門、傳送板等），不要碰佈景。
- **每一步都要測試通過才 commit**：PIE 實測受影響的玩法，並執行 `Tools/verify.py`，最後一行要是 `VERIFY_ALL_PASS`。測試失敗時不要 commit。
- 不要 push，除非使用者明確要求。
