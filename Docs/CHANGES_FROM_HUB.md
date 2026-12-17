# 舊版遷移指南

本分支採用集中地圖與按關卡分類的結構。由 `hub` 或 `final-showcase` 遷移時，先開啟新版 `final_exam.uproject`，再依下表找對應資產。

| 用途 | 舊版位置或名稱 | 新版位置 |
|---|---|---|
| 大廳 | `LV_Archery` | `/Game/Maps/L_Hub` |
| 射箭 | `Archery/Maps/L_Range` | `/Game/Maps/L_Range` |
| 符文 | `L_Rune` | `/Game/Maps/L_Runes` |
| 斷崖 | `L_Trial03_Cliff` | `/Game/Maps/L_Cliff` |
| 斷崖管理 | `BP_Trial03ManagerV4` | `/Game/Cliff/Blueprints/BP_CliffManager` |
| 大廳入口 | 舊傳送板 | `/Game/Shared/Gaze/BP_TravelGate` |
| 第四關 | 新增 | `/Game/Maps/L_Hunt` |

## 遷移順序

1. 先用 Git LFS 取得完整資產，確認 `uasset` 與 `umap` 已下載。
2. 開啟 `L_Hub`，確認四道門分別指向 `L_Range`、`L_Runes`、`L_Cliff`、`L_Hunt`。
3. 舊地圖的關卡邏輯請逐項核對新路徑。直接覆蓋新地圖會還原門、出生點及管理器設定。
4. 若需換佈景，依 [交接說明](Handoff.md) 處理子關卡，保留主地圖的遊戲物件。
5. 執行驗證工具與換圖測試，最後接上頭顯檢查實際輸入。

舊路徑只供辨識。新修改請使用 Content Browser 的重新命名與重新導向修復功能，避免直接在檔案總管搬動 Unreal 資產。

