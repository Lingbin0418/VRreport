# 終末地 VR 期末專案（課程：虛擬與擴充實境）

這份檔案給 Claude Code 讀。使用者是大學生，這是課程的 Unreal Engine 期末專案，4 人一組。請一律用**繁體中文**跟使用者溝通。

## 老師的硬性要求（評分依據）

- **必須使用 UE 內建的 VR 範本**，以及**課程中做過的凝視（Gaze）互動**（W11 Gaze、W13 Time Based Gaze＋進度條）
- **場景必須使用 Fab（虛幻商城）的素材**
- 繳交：專案檔＋簡報（動機、故事背景、遊玩方法、畫面截圖）
- 評分：創意 40%、完成度 30%、簡報 20%、書面報告 10%；加分（額外互動、自製美術）至多 +20%
- 時程：12/14 Workshop（B1004、B1008 可借頭顯）、**12/21 期末展示**、12/28 報告截止

**原則：能用課堂教過的節點和做法，就用課堂的做法**（名稱也沿用），方便報告時對照課程內容。課程做法寫在專案文件《W11 Gaze VR 實作步驟》《W13 計時凝視與進度條 實作步驟》。

## 遊戲結構

- **主地圖（Hub）**：村莊場景（同學從 Fab 挑的）。玩家從出發點沿路前進，走到 4 個關卡入口。
- **關卡入口**：盯著入口 → 上方出現進度條 → 填滿就進入該關（W13 Time Based Gaze＋BP_Timer）。
- **4 個關卡**：每位組員一關，各自用不同風格的 Fab 場景和不同玩法。
- **本人負責的關卡：射箭靶場**，參考《明日方舟：終末地》1.5 版提豐射箭場的「Flock of Fowlbeasts」：用視線掃過成隊形飛行的全息靶，一次鎖定多個，扣扳機後每個靶各飛去一支追蹤箭。不使用遊戲本身的角色、模型或素材。

### 射箭關卡的凝視設計（重點，也是創意分數的核心）

`AC_LockOn` 的 `AimSource` 設成**頭顯攝影機**＝「**看到哪裡就鎖到哪裡**」（凝視鎖定），扣扳機放箭。

- W11 的 LineTraceForward 是一條線、一次一個目標；我們把它擴充成**錐形範圍、可同時鎖定多個**。
- W13 的「盯滿 TimerLength 秒才觸發」＝我們的 `LockDwell`（盯 0.15 秒才上鎖）。
- 沒戴頭顯時，照 W11 的做法用滑鼠轉視角測試，滑鼠左鍵＝扣扳機。

## 環境

- **Unreal Engine 5.8.4**，Blueprint 專案，全組固定這個版本
- Windows 11 筆電：RTX 5070 Ti Laptop GPU（另有 AMD 內顯）、32 GB RAM。編輯器必須跑在 NVIDIA 獨顯上，卡頓時先檢查 Windows 圖形設定裡 UnrealEditor.exe 是否設為「高效能」
- 透過 Epic 官方的 Unreal MCP（ModelContextProtocol＋All Toolsets）操作編輯器
- Git＋Git LFS
- **主專案：`C:\UE\EndfieldVR\finalproject`**（5.8 的 VR 範本）。射箭核心（步驟 1～4）已從舊專案 `C:\UE\ArcheryVR\MyProject` 用 Migrate 搬進 `Content/Archery`
- **5.8 的 VR 範本命名和課堂投影片不同**：課堂用的是舊版 `VRTemplate/Blueprints/VRPawn`；5.8 是 `XRFramework` 資料夾、地圖 `L_XRTemplate`、GameMode `BP_XRGameMode`。照課堂步驟做時，先找出 5.8 對應的 Pawn、GameMode、輸入資產，向使用者說明對應關係再動手
- Migrate 時連帶搬進了 First Person 範本的 `FirstPerson`、`Characters`、`Input` 等資料夾（BP_ArcheryPawn 用到的）。等 BP_GazePawn 取代 BP_ArcheryPawn 後，再列出可以刪的清單問使用者。遇到同路徑檔案時選了「不覆蓋」，所以 `LevelPrototyping` 等共用素材是 VR 範本的版本

## 和使用者合作的規則

1. **一次只做一個步驟**。做完列出「完成檢查」，請使用者按 Play 測試，確認後才做下一步。新階段開始時，先用 plan mode 給計畫。
2. 每一步開始前確認 Git 工作區乾淨；使用者確認後才 commit，訊息格式：`Step X.Y: <做了什麼>`。
3. **存檔只用 save_assets 指定路徑，不要用 Save All**（Save All 會把範本資產也存進去）。MCP 工具一次呼叫一個，等編譯完成再繼續。
4. 每做完一件事，用一兩句話說明**在編輯器哪裡改了什麼**，並標出**對應到哪一堂課的哪個做法**。使用者要能在報告和展示時解釋。
5. 不修改範本和 Fab 素材的原始資產；要改就先複製到自己的資料夾。範本附帶的東西要刪之前先列出來問。
6. 可調數值都做成 **Instance Editable** 變數，Category 設成 `Archery|Tuning`（射箭）或 `Gaze|Tuning`（凝視）。
7. MCP 做不到的事（例如建新關卡、勾 Expose on Spawn），停下來請使用者手動做，給出精確的點選步驟。不要自行改用 C++。
8. 路徑和資產名稱只用英文，不要有中文或空格。
9. 已知的 MCP 限制：
   - `read_graph_dsl` 讀 Enhanced Input 事件會漏掉接線，改用 `get_connected_subgraph` 檢查。
   - DSL 可能選錯同名節點（例如 SetVectorParameterValue），用 `create_node` 指定 declaring class。
   - Blueprint 變數的 Map key 型別改不了，改用平行陣列。
   - Expose on Spawn 要使用者手動勾。
   - 跨藍圖呼叫自訂函式不穩定；能用引擎內建機制（Apply Damage／Event AnyDamage、Cast、課堂的 BP_InteractiveBase.Activate）就用內建的。

## 資料夾

```
Content/
  Shared/           全組共用：玩家、凝視系統、GameMode 基底
    Player/         BP_GazePawn（由 VR 範本的 Pawn 複製）、IA_Draw、IMC_Gaze
    Gaze/           BP_InteractiveBase、BP_GazeTeleportPad、BP_LevelPortal、BP_Timer、WBP_Timer
  Hub/              主地圖 L_Hub 與村莊擺設
  Archery/          射箭關卡（本人）：Blueprints、Components、Materials、UI、Maps、FX、Audio
  Level2_xxx/ …     其他組員各自的關卡
  （Fab 素材）       依 Fab 匯入時的預設資料夾，不要搬動、不要直接修改
```

前綴：`BP_` Blueprint、`AC_` Actor Component、`IA_`／`IMC_` 輸入、`M_`／`MI_` 材質、`WBP_` Widget、`L_` 地圖。

## 已完成（在舊專案 MyProject，步驟 1～4，皆已 commit）

| 資產 | 內容 |
|---|---|
| `AC_LockOn` | 錐形範圍判斷、停留計時（DwellTargets＋DwellValues 平行陣列）、LockedTargets、StartAim／UpdateLock／Release、SpawnArrow／FireArrows |
| `BP_Arrow` | CollisionSphere（Projectile、只 Overlap WorldDynamic）、ProjectileMovement 追蹤；碰到自己的 TargetActor（或直線箭碰到第一個 BP_Target，Step 3.1）就 Apply Damage 後銷毀 |
| `BP_Target` | 全息方塊靶，M_Hologram 自發光材質；SetLocked 變藍；Event AnyDamage → Shatter（bShattered 防重複） |
| `M_Hologram`、`MI_Hologram_Default`、`MI_Hologram_Arrow` | Unlit，EmissiveColor × EmissiveStrength（**自製材質，可列加分**） |
| `WBP_Crosshair` | 畫面中央白點（VR 版改用世界空間準心或不用） |
| `IA_Draw`、`IMC_Archery`、`BP_ArcheryPawn`、`BP_ArcheryGameMode`、`L_Range_MVP` | 桌機測試用；搬到新專案後由 BP_GazePawn 取代 Pawn |

### 射箭核心規格（保持不變）

1. 按住（IA_Draw Started）→ `StartAim`。
2. 每幀對每個 BP_Target：`Dot(Normalize(TargetLoc − AimLoc), AimForward) ≥ Cos(Min(LockAngle, Atan2(LockRadius, 距離)))` 且距離 ≤ LockRange，就累計停留時間；離開範圍歸零。（判定範圍是「視線旁 LockRadius 公分內」，遠處的靶要一個一個掃，Step 3.2）
3. 停留 ≥ LockDwell 就上鎖（變藍），最多 MaxLocks 個，每靶只鎖一次。
4. 放開（IA_Draw Completed）→ `Release`：每個鎖定的靶各生成一支追蹤箭；沒鎖到就直線射一支。
5. 命中 → Apply Damage → 靶 Shatter → 通知 GameMode 加分。

| 變數 | 起始值 | 所在 |
|---|---|---|
| LockAngle | 12 度（近距離上限） | AC_LockOn |
| LockRadius | 120 cm（BP_GazePawn 的 LockOn 元件；AC_LockOn 預設 70） | AC_LockOn |
| LockDwell | 0.05 秒（BP_GazePawn 的 LockOn 元件；AC_LockOn 預設 0.15） | AC_LockOn |
| MaxLocks | 7 | AC_LockOn |
| LockRange | 3000 uu | AC_LockOn |
| Initial / Max Speed | 2500 uu/s | BP_Arrow |
| Homing Acceleration Magnitude | 8000（繞圈打不到就調高） | BP_Arrow |
| Initial Life Span | 3 秒 | BP_Arrow |
| TimeLimit | 60 秒 | BP_ArcheryGameMode |
| Count / Radius / Speed / StartDelay | 6 / 150 uu / 300 uu/s / 0 秒 | BP_Formation |

**星數**：全部擊破 3 星；≥ 70% 2 星；≥ 40% 1 星。

## 製作階段

### 階段 0：建立 VR 範本的主專案（使用者手動為主）

0.1 Unreal 5.8.4 → New Project → Games → **Virtual Reality**（Blueprint、勾 Starter Content），路徑例如 `C:\UE\EndfieldVR`。
0.2 開啟 Unreal MCP＋All Toolsets 外掛、勾 Auto Start Server；`claude mcp add --transport http --scope project unreal http://127.0.0.1:8000/mcp`。
0.3 在舊專案 MyProject 的 Content Browser 對 `Archery` 資料夾按右鍵 → **Migrate**，目的地選新專案的 `Content` 資料夾（W6 講義 02_L2 的做法）。
0.4 新專案 `git init`、`git lfs track "*.uasset" "*.umap"`、`.gitignore`，放入本檔，第一次 commit。
完成檢查：新專案打開 VR 範本地圖按 Play 正常；Content/Archery 底下的資產都在，BP_Target、BP_Arrow、AC_LockOn 編譯無錯誤。

### 階段 1：共用玩家與凝視系統（W11、W13）

1.1 **BP_GazePawn**：複製 VR 範本的 Pawn 到 Shared/Player。照 W11 步驟 2：沒戴頭顯時 Tracking Origin 設 Eye Level、攝影機高度 160、Use Pawn Control Rotation、Mouse X／Y 轉視角。建 `BP_GazeGameMode`（複製範本 GameMode），Default Pawn = BP_GazePawn。
1.2 **LineTraceForward**（Pure，1500 uu，Visibility）與 **BP_InteractiveBase**（空的 Activate 函式），照 W11 步驟 3、1。
1.3 **TimeBasedGaze**：Set Timer by Function Name（Interact）、FocusTimer、TimerLength（預設 3 秒）、Clear and Invalidate Timer by Handle，Event Tick 呼叫它。照 W13 第 1 節。
1.4 **WBP_Timer**（Progress Bar，TimerPercent ＝ Get Timer Elapsed Time by Handle ÷ TimerLength，Clamp 0～1）與 **BP_Timer**（World 空間 Widget，生成時面向玩家），照 W13 第 2、3 節，包含「移開視線就 Destroy」。
1.5 **BP_GazeTeleportPad**（W11 步驟 7 的傳送板，改成 Time Based）與 **BP_LevelPortal**（BP_InteractiveBase 的子類別，變數 `LevelName`，Activate → Open Level by Name）。
完成檢查：測試地圖中盯著傳送板 3 秒會傳送、盯著入口 3 秒會切換地圖，進度條正常出現與消失。

### 階段 2：射箭關卡接上 VR 與凝視

2.1 在 BP_GazePawn 加 `AC_LockOn`，`AimSource` ＝ 頭顯攝影機（凝視鎖定）。`IA_Draw` 同時對應滑鼠左鍵與右手扳機，加進 BP_GazePawn 的 IMC。
2.2 `L_Range_MVP` 的 GameMode 改為 `BP_ArcheryGameMode`（父類別改成 BP_GazeGameMode）。
2.3 **計時與計分**（W13 做法）：`Set Timer by Function Name` 每秒倒數；Score、TimeLeft、TotalTargets；時間到或全滅 → 停止輸入、算星數。靶通知 GameMode 加分的方式先在 plan mode 說明。
2.4 **世界空間 HUD**：分數與剩餘時間做成 Widget，放在玩家前方的 3D 看板（W13 BP_Timer 的世界空間 Widget 做法），剩餘時間用 Progress Bar。桌機和 VR 共用，之後不用再轉換。
2.5 **BP_Formation**：Spline＋FormationRoot，依 Count／Radius 在圓上生成靶，沿路徑移動，StartDelay 控制出場；排一局 60 秒，3～4 波。
2.6 結算後出現「返回主地圖」的 BP_LevelPortal（盯 3 秒回 Hub）。
完成檢查：戴或不戴頭顯都能完整玩一局；凝視鎖定、扳機或左鍵放箭、計分、星數、返回主地圖都正常。

### 階段 3：場景與主地圖

3.1 從 Fab 挑射箭關卡的場景（雪地、冰原或山崖風格，**卡通、低面數優先**）加入專案，換掉方塊岩石。燈光改 Static 後 Build Lighting，關掉 Lumen。
3.2 **Hub**：村莊地圖 L_Hub。出發點 → 沿路放 BP_GazeTeleportPad → 4 個 BP_LevelPortal。只保留**一個** Directional Light，Build Lighting 和 Reflection Captures。
3.3 效能：VR 目標 72 FPS 以上。用 `stat fps`、`stat unit` 檢查，村莊物件太多就刪減遠處物件或調整 LOD。
完成檢查：從 Hub 走到射箭入口、進關、玩完、回 Hub 全程不卡。

### 階段 4：打磨與展示

鎖定音效、命中 Niagara 碎裂特效（自製特效可列加分）、拉弓距離決定最多鎖定數（選做）、錄示範影片、簡報截圖。

## 時程

| 日期 | 目標 |
|---|---|
| 11/30–12/6 | 階段 0～1，階段 2.1～2.4 |
| 12/7–12/13 | 階段 2.5～2.6、階段 3；組員開始在主專案做各自關卡 |
| 12/14 | Workshop，B1004／B1008 借頭顯做 VR 實測 |
| 12/15–12/20 | 階段 4、整合 4 關、簡報 |
| 12/21 | 期末展示 |
| 12/28 | 書面報告截止 |

## 組員協作（待全組確認）

- 共用藍圖（Shared/）同一時間只由一人修改；其他人只動自己的關卡資料夾和 `.umap`。
- **Fab 場景包很大，不放進 Git**：在 `.gitignore` 排除 Fab 素材的資料夾，每位組員從自己的 Fab 帳號把同一份免費素材加進專案的相同路徑。Git 只存我們自己做的資產。
- **射箭關卡 L_Range 用 VoxelWinter**（`Content/VoxelWinter/`，已在 `.gitignore`）：打開 `Content/Archery/Maps/L_Range.umap` 前，先從自己的 Fab 帳號把 VoxelWinter 加進專案，路徑必須是 `Content/VoxelWinter/`，否則地圖會缺模型。L_Range 的擺設由本人負責，其他人不要改這張地圖。

## 已知陷阱

- 同一個靶被兩支箭鎖住 → 清單去重，每靶只鎖一次。
- 箭互撞 → 箭的碰撞 Ignore Projectile＋Always Spawn。
- 箭半路擦過別的靶 → 只有自己的 TargetActor 會收到 Apply Damage。
- 箭繞圈打不到 → 提高 Homing Acceleration 或降低速度。
- VR 掉幀 → 關掉 Lumen，Static 光源＋Build Lighting；靶用自發光材質；Hub 只留一個 Directional Light。
- 凝視傳送點（BP_GazeTeleportPad）要**離牆至少 100 cm**，而且站在上面時要能**直接看到所有可凝視的目標**（中間不能有方塊等物件擋住）。否則傳送後攝影機貼著牆，凝視射線一出發就打到牆，進度條不會出現（Step 2.10，L_GazeTest）。之後做村莊主地圖 L_Hub 也要遵守。
- **Fab 模型的簡化碰撞會擋凝視**：Fab 的建築（例如 VoxelWinter 的 BP_Watchtower）常用一個大方盒當簡化碰撞（Simple Collision），把整個塔頂或屋內包住。玩家站在裡面時，凝視射線一出發就打到它，進度條不會出現；直線箭也會先碰到它。解法：LineTraceForward 的 Line Trace By Channel 勾 **Trace Complex**（Step 3.7，改用模型實際表面判定，真的牆仍會擋）；箭只對 BP_Target 起反應（Step 3.1）。用 MCP 的 `trace_world` 檢查時要注意它固定用 Trace Complex，會顯示「沒擋到」。
- 凝視線和射箭都看攝影機：Hub 的 TimeBasedGaze 只對 BP_InteractiveBase 有反應，不會干擾射箭的 BP_Target。
- 組員 UE 版本不同會打不開檔案 → 全組固定 5.8.4。
