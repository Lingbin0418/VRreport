# 終末地 VR｜四關整合版（level4-wip）

> Unreal Engine **5.8**｜Windows｜DX11｜OpenXR｜目標頭顯 **HTC VIVE Cosmos**（透過 SteamVR）
> 專案檔：`final_exam.uproject`｜預設啟動地圖：`/Game/Maps/L_Hub`

這個分支是全組**四個關卡的整合版**。它從 `final-showcase` 分支的 `690b0af` 接著做，**不是 orphan**：`final-showcase` 的歷史都保留在這個分支裡。`final-showcase` 本身維持原狀。

和 `final-showcase` 相比，新增了這些內容：

- **第 4 關 狩獵 Hunt**（`L_Hunt`）：石像守衛、凝視停止與凝視能量、一般箭／傳送箭、要害、出口、自動脫困、結束時的返回門／重來門
- **第 4 關佈景**：子關卡 `L_Hunt_Art` 和它用到的 Fab 素材 `Content/Inferno_World_Free/` 已放進 repo（用 Git LFS 存放）
- **大廳**：第 4 道門 `Gate_Hunt`、村長 NPC、過關記錄（金色勾勾、燈籠、「村莊管理員」稱號）
- **組員關卡的小修正**：符文的鎖定與命中判定、終點傳送板改成凝視觸發；各關在過關時記錄進度
- **VR 顯示**：所有 UI 在頭顯裡都看得到；切換箭種加上左手扳機
- `Tools/verify.py` 的對應檢查

> **`690b0af` 之後每個 commit 改了什麼**（含動到組員關卡的部分），請讀 [Docs/CHANGES_AFTER_SHOWCASE.md](Docs/CHANGES_AFTER_SHOWCASE.md)。
>
> **手上還是 `hub` 版本的組長和組員，請先讀 [Docs/CHANGES_FROM_HUB.md](Docs/CHANGES_FROM_HUB.md)。** 裡面逐項列出從 hub 到 `final-showcase` 的所有調整：設定、108 項舊路徑→新路徑對照、遊戲邏輯修正、VIVE Cosmos 按鍵、美術、刪除與新增的檔案、驗證結果。

---

## 目錄

1. [遊戲流程一覽](#1-遊戲流程一覽)
2. [每個關卡放在哪裡（最重要）](#2-每個關卡放在哪裡最重要)
3. [資料夾結構](#3-資料夾結構)
4. [第一次開啟專案](#4-第一次開啟專案)（含 [ZIP 懶人包](#zip-懶人包releasevr_showcase_ue58zip)）
5. [VIVE Cosmos 實機展示步驟](#5-vive-cosmos-實機展示步驟)
6. [操作方式總表](#6-操作方式總表)
7. [各關卡詳細說明](#7-各關卡詳細說明)
8. [如何替換場景美術（組長必讀）](#8-如何替換場景美術組長必讀)
9. [自動化驗證](#9-自動化驗證)
10. [本版修正紀錄](#10-本版修正紀錄)
11. [已知限制與上台前檢查清單](#11-已知限制與上台前檢查清單)
12. [常見問題](#12-常見問題)

---

## 1. 遊戲流程一覽

```text
                         ┌──────────────────────────┐
                         │  大廳 L_Hub（村莊廣場）  │  ← 遊戲啟動點
                         │  凝視入口圓點 2 秒進入   │
                         └──────┬─────┬─────┬───────┘
                    左前方      │     │中央上方   │ 右前方
              ┌─────────────────┘     │     └──────────────────┐
              ▼                       ▼                        ▼
   ┌────────────────────┐ ┌──────────────────────┐ ┌──────────────────────┐
   │ 01 RANGE 射箭      │ │ 02 RUNES 符文神殿    │ │ 03 CLIFF 斷崖攀爬    │
   │ /Game/Maps/L_Range │ │ /Game/Maps/L_Runes   │ │ /Game/Maps/L_Cliff   │
   │ 60 秒鎖定射擊飛靶  │ │ 射擊符文解開兩道石門 │ │ 鉤爪跳躍登頂、限時   │
   └─────────┬──────────┘ └──────────┬───────────┘ └──────────┬───────────┘
             │ 結算後凝視返回門      │ 凝視終點傳送板 2 秒    │ 結算後凝視返回門
             └───────────────────────┴────────────────────────┘
                                     ▼
                               回到大廳 L_Hub
```

```text
   大廳右側第 4 道門（03 CLIFF 再往右）
              ▼
   ┌──────────────────────────────────────────────────────┐
   │ 04 HUNT 狩獵試煉                                     │
   │ /Game/Maps/L_Hunt                                    │
   │ 別移開視線：凝視停住守衛、傳送箭逃到出口或擊破要害   │
   └─────────────┬────────────────────────────────────────┘
                 │ 勝負後凝視返回門（落敗另有重試門）
                 ▼
           回到大廳 L_Hub
```

四關彼此獨立，玩家可以依任意順序遊玩，每一關結束後都會回到大廳。

過關會記在 `BP_EndfieldGameInstance`（只存在記憶體，重開遊戲就歸零）。回到大廳時，村長 NPC 會說出新的進度，已過關的門上方會亮起金色勾勾；四關全過後大廳燈籠全亮，並顯示「村莊管理員」稱號。

---

## 2. 每個關卡放在哪裡（最重要）

所有**地圖**都集中放在 `Content/Maps/`。每一關的**藍圖、材質、音效、UI**則放在以關卡命名的資料夾裡。

| 關卡 | 地圖（Content Browser 路徑） | 關卡專屬資產資料夾 | GameMode／玩家 Pawn | 大廳入口（Actor 名稱與位置） |
|---|---|---|---|---|
| **大廳 Hub** | `Content/Maps/L_Hub`，佈景子關卡 `L_Hub_Art` | `Content/Shared/`（共用）、`Content/Environment/Hub/`（佈景） | `BP_GazeGameMode`／`BP_GazePawn` | 出生點 `Start_Hub (0, 0, 10)` |
| **01 射箭 Range** | `Content/Maps/L_Range`，佈景子關卡 `L_Range_Art` | `Content/Range/` | `BP_RangeGameMode`／`BP_GazePawn` | 大廳**左前方**的 `BP_TravelGate`（Destination = `/Game/Maps/L_Range`） |
| **02 符文 Runes** | `Content/Maps/L_Runes` | `Content/Runes/`、`Content/Fab/`（埃及神殿素材） | `BP_XRGameMode`／`BP_RunePawn`（自動接管玩家 0） | 大廳**中央上方**的 `BP_TravelGate`（Destination = `/Game/Maps/L_Runes`） |
| **03 斷崖 Cliff** | `Content/Maps/L_Cliff`（含 `L_Cliff_BuiltData` 光照資料） | `Content/Cliff/`、`Content/LP_RocksandCliffs/`（岩石素材） | 專案預設 `BP_XRGameMode`／XR 範本 VR Pawn；流程由 `BP_CliffManager` 控制 | 大廳**右前方**的 `BP_TravelGate`（Destination = `/Game/Maps/L_Cliff`） |
| **04 狩獵 Hunt** | `Content/Maps/L_Hunt`，佈景子關卡 `Content/Maps/L_Hunt_Art` | `Content/Hunt/`；佈景用 `Content/Inferno_World_Free/`（Fab 素材，已在 repo，用 Git LFS 存放） | `BP_HuntGameMode`（繼承 `BP_RangeGameMode`）／`BP_GazePawn` | 大廳**右側**（Cliff 再往右）的 `Gate_Hunt`（Destination = `/Game/Maps/L_Hunt`） |

### 各關「回大廳」的設定位置

如果要修改，請改這些地方：

| 關卡 | 回程物件 | 設定欄位 |
|---|---|---|
| 射箭 | `L_Range` 裡右側的 `RETURN` 門（`BP_TravelGate`）＋結算後出現的返回門 | 門的 `Destination`；`BP_RangeGameMode` 的 `HubLevelName` |
| 符文 | `L_Runes` 裡的終點發光板 `BP_RuneExitPad`（位置約 `-2280, -80, -10`） | `DestinationLevel` |
| 斷崖 | `L_Cliff` 裡的 `BP_CliffManager`（Actor 名稱 `T3_TrialManager`） | `HubMapName`；重玩路徑在函式 `RetryTrial` |
| 狩獵 | 結束時在玩家面前生成的 `BP_LevelPortal`（勝利＝返回門，失敗＝重來門） | `BP_HuntGameMode` 的 `HubLevelName`、`RetryLevelName` |

> 目前所有回程目標都是 `/Game/Maps/L_Hub`，所有入口目標都是 `/Game/Maps/L_Range`、`L_Runes`、`L_Cliff`、`L_Hunt`。如果之後要更改地圖名稱，**請在 UE 的 Content Browser 裡用 Rename**，不要直接在檔案總管改檔名。另外別忘了同步修改上述欄位，以及 `Config/DefaultEngine.ini`、`Config/DefaultGame.ini` 中的地圖路徑。

---

## 3. 資料夾結構

```text
VR_Showcase/
├── final_exam.uproject          # 用 UE 5.8 開這個檔
├── README.md                    # 本說明
├── Test-Travel.ps1              # 自動測 5 條「大廳 ↔ 關卡」換圖路線
├── Release/
│   └── VR_Showcase_UE58.zip     # 整份專案的 ZIP 懶人包（見第 4 節）
├── Config/                      # 引擎設定（DX11、OpenXR、預設地圖、打包地圖清單、輸入）
├── Docs/
│   ├── CHANGES_FROM_HUB.md      # ★ 從 hub 分支到現在的完整變更說明
│   ├── Handoff.md               # 組長交接說明（場景替換、實機驗收清單）
│   ├── QA.md                    # 整合稽核與驗收報告
│   └── Travel.log.txt           # 自動化測試紀錄
├── Tools/
│   └── verify.py                # 全專案自動驗證腳本（見第 9 節）
└── Content/
    ├── Maps/                    # ★ 所有地圖
    │   ├── L_Hub.umap           #   大廳（遊戲邏輯：出生點、四道入口門、村長、過關標記）
    │   ├── L_Hub_Art.umap       #   大廳佈景子關卡（自製村莊，可整個替換）
    │   ├── L_Range.umap         #   第一關射箭（遊戲邏輯：出生點、4 組靶陣、計分板、返回門）
    │   ├── L_Range_Art.umap     #   第一關佈景子關卡（自製雪地，可整個替換）
    │   ├── L_Runes.umap         #   第二關符文神殿
    │   ├── L_Cliff.umap         #   第三關斷崖
    │   ├── L_Cliff_BuiltData.uasset
    │   └── L_Hunt.umap          #   第四關狩獵（遊戲邏輯＋氣氛；佈景在子關卡 L_Hunt_Art.umap）
    ├── Shared/                  # 全組共用
    │   ├── BP_GazeGameMode      #   大廳 GameMode
    │   ├── Gaze/                #   BP_TravelGate（凝視傳送門）、BP_LevelPortal、BP_Timer、WBP_Timer、BP_InteractiveBase
    │   ├── Player/              #   BP_GazePawn（凝視玩家）、IMC_Gaze、IA_Draw、IA_GazeLook、WBP_Crosshair
    │   ├── Materials/           #   發光、傳送門全息等共用材質
    │   ├── Progress/            #   BP_EndfieldGameInstance（過關進度）、BP_GateClearMark（門上的勾勾）、WBP_VillageTitle、M_ClearMark
    │   └── NPC/                 #   BP_VillageElder（村長）、WBP_ElderDialog、WBP_ElderGaze、M_WarmLanternGlow、NS_ElderCelebrate
    ├── Range/                   # 第一關專屬
    │   ├── Blueprints/          #   BP_RangeGameMode、BP_RangeHUD、BP_Formation、BP_Target、BP_Arrow、AC_LockOn
    │   ├── Materials/           #   靶與箭的全息材質、鎖定環
    │   ├── UI/WBP_RangeHUD
    │   └── Audio/MS_LockPing
    ├── Runes/                   # 第二關專屬
    │   ├── Blueprints/          #   BP_RunePawn、BP_RuneManagerZone1/2、BP_RuneZone1/2、BP_RuneTarget、
    │   │                        #   BP_RuneArrow、BP_HintTablet、BP_TempleDoor、BP_RuneExitPad
    │   ├── Input/               #   IMC_Runes、IA_RuneDraw、IA_RuneMove、IA_RuneLook、IA_RuneSwitchArrow
    │   ├── Materials/  UI/WBP_ExitCountdown  Audio/MS_RuneLockPing
    ├── Cliff/                   # 第三關專屬
    │   ├── Blueprints/          #   BP_CliffManager、BP_CliffPlatform、BP_CliffMovingPlatform、
    │   │                        #   BP_CliffVanishPlatform、BP_CliffTrapPlatform、BP_CliffGrappleHook、
    │   │                        #   BP_CliffGazeRing、BP_CliffReturnPortal、BP_CliffScoreSave
    │   ├── Materials/           #   卡片風格、鉤爪、消失平台發光等材質
    │   └── Audio/               #   SFX_Cliff_*（發射、落地、墜落、成功、超時）
    ├── Hunt/                    # 第四關專屬
    │   ├── Blueprints/          #   BP_HuntGameMode、BP_HuntDirector、BP_HuntGuardian、BP_HuntWeakPoint、BP_HuntExit、BP_HuntBanner
    │   ├── UI/                  #   WBP_HuntHUD（凝視能量、箭種、訊息）
    │   ├── Materials/           #   M_HuntWeakPoint（要害脈動發光）、M_HuntStone、M_HuntEmber、M_GlowHunt（大廳第 4 門框）
    │   └── FX/                  #   NS_HuntEmbers（飄散火星）、NS_HuntWeakPointBurst（要害爆散）
    ├── Environment/             # 自製低面數佈景
    │   ├── Hub/                 #   SM_Hub_*（村莊）
    │   ├── Range/               #   SM_Range_*（雪地）
    │   └── Materials/           #   M_*（15 個佈景材質）
    ├── Fab/                     # 第二關用的埃及神殿素材（Fab）
    ├── LP_RocksandCliffs/       # 第三關與大廳外圈用的岩石素材
    ├── LevelPrototyping/        # UE 原型網格（方塊、球等）
    ├── XRFramework/             # UE 5.8 VR 範本核心（BP_XRGameMode、VR Pawn、IMC_Weapon_Right…）
    └── XRMannequins/            # UE 5.8 VR 範本手部模型
```

**命名規則**：

| 前綴 | 類型 |
|---|---|
| `L_` | 地圖 |
| `BP_` | Blueprint |
| `AC_` | Actor Component |
| `WBP_` | Widget |
| `M_` / `MI_` | 材質／材質實例 |
| `SM_` | 靜態網格 |
| `IA_` / `IMC_` | 輸入動作／輸入映射 |
| `MS_` / `SFX_` | 音效 |

---

## 4. 第一次開啟專案

1. 安裝 **Unreal Engine 5.8**（Epic Games Launcher）。
2. 取得專案：
   ```powershell
   git lfs install
   git clone -b level4-wip https://github.com/Lingbin0418/VRreport.git VR_Showcase
   ```
   `.uasset`／`.umap` 使用 **Git LFS** 儲存，**一定要先安裝 Git LFS**，否則抓下來的會是只有幾百 bytes 的指標檔，UE 會打不開。第 4 關的佈景（`L_Hunt_Art` 和 `Content/Inferno_World_Free/`）也在 repo 裡，同樣要 Git LFS 才抓得到。不想用 git 的話，請改用下方的 **ZIP 懶人包**。
3. 建議把專案放在**路徑短的本機磁碟**，例如 `D:\VR_Showcase`。
4. 雙擊 `final_exam.uproject`。第一次開啟需要編譯 Shader，大約 5–20 分鐘，視電腦而定，請等右下角進度跑完。
5. 打開後會自動進入大廳 `L_Hub`。

> **需不需要 Visual Studio？**
> - **在編輯器裡遊玩（Play／VR Preview）不需要** Visual Studio。這個專案只有藍圖。
> - **打包成 exe 需要**：專案啟用了 OpenXR 等 VR 外掛，打包時 UE 會把它當成有程式碼的專案，重新編譯遊戲執行檔。請安裝 **Visual Studio 2022**，勾選「**使用 C++ 的遊戲開發**」工作負載，並確認有 **MSVC v143 建置工具（最新版）** 和 **Windows 11 SDK 10.0.22621.0**。沒裝的話，打包會出現「SDK Not Setup」，接著失敗並顯示 `Sdk: not found`。

> 如果出現「需要 Visual C++ 14.50 以上執行階段」：這是 UE 5.8 引擎本身的需求，不是專案的問題。請執行 `UE_5.8\Engine\Extras\Redist\en-us\vc_redist.x64.exe`，然後重開機。

### ZIP 懶人包（`Release/VR_Showcase_UE58.zip`）

**這個 ZIP 是什麼**：`level4-wip` 分支的整份專案打包成的單一壓縮檔，**四關都有，含第 4 關佈景**（`L_Hunt_Art` 和 `Content/Inferno_World_Free/`）。它**不包含** `Saved/`、`Intermediate/`、`DerivedDataCache/` 這類開啟專案時會自動產生的暫存。檔案數、大小和打包時的 commit，詳見 `Release/ZIP_INFO.txt`。

**誰該用它**：

- 不會用 git，或電腦沒有安裝 Git LFS 的組員
- 要把專案拷貝到**展示用電腦**、隨身碟或雲端硬碟的組長
- 想保留一份「期末交件版」備份的人

**怎麼用**：

1. 在 GitHub 切到 `level4-wip` 分支 → 進入 `Release/` → 點 `VR_Showcase_UE58.zip` → 按右上角 **Download raw file**。這個 ZIP 用 Git LFS 存放，網頁上的下載按鈕會給你完整檔案。
2. 解壓縮到路徑短的本機磁碟，例如 `D:\`，會得到 `D:\VR_Showcase\`。
3. 雙擊 `VR_Showcase\final_exam.uproject`，後續步驟和上面相同。

> ZIP 是交件當下的快照。之後如果有人修改了分支內容，請重新打包 ZIP 並一起 commit，避免兩者內容不一致。

---

## 5. VIVE Cosmos 實機展示步驟

1. **先接頭顯，再開 UE**：VIVE Cosmos 接上電腦後，依序開啟 **VIVE Console → SteamVR**，確認頭顯和左右兩支手把在 SteamVR 視窗裡都顯示為綠色。
2. **確認 OpenXR Runtime 是 SteamVR**：打開 SteamVR 設定 → OpenXR，按「設為目前 OpenXR Runtime」。
3. 開啟 `final_exam.uproject`，在上方工具列 **Play** 旁的下拉選單選擇 **VR Preview**。
4. 戴上頭顯。鏡片中間有配戴感應器，沒戴上（或沒遮住）時，OpenXR 不會把按鍵送進遊戲。
5. 站在村莊廣場上，轉頭看入口圓點 2 秒即可進入關卡。

> 如果 UE 已經開著才接頭顯，**請重開 UE**，否則不會進入 VR。
> 沒有頭顯時，直接按一般 **Play** 也能用滑鼠和鍵盤測完整流程（見下表）。

---

## 6. 操作方式總表

VIVE Cosmos 手把在 SteamVR 下會以 OpenXR 的控制器 Profile 送進 UE。專案三組輸入映射（`IMC_Gaze`、`IMC_Runes`、`IMC_Weapon_Right`，優先權 20）已同時綁定以下控制器的**扳機 Click＋Axis**和**左搖桿 2D（含 DeadZone）**：

- Oculus Touch
- Vive
- Valve Index
- Mixed Reality
- PICO

所以不論 SteamVR 用哪一種相容模式，都能觸發。

> UE 5.8 內建的 OpenXR 沒有獨立的「HTC Vive Cosmos controller」Profile（要另外裝 VIVE OpenXR 外掛才有）。Cosmos 手把經過 SteamVR 時會被對應到上面其中一種 Profile，所以 `Tools/verify.py` 會檢查：第 4 關的**射箭**（`IMC_Gaze` 的 `IA_Draw`，右扳機）和**切換箭種**（左扳機）在 Vive、Oculus Touch、Valve Index、Mixed Reality 四種 Profile 上都有綁定。

**VR 顯示**：頭顯裡只看得到 3D 空間裡的 UI（World Space 的 Widget Component 或 TextRender）。用 Add to Viewport 加到螢幕上的 UI 只會出現在電腦的預覽視窗，戴頭顯時看不到。目前只有兩個這種 UI：桌機的準心 `WBP_Crosshair`（只在沒接頭顯時加上）和第 2 關的螢幕倒數 `WBP_ExitCountdown`（保留給桌機，VR 改看傳送板上方的進度條）。

| 場景 | VIVE Cosmos | 桌機測試（無頭顯） |
|---|---|---|
| 大廳 | 轉頭凝視入口圓點 2 秒（移開視線就歸零） | 滑鼠轉視角凝視 2 秒 |
| 01 射箭 | **按住右手扳機**→轉頭掃過飛靶鎖定→**放開扳機**射出追蹤箭 | 按住滑鼠左鍵→掃視→放開 |
| 02 符文 | **左搖桿**往視線方向移動；**按住右扳機**鎖定符文、**放開**射擊；走進終點後凝視傳送板 2 秒回大廳（板子上方有藍色凝視進度條） | `WASD` 移動，滑鼠左鍵按住／放開；滑鼠對準傳送板 2 秒 |
| 03 斷崖 | 看向**下一塊**岩台上的標記，**按住右扳機 1 秒**丟出鉤爪攀過去（紅色裂紋岩石是陷阱）；左搖桿左右可分段轉向 | 滑鼠對準標記，**按住空白鍵 1 秒**；結算後 `H` 回大廳、`R` 重玩 |
| 04 狩獵 | **盯住守衛**讓它停下（會消耗凝視能量）。**左手扳機**切換箭種（原本的右手 A 鍵、Vive 右觸控板按下也還能用）。一般箭：**按住右扳機**→掃過要害鎖定→**放開**齊射。傳送箭：放開扳機直射，射向地面就會傳送。盯著出口 2 秒或走進出口就是逃脫。結束後凝視返回門（勝利）或重來門（失敗）2 秒 | 盯住守衛用滑鼠；`Q`／右鍵切換箭種；左鍵按住→掃視→放開 |

---

## 7. 各關卡詳細說明

### 大廳 Hub｜`Content/Maps/L_Hub`

- **玩法**：玩家站在村莊中央的圓形石磚廣場上，周圍約 4.5 公尺處有四道門，分別是 `01 RANGE`、`02 RUNES`、`03 CLIFF`、`04 HUNT`（第 4 道在 Cliff 右邊，玩家需往右轉頭）。凝視門中央的發光圓點 2 秒即可進入關卡。
- **主圖 `L_Hub`**：只放遊戲邏輯，包括出生點 `Start_Hub` 和四個 `BP_TravelGate`（`Content/Shared/Gaze/BP_TravelGate`）。第 4 道門 `Gate_Hunt` 位於 `(-16, 450, 135)`、Yaw 92°，門框是 `Travel/Stage` 裡的 `Stage_ChainDark`／`Stage_HuntGlow`，招牌是 `Sign_04   HUNT`。
- **佈景子關卡 `L_Hub_Art`**：放自製村莊（`Content/Environment/Hub/SM_Hub_*`）和外圈岩山。這個子關卡設為 Always Loaded，可以整個移除替換。
- **凝視邏輯**：`BP_TravelGate` 每個 Tick 從玩家相機發出視線；對準時累積計時，滿 2 秒就呼叫 `OpenLevel(Destination)`。
- **村長 `VillageElder`**（`Content/Shared/NPC/BP_VillageElder`）：在出生點右前方約 2.5 m、偏 23°（`(230, -98, -10)`），夾在 RANGE 和 RUNES 兩道門中間，不擋視線，也離每道門的凝視點 20° 以上。
  - 外型：用基本形狀拼成，約 1.75 m：斗篷、兜帽、發光的眼睛、鬍子、木杖和暖光燈籠，配色沿用村莊材質（Teal／Sage／Brass／Wood）。全部 NoCollision。
  - 動作：待機時微微呼吸，說話時身體輕輕搖擺，燈籠的點光源會輕微閃爍，身體一直轉向玩家。
  - 對話框：頭上的 World Space Widget `WBP_ElderDialog`，名牌「村長」。框的大小跟著文字變（寬 800 px 內換行，底邊固定在頭頂上方 Z 215），長台詞不會被切掉。台詞一字一字打出（每秒 16 字），配上引擎內建的 `VR_click1` 輕敲音。
  - 說話規則：
    - 第一次進大廳：1 秒後自動說 4 句開場白，每句約 4 秒。
    - 從關卡回來且有新過關：自動說一句進度台詞。
    - 凝視村長 1.5 秒（頭上出現藍色進度條，樣式同 `WBP_Timer`）：說目前進度。說完要先移開視線，才能再觸發。
    - 彩蛋：進度說完後再凝視，說彩蛋台詞。之後進度和彩蛋輪流出現。
    - 村長說話時，四道門照樣可以凝視。
  - 結局：四關全過時說結局台詞，同時大廳燈籠（`HubArt_Lantern`，Tag `HubLantern`）換成暖色發光材質、噴一次暖色粒子（`NS_ElderCelebrate`，約 60 顆），並在村長上方顯示「村莊管理員」。之後每次回大廳，燈籠和稱號都會保持點亮。
- **過關標記 `ClearMark_1_Range`～`ClearMark_4_Hunt`**（`BP_GateClearMark`，`TrialIndex` 1–4）：金色發光勾勾，放在每道門的上方（RUNES 門在下方）。只有該關過關才會顯示，會上下浮動並轉向玩家。這裡沒用 3D 文字的 ★，因為字型不一定有這個字。
- **過關進度 `BP_EndfieldGameInstance`**（`Config/DefaultEngine.ini` 的 `GameInstanceClass`）：存 4 個過關旗標，以及「村長上次說到哪」（`IntroDone`、`NewClear`、`LastCleared`、`EasterNext`、`Celebrated`）。只存在記憶體，重開遊戲就歸零。
  - 各關在「過關那一刻」呼叫 `Get Game Instance → Cast To BP_EndfieldGameInstance → MarkCleared(關卡編號)`。組員的關卡只多了下表這一個呼叫（例外：第 2 關的終點傳送板依使用者要求改成凝視觸發，見「02 符文」）：

    | 關卡 | 藍圖 | 新增的函式 | 呼叫位置 | 條件 |
    |---|---|---|---|---|
    | 1 射箭 | `Content/Range/Blueprints/BP_RangeGameMode` | `RecordTrialClear` → `MarkCleared(1)` | `EndGame` 裡印出結算之後、`SpawnReturnPortal` 之前 | `Stars >= 1` |
    | 2 符文 | `Content/Runes/Blueprints/BP_RuneExitPad` | `RecordTrialClear` → `MarkCleared(2)` | `ProceedToLevel` 事件裡、`OpenLevel` 之前（凝視滿 2 秒、回大廳前） | 無 |
    | 3 斷崖 | `Content/Cliff/Blueprints/BP_CliffManager` | `RecordTrialClear` → `MarkCleared(3)` | `CompleteTrial`（登頂成功）設好 `bIsFinished` 之後 | 無 |
    | 4 狩獵 | `Content/Hunt/Blueprints/BP_HuntGameMode` | `RecordHuntClear` → `MarkCleared(4)` | `EndGame` 印出結果之後 | `bVictory`（擊破或逃脫） |

  - `BP_HuntGameMode` 雖然繼承 `BP_RangeGameMode`，但它覆寫了 `EndGame` 且沒有呼叫父類別，所以第 4 關不會被記成第 1 關。實測：狩獵失敗不記錄，逃脫或擊破只記 `trial cleared 4`。

### 01 射箭 Range｜`Content/Maps/L_Range`

- **玩法**：一共 60 秒。四組全息飛靶陣（`BP_Formation`）會依序出現，分別在 0、12、24、36 秒，每組 6 個靶。按住扳機時轉頭掃過靶就能鎖定（鎖定環＋提示音），放開扳機會對所有鎖定目標發射追蹤箭。時間到或全部擊破後會結算分數。
- **核心資產**（`Content/Range/Blueprints/`）：
  - `BP_RangeGameMode`：計時、計分、結算，以及回大廳的 `HubLevelName`
  - `AC_LockOn`：鎖定邏輯
  - `BP_Arrow`：追蹤箭
  - `BP_Target`：靶
  - `BP_Formation`：靶陣移動
  - `BP_RangeHUD` 和 `UI/WBP_RangeHUD`：場景中的 3D 計分倒數看板
- **主圖 `L_Range`** 放的物件：
  - `PlayerStart`（約 `-416, -1146, 600`，朝向 Yaw -55°）
  - `Formation_1_LeftToRight`、`Formation_2_RightToLeft`、`Formation_3_FarToNear`、`Formation_4_Rising`
  - 計分看板
  - 右側 `RETURN` 返回門
- **佈景子關卡 `L_Range_Art`**：自製雪地（`Content/Environment/Range/SM_Range_*`），可整個替換。

### 02 符文 Runes｜`Content/Maps/L_Runes`

- **玩法**：玩家在埃及神殿中移動，依照石板（`BP_HintTablet`）的提示，用鎖定射擊的方式點亮正確的符文（`BP_RuneTarget`）：
  - 第一區由 `BP_RuneManagerZone1` 和 `BP_RuneZone1` 判定，解開後石門 `BP_TempleDoor` 打開。
  - 第二區由 `BP_RuneManagerZone2` 和 `BP_RuneZone2` 判定。
  - 走進終點門後，**凝視**終點傳送板 `BP_RuneExitPad` 2 秒就回到大廳，移開視線就歸零。進度顯示有兩種：板子上方約 60 cm 的 World Space 進度條 `GazeBarUI`（`WBP_ElderGaze`，樣式同 `WBP_Timer`，永遠轉向玩家，VR 看得到），以及桌機用的螢幕倒數 `WBP_ExitCountdown`。不使用碰撞：每個 Tick 從玩家相機往視線方向打 Visibility line trace（`GazeRange` 30 m），落點在發光板 `padMesh` 的範圍內（水平 ±30 cm、垂直 ±60 cm 容差）就算在看。門關著時視線會被門擋住，所以不能從起點直接看過去跳關。可調 `GazeSeconds`（預設 2）、`GazeRange`（預設 3000）。
- **玩家**：`BP_RunePawn` 會自動接管玩家。在 `BeginPlay` 裡判斷 `IsHeadMountedDisplayEnabled`：
  - 有接頭顯：由頭顯直接控制視角，並設定為眼睛高度。
  - 沒接頭顯：使用滑鼠視角。
- **輸入**：`Content/Runes/Input/IMC_Runes`，在 `BeginPlay` 以優先權 20 加入。
- **素材**：神殿場景使用 `Content/Fab/` 裡的埃及神殿素材。

### 03 斷崖 Cliff｜`Content/Maps/L_Cliff`

- **玩法**：**30 秒**內從起點岩台（`T3_Start_Deck`）用鉤爪（`BP_CliffGrappleHook`）一路攀到山頂岩台（`T3_Goal_Deck`）。看向下一塊平台上的標記（`BP_CliffGazeRing`），**按住扳機 1 秒**丟出鉤爪。路線順序為：起點 → 移動平台 ×2 → 碎裂平台 ×2 → 終點。兩側另有 4 塊紅色裂紋的陷阱岩台。路線上有四種平台：
  - `BP_CliffPlatform`：一般平台
  - `BP_CliffMovingPlatform`：移動平台
  - `BP_CliffVanishPlatform`：會碎裂消失的平台
  - `BP_CliffTrapPlatform`：陷阱平台
- **碎板重生規則**：掉落或踩到已經消失的碎板時，`BP_CliffManager.RespawnPlayer` 會**往回找最近一塊仍然存在的平台**，讓玩家重生在那裡。不會重生在碎掉的板子上，也不會多退一格。
- **結算**：登頂或時間到後會顯示成績（`BP_CliffScoreSave` 負責儲存紀錄），並出現返回門 `BP_CliffReturnPortal`，凝視 2 秒回大廳。
- **核心**：`BP_CliffManager`（場景中的 Actor 名稱是 `T3_TrialManager`），它的 `RoutePlatforms` 陣列定義了路線順序。

### 04 狩獵 Hunt｜`Content/Maps/L_Hunt`

- **玩法（proposal「別移開視線」）**：石像守衛（`BP_HuntGuardian`）會一直朝玩家逼近。用一般箭射要害讓它暫停，用傳送箭移動。**打敗守衛**或**逃到出口**都算過關。
  - **開場**：玩家在 `PlayerStart_Hunt`（Tag `HuntStart`）出生並面向守衛。前 4 秒守衛沉睡，不動，眼睛和裂縫是暗的。4 秒到了或玩家先射中它，守衛就會甦醒：眼睛亮起、身體震一下、播放低吼，HUD 顯示「它發現你了！／尋找青色光柱——那是出口」。**倒數 120 秒從甦醒開始算**。
  - **凝視停止**：守衛在視線中央約 25° 內、而且沒被遮住時會停下；移開視線它就繼續靠近。
  - **凝視能量**：HUD 上的進度條。盯著守衛時會消耗，約 6 秒耗完；移開視線時回充，約 8 秒充滿。耗盡後進度條變紅，就算看著也停不住，要回充到一半才恢復。
  - **兩種箭**：VR 按**左手扳機**切換（所有手把都有扳機；右手 A 鍵、Vive 右觸控板按下也保留）；桌機按 `Q` 或滑鼠右鍵。HUD 用顏色區分箭種（一般箭**橘色**、傳送箭**青色**），切換時畫面中央閃一次大字「一般箭／傳送箭」（`WBP_HuntFlash`，鏡頭前 170 cm，0.9 秒）。提示寫「左扳機切換箭矢」。
    - **一般箭**：沿用鎖定齊射。命中要害時守衛**暫停 3 秒**，暫停期間不消耗凝視能量。射中守衛身體但不是要害時，HUD 提示「瞄準發光的要害」（守衛石塊沒有碰撞，所以用石塊的包圍盒判斷）。
    - **傳送箭**：直射一支，射中朝上的地面（法線 z ≥ 0.7）就把玩家傳過去，畫面會淡出淡入。射中牆面、射向天空，或掉到防掉落線以下，都算無效。
      - **落點檢查**：先確認玩家站得下（半徑 25 cm 的身體在離地 30–170 cm 不碰地形、頭頂 160 cm 處沒有被地形包住）；站不下就往上 40／90 cm、周圍 70／140 cm 八個方向找空位，都找不到就顯示「傳送無效：那裡站不下」。
      - 傳送箭射到守衛不會傳送，HUD 提示「傳送箭不能攻擊，切回一般箭」。
  - **防掉落**：玩家掉到防掉落線以下時，會被傳回上一個安全位置。
  - **自動脫困**：相機被地形包住（上方有地形、往上卻打不到地形）、相機在幾何體裡、或身體和地形重疊，持續超過 1 秒就傳回上一個安全位置，HUD 顯示「已脫困」。
    - **安全位置**：每 0.5 秒檢查一次，玩家腳下 40 cm 內是朝上的地面就記下來；傳送成功也會記下。找不到空位時退回開場出生點。
    - 開場出生點和救回點也都先做同樣的落點檢查。
  - **要害**：4 個要害繞著守衛身體慢慢轉（`OrbitSpeed` 20°/s），全破就是「**擊敗**」。
  - **出口** `BP_HuntExit`：青藍色門框和發光面板，跟紅色場景成對比。走進門內或盯著它 2 秒（12 m 內）就是「**逃脫**」。
    - **光柱**：從門口往上約 30 m 的半透明青色光柱（`M_HuntExitBeam`：Unlit、Additive、關閉 Apply Fogging，遠處穿過紅霧也看得到），NoCollision，不擋凝視和箭。
    - **呼吸**：光柱、門框、發光面板和燈光約 2 秒一次明暗變化（材質用 Time 節點，燈光在 Tick 調亮度）。
    - **文字**：門上方的 Widget（World 空間，永遠轉向玩家）顯示大字「出口」、中字「EXIT」、小字「盯住 2 秒逃脫」。
    - **凝視進度條**：盯著出口時，文字下方的進度條（沿用 `WBP_Timer` 的白方塊風格，青色）會在 2 秒內填滿；移開視線就歸零。
    - **特效**：`NS_HuntExitMotes`（由 `NS_HuntEmbers` 複製）青色光點從門口往上飄，每秒約 10 顆。
  - **HUD 出口指引**：畫面邊緣有指向出口的箭頭和距離（例如「出口 35 m」）。出口在畫面中央約 15° 內時隱藏箭頭。
  - **失敗**：被守衛追上（150 cm 內），或 120 秒時間到。
  - **結束**：守衛凍結，HUD 顯示結果（第 4 關不放第一關的計分看板）。勝利時只在玩家面前生成**返回門**（回 `L_Hub`）；失敗時只生成**重來門**（重新載入 `L_Hunt`）。凝視門 2 秒即可傳送。
    - 門生成在玩家周圍 3 m，先試正前方，再依序試 ±45°、±90°、±135°、180°，選第一個「鏡頭看得到、地面朝上、門框 60 cm 半徑內沒有地形」的方向。
    - HUD 用大字顯示結果，一直到傳送為止：「被抓住了！盯著重來門 2 秒」、「時間到了！盯著重來門 2 秒」、「逃脫成功！盯著返回門 2 秒回大廳」、「擊敗守衛！盯著返回門 2 秒回大廳」。畫面中央也會閃一次短字。
    - 遊戲結束後不再處理凝視、切換箭種和傳送箭，避免其他訊息蓋掉結果。結束時玩家卡在地形裡，會先脫困再放門。
- **執行期才生成的物件**：
  - `BP_HuntGameMode` 在 BeginPlay 生成 `BP_HuntDirector`。
  - `BP_HuntDirector` 負責：HUD（`WBP_HuntHUD`，World 空間跟著鏡頭：鏡頭前 150 cm、往下 42 cm，約在視線中央下方 15°，不擋準心；頭顯和桌機都用同一個）、出口指引（`WBP_HuntExitPointer`，鏡頭前 160 cm）、凝視與能量、切換箭種、傳送箭、防掉落、把玩家放到 `HuntStart`、玩家貼地。
  - 貼地規則：trace 打到比起點高 300 以上的東西時，保留原本的 Z。
- **地形 trace 一律用 Complex collision**：`L_Hunt_Art` 的部分岩石有很大的 Simple collision，玩家和守衛都在它裡面。用 Simple trace 會一開始就判定撞到，所以要改用 Complex。
- **防掉落線** = min(玩家起點地面, 守衛地面) − 500。玩家起點在約 9 m 高的岩台上，競技場地面在 Z≈0。照「起點 − 500」算的話，走下去打守衛也會被當成掉落，所以改成這個算法。
- **沿用第一關（不複製）**：
  - `BP_GazePawn`＋`AC_LockOn`＋`BP_Arrow`：射擊與鎖定。切到傳送箭時，`MaxLocks` 設成 0，放開後直射一支，由 Director 接管那支箭。
  - `BP_HuntWeakPoint` 繼承 `BP_Target`。
  - `BP_HuntGameMode` 繼承 `BP_RangeGameMode`。覆寫了 `BeginPlay`（不立刻倒數）、`EndGame`（三種結果）、`SpawnReturnPortal`（只生一道門，放在玩家面前）。MCP 無法建立 Parent 呼叫節點，父類別的對應邏輯是抄寫過來的，改父類別時請一併檢查。
- **核心資產**（`Content/Hunt/`）：
  - `Blueprints/BP_HuntGuardian`：`Hunt|Tuning` 可調 `Speed`、`StunTime` 3、`CatchRadius` 150、`StartDelay` 4、`ArrivalTime` 40、`OrbitSpeed` 20。
  - `Blueprints/BP_HuntDirector`：`Hunt|Tuning` 可調 `GazeAngle` 25、`GazeDrainTime` 6、`GazeRechargeTime` 8、`ArrowMaxTime` 3、`FallDepth` 500。
  - `Blueprints/BP_HuntExit`：`GazeSeconds` 2、`EnterRadius` 140、`GazeRange` 1200。BeginPlay 時會自動貼地。元件：門框、發光面板、`Portal`、`ExitLight`（青色、不投影）、`Beam`、`Motes`、`Label`（`WBP_HuntExitLabel`）。
  - `Blueprints/BP_HuntGameMode`（`TimeLimit` 120、`RetryLevelName`；`DebugDriverPath` 只給自動測試用，必須保持空白）、`BP_HuntWeakPoint`、`BP_HuntBanner`。
  - `UI/WBP_HuntHUD`：結果大字（`ResultText` 金色／`ResultFail` 紅色）、訊息、剩餘秒數、凝視能量條、箭種（`ArrowText` 橘色／`ArrowTextTP` 青色；MCP 無法對單一 TextBlock 設顏色，所以用兩個固定顏色的 TextBlock 切換顯示）、兩行提示。
  - `UI/WBP_HuntFlash`：畫面中央的大字閃示（切換箭種、結束結果）。
  - `UI/WBP_HuntExitLabel`（出口文字＋凝視進度條）、`UI/WBP_HuntExitPointer`（出口箭頭＋距離）。
  - `Materials/M_HuntExitBeam`、`M_HuntExitPortal`、`M_HuntExitGlow`、`M_HuntExitFrame`；`FX/NS_HuntExitMotes`。
- **主圖 `L_Hunt`** 的物件（都在 `Gameplay` 資料夾）：
  - `PlayerStart_Hunt`：組員擺在 `(1490, 2193, 1613)`，Yaw −130。
  - `Guardian`：組員擺在 `(-774, 2946, 940)`；`Banner`。
  - `Exit`（`BP_HuntExit`）：組員擺在 `(-2019, -1685, 1498)`，Yaw 50。
  - 第一關的計分看板 `Scoreboard`（`BP_RangeHUD`）已移除，verify 會檢查 L_Hunt 裡沒有它。
  - 地圖中間（出口下方）原本有一大片沒有地面的洞，已由組員在 `L_Hunt` 主圖裡手動補好（Step 6.12）。之後請不要用程式自動補洞或移動這些補洞物件。
  - 舊的 `Spot_Return`／`Spot_Retry` 已移除。
- **氣氛**（`Atmosphere` 資料夾）：紅色 `Hunt_Fog`、Unbound 的 `Hunt_PostProcess`、`Hunt_Embers`。沒有新增 Directional Light。
- **佈景子關卡 `L_Hunt_Art`**：使用 Fab 的 `Inferno_World_Free`，兩者都已放進 repo（Git LFS）。AI 工具不讀取、不修改這些佈景。因為有這個子關卡，`Tools/verify.py` 不載入 `L_Hunt`，只檢查資產。

---

## 8. 如何替換場景美術（組長必讀）

原本 `hub` 分支使用的 `Fantastic_Village_Pack`（大廳村莊）和 `VoxelWinter`（第一關雪地）兩套 Fab 素材被 `.gitignore` 排除，所以從 GitHub 下載的版本沒有這兩套素材。本版的處理方式是**用自製低面數佈景代替**，並把佈景放在獨立的子關卡裡，方便日後整個替換：

1. 在 Fab 領取素材並加入專案。兩套都有免費的 Personal 授權，請確認你符合授權條件。
2. 開啟 `L_Range`（或 `L_Hub`）→ 選單 **Window → Levels** → 在 `L_Range_Art`（或 `L_Hub_Art`）上按右鍵 → **Remove Level**。
3. 在主圖擺放新的場景，**但不要刪除或移動以下遊戲物件**：
   - `L_Range`：`PlayerStart`、4 個 `Formation_*`、計分看板、`RETURN` 門。地面高度請保持在 `Z ≈ 500` 左右。
   - `L_Hub`：`Start_Hub`、四道 `BP_TravelGate`、`VillageElder`、四個 `ClearMark_*`。不要讓建築或樹擋住出生點看向四道門的視線。替換燈籠時，新燈籠要加上 Tag `HubLantern`，結局時才會亮起。
   - `L_Hunt`：`Gameplay` 資料夾的物件（`PlayerStart_Hunt` 要保留 Tag `HuntStart`）。守衛、出口、玩家都會用 Complex trace 自動貼地。
4. 完成後執行 `Test-Travel.ps1`，確認五條路線都還能通過。

詳細步驟請見 [Docs/Handoff.md](Docs/Handoff.md)。

---

## 9. 自動化驗證

在專案根目錄用 PowerShell 執行以下指令（UE 安裝在其他位置時，請修改 `-UE` 參數的路徑）：

```powershell
# 1) 全專案檢查：資產相依、藍圖編譯、畫面除錯字、輸入綁定、5 張地圖（L_Hunt 加入佈景子關卡後只查資產）、碎板重生 8 種情境、過關進度與村長
& "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\final_exam.uproject" -run=pythonscript -script="$PWD\Tools\verify.py" -unattended -nullrhi -nosplash
# 結果寫在 Saved\verify.txt，最後一行應為 VERIFY_ALL_PASS

# 2) 實際遊戲模式換圖測試（5 條路線：大廳→符文、大廳→斷崖→超時回大廳、大廳→射箭→結算回大廳、符文終點板→大廳、射箭側門→大廳）
.\Test-Travel.ps1 -UE "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
```

最近一次結果記錄在 [Docs/Travel.log.txt](Docs/Travel.log.txt)。

---

## 10. 本版修正紀錄

> 下表是摘要。完整逐項說明（含每個資產的舊路徑 → 新路徑）請見 [Docs/CHANGES_FROM_HUB.md](Docs/CHANGES_FROM_HUB.md)。

| 類別 | 內容 |
|---|---|
| 結構 | 原本 6–7 層的路徑（如 `Archery/Levels/LingBin/Level_2/...`、`Trials/Trial03/...`、`LV_Archery/...`）改為 `Maps / Shared / Range / Runes / Cliff / Environment`，並清除 108 個 Redirector |
| 換圖 | 大廳三道門、射箭返回門與 `HubLevelName`、符文終點板、斷崖 `HubMapName` 與 `RetryTrial`，全部改為新的地圖路徑 |
| 大廳 | 入口改為凝視 2 秒觸發（移開即歸零），避免誤觸 |
| 進度 | 新增 `BP_EndfieldGameInstance` 記錄四關過關、村長 NPC 對話（開場／進度／彩蛋／結局）、門上過關標記、全破後燈籠全亮與「村莊管理員」稱號 |
| 符文 | 終點傳送板的碰撞範圍擴大並置中（95×95×125）；`BP_RunePawn` 修正戴頭顯時轉頭畫面不動的問題 |
| 斷崖 | 碎板重生改成退回最近一塊仍存在的平台（8 種情境自動測試通過） |
| 輸入 | 三組 IMC 補齊各 OpenXR Profile 的扳機 Click／Axis 和搖桿 DeadZone，並調整優先權，避免和 VR 範本的輸入衝突 |
| 畫面 | 關閉所有藍圖的 PrintString／PrintText 畫面除錯字 |
| 美術 | 清除大廳裡誤放的雪山巨石、重疊門框和外露的黑色底板；清除射箭關的空殼特效物件；15 個佈景材質補上 Roughness／Metallic |
| 效能 | 改用 DX11，關閉 Ray Tracing、Substrate 和 SkinCache Shader，目標平台只留 Windows，首次開啟的編譯時間明顯縮短 |
| 第 4 關 | 移除誤留的第一關計分看板；地圖中間（出口下方）的洞由組員在 `L_Hunt` 手動補好並提交。岩漿出局規則先不做 |
| 大廳 | 村長對話框改成依文字自動調整大小（`Draw at Desired Size`，寬度固定換行），底邊固定在頭上；原本 250 px 高，第三行會被切掉 |
| 符文 | 終點傳送板 `BP_RuneExitPad` 改成凝視 2 秒觸發，不再使用碰撞（移除 `TriggerBox` 和計時器）；門關著時視線被擋住，不能跳關 |
| VR 顯示 | 全專案 UI 檢查：只有符文的螢幕倒數在頭顯裡看不到，所以在傳送板上方加了 World Space 凝視進度條（只加顯示，玩法不變）；桌機準心只在沒接頭顯時使用 |
| 第 4 關 | 切換箭種加上**左手扳機**（Oculus Touch／Vive／Valve Index／Mixed Reality／PICO），HUD 提示改成「左扳機切換箭矢」；verify 檢查射箭和切換在 Cosmos 會用到的 Profile 上都有綁定 |
| 第 4 關 | 試玩卡進地形：傳送落點、防掉落救回點、出生點先檢查玩家站不站得下；被地形包住超過 1 秒自動脫困（HUD「已脫困」）；結束時門會避開地形、HUD 大字顯示結果到傳送為止；箭種用橘／青色區分並閃大字；傳送箭射守衛、一般箭射到非要害都有提示 |

---

## 11. 已知限制與上台前檢查清單

- 自動化測試是在**沒有接頭顯的電腦**上執行的（遊戲模式、無畫面）。換圖、藍圖編譯和碎板邏輯都已驗證，但**實機手感、幀率和手把按鍵，仍需要在接上 VIVE Cosmos 的電腦上走一次**：
  - [ ] SteamVR 顯示頭顯和雙手把都是綠燈，OpenXR Runtime 設為 SteamVR
  - [ ] 大廳：靜止不看門 5 秒不會誤進關；凝視 2 秒可以進關
  - [ ] 射箭：按住扳機掃靶會出現鎖定環，放開後射出，分數會增加；結算後可以回大廳
  - [ ] 符文：轉頭時視角跟著動；左搖桿可以移動；能解開兩道石門；終點板站 3 秒回大廳
  - [ ] 斷崖：按住扳機 1 秒可以丟出鉤爪；故意掉落時，會重生在最近的安全平台；結算後可以回大廳
  - [ ] 狩獵：大廳往右轉頭凝視第 4 道門進關；4 秒後守衛甦醒；盯住它會停下、能量耗盡後會再走；一般箭能讓它暫停；傳送箭能移動；破 4 個要害＝擊敗、進出口＝逃脫，兩者都只出現返回門；遠處看得到青色光柱，盯出口時進度條會填滿、移開歸零，HUD 箭頭指向出口；被抓到只出現重來門；幀率維持 72 FPS
- 排行榜（`BP_CliffScoreSave`）的資料存在本機 `Saved/SaveGames`，換電腦後會重置。

---

## 12. 常見問題

**Q：打開專案時說找不到某些素材，或地圖是空的？**
A：大多是沒有安裝 Git LFS。請執行 `git lfs install` 後重新 clone，或執行 `git lfs pull`。

**Q：手把按了沒反應？**
A：請依序檢查以下幾點：

1. 是否有戴上頭顯（配戴感應器）。
2. OpenXR Runtime 是否為 SteamVR。
3. 到 SteamVR 設定 → 控制器 → 管理控制器綁定，選擇 UnrealEditor，切回預設綁定，或把相容模式改為 **Oculus Touch**，然後重開 VR Preview。

**Q：進 VR Preview 後是黑畫面，或只有桌面視窗？**
A：請先開 SteamVR，再開 UE。如果 UE 已經開著才接頭顯，必須重開 UE。

**Q：可以修改關卡順序或新增第四關嗎？**
A：可以。在 `L_Hub` 複製一個 `BP_TravelGate`，把 `Destination` 改成新地圖路徑；然後在新地圖放一個 `Destination = /Game/Maps/L_Hub` 的返回門即可。新地圖也要加入 `Config/DefaultGame.ini` 的 `MapsToCook`，打包時才會包含進去。
