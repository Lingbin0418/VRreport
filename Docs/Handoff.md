# 組長交接說明

## 開啟與串接

用 Unreal Engine 5.8 開啟 `final_exam.uproject`，從 `/Game/Maps/L_Hub` 開始。大廳四道 `BP_TravelGate` 透過 `Destination` 指向各關。進門需要連續凝視入口圓點 2 秒。

每關的桌機按鍵、VR 扳機與凝視操作整理於 [README 的關卡與操作](../README.md#關卡與操作)。展示前請逐一測試實際使用的控制器。

| 關卡 | 主地圖 | 返回方式 |
|---|---|---|
| 射箭 | `L_Range` | 結算返回門或側邊返回門 |
| 符文 | `L_Runes` | 終點 `BP_RuneExitPad` 凝視 2 秒 |
| 斷崖 | `L_Cliff` | 結算返回門或桌機 H |
| 狩獵 | `L_Hunt` | 結算返回門，失敗時可重試 |

各關過關進度由 `BP_EndfieldGameInstance` 保存於本次遊戲工作階段。請從大廳依序驗證入口、關卡操作、結算與返回。

## 第三關設定

- `BP_CliffManager` 的 BeginPlay 將倒數設為 45 秒。
- `T3_TrialManager` 的 `RoutePlatforms` 依起點、兩塊移動板、兩塊消失板、終點排列。
- `T3_PlayerStart` 是出生標記，管理器會把玩家對齊安全岩台。調整起點時也要核對 `T3_Start_Deck` 和路線第 0 項。
- 桌機瞄準下一塊岩台後按 R，結算後 R 重玩。VR 使用右扳機。落下後回到最近仍可站立的平台，倒數繼續。

## 替換佈景

大廳與第一關佈景分別位於 `L_Hub_Art`、`L_Range_Art`，第四關佈景位於 `L_Hunt_Art`。先備份主地圖，再從 Window → Levels 檢查子關卡。

1. 依素材授權將需要的資產加入自己的專案。
2. 在 Levels 中調整佈景子關卡的載入設定，或用新子關卡替換。
3. 保留主地圖內的出生點、入口、管理器、靶陣與碰撞底板。
4. 確認新地面能站立，入口與目標的視線未被遮擋。
5. 儲存後執行驗證與換圖測試，再用頭顯逐關確認。

## 展示前檢查

- 確認 Git LFS 資產已完整下載，並使用正確的 OpenXR Runtime。
- 先用桌機 Play 測試四道門與各關返回。
- 接上頭顯後確認雙手輸入、轉頭、射擊和傳送。
- 第三關測試 R、掉落、消失板與 45 秒超時。
- 第四關測試凝視守衛、切換箭種、出口及重試。

詳細自動化結果見 [QA](QA.md)。

## VR 輸入與除錯顯示

- OpenXR 只會注入 Input Action，不會送出按鍵事件。藍圖裡的 `WasInputKeyJustPressed` 或按鍵節點收不到手把輸入，VR 操作一律透過 Input Action，且所屬 IMC 要列在 `DefaultInput.ini` 的 `DefaultMappingContexts`。
- 扳機動作使用 Axis1D，門檻 0.5 設在 Input Action。按住型動作用 `Down`。`Pressed` 只成立一幀，會立刻觸發 `Completed` 並把箭射出，只適合切換箭種這類單次動作。
- 同一隻手、同一種控制器的 Modifier 會合併套用，因此搖桿移動只綁 2D Axis，不要再加 X、Y。
- 視野左上方的小字顯示扳機狀態與鎖定數。要關閉時，取消 `Content/Shared/Player/BP_InputDebug` 的 `bShowInputDebug`。
