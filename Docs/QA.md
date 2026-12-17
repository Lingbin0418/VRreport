# 整合稽核與驗收報告 ｜ 2026-12-15

## 1. 基準與專案結構重構

本版以 `Lingbin0418/VRreport` 的 `hub` 分支（`f1391a3`）為基準，針對 **Unreal Engine 5.8（Windows DX11）** 與 **HTC VIVE Cosmos** 完成整合修復與結構重整：

- **扁平化目錄與統一命名**：消除原本多達 6～7 層的巢狀路徑（`Archery/Levels/LingBin/Level_2/Core_L2/...`、`Trials/Trial03/...`、`LV_Archery/...`、`Environment/Trail/...`），統一重構為 `Maps/`、`Shared/`、`Range/`、`Runes/`、`Cliff/`、`Environment/` 等直覺模組資料夾，全數重新儲存參照並清除 108 個 `ObjectRedirector` 與舊殘留目錄。
- **可獨立替換的佈景子關卡**：原分支因 `.gitignore` 排除 `Fantastic_Village_Pack` 與 `VoxelWinter`，本版將自製村莊與自製雪地完全隔離於 `/Game/Maps/L_Hub_Art` 與 `/Game/Maps/L_Range_Art`（Always Loaded 子關卡），主圖僅保留遊戲邏輯，方便組長一鍵移除子關卡並換回原版 Fab 素材。

| 用途 | 地圖完整路徑 | 子關卡 |
|---|---|---|
| 預設大廳（村莊） | `/Game/Maps/L_Hub` | `/Game/Maps/L_Hub_Art` |
| 第一關：射箭 | `/Game/Maps/L_Range` | `/Game/Maps/L_Range_Art` |
| 第二關：符文 | `/Game/Maps/L_Runes` | `/Game/XRFramework/Levels/L_XRTemplate_Lighting` |
| 第三關：斷崖 | `/Game/Maps/L_Cliff` | － |

---

## 2. 修復項目彙整

### VIVE Cosmos 輸入與頭顯追蹤
- **三關輸入映射（Priority 20）**：`IMC_Gaze`（`IA_Draw`）、`IMC_Runes`（`IA_RuneDraw`、`IA_RuneMove`）、`IMC_Weapon_Right`（`IA_Shoot_Right`）均已補齊 `OculusTouch`、`Vive`（含 `Trigger_Click` 與 `Trigger_Axis` 雙重綁定）、`ValveIndex`（`Click` + `Axis`）、`MixedReality`（`Click` + `Axis`）及 `PICO` 右手扳機，以及左搖桿 2D（含 `InputModifierDeadZone`），確保 VIVE Cosmos 透過 SteamVR／VIVE OpenXR 執行時類比扳機與左搖桿皆能直接觸發。
- **第二關 `BP_RunePawn` HMD 視角鎖定修復**：修復原版 `Camera.bUsePawnControlRotation` 恆為 `True` 導致戴 VR 頭顯無法轉頭的問題；現於 `BeginPlay` 依 `IsHeadMountedDisplayEnabled` 自動切換 VR 頭顯模式（關閉 `bUsePawnControlRotation`、設定 `Local` 眼高追蹤）與桌機滑鼠模式。

### 關卡邏輯與除錯清理
- **大廳（`L_Hub`）**：改用 `BP_GazeGameMode` 與三座 `BP_TravelGate`（視線夾角約 10 度內連續凝視 2 秒進關；中央符文門置於上方避免出生誤觸）。
- **射箭（`L_Range`）**：更新 `BP_RangeGameMode.HubLevelName` 與側邊 `Gate_Hub` 返回路徑至 `/Game/Maps/L_Hub`，保留四組 `BP_Formation` 與計分星數結算。
- **符文（`L_Runes`）**：擴大終點 `ExitPad_Hub`（`BP_RuneExitPad`）碰撞盒至 `95 × 95 × 125 cm` 並置中，更新返回路徑至 `/Game/Maps/L_Hub`。
- **斷崖（`L_Cliff`）**：更新 `BP_CliffManager` 預設與關卡實例之 `HubMapName` 至 `/Game/Maps/L_Hub`、`RetryTrial` 重玩路徑至 `/Game/Maps/L_Cliff`；修復 `RespawnPlayer` 碎板重生邏輯，改為往回尋找最近一塊 `bAvailable == True` 的安全平台。
- **關閉螢幕除錯訊息**：關閉全專案所有藍圖 `PrintString` 與 `PrintText` 的 `bPrintToScreen`（共 22 處，驗證 `debug_on_screen = []`）。

### 自製美術、材質與場景邏輯校正
- **大廳村莊**：移除誤留於村莊內的 18 顆 36 公尺雪山巨石與 12 個與木造門柱重疊閃爍的舊黑框柱塊；於 `L_Hub_Art` 樹林外圍（半徑 `4200 cm`）新增 16 座暖色遠山；下移碰撞底板並改為灰岩材質以消除草地外露黑邊；標題更正為 `E N D F I E L D   H U B`。
- **雪地射箭場**：清除 6 個無素材 `NS_VoxelSnowfall` 空殼物件與主圖外圍 18 顆重疊岩石；下移碰撞底板並套用 `MI_Rocks_Snowy` 雪岩材質。
- **環境材質物理粗糙度**：調整 `Content/Environment/Materials/M_*` 共 15 個材質之 `Roughness` 與 `Metallic`，消除預設 `0.5` 造成的塑膠反光。
- **效能與專案設定**：Windows 預設使用 DX11，關閉 Ray Tracing、Virtual Shadow Maps 與 Lumen，設定 4 張 `MapsToCook`，Visual C++ 執行階段已更新至 `14.50.35719`（UE 啟動檢查 `0 error`）。

---

## 3. 自動化驗證結果

1. **資產、藍圖與地圖檢查（`Tools/verify.py`）**：
   - `246` 個套件掃描：**`0` 個遺失 `/Game` 相依、`0` 個殘留 `ObjectRedirector`**
   - `45` 個 Blueprint 重新編譯：**`0` 編譯錯誤、`0` 處螢幕除錯文字**
   - 4 張主地圖 `MapCheck`：**各 `0 Error(s), 0 Warning(s)`**
   - 出生點地面碰撞與所有傳送門／計分板／靶陣 `LineTrace` 視線檢測：**全數通過無遮擋**
   - 第三關斷崖碎板重生 `8` 組邊界情境（含連續兩塊板消失退回前好板）：**`8 / 8 PASS`**
2. **五條遊戲換圖與回程實測（`Test-Travel.ps1`）**：
   - `runes`：大廳 `L_Hub` → 凝視進入 `L_Runes` ✅
   - `pad`：`L_Runes` 終點傳送板站立 3 秒 → 返回 `L_Hub` ✅
   - `range`：大廳 `L_Hub` → 凝視進入 `L_Range` → 60 秒結算返回門 → 返回 `L_Hub` ✅
   - `exit`：`L_Range` 右側 `RETURN` 門凝視 2 秒 → 返回 `L_Hub` ✅
   - `cliff`：大廳 `L_Hub` → 凝視進入 `L_Cliff` → 30 秒超時結算回程 → 返回 `L_Hub` ✅

> **環境限制提醒**：本機未接實體頭顯（OpenXR Loader 無作用中 Runtime），因此實體 **VIVE Cosmos** 左右眼立體畫面、手把實際手感、完整手動解謎通關與幀率，請依 [Handoff.md](Handoff.md) 第 5 節清單於接上頭顯後實機驗收。
