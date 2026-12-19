# 終末地 VR｜四關整合專案

1219 測試分支 = 1217（596573e）+ VR 輸入修正：扳機按住才鎖定、放開才射出；補齊 Vive Wand 和 Oculus Touch（Cosmos／Focus 3）的綁定；第 4 關左扳機切換箭種；第 2 關支援 Vive 觸控板移動；視野左上角有扳機狀態的除錯小字。尚未用頭顯實測，請用 VIVE 2016／Cosmos／Focus 3 測試後回報。

使用 Unreal Engine 5.8 開啟 `final_exam.uproject`。專案包含村莊大廳、射箭、符文、斷崖及狩獵關卡。預設從 `L_Hub` 啟動。

## 取得專案

先安裝 Git LFS，再下載 `1219` 分支。大型地圖與藍圖使用 Git LFS。

```powershell
git lfs install
git clone --branch 1219 https://github.com/Lingbin0418/VRreport.git
cd VRreport
git lfs pull
```

用 Unreal Engine 5.8 開啟 `final_exam.uproject`。第一次開啟會建立快取，請等候編輯器完成載入。請使用 `1219` 分支的專案檔。

也可取得 `Release/1219_VR_Showcase_UE58.zip`，內容包含四關、第 4 關佈景和 VR 輸入修正。解壓縮到有足夠空間的資料夾後，開啟根目錄的 `final_exam.uproject`。封存檔使用 Git LFS，透過 Git 下載時請先執行 `git lfs pull`。

## 快速展示

1. 開啟 `Content/Maps/L_Hub`，按 Play。
2. 將視角對準入口發光圓點約 2 秒，進入對應關卡。
3. 若要使用頭顯，先啟動裝置所需的串流軟體與 OpenXR Runtime，確認 SteamVR 能看到頭顯及左右手把，再使用 VR Preview。
4. 實際手把按鍵與追蹤仍需接上使用中的裝置驗收。設定與限制見 [交接說明](Docs/Handoff.md)。

## 關卡與操作

| 關卡 | 桌機按鍵 | VR 操作 |
|---|---|---|
| 大廳 `L_Hub` | 滑鼠對準入口圓點 2 秒 | 轉頭凝視入口圓點 2 秒 |
| 01 射箭 `L_Range` | 按住滑鼠左鍵，掃過飛靶鎖定，放開射擊。對準返回門 2 秒 | 按住右扳機，轉頭掃過飛靶，放開射擊。凝視返回門 2 秒 |
| 02 符文 `L_Runes` | WASD 移動，按住滑鼠左鍵鎖定、放開射擊。對準終點板 2 秒 | 左搖桿移動，右扳機按住鎖定、放開射擊。凝視終點板 2 秒 |
| 03 斷崖 `L_Cliff` | 滑鼠對準下一塊岩台，按 R 跳躍。空白鍵也可觸發。結算後 R 重玩、H 回大廳 | 轉頭對準岩台，按右扳機觸發。左搖桿左右轉向 |
| 04 狩獵 `L_Hunt` | 滑鼠對準守衛可暫停它。滑鼠左鍵按住／放開操作箭矢，Q 或滑鼠右鍵切換箭種 | 凝視守衛，右扳機按住／放開操作箭矢，左扳機切換箭種。結算後凝視返回或重試門 |

第三關限時 45 秒。落下後倒數繼續，角色會回到最近仍可站立的安全岩台。陷阱岩台不可當作安全點。第四關可擊破守衛要害或抵達出口，結算後依畫面提示返回或重試。

## 專案結構

- `Content/Maps/` 放主地圖與佈景子關卡。
- `Content/Range/`、`Runes/`、`Cliff/`、`Hunt/` 分別放各關邏輯與資產。
- `Content/Shared/` 放入口、進度與村長等共用內容。
- `Content/XRFramework/` 放 XR Pawn、輸入與傳送框架。
- `Tools/verify.py` 檢查藍圖、資產相依及部分關卡設定。
- `Test-Travel.ps1` 執行桌機遊戲模式換圖測試。

## 驗證與交接

```powershell
$ue = "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
& $ue "$PWD\final_exam.uproject" -run=pythonscript "-script=$PWD\Tools\verify.py" -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities -unattended -nullrhi -nosplash
Get-Content .\Saved\verify.txt -Tail 5
.\Test-Travel.ps1 -UE $ue
```

檢查 `Saved/verify.txt` 最後是否為 `VERIFY_ALL_PASS`，並查看換圖測試結果。自動測試無法取代頭顯實機驗收。

- [組長交接與場景替換](Docs/Handoff.md)
- [本版調整](Docs/CHANGES_AFTER_SHOWCASE.md)
- [舊版路徑對照](Docs/CHANGES_FROM_HUB.md)
- [驗證結果與限制](Docs/QA.md)

