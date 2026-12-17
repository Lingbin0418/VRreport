# 從 `hub` 分支到 `final-showcase` 的完整變更說明

> **寫給手上還是 `hub` 版本的組長與組員。**
> 基準：`hub` 分支 commit `f1391a3`（2026-12-14，「Hub: merged final_exam project; fix homing arrows colliding with each other」）
> 目前：`final-showcase` 分支（Unreal Engine 5.8，Windows，DX11，目標頭顯 HTC VIVE Cosmos）
>
> 這份文件列出從 hub 到現在**所有**做過的調整，依類別分成：設定、資料夾與命名、遊戲邏輯、VIVE Cosmos 輸入、美術、刪除的檔案、新增的檔案、驗證。檔案對照表是直接拿 GitHub 上 `hub` 的檔案清單和目前分支逐一比對產生的。

---

## 0. 一分鐘總覽

| 項目 | hub（舊） | final-showcase（新） |
|---|---|---|
| 預設地圖 | `/Game/LV_Archery/Maps/LV_Archery` | `/Game/Maps/L_Hub` |
| 三關地圖 | `Archery/Maps/L_Range`、`Archery/Levels/LingBin/Level_2/Maps_L2/L_Rune`、`Trials/Trial03/L_Trial03_Cliff` | 全部集中到 `Content/Maps/`：`L_Range`、`L_Runes`、`L_Cliff` |
| 大廳進關方式 | 踩傳送板（`BP_TeleportPad` 系列） | **凝視**入口圓點 2 秒（新的 `BP_TravelGate`），移開視線就歸零 |
| 缺少的商城素材 | `Fantastic_Village_Pack`、`VoxelWinter` 被 `.gitignore` 排除，下載後大廳和第一關是空的 | 換成專案內建的自製佈景，放在可整個替換的子關卡 `L_Hub_Art`、`L_Range_Art` |
| 檔案數 | 390 | 259（+1 個 ZIP） |
| 路徑最深 | 7 層（`Archery/Levels/LingBin/Level_2/Core_L2/Input/...`） | 3 層（`Runes/Input/IMC_Runes`） |
| 繪圖 API | DX12＋Lumen＋Ray Tracing＋Substrate＋Virtual Shadow Maps | DX11，以上全部關閉（首次開專案的 Shader 編譯快很多） |
| 頭顯 | 未特別適配 | VIVE Cosmos（SteamVR／OpenXR）按鍵與頭顯追蹤都已適配 |
| 回大廳 | 第三關回到不存在的地圖等問題 | 三關都能正確回到 `L_Hub`（自動化測試通過） |

檔案數量變化：hub 的 390 個檔案中，**144 個沒動**、**69 個改名或搬移**（共 108 條改名規則，含 `.umap` 和其 BuiltData）、**177 個沒有被任何關卡使用而移除**；另外**新增 47 個**（自製佈景、凝視傳送門、文件、測試腳本、ZIP）。

---

## 1. 專案與引擎設定（`final_exam.uproject`、`Config/`）

### `final_exam.uproject`
- `TargetPlatforms`：原本列了 12 個平台（Android、IOS、Linux、Mac、PS4、PS5、Switch、XboxOne、XSX、VisionOS…），改為只留 **`Windows`**，避免每次開專案都去檢查用不到的 SDK。
- `PICOController` 外掛的平台由 `Win64 / Linux / Android` 改為只留 `Win64`。
- 移除 `ModelContextProtocol`、`MCPClientToolset`、`AllToolsets` 三個 AI 工具外掛。它們是開發時給 AI 助手用的，遊戲不需要，而且其他組員的電腦不一定有。

### `Config/DefaultEngine.ini`
| 設定 | hub | 現在 | 原因 |
|---|---|---|---|
| `EditorStartupMap`／`GameDefaultMap` | `LV_Archery` | `/Game/Maps/L_Hub` | 地圖改名 |
| `DefaultGraphicsRHI` | DX12（還重複寫了 Default） | **DX11** | 筆電和展示電腦較穩定，Shader 少很多 |
| `r.RayTracing`、`RayTracingProxies` | True | False | 用不到，而且很吃效能 |
| `r.Substrate` | True | False | 搭配 DX11 時單一 Shader 要編 80 秒以上，是開專案超慢的主因 |
| `r.SkinCache.CompileShaders` | True | False | 同上，用不到 |
| `r.DynamicGlobalIlluminationMethod`（Lumen GI） | 1 | 0 | VR 用 Lumen 太吃效能 |
| `r.ReflectionMethod`（Lumen 反射） | 1 | 0 | 同上 |
| `r.Shadow.Virtual.Enable` | 1 | 0 | 同上 |
| `r.GenerateMeshDistanceFields` | True | False | 只有 Lumen 需要 |
| 重複出現的 `AutoExposure`／`LocalExposure` 行 | 各寫兩次 | 只留一次 | 清理 |
| `AndroidFileServer` 外掛 | 開啟、允許網路連線 | 關閉 | 本專案不做 Android 打包 |

### `Config/DefaultGame.ini`
- 新增 `MapsToCook`：`L_Hub`、`L_Range`、`L_Runes`、`L_Cliff`。打包成執行檔時才會把四張地圖都包進去（hub 沒有設定）。

### `Config/DefaultInput.ini`
- 新增兩個預設輸入映射，優先權都是 **20**，比 VR 範本預設的 0 高：
  - `/Game/Shared/Player/IMC_Gaze`
  - `/Game/Runes/Input/IMC_Runes`

  這樣扳機會優先給我們的遊戲邏輯使用，不會被範本的拿取／射擊吃掉。

### 刪除的設定檔
- `Config/Android/AndroidEngine.ini`、`Config/Mac/MacEngine.ini`、`Config/VisionOS/*.ini`：只支援 Windows 後就用不到了。
- `.mcp.json`、`CLAUDE.md`：AI 開發工具的設定，和遊戲無關。

### `.gitignore`／`.gitattributes`
- `.gitignore` 依然排除 `Fantastic_Village_Pack`、`VoxelWinter`，另外新增排除 `Saved/`、`Intermediate/`、`DerivedDataCache/`、`Content/Developers/`、`Content/Collections/` 和 ZIP（`Release/VR_Showcase_UE58.zip` 除外）。
- `.gitattributes`：除了 `.uasset`、`.umap`，`.zip` 也改用 Git LFS 存放。

---

## 2. 資料夾與命名重整

hub 的資料夾是各組員分支直接合併的結果，同一關的東西散在好幾個地方，名稱也有 `L2`、`T3`、`V4`、`Brchery`（拼錯的 Archery 副本）等混雜的命名。現在統一成「**地圖放 `Maps/`，各關資產放在以關卡命名的資料夾**」：

| hub 的位置 | 內容 | 現在的位置 |
|---|---|---|
| `LV_Archery/` | 大廳地圖、傳送板 | 地圖 → `Maps/L_Hub`；傳送板 → `Runes/Blueprints/BP_RuneExitPad` |
| `Archery/`（Blueprints、Components、Materials、UI、Audio、Maps） | 第一關射箭 | `Range/` |
| `Archery/Levels/LingBin/Level_2/...` | 第二關符文 | `Runes/` |
| `Trials/Trial03/` | 第三關斷崖 | `Cliff/`；大廳也會用到的發光材質 → `Shared/Materials/` |
| `Environment/Trail/`（hub 之後才新增的自製佈景） | 自製村莊、雪地 | `Environment/Hub/`、`Environment/Range/`、`Environment/Materials/` |
| `Brchery/` | `Archery` 的舊副本，沒有任何關卡使用 | 已刪除 |

**改名規則**：
- 去掉分支代號：`L2`、`T3`、`Trial03`、`V4`、`V2`。
- 用關卡名稱當前綴：`BP_Trial03ManagerV4` → `BP_CliffManager`、`BP_TestPawnL2` → `BP_RunePawn`、`IMC_ArcheryL2` → `IMC_Runes`。
- 同一類資產用一致的命名：`M_T3_StartGlow` → `M_GlowStart`、`SFX_T3_Fall` → `SFX_Cliff_Fall`。

改名是在 UE 編輯器內用 **Rename Assets** 完成的。所有引用都會跟著更新，事後重新儲存所有引用到的資產，並清除了 108 個 Redirector。所以**藍圖之間的引用都是正確的**（verify.py 檢查：246 個資產，0 個遺失相依）。

### 2.1 完整的「舊路徑 → 新路徑」對照表（108 項）

#### 地圖（7 項）

| hub 舊路徑 | 現在的新路徑 |
|---|---|
| `/Game/LV_Archery/Maps/LV_Archery` | `/Game/Maps/L_Hub` |
| `/Game/Archery/Maps/L_Range` | `/Game/Maps/L_Range` |
| `/Game/Archery/Levels/LingBin/Level_2/Maps_L2/L_Rune` | `/Game/Maps/L_Runes` |
| `/Game/Trials/Trial03/L_Trial03_Cliff` | `/Game/Maps/L_Cliff` |
| `/Game/Trials/Trial03/L_Trial03_Cliff_BuiltData` | `/Game/Maps/L_Cliff_BuiltData` |
| `/Game/Environment/Maps/L_Village_Art` | `/Game/Maps/L_Hub_Art` |
| `/Game/Environment/Maps/L_Winter_Art` | `/Game/Maps/L_Range_Art` |

#### 第一關 射箭（Range）（12 項）

| hub 舊路徑 | 現在的新路徑 |
|---|---|
| `/Game/Archery/Audio/MS_LockPing` | `/Game/Range/Audio/MS_LockPing` |
| `/Game/Archery/Blueprints/BP_ArcheryGameMode` | `/Game/Range/Blueprints/BP_RangeGameMode` |
| `/Game/Archery/Blueprints/BP_ArcheryHUD` | `/Game/Range/Blueprints/BP_RangeHUD` |
| `/Game/Archery/Blueprints/BP_Arrow` | `/Game/Range/Blueprints/BP_Arrow` |
| `/Game/Archery/Blueprints/BP_Formation` | `/Game/Range/Blueprints/BP_Formation` |
| `/Game/Archery/Blueprints/BP_Target` | `/Game/Range/Blueprints/BP_Target` |
| `/Game/Archery/Components/AC_LockOn` | `/Game/Range/Blueprints/AC_LockOn` |
| `/Game/Archery/Materials/M_Hologram` | `/Game/Range/Materials/M_TargetHologram` |
| `/Game/Archery/Materials/M_LockRing` | `/Game/Range/Materials/M_LockRing` |
| `/Game/Archery/Materials/MI_Hologram_Arrow` | `/Game/Range/Materials/MI_ArrowHologram` |
| `/Game/Archery/Materials/MI_Hologram_Default` | `/Game/Range/Materials/MI_TargetHologram` |
| `/Game/Archery/UI/WBP_ArcheryHUD` | `/Game/Range/UI/WBP_RangeHUD` |

#### 第二關 符文（Runes）（22 項）

| hub 舊路徑 | 現在的新路徑 |
|---|---|
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_ArrowBaseL2` | `/Game/Runes/Blueprints/BP_RuneArrow` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_HintTabletL2` | `/Game/Runes/Blueprints/BP_HintTablet` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_RuneL2` | `/Game/Runes/Blueprints/BP_RuneZone1` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_RuneL21` | `/Game/Runes/Blueprints/BP_RuneZone2` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_RuneManagerL2` | `/Game/Runes/Blueprints/BP_RuneManagerZone1` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_RuneManagerL21` | `/Game/Runes/Blueprints/BP_RuneManagerZone2` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_TargetL2` | `/Game/Runes/Blueprints/BP_RuneTarget` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_TempleDoorL2` | `/Game/Runes/Blueprints/BP_TempleDoor` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/BP_TestPawnL2` | `/Game/Runes/Blueprints/BP_RunePawn` |
| `/Game/LV_Archery/BP_TeleportPad` | `/Game/Runes/Blueprints/BP_RuneExitPad` |
| `/Game/LV_Archery/WBP_TeleportCountdown` | `/Game/Runes/UI/WBP_ExitCountdown` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/Audio/MS_LockPingL2` | `/Game/Runes/Audio/MS_RuneLockPing` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/Input/IA_DrawL2` | `/Game/Runes/Input/IA_RuneDraw` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/Input/IA_LookL2` | `/Game/Runes/Input/IA_RuneLook` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/Input/IA_MoveL2` | `/Game/Runes/Input/IA_RuneMove` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/Input/IA_SwitchArrowL2` | `/Game/Runes/Input/IA_RuneSwitchArrow` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/Input/IMC_ArcheryL2` | `/Game/Runes/Input/IMC_Runes` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/M_LockRingL2` | `/Game/Runes/Materials/M_RuneLockRing` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/M_RuneLitL2` | `/Game/Runes/Materials/M_RuneLit` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/M_RuneWrongL2` | `/Game/Runes/Materials/M_RuneWrong` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/M_TargetLockedL2` | `/Game/Runes/Materials/M_RuneTargetLocked` |
| `/Game/Archery/Levels/LingBin/Level_2/Core_L2/M_TargetNormalL2` | `/Game/Runes/Materials/M_RuneTargetNormal` |

#### 第三關 斷崖（Cliff）（22 項）

| hub 舊路徑 | 現在的新路徑 |
|---|---|
| `/Game/Trials/Trial03/Audio/SFX_T3_Fall` | `/Game/Cliff/Audio/SFX_Cliff_Fall` |
| `/Game/Trials/Trial03/Audio/SFX_T3_HookFire` | `/Game/Cliff/Audio/SFX_Cliff_HookFire` |
| `/Game/Trials/Trial03/Audio/SFX_T3_Land` | `/Game/Cliff/Audio/SFX_Cliff_Land` |
| `/Game/Trials/Trial03/Audio/SFX_T3_Success` | `/Game/Cliff/Audio/SFX_Cliff_Success` |
| `/Game/Trials/Trial03/Audio/SFX_T3_TimeUp` | `/Game/Cliff/Audio/SFX_Cliff_TimeUp` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03GazeRing` | `/Game/Cliff/Blueprints/BP_CliffGazeRing` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03GrappleHook` | `/Game/Cliff/Blueprints/BP_CliffGrappleHook` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03ManagerV4` | `/Game/Cliff/Blueprints/BP_CliffManager` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03MovingPlatform` | `/Game/Cliff/Blueprints/BP_CliffMovingPlatform` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03Platform` | `/Game/Cliff/Blueprints/BP_CliffPlatform` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03ReturnPortal` | `/Game/Cliff/Blueprints/BP_CliffReturnPortal` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03ScoreSave` | `/Game/Cliff/Blueprints/BP_CliffScoreSave` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03TrapPlatform` | `/Game/Cliff/Blueprints/BP_CliffTrapPlatform` |
| `/Game/Trials/Trial03/Blueprints/BP_Trial03VanishPlatformV2` | `/Game/Cliff/Blueprints/BP_CliffVanishPlatform` |
| `/Game/Trials/Trial03/Materials/M_T3_CardPaper` | `/Game/Cliff/Materials/M_Cliff_CardPaper` |
| `/Game/Trials/Trial03/Materials/M_T3_CardYellow` | `/Game/Cliff/Materials/M_Cliff_CardYellow` |
| `/Game/Trials/Trial03/Materials/M_T3_GazeGlow` | `/Game/Cliff/Materials/M_Cliff_GazeGlow` |
| `/Game/Trials/Trial03/Materials/M_T3_HookGunmetal` | `/Game/Cliff/Materials/M_Cliff_HookGunmetal` |
| `/Game/Trials/Trial03/Materials/M_T3_HookYellow` | `/Game/Cliff/Materials/M_Cliff_HookYellow` |
| `/Game/Trials/Trial03/Materials/M_T3_SkyBackdrop` | `/Game/Cliff/Materials/M_Cliff_SkyBackdrop` |
| `/Game/Trials/Trial03/Materials/M_T3_TextOverlay` | `/Game/Cliff/Materials/M_Cliff_TextOverlay` |
| `/Game/Trials/Trial03/Materials/M_T3_VanishGlow` | `/Game/Cliff/Materials/M_Cliff_VanishGlow` |

#### 共用（Shared）（8 項）

| hub 舊路徑 | 現在的新路徑 |
|---|---|
| `/Game/Trials/Trial03/Materials/M_T3_CardInk` | `/Game/Shared/Materials/M_CardInk` |
| `/Game/Trials/Trial03/Materials/M_T3_ChainDark` | `/Game/Shared/Materials/M_ChainDark` |
| `/Game/Trials/Trial03/Materials/M_T3_StartGlow` | `/Game/Shared/Materials/M_GlowStart` |
| `/Game/Trials/Trial03/Materials/M_T3_GoalGlow` | `/Game/Shared/Materials/M_GlowGoal` |
| `/Game/Trials/Trial03/Materials/M_T3_MovingGlow` | `/Game/Shared/Materials/M_GlowMoving` |
| `/Game/Trials/Trial03/Materials/M_T3_PortalGlow` | `/Game/Shared/Materials/M_GlowPortal` |
| `/Game/Shared/Materials/M_Hologram` | `/Game/Shared/Materials/M_PortalHologram` |
| `/Game/Shared/Materials/MI_Hologram_Portal` | `/Game/Shared/Materials/MI_PortalHologram` |

#### 自製佈景（Environment）（37 項）

| hub 舊路徑 | 現在的新路徑 |
|---|---|
| `/Game/Environment/Trail/M_Brass` | `/Game/Environment/Materials/M_Brass` |
| `/Game/Environment/Trail/M_Cedar` | `/Game/Environment/Materials/M_Cedar` |
| `/Game/Environment/Trail/M_Clay` | `/Game/Environment/Materials/M_Clay` |
| `/Game/Environment/Trail/M_Ice` | `/Game/Environment/Materials/M_Ice` |
| `/Game/Environment/Trail/M_Lantern` | `/Game/Environment/Materials/M_Lantern` |
| `/Game/Environment/Trail/M_Limewash` | `/Game/Environment/Materials/M_Limewash` |
| `/Game/Environment/Trail/M_Mist` | `/Game/Environment/Materials/M_Mist` |
| `/Game/Environment/Trail/M_Pine` | `/Game/Environment/Materials/M_Pine` |
| `/Game/Environment/Trail/M_Sage` | `/Game/Environment/Materials/M_Sage` |
| `/Game/Environment/Trail/M_Slate` | `/Game/Environment/Materials/M_Slate` |
| `/Game/Environment/Trail/M_Snow` | `/Game/Environment/Materials/M_Snow` |
| `/Game/Environment/Trail/M_Spruce` | `/Game/Environment/Materials/M_Spruce` |
| `/Game/Environment/Trail/M_Teal` | `/Game/Environment/Materials/M_Teal` |
| `/Game/Environment/Trail/M_Tile` | `/Game/Environment/Materials/M_Tile` |
| `/Game/Environment/Trail/M_Wood` | `/Game/Environment/Materials/M_Wood` |
| `/Game/Environment/Trail/SM_Village_Brass` | `/Game/Environment/Hub/SM_Hub_Brass` |
| `/Game/Environment/Trail/SM_Village_Cedar` | `/Game/Environment/Hub/SM_Hub_Cedar` |
| `/Game/Environment/Trail/SM_Village_Clay` | `/Game/Environment/Hub/SM_Hub_Clay` |
| `/Game/Environment/Trail/SM_Village_Lantern` | `/Game/Environment/Hub/SM_Hub_Lantern` |
| `/Game/Environment/Trail/SM_Village_Limewash` | `/Game/Environment/Hub/SM_Hub_Limewash` |
| `/Game/Environment/Trail/SM_Village_Pine` | `/Game/Environment/Hub/SM_Hub_Pine` |
| `/Game/Environment/Trail/SM_Village_Sage` | `/Game/Environment/Hub/SM_Hub_Sage` |
| `/Game/Environment/Trail/SM_Village_Slate` | `/Game/Environment/Hub/SM_Hub_Slate` |
| `/Game/Environment/Trail/SM_Village_Spruce` | `/Game/Environment/Hub/SM_Hub_Spruce` |
| `/Game/Environment/Trail/SM_Village_Teal` | `/Game/Environment/Hub/SM_Hub_Teal` |
| `/Game/Environment/Trail/SM_Village_Tile` | `/Game/Environment/Hub/SM_Hub_Tile` |
| `/Game/Environment/Trail/SM_Village_Wood` | `/Game/Environment/Hub/SM_Hub_Wood` |
| `/Game/Environment/Trail/SM_Winter_Brass` | `/Game/Environment/Range/SM_Range_Brass` |
| `/Game/Environment/Trail/SM_Winter_Cedar` | `/Game/Environment/Range/SM_Range_Cedar` |
| `/Game/Environment/Trail/SM_Winter_Ice` | `/Game/Environment/Range/SM_Range_Ice` |
| `/Game/Environment/Trail/SM_Winter_Lantern` | `/Game/Environment/Range/SM_Range_Lantern` |
| `/Game/Environment/Trail/SM_Winter_Mist` | `/Game/Environment/Range/SM_Range_Mist` |
| `/Game/Environment/Trail/SM_Winter_Pine` | `/Game/Environment/Range/SM_Range_Pine` |
| `/Game/Environment/Trail/SM_Winter_Slate` | `/Game/Environment/Range/SM_Range_Slate` |
| `/Game/Environment/Trail/SM_Winter_Snow` | `/Game/Environment/Range/SM_Range_Snow` |
| `/Game/Environment/Trail/SM_Winter_Spruce` | `/Game/Environment/Range/SM_Range_Spruce` |
| `/Game/Environment/Trail/SM_Winter_Wood` | `/Game/Environment/Range/SM_Range_Wood` |
> 地圖的 `_BuiltData`（光照資料）會跟著地圖一起改名。例如 `L_Trial03_Cliff_BuiltData` → `L_Cliff_BuiltData`。

---

## 3. 遊戲邏輯修正

### 大廳 `L_Hub`（原 `LV_Archery`）
- **進關方式**：原本是 `LV_Archery` 裡的傳送板（`BP_TeleportPad` 系列，要走過去踩上），在 VR 裡很難精準觸發。舊的 `BP_TeleportPad1`、`BP_TeleportPad2` 已經移除；`BP_TeleportPad` 則保留給第二關終點使用（改名為 `BP_RuneExitPad`）。現在換成新的 **`Shared/Gaze/BP_TravelGate`**：每個 Tick 從玩家相機發出視線，視線在入口中央約 10 度範圍內連續停留 **2 秒**就呼叫 `OpenLevel`，移開視線就歸零。
- **三道門的位置**：出生點 `Start_Hub (0,0,10)` 前方約 4.5 公尺。
  - 左前方是 `01 RANGE`（`Gate_Range`）
  - 中央上方是 `02 RUNES`（`Gate_Runes`）。刻意放高，避免玩家一進大廳就誤觸。
  - 右前方是 `03 CLIFF`（`Gate_Cliff`）
- **場景**：hub 的大廳使用 `Fantastic_Village_Pack`，下載後會缺素材。現在改用自製村莊（見第 5 節）。標題文字改成 `E N D F I E L D   H U B`，地上加了「LOOK AT A…」的凝視提示文字。
- GameMode 是 `Shared/BP_GazeGameMode`，玩家是 `Shared/Player/BP_GazePawn`。

### 第一關 射箭 `L_Range`（原 `Archery/Maps/L_Range`）
- `BP_ArcheryGameMode` 改名為 `BP_RangeGameMode`。結算後回大廳的變數 `HubLevelName` 改成 `/Game/Maps/L_Hub`。
- 右側返回門 `Gate_Hub`（`BP_TravelGate`）的目的地改成 `/Game/Maps/L_Hub`，凝視 2 秒回大廳。
- 雪地場景原本使用 `VoxelWinter`，下載後會缺素材。現在改用自製雪地子關卡 `L_Range_Art`。
- 移除 6 個沒有素材的 `NS_VoxelSnowfall` 空殼粒子物件（它們在缺少 VoxelWinter 時會報錯），以及 18 顆和佈景重疊的固定岩石。
- 玩法本身（4 組靶陣共 24 靶、60 秒、鎖定後放開扳機射追蹤箭、星數結算）**沒有更動**。hub 最後一個 commit 修的「追蹤箭互相碰撞」也保留著。

### 第二關 符文 `L_Runes`（原 `.../Level_2/Maps_L2/L_Rune`）
- **終點傳送板**（原 `LV_Archery/BP_TeleportPad`，現在是 `Runes/Blueprints/BP_RuneExitPad`）：觸發範圍原本太小，而且偏離中心，常常站上去卻沒反應。現在擴大為 **95 × 95 × 125 cm** 並置中。站滿 3 秒（`WBP_ExitCountdown` 倒數）回到 `/Game/Maps/L_Hub`。
- **`BP_RunePawn`（原 `BP_TestPawnL2`）戴頭顯無法轉頭**：相機開著 `Use Pawn Control Rotation`，會蓋掉頭顯的轉頭。現在在 `BeginPlay` 判斷 `IsHeadMountedDisplayEnabled`：
  - 有頭顯：關閉 `bUsePawnControlRotation` 和 `bUseControllerRotationYaw`，`SetTrackingOrigin(Local)`，相機高度設為 55 cm，畫面完全由頭顯控制。
  - 沒有頭顯：維持原本的滑鼠視角和 WASD 移動，方便桌機測試。
  - 移動與瞄準原本就是用相機前方向，所以戴頭顯時「看哪裡就往哪裡走、往哪裡射」。
- 解謎內容（兩區符文、石板提示、石門）**沒有更動**。

### 第三關 斷崖 `L_Cliff`（原 `Trials/Trial03/L_Trial03_Cliff`）
- **回大廳**：`BP_CliffManager`（原 `BP_Trial03ManagerV4`）的 `HubMapName` 原本指向一張不存在的大廳地圖，結算後回不去。現在改成 `/Game/Maps/L_Hub`。場景中的實例 `T3_TrialManager` 也一併修正。
- **重玩**：`RetryTrial` 函式內的 `OpenLevel` 改成 `/Game/Maps/L_Cliff`。
- **碎板重生邏輯（重要）**：原本有兩個問題：
  1. 目標平台消失時，重生點會多退一格。
  2. 腳下的平台消失時，會把已經碎掉的平台重新顯示，讓玩家站回碎板上。

  現在 `RespawnPlayer` 會**從目前位置往回找最近一塊 `bAvailable == True`（仍存在）的平台**，在那裡重生。已用 8 種情境自動測試，包括「連續兩塊碎板都消失」，全部通過。
- 玩法（30 秒、按住扳機 1 秒丟鉤爪、移動平台 ×2、碎板 ×2、陷阱岩台 ×4）**沒有更動**。

### 全專案
- 關閉所有藍圖中 `Print String`／`Print Text` 的 **Print to Screen**，共約 22 處，畫面上不會再出現除錯文字。輸出到 Log 的部分保留，除錯時還看得到。

---

## 4. VIVE Cosmos 輸入適配

VIVE Cosmos 透過 **SteamVR 的 OpenXR** 連到 UE。SteamVR 會把 Cosmos 手把模擬成其他控制器的 Profile，所以三組輸入映射都補齊了**所有** UE 5.8 OpenXR 支援的控制器扳機和搖桿，不論 SteamVR 用哪種相容模式都能觸發：

| 輸入映射 | 動作 | 新增的按鍵 |
|---|---|---|
| `Shared/Player/IMC_Gaze`（大廳、射箭） | `IA_Draw`（拉弓） | OculusTouch／Vive／ValveIndex／MixedReality／PICO 右扳機 **Click**，以及 Vive／ValveIndex／MixedReality 右扳機 **Axis** |
| `Runes/Input/IMC_Runes`（符文） | `IA_RuneDraw` | 同上 |
| | `IA_RuneMove`（移動） | OculusTouch／ValveIndex／MixedReality／PICO **左搖桿 2D**（加上 DeadZone，避免搖桿飄移） |
| `XRFramework/Input/IMC_Weapon_Right`（斷崖） | `IA_Shoot_Right` | 同扳機那一列 |

- 同時綁定 Click 和 Axis 的原因：Cosmos 是類比扳機，在部分 SteamVR 映射下不會送出 Click。改用 Axis，按超過一半就算按下。
- 優先權：`IMC_Gaze`、`IMC_Runes` 為 20（見第 1 節），高於 VR 範本預設的 0。
- 原本的鍵盤和滑鼠綁定（左鍵、WASD、空白鍵、H、R）都保留，沒有頭顯也能測試。

---

## 5. 美術

### 為什麼要做自製佈景
hub 的大廳和第一關使用兩套 Fab 商城素材：
- `Fantastic_Village_Pack`（大廳村莊）
- `VoxelWinter`（第一關雪地）

這兩套都被 `.gitignore` 排除，**任何人從 GitHub 下載 hub 都會缺素材**，場景是空的或會報錯。所以現在：

1. 用專案內建的低面數網格做了自製**村莊**和**雪地**（`Content/Environment/`，12＋10 個網格、15 個材質）。
2. 佈景**全部放在獨立的子關卡**：大廳是 `Maps/L_Hub_Art`，第一關是 `Maps/L_Range_Art`。主地圖只放遊戲邏輯物件，例如出生點、門、靶陣、計分板。
3. 組長如果想換回原版 Fab 素材，只要在 **Window → Levels** 移除子關卡，再擺上新場景即可，不會影響遊戲邏輯（步驟見 `README.md` 第 8 節、`Docs/Handoff.md` 第 4 節）。

這兩套素材在 Fab 都有免費的 Personal 授權，已經領取到專案成員的 Fab 收藏庫。不過交件版使用自製佈景，所以組員不用另外下載。

### 校正內容
- **大廳**：
  - 移除誤留在村莊裡的 **18 顆 36 公尺高雪山巨石**（`MI_Rocks_Snowy`）。原本直接穿過房屋和樹木，而且綠色村莊裡出現雪山也不合理。
  - 改在樹林外圈（半徑 42 公尺）放 16 座暖色岩山當作遠景。
  - 移除 12 個和木造門柱重疊、會閃爍（Z-fighting）的舊黑色門框方塊。
  - 碰撞底板 `Hub_FloorCollision` 下移到草地下方並改成灰岩材質，原本會在草地外露出一圈黑色方塊。
- **第一關**：碰撞底板 `Range_FloorCollision` 微調到雪面下方，並套用雪岩材質，避免遠處閃爍。
- **材質**：自製的 15 個材質（`Environment/Materials/M_*`）補上合理的 Roughness／Metallic。原本預設 0.5，看起來像塑膠：
  - 雪、草木、石灰牆、木材：高粗糙度
  - 冰：低粗糙度
  - 黃銅：有金屬感
  - 燈籠：自發光
- **第二、三關**：美術沒有更動（埃及神殿 Fab 素材、LP_RocksandCliffs 岩石）。

### 視線與地面檢查（不需要渲染畫面）
- 大廳出生點看三道門、第一關出生點看 4 組靶陣、計分板和返回門：用三角面精確射線檢查，**全部沒有被佈景擋住**。
- 大廳、第一關、第三關的出生點腳下都有地面。第二關玩家 Pawn 直接放在地板上。
- 第三關每一塊平台都看得到下一塊平台的凝視標記。

---

## 6. 移除的檔案（177 個）

這些檔案在**四張正式地圖中都沒有被引用**，大多是 UE 範本的示範內容、分支合併時留下的重複副本，以及舊的測試地圖。刪除前已用 UE 的資產相依檢查確認沒有被引用，刪除後也再驗證過 0 個遺失相依。如果之後還需要，可以從 `hub` 分支找回。

- **`Content/Archery`**（5 個）：`BP_TestPawn`、`M_DoorL2`、`M_FloorL2`、`L_Rangeee`、`L_Range_MVP`
- **`Content/BP_InteractiveBase.uasset`**（1 個）：`BP_InteractiveBase`
- **`Content/BP_Interactive_Cube.uasset`**（1 個）：`BP_Interactive_Cube`
- **`Content/Brchery`**（22 個）：`MS_LockPing`、`BP_ArcheryGameMode`、`BP_Arrow`、`BP_Formation`、`BP_Target`、`AC_LockOn`、`MS_LockPing`、`BP_ArrowBase`、`BP_Target`、`BP_TestPawn`、`IA_Draw`、`IA_Look`、`IA_Move`、`IA_SwitchArrow`、`IMC_Archery`、`M_LockRing`、`M_TargetLocked`、`M_TargetNormal`、`MI_Hologram_Arrow`、`MI_Hologram_Default`、`M_Hologram`、`M_LockRing`
- **`Content/LP_RocksandCliffs`**（37 個）：`BP_Prefab_01`、`BP_Prefab_02`、`BP_Prefab_03`、`BP_Prefab_04`、`BP_Prefab_RockCluster_Master`、`Demonstration`、`Overview`、`SM_Rock_Large_01`、`SM_Rock_Large_08`、`sm_cliff_10`、`sm_cliff_11`、`sm_cliff_12`、`sm_cliff_13`、`sm_cliff_14`、`sm_cliff_15`、`sm_cliff_16`、`sm_cliff_17`、`sm_mountain_05`、`sm_mountain_06`、`sm_rock_arch_01`、`sm_rock_archbridge`、`sm_rock_clump_01`、`sm_rock_clump_02`、`sm_rock_clump_04`、`sm_rock_large_02`、`sm_rock_large_03`、`sm_rock_large_04`、`sm_rock_large_05`、`sm_rock_large_13`、`sm_rock_large_14`、`sm_rock_large_15`、`sm_rock_large_16`、`sm_rock_large_17`、`sm_rock_slab`、`sm_rock_small_01`、`sm_rock_small_02`、`sm_rock_small_03`
- **`Content/LV_Archery`**（3 個）：`BP_TeleportPad1`、`BP_TeleportPad2`、`LV_WinterArchery`
- **`Content/LevelPrototyping`**（23 個）：`BP_DoorFrame`、`SM_Door`、`SM_DoorFrame_Corner`、`SM_DoorFrame_Edge`、`MI_GlowNT`、`M_GradientGlow`、`M_SimpleGlow`、`SM_CircularBand`、`SM_CircularGlow`、`NS_JumpPad`、`BP_JumpPad`、`SM_TargetBaseMesh`、`BP_WobbleTarget`、`MI_DefaultColorway`、`MI_PrototypeGrid_Gray_02`、`MI_PrototypeGrid_Gray_Round`、`MI_PrototypeGrid_TopDark`、`M_FlatCol`、`SM_ChamferCube`、`SM_Plane`、`SM_QuarterCylinder`、`SM_QuarterCylinderOuter`、`SM_Ramp`
- **`Content/Shared`**（4 個）：`BP_GazeTeleportPad`、`BP_Interactive_Cube`、`L_GazeTest`、`MI_Hologram_Pad`
- **`Content/Trials`**（1 個）：`BP_Trial03TeleportArrow`
- **`Content/VRSpectator`**（11 個）：`EVRSpectatorMode`、`IA_VRSpectator_FOV`、`IA_VRSpectator_FOV_Reset`、`IA_VRSpectator_FadeInOut`、`IA_VRSpectator_Look`、`IA_VRSpectator_Move`、`IA_VRSpectator_ResetRotation`、`IA_VRSpectator_Toggle`、`IMC_VRSpectator`、`RT_VRSpectator`、`VRSpectator`
- **`Content/Weapons`**（27 個）：`FirstPersonTemplateWeaponFire02`、`M_GrenadeLauncher`、`M_ProjectileBullet`、`FirstPersonProjectileMesh`、`PA_GrenadeLauncher`、`SKM_GrenadeLauncher`、`SK_GrenadeLauncher`、`SM_GrenadeLauncher`、`T_FPGun_M`、`T_FPGun_N`、`MI_Weapon_Pistol`、`PA_Pistol`、`SKM_Pistol`、`SK_Pistol`、`SM_Pistol`、`T_Pistol_AORM`、`T_Pistol_D`、`T_Pistol_Masks`、`T_Pistol_N`、`M_Rifle`、`M_Weapon`、`PA_Rifle`、`SKM_Rifle`、`SK_Rifle`、`SM_Rifle`、`T_Rifle_BC`、`T_Rifle_N`
- **`Content/XRFramework`**（18 個）：`Fire01`、`Fire_Cue`、`BP_Grabbable_SmallCube`、`BP_Pistol`、`BP_Projectile`、`PistolFireHapticEffect`、`IA_Menu_Interact_Left_Released`、`IA_Menu_Interact_Right_Released`、`L_XRTemplate`、`L_XRTemplate_BuiltData`、`MI_Grid_Accent`、`MI_Grid_Default`、`MI_Projectile`、`MI_VRColorway`、`M_GridRotation`、`M_LeftEyeGreen_RightEyeRed`、`M_Projectile`、`T_Grid`
- **`Content/XRMannequins`**（18 個）：`MI_Quinn_01`、`MI_Quinn_02`、`SKM_QuinnXR_left`、`SKM_QuinnXR_right`、`T_Quinn_01ID_BN`、`T_Quinn_01ID_D`、`T_Quinn_01ID_MSR_MSK`、`T_Quinn_01ID_N`、`T_Quinn_01ID_Tan`、`T_Quinn_01_ASAOMASK_MSK`、`T_Quinn_01_CCRCCPlastic_MSK`、`T_Quinn_02ID_BN`、`T_Quinn_02ID_D`、`T_Quinn_02ID_MSR_MSK`、`T_Quinn_02ID_N`、`T_Quinn_02ID_Tan`、`T_Quinn_02_ASAOMASK_MSK`、`T_Quinn_02_CCRCCPlastic_MSK`
- **`（專案根目錄／Config）`**（6 個）：`.mcp`、`CLAUDE`、`AndroidEngine`、`MacEngine`、`VisionOSDeviceProfiles`、`VisionOSEngine`
---

## 7. 新增的檔案

| 檔案 | 用途 |
|---|---|
| `Content/Shared/Gaze/BP_TravelGate` | 新的凝視傳送門（大廳三道門、第一關返回門） |
| `Content/Maps/L_Hub_Art`、`Content/Maps/L_Range_Art` | 可整個替換的自製佈景子關卡 |
| `Content/Environment/Hub/SM_Hub_*`（12）、`Range/SM_Range_*`（10）、`Materials/M_*`（15） | 自製村莊、雪地網格和材質 |
| `README.md` | 專案總說明（每一關放在哪裡、操作、啟動步驟） |
| `Docs/CHANGES_FROM_HUB.md` | 本文件 |
| `Docs/Handoff.md` | 組長交接說明（換場景、實機驗收清單） |
| `Docs/QA.md` | 稽核與驗收報告 |
| `Docs/Travel.log.txt` | 最近一次自動化測試紀錄 |
| `Tools/verify.py` | 全專案自動驗證腳本 |
| `Test-Travel.ps1` | 五條「大廳 ↔ 關卡」換圖自動測試 |
| `Release/VR_Showcase_UE58.zip` | 整份專案的 ZIP 懶人包 |

---

## 8. 驗證結果

| 檢查 | 結果 |
|---|---|
| `Tools/verify.py`：246 個資產相依 | 0 個遺失、0 個殘留 Redirector |
| 45 個 Blueprint 編譯 | 0 錯誤，畫面除錯文字 0 處 |
| 4 張地圖 Map Check | 各 0 Error、0 Warning |
| 斷崖碎板重生 8 種情境 | 全部通過 |
| `Test-Travel.ps1` 遊戲模式 5 條路線 | 大廳→符文、大廳→斷崖→超時回大廳、大廳→射箭→結算回大廳、符文終點板→大廳、射箭返回門→大廳，全部通過 |
| 從 GitHub 重新 clone 後再跑 verify.py | 通過（下載後可以直接開啟） |

**尚未驗證**：這些測試都在沒有接頭顯的電腦上執行。實際戴上 VIVE Cosmos 的手感、手把按鍵和幀率，以及畫面美感，需要上台前在展示電腦走一次 `README.md` 第 11 節的檢查清單。

---

## 9. 誰做了什麼（工作流程）

1. **hub（`f1391a3`）**：合併了 `level1-archery`、Level 2 符文和 `level3-cliff` 三關。
2. **整合第一階段（Codex 協助）**：修正輸入映射和優先權；把大廳改成凝視進關；修正符文傳送板和斷崖回程；製作自製佈景；設定 MapsToCook；改用 DX11；修正碎板重生；關閉畫面除錯字。
3. **整合第二階段（Antigravity 協助）**：資料夾和命名重整（108 項改名）；VIVE Cosmos 按鍵和 `BP_RunePawn` 頭顯修正；大廳和第一關美術校正；關閉 Substrate；目標平台精簡。
4. **收尾（Claude Code 協助）**：複查藍圖接線、無渲染的視線和地面檢查、完整重新驗證、撰寫 README 和本文件、建立 `final-showcase` 分支並推上 GitHub、製作 ZIP。

所有調整都由專案成員確認後才套用，並且都在 `final-showcase` 這個獨立分支上，**`hub`、`main`、`level1-archery`、`level3-cliff` 都沒有被修改**。
