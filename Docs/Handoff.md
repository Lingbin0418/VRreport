# 組長交接說明 ｜ 終末地 VR 期末專案

更新日期：2026-12-15 ｜ 引擎：Unreal Engine 5.8（Windows，DX11）｜ 目標頭顯：**HTC VIVE Cosmos** ｜ 專案：`final_exam.uproject`

---

## 1. 專案總覽與關卡路線

本版以 `Lingbin0418/VRreport` 的 `hub` 分支（`f1391a3`）為基準完成整合、邏輯修復、資料夾扁平化重構、VIVE Cosmos 輸入適配與自製場景美術校正。所有地圖統一集中於 `/Game/Maps/`，結構一目了然：

| 關卡角色 | 地圖路徑 | 核心藍圖／GameMode | VIVE Cosmos 操作 | 回大廳機制 |
|---|---|---|---|---|
| **大廳（預設啟動圖）** | `/Game/Maps/L_Hub`（含子關卡 `L_Hub_Art`） | `BP_GazeGameMode` ／ `BP_GazePawn` | 轉頭凝視三道門中心圓點 2 秒 | － |
| **第一關：射箭（左門）** | `/Game/Maps/L_Range`（含子關卡 `L_Range_Art`） | `BP_RangeGameMode` ／ `BP_GazePawn` | 按住右扳機轉頭掃視鎖定靶，放開射出追蹤箭 | 60 秒或全滅結算後凝視前方返回門 3 秒，或右側 `RETURN` 門 2 秒 |
| **第二關：符文（中上門）** | `/Game/Maps/L_Runes` | `BP_RunePawn`（自動接管 Player0） | 左搖桿移動；按住右扳機鎖定符文、放開射擊解開兩區石門 | 走上終點發光傳送板（`ExitPad_Hub`）停留 3 秒 |
| **第三關：斷崖（右門）** | `/Game/Maps/L_Cliff` | `BP_XRGameMode` ／ `BP_CliffManager` | 凝視岩台標記，按右扳機發射鉤爪移動；左搖桿左右分段轉向 | 結算後凝視傳送門 2 秒（桌機鍵盤 `H` 返回、`R` 重玩） |

---

## 2. 資料夾重構與命名規範（消除過深層級與混亂命名）

已移除原本多達 6～7 層的巢狀路徑（如 `Archery/Levels/LingBin/Level_2/Core_L2/...`、`Trials/Trial03/...`、`LV_Archery/...`、`Environment/Trail/...`）與全部 108 個 Redirector，並排除 `Saved`、`Intermediate`、`DerivedDataCache` 等編譯暫存，加快開啟與編譯速度：

- `Content/Maps/`：4 張正式遊玩主地圖（`L_Hub`、`L_Range`、`L_Runes`、`L_Cliff`）＋ 2 張獨立佈景子關卡（`L_Hub_Art`、`L_Range_Art`）。
- `Content/Shared/`：共用凝視與玩家資產（`BP_GazeGameMode`、`Gaze/BP_TravelGate`、`Gaze/BP_LevelPortal`、`Gaze/BP_Timer`、`Player/BP_GazePawn`、`Player/IMC_Gaze`、`Materials/`）。
- `Content/Range/`：射箭關卡專屬資產（`BP_RangeGameMode`、`BP_RangeHUD`、`BP_Formation`、`BP_Target`、`BP_Arrow`、`AC_LockOn`、`WBP_RangeHUD` 等）。
- `Content/Runes/`：符文關卡專屬資產（`BP_RunePawn`、`BP_RuneManagerZone1/2`、`BP_RuneZone1/2`、`BP_RuneTarget`、`BP_HintTablet`、`BP_TempleDoor`、`BP_RuneExitPad`、`IMC_Runes` 等）。
- `Content/Cliff/`：斷崖關卡專屬資產（`BP_CliffManager`、`BP_CliffPlatform`、`BP_CliffMovingPlatform`、`BP_CliffVanishPlatform`、`BP_CliffTrapPlatform`、`BP_CliffGrappleHook`、`BP_CliffReturnPortal` 等）。
- `Content/Environment/`：自製低面數村莊（`Hub/SM_Hub_*`）、雪地（`Range/SM_Range_*`）靜態網格與 15 個環境材質（`Materials/M_*`）。

---

## 3. 本次修復重點（遊戲邏輯、VIVE Cosmos 與自製美術）

### A. HTC VIVE Cosmos 頭顯與控制器完整支援
1. **修正第二關 `BP_RunePawn` 戴頭顯無法轉頭的重大 Bug**：原版 `BP_RunePawn` 的 `Camera` 固定開啟 `bUsePawnControlRotation = True`，在 UE5 會覆蓋 `bLockToHmd` 導致 VR 頭顯轉頭無效。已在 `BeginPlay` 加入 `IsHeadMountedDisplayEnabled` 自動判斷：
   - **連接 VIVE Cosmos 時**：自動關閉 `bUsePawnControlRotation` 與 `bUseControllerRotationYaw`、設定 `SetTrackingOrigin(Local)` 與相機相對高度 `55 cm`（神殿內實際視線高度約 `155 cm`），讓 VIVE Cosmos 6DoF 轉頭直接驅動瞄準與移動方向。
   - **未接頭顯（桌機測試）時**：自動維持滑鼠轉視角與 `WASD` 移動。
2. **三關右手扳機與左手搖桿全設定檔綁定**：在 `IMC_Gaze`、`IMC_Runes`、`IMC_Weapon_Right`（皆設為 Priority `20`，高於 VR 範本預設的 `0`）同時綁定 `Trigger_Click` 與 `Trigger_Axis`（涵蓋 `OculusTouch`、`Vive`、`ValveIndex`、`MixedReality`、`PICO`），避免 VIVE Cosmos 類比扳機在部分 SteamVR OpenXR 映射下未觸發二段 Click 的問題；`IMC_Runes` 左搖桿 2D 移動皆已加上 `DeadZone` 防飄移。

### B. 遊戲邏輯與畫面除錯字修復
1. **第三關碎板安全重生（`BP_CliffManager.RespawnPlayer`）**：修正原本跳上消失平台或落空時會重生在已碎裂平台／多退一格的邏輯，改為重生前自動往回搜尋最近一塊 `bAvailable == True` 的安全平台（通過 8 組包含連續兩塊板消失的自動化情境測試）。
2. **大廳與三關往返路徑閉環**：修正斷崖預設回程與 `RetryTrial` 重玩路徑、射箭結算門 `HubLevelName` 與側邊 `RETURN` 門、擴大符文終點 `ExitPad_Hub` 觸發盒至 `95 × 95 × 125 cm` 並置中。
3. **清除全專案螢幕除錯文字**：關閉所有藍圖中 `PrintString` 與 `PrintText` 的 `bPrintToScreen`（包含 `BP_RunePawn` 內原本漏關的 2 處 `PrintText`），驗證 `debug_on_screen` 為 `0` 處。

### C. 自製美術與場景合理性校正
1. **大廳村莊（`L_Hub` ＋ `L_Hub_Art`）**：
   - 清除原本因大小寫判斷漏刪而誤留在綠地村莊內的 **18 顆 36 公尺雪山巨石（`MI_Rocks_Snowy`）**（原本直接穿過村莊房屋與樹林），改於 `L_Hub_Art` 最外圈（半徑 `4200 cm`，樹林外圍）配置 16 座暖色岩山圍合天際線。
   - 移除主圖與 `L_Hub_Art` 木造鳥居門柱重疊閃爍（Z-fighting）的 12 個舊黑框柱塊。
   - 將碰撞底板 `Hub_FloorCollision` 下移至草地與圓形石磚廣場下方並改為灰岩材質，消除原本露出草地外的黑色方塊；將大廳標題由雪地名稱 `FROSTWATCH` 更正為符合專案主題的 `E N D F I E L D   H U B`。
2. **第一關雪地射箭場（`L_Range` ＋ `L_Range_Art`）**：
   - 清除原地圖殘留的 **6 個無素材 `NS_VoxelSnowfall` 空殼物件**，並將主圖外圍 18 顆固定岩石移出，讓 100% 雪地佈景集中於可獨立卸載的 `L_Range_Art` 子關卡。
   - 將碰撞底板 `Range_FloorCollision` 微調至雪地表面下方並套用 `MI_Rocks_Snowy` 雪岩材質，避免遠處深度閃爍。
3. **自製環境材質去塑膠感**：為 `Content/Environment/Materials/M_*` 共 15 個材質補上物理合理的 `Roughness` 與 `Metallic`（雪地、草木、石灰牆、木材採高粗糙度柔光；冰面低粗糙度；黃銅具金屬度；燈籠自發光）。
4. **視線與地面碰撞驗證**：已對大廳與三關出生點執行地面碰撞與凝視目標 `LineTrace` 檢測，確認所有傳送門、計分板與四組靶陣皆零遮擋。

---

## 4. 如何替換為原版 Fab 村莊／雪地場景（組長必讀）

原 GitHub `hub` 分支因 `.gitignore` 排除了 `Fantastic_Village_Pack` 與 `VoxelWinter` 兩套大型商城素材。本專案已將自製村莊與自製雪地完全隔離在 **`L_Hub_Art`** 與 **`L_Range_Art`** 兩個獨立子關卡（Always Loaded），主地圖只保留遊戲邏輯物件，因此組長可隨時無痛替換：

> 兩套素材皆可在 Fab 免費領取 Personal 授權（Fantastic Village Pack、Voxel Biomes: Winter，限過去 12 個月營收或資金未超過 10 萬美元之個人或小團隊，無須購買付費版）。

### 替換步驟（以第一關雪地 `L_Range` 為例，大廳 `L_Hub` 相同）
1. 在 **Epic Games Launcher → Fab Library** 將素材加入專案（`Content/VoxelWinter/` 或 `Content/Fantastic_Village_Pack/`）。
2. 開啟 `/Game/Maps/L_Range`，點選上方選單 **Window → Levels**，對子關卡 **`L_Range_Art`** 按右鍵 → **Remove Level**（整套自製雪地即一次移除）。
3. 在場景中擺放 Fab 雪地物件，**請保留主地圖內原有的遊戲核心物件不要刪除**：
   - `PlayerStart`（玩家出生點，約 `-415.6, -1145.5, 600`，朝向 Yaw `-55°`）
   - `Formation_1_LeftToRight` ～ `Formation_4_Rising`（四組飛行靶陣，高度約 `758～1108`）
   - `BP_ArcheryHUD`（前方 3D 計分倒數看板）
   - `Gate_Hub`（右側 `RETURN` 返回門，約 `-86.6, -868.5, 740`）
   - 新地面高度請維持在 `Z ≈ 500` 左右（與 `Range_FloorCollision` 對齊），避免靶陣過高或埋入地面。
4. 大廳 `/Game/Maps/L_Hub` 同理：在 **Levels** 視窗移除 **`L_Hub_Art`** 後擺放村莊場景，保留 `Start_Hub (0, 0, 10)` 與前方三道門 `Gate_Range`、`Gate_Runes`、`Gate_Cliff`（距離出生點約 `4.5 公尺`，請勿讓建築或樹木擋住出生點看向三道門的視線）。
5. **切勿用其他分支或舊版的 `.umap` 直接覆蓋 `Content/Maps/`**，否則會蓋掉已修復的傳送門、出生點與路徑設定。替換完成後可執行根目錄 `./Test-Travel.ps1` 驗證五條路線。

---

## 5. 展示前 VIVE Cosmos 實機驗收清單

- [ ] **重開機確認**：若剛安裝或更新過 Windows Visual C++ 14.50+ 執行階段（UE 5.8 引擎本身需求，安裝檔位於 `Engine/Extras/Redist/en-us/vc_redist.x64.exe`），請先重開機一次。
- [ ] **VIVE Console ＋ SteamVR 連線**：確認 VIVE Cosmos 頭顯與左右手把在 SteamVR 皆亮綠燈，且 OpenXR Runtime 指向 SteamVR（先開好 SteamVR 再開 `final_exam.uproject`）。
- [ ] **大廳測試（`L_Hub`）**：啟動 VR Preview 戴上頭顯（觸發鏡片間配戴感應器），靜止 5 秒確認不會誤觸進關；凝視任一門 1 秒移開確認計時歸零，凝視滿 2 秒確認順利進關。
- [ ] **第一關射箭（`L_Range`）**：按住右手食指扳機、轉頭掃過多個飛行靶確認變色上鎖、放開扳機確認射出追蹤箭並加分；測一次結算返回門或右側 `RETURN` 門回大廳。
- [ ] **第二關符文（`L_Runes`）**：轉頭確認神殿視角隨 VIVE Cosmos 自由轉動；推左手搖桿確認前後左右移動順暢；按住右扳機鎖定並射擊符文解開兩區石門，最後踩上終點發光板 3 秒回大廳。
- [ ] **第三關斷崖（`L_Cliff`）**：轉頭凝視平台標記按右扳機發射鉤爪；刻意測試消失碎板或落空，確認重生在最近一塊仍可站立的安全平台上；結算後凝視返回門回大廳。
