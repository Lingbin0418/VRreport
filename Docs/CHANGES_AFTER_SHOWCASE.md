# final-showcase（690b0af）之後的變更

`level4-wip` 從 `final-showcase` 分支的 `690b0af`（Docs: full changelog from hub）接著做，不是 orphan。下面依時間順序列出之後每個 commit 改了什麼。

- 標成 **【動到組員關卡】** 的項目，改到了組員負責的第 2 關符文（`Content/Runes/`、`L_Runes`）或第 3 關斷崖（`Content/Cliff/`、`L_Cliff`）。
- 第 1 關射箭（`Content/Range/`）、大廳、第 4 關狩獵是另外列出的。
- 所有 commit 都經過 PIE 實測，並執行 `Tools/verify.py`（最後一行 `VERIFY_ALL_PASS`）。

## 總覽

| Commit | 標題 | 動到組員關卡 |
|---|---|---|
| `5be483a` | Runes: lock the rune nearest the crosshair and reset stale dwell | **是（符文）** |
| `262627b` | Runes: arrows ignore scenery, keep solved runes lit, log every hit | **是（符文）** |
| `b5c477d` | Step 6.1: Hunt setup | 否 |
| `0fa5c47` | Step 6.2: Level 4 Hunt core | 否 |
| `3893255` | Step 6.3: Hunt atmosphere | 否 |
| `4bfca42` | Step 6.4: Hub gate 4 to L_Hunt | 否 |
| `379417f` | Step 6.5: README Level 4 (Hunt) section | 否 |
| `03a8b01` | Step 6.6a: Golem look and ground snap (WIP) | 否 |
| `585a4ce` | Step 6.6: Hunt gameplay per proposal | 否 |
| `150d45e` | Step 6.7: Make Hunt exit visible | 否 |
| `ef803ef` | Step 6.9: Village elder and trial progress | **是（符文、斷崖：只加過關記錄）** |
| `33e5ab7` | Step 6.10: Hunt hole patch and scoreboard removal | 否 |
| `87ed268` | Step 6.11: Elder dialog fits long lines; drop hole patch checks | 否 |
| `dd14a70` | Step 6.12: Hunt hole patched by hand | 否 |
| `388c6c0` | Step 6.13: Runes exit pad uses gaze instead of collision | **是（符文）** |
| `6c3d2b0` | Step 6.12: VR-visible UI | **是（符文：只加顯示）** |
| `f89301e` | Step 6.13: Hunt unstuck, clear end state, arrow mode clarity | 否 |
| `9786a75` | Hunt: keep arrow mode after teleport | 否 |
| （本次） | Docs and Hunt art map for level4-wip | 否 |

步驟編號有重複：「Step 6.12」用在 `dd14a70` 和 `6c3d2b0`，「Step 6.13」用在 `388c6c0` 和 `f89301e`。請以 commit 編號為準。Step 6.8（左手扳機切換箭種）併在 `6c3d2b0` 裡。

## 各 commit 內容

### `5be483a` Runes: lock the rune nearest the crosshair and reset stale dwell — 【動到組員關卡】

- `BP_RunePawn`：
  - 新增 `UpdateBestTarget`，只鎖定「看得到、可以鎖定、離準心最近」的符文，只有它會累積凝視時間。以前由 Actor 順序決定，在第 2 區瞄準 1 號符文可能會鎖到 4 號。
  - 新增 `ResetDwell`，按下扳機時清掉所有符文的凝視時間，剛射過的符文不會馬上又被鎖定。
- `BP_RuneArrow`：只回報打中「被鎖定的符文」；擦到其他符文的箭直接消失。
- 新增 `CLAUDE.md`：指向 README、規定不能用 AI 讀寫 Fab 素材、每一步都要測試才 commit。

### `262627b` Runes: arrows ignore scenery, keep solved runes lit, log every hit — 【動到組員關卡】

- `BP_RuneArrow`：關閉球體碰撞，改用 `CheckTargetReached`。箭的路徑經過鎖定符文 `HitRadius`（90）以內就算命中。以前佈景會吃掉箭，進度沒變，下一個正確的符文卻變紅。
- `BP_RuneManagerZone1/2`：新增 `LogRune`，把「[Runes ZoneN] hit rune X, progress A -> B OK/WRONG」寫進 Log，不顯示在畫面上。
- `BP_RuneZone1/2`：答對的符文保持發亮、不能再鎖定，直到射錯（全部重設）或過關。

### `b5c477d` Step 6.1: Hunt setup

- `.gitignore` 排除 `Content/Inferno_World_Free/`（第 4 關佈景用的 Fab 素材）。這條在本次 commit 拿掉了。
- `verify.py` 略過 Fab 佈景。

### `0fa5c47` Step 6.2: Level 4 Hunt core

- 新增 `BP_HuntGuardian`（守衛）、`BP_HuntWeakPoint`（要害，繼承第 1 關的 `BP_Target`）、`BP_HuntGameMode`（繼承第 1 關的 `BP_RangeGameMode`）、`BP_HuntBanner`、`BP_HuntSpot`，以及 3 個材質。
- 新增地圖 `L_Hunt`。
- 繼承第 1 關的類別，但沒有修改第 1 關的檔案。

### `3893255` Step 6.3: Hunt atmosphere

- `L_Hunt`：紅色高度霧、後製（VR 關閉 Lumen GI／反射）、Niagara 火星 `NS_HuntEmbers`、要害破壞特效 `NS_HuntWeakPointBurst`。

### `4bfca42` Step 6.4: Hub gate 4 to L_Hunt

- 大廳 `L_Hub`：在 Cliff 門右邊新增第 4 道門 `Gate_Hunt`、指示牌和門框。
- `Config/DefaultGame.ini`：`MapsToCook` 加入 `L_Hunt`。
- `verify.py`：檢查大廳 4 道門、Hunt 資產；`L_Hunt` 沒有佈景子關卡時才載入它。

### `379417f` Step 6.5: README Level 4 (Hunt) section

- README 新增第 4 關說明。

### `03a8b01` Step 6.6a: Golem look and ground snap (WIP)

- 守衛外觀改成熔岩石像：石塊身體、熔岩裂縫材質、眼睛 `M_HuntEye`、火花 `NS_HuntGolemSparks`；走路搖晃、被擊中時震動變暗。
- 守衛和 `BP_HuntSpot` 自動貼地；速度依距離計算（`ArrivalTime`）。
- `L_Hunt` 保留組員手動擺放的玩家出生點和守衛位置。
- `.gitignore` 排除 `Content/Maps/L_Hunt_Art.umap`。這條在本次 commit 拿掉了。

### `585a4ce` Step 6.6: Hunt gameplay per proposal

- 守衛開場沉睡 4 秒，時間到或第一次被射中就甦醒；倒數 120 秒從甦醒開始。
- 凝視停止（25° 內、沒被遮住）和凝視能量條（6 秒耗完、8 秒充滿）。
- 新增執行期生成的 `BP_HuntDirector` 和 HUD `WBP_HuntHUD`。
- 兩種箭：鎖定齊射暫停守衛 3 秒；傳送箭把玩家傳到朝上的地面。
- 防掉落；要害繞著守衛轉。
- 新增出口 `BP_HuntExit`（取代 `BP_HuntSpot`）：走進去或凝視 2 秒就逃脫。
- 三種結果（擊敗／逃脫／失敗），在玩家面前生成返回門或重來門。
- 地形 trace 改用 Complex collision。

### `150d45e` Step 6.7: Make Hunt exit visible

- `BP_HuntExit`：青色門框、發光面板、燈光、呼吸明暗，30 m 不受霧影響的光柱，光點特效 `NS_HuntExitMotes`，World Space 文字「出口／EXIT／盯住 2 秒逃脫」和凝視進度條。
- `BP_HuntDirector`：甦醒訊息加上光柱提示；新增出口指引箭頭和距離 `WBP_HuntExitPointer`。
- `L_Hunt`：出口在原位置重新擺放（舊的不顯示）。

### `ef803ef` Step 6.9: Village elder and trial progress — 【動到組員關卡：只加過關記錄】

- 新增 `BP_EndfieldGameInstance`（設成 GameInstanceClass），在記憶體裡記錄 4 關過關狀態和村長說到哪裡。
- **過關的那一刻**加上記錄呼叫，其他邏輯沒有改：
  - 第 1 關：`BP_RangeGameMode` EndGame（1 星以上）
  - **第 2 關（組員）**：`BP_RuneExitPad` 在 OpenLevel 之前
  - **第 3 關（組員）**：`BP_CliffManager` CompleteTrial
  - 第 4 關：`BP_HuntGameMode` EndGame（勝利）
- 大廳：新增村長 `BP_VillageElder`（打字機對話、1.5 秒凝視條、開場／進度／彩蛋／結局台詞）、每道門的過關記號 `BP_GateClearMark`、全破時燈籠全亮、火花和「村莊管理員」稱號。
- `Config/DefaultEngine.ini`、`L_Hub`、`L_Hub_Art`、`verify.py`、README 同步更新。

### `33e5ab7` Step 6.10: Hunt hole patch and scoreboard removal

- `L_Hunt`：移除第 1 關留下的計分看板 `BP_RangeHUD`。
- 用 35 塊石塊補出口下方的洞（之後被組員的手工補洞取代，見 `87ed268`、`dd14a70`）。
- 保留組員新擺的出生點、守衛和出口位置。

### `87ed268` Step 6.11: Elder dialog fits long lines; drop hole patch checks

- `WBP_ElderDialog`：移除重複的內距，728 px 換行。
- `BP_VillageElder`：對話框依內容調整大小，底邊固定，往上長；大廳的村長在原位置重新擺放。
- 組員改成手工補洞，所以 `verify.py`、README 拿掉補洞檢查和說明。

### `dd14a70` Step 6.12: Hunt hole patched by hand

- `L_Hunt`：組員手工補好出口下方的洞。
- README 同步說明。

### `388c6c0` Step 6.13: Runes exit pad uses gaze instead of collision — 【動到組員關卡】

- `BP_RuneExitPad`：改成凝視傳送板 2 秒觸發（`GazeSeconds`、`GazeRange`）。用鏡頭的射線判斷，石門關著時視線會被擋住，不能跳關。
- 移除 `TriggerBox` 和它的重疊／計時邏輯；`ProceedToLevel → RecordTrialClear → OpenLevel` 不變。
- `L_Runes`：傳送板重新擺放。
- `verify.py`、README 同步更新。

### `6c3d2b0` Step 6.12: VR-visible UI — 【動到組員關卡：只加顯示】

- 檢查全專案 UI：只有桌機準心和符文的終點倒數是螢幕 UI，其餘都是 World Space 或 TextRender。
- **第 2 關（組員）**：`BP_RuneExitPad` 上方加 World Space 凝視進度條 `GazeBarUI`，移開視線就隱藏歸零；桌機倒數保留，玩法不變。`L_Runes` 的傳送板重新擺放。
- 第 4 關（含 Step 6.8）：切換箭種加上左手扳機（Oculus Touch／Vive／Valve Index／Mixed Reality／PICO），保留右手 A、Vive 觸控板、`Q`、滑鼠右鍵；HUD 提示改成「左扳機切換箭矢」。
- `verify.py`：射箭和切換箭種在 VIVE Cosmos 會用到的 Profile 上都有綁定；符文傳送板的進度條是 World Space；Hunt HUD 距離。

### `f89301e` Step 6.13: Hunt unstuck, clear end state, arrow mode clarity

- 傳送落點、防掉落救回點、開場出生點：先檢查玩家站不站得下，站不下就往上或附近找空位，找不到就算傳送無效。
- 被地形包住超過 1 秒自動傳回安全位置，HUD 顯示「已脫困」。
- 返回門／重來門放在玩家周圍 3 m 第一個沒被擋住的方向；HUD 大字顯示結果直到傳送；遊戲結束後不再處理箭和凝視。
- 箭種用橘色／青色區分，切換時中央閃大字（新增 `WBP_HuntFlash`）；傳送箭射守衛、一般箭射到非要害都有提示。
- 這個 commit 也加了「傳送後自動切回一般箭」，下一個 commit 拿掉了。

### `9786a75` Hunt: keep arrow mode after teleport

- 傳送後維持原本的箭種，只有玩家自己切換時才換。

### 本次：Docs and Hunt art map for level4-wip

- `.gitignore` 不再排除 `Content/Maps/L_Hunt_Art.umap` 和 `Content/Inferno_World_Free/`；`.gitattributes` 讓 `.uasset`／`.umap`／`.zip` 走 Git LFS。
- 加入第 4 關佈景子關卡 `Content/Maps/L_Hunt_Art.umap`。`Content/Inferno_World_Free/` 和 ZIP 由組長另外加入。
- README：開頭改成 level4-wip 四關整合版、clone 指令改成 `-b level4-wip`、Visual Studio 說明、ZIP 懶人包說明；新增本文件。
