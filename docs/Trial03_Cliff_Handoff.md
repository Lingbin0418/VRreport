# 第三關：峽谷懸崖攀爬（Trial 03）交接說明

負責人：劉姮廷　分支：`level3-cliff`（從 `level1-archery` 開出，只新增第三關的檔案，沒有改動任何共用資產）

## 這個分支加了什麼

| 路徑 | 內容 |
|---|---|
| `Content/Trials/Trial03/L_Trial03_Cliff.umap` | 第三關地圖 |
| `Content/Trials/Trial03/Blueprints/` | `BP_Trial03ReturnPortal`（結束後的凝視返回傳送門）、`BP_Trial03ManagerV4`（關卡主控：凝視、計時、陷阱、排行榜、結算）、`BP_Trial03GrappleHook`（鉤爪＋鐵鍊）、`BP_Trial03GazeRing`（凝視進度環）、`BP_Trial03Platform` / `MovingPlatform` / `VanishPlatformV2` / `TrapPlatform`（岩點）、`BP_Trial03ScoreSave`（排行榜存檔）、`BP_Trial03TeleportArrow`（舊版箭，Manager 仍引用，保留） |
| `Content/Trials/Trial03/Materials/` | 自製材質（鉤爪金屬、黃色塗裝、發光岩點、天空、浮空文字 `M_T3_TextOverlay`） |
| `Content/Trials/Trial03/Audio/` | 自製合成音效 5 個（鉤爪射出、落地、崩落墜落、通關、時間到） |
| `Content/LP_RocksandCliffs/` | Fab 免費素材「Low Poly Cliffs & Rocks」（Jay Creations）。**repo 公開期間請勿外流，組長會改成私人 repo**；若之後改成不上傳 Fab，請每人從 Fab 加入同一包，路徑必須是 `Content/LP_RocksandCliffs/` |

另外用到 VR 範本內建的 `Content/XRFramework`（`BP_XRPawn`、`IMC_Weapon_Right`、`IA_Shoot_Right`），主專案本來就有。

## 玩法

1. 玩家站在崖底起點，前方岩石一路往上到山頂。
2. **凝視下一顆岩石並按住扳機**（桌機：滑鼠指著岩石、按住空白鍵）約 1 秒，進度環填滿就射出鉤爪，鐵鍊把玩家拉上去。只有「下一顆」岩石（和陷阱岩）能被選，看更後面的岩石沒有反應，避免抄捷徑。
3. 有移動岩、會崩落的消失岩，以及外觀和一般岩石完全一樣的**陷阱岩**；踩到會崩落墜落，回到**上一顆安全的岩點**。
4. 時限 **30 秒**。登頂顯示「TRIAL COMPLETE」、通關時間與 TOP 10 排行榜；超時顯示「TIME'S UP!」。結果文字直接浮在玩家眼前，**顯示 2 秒後消失**。
5. 文字消失後，玩家正前方出現會**發光脈動的返回傳送門**（`BP_Trial03ReturnPortal`），**盯著它 2 秒就回 Hub**（W13 Time Based Gaze 的做法，桌機用滑鼠指著）。
6. 也可以 `R` / 空白鍵 / 扳機 = 重玩；`H` = 回主地圖。

畫面文字用英文，因為 3D TextRender 的預設字型沒有中文字。

## 和 Hub 串接（照 level1-archery 的做法）

- **Hub → 第三關**：在 L_Hub 第三個入口放一個 `BP_LevelPortal`，`LevelName` 填完整路徑  
  `/Game/Trials/Trial03/L_Trial03_Cliff`
- **第三關 → Hub**：地圖裡的 `T3_TrialManager`（`BP_Trial03ManagerV4`）有 Instance Editable 變數 `HubMapName`，預設已填 `/Game/Hub/L_Hub`（CLAUDE.md 規劃的 Hub 位置）。Hub 路徑若不同，改這一格即可。
- 回 Hub：結束 2 秒後出現的返回傳送門（盯 2 秒），或鍵盤 `H`。傳送門的 `GazeSeconds`（盯幾秒）、`ShowAfter`（結束後幾秒出現）可在地圖裡的 `T3_Extra_ReturnPortal` 調整。

## 可調數值（`T3_TrialManager` 細節面板）

| 變數 | 預設 | 說明 |
|---|---|---|
| `RemainingSeconds` | 30 | 時限 |
| `HubMapName` | `/Game/Hub/L_Hub` | 回主地圖 |
| `LeaderboardSlotOverride` | 空 | 測試時填別的存檔名，避免弄髒正式排行榜 |

## 注意

- 地圖沒有 NavMesh（不需要，移除後編輯器才不卡）。
- 只在桌機模式完整測試過（滑鼠瞄準＋空白鍵）；VR 頭顯尚未實測，12/14 Workshop 借頭顯時測。
- UE 版本 5.8.4。
