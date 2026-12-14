# 快速入門 · Windows 三語桌面點讀

## 一鍵安裝

1. 下載 [TrilingualMemo-Setup-x64.exe](https://github.com/later0978-sys/trilingual-pdf-memo/releases/latest/download/TrilingualMemo-Setup-x64.exe)。
2. 雙擊執行。安裝器會為目前使用者建立桌面和開始功能表捷徑，完成後自動開啟。
3. 點五十音「あ」試聽，或按 Ctrl + F 輸入 `where`，按 Enter 定位，再點英文和下方日文。中文欄只顯示提示。

也可直接下載 [TrilingualMemo.exe](https://github.com/later0978-sys/trilingual-pdf-memo/releases/latest/download/TrilingualMemo.exe) 免安裝版。兩者包含相同詞表與離線發音，任選一個。**GitHub 的 Code → Download ZIP 只含原始碼，沒有 Windows 執行檔。**

- **系統**　Windows 10 / 11 x64，需 .NET Framework 4.8 或更新的 4.x 版本。舊版 Windows 10 若未安裝，請透過 Windows Update 或 [Microsoft 官方下載頁](https://dotnet.microsoft.com/download/dotnet-framework/net48) 更新。
- **安全提示**　目前未使用程式碼簽章。若 Windows 顯示未知發行者，請確認來源是本專案 [Releases](https://github.com/later0978-sys/trilingual-pdf-memo/releases)，並用下列指令與同一版本的 SHA256SUMS.txt 核對。不要停用系統防護。
- **安裝位置**　`%LOCALAPPDATA%\Programs\TrilingualPdfMemo`。不需要系統管理員權限，不會新增登入自動啟動項。
- **找不到面板**　點系統匣書本圖示或再次啟動程式。從 ⋯ 選單可重設位置、大小和閱讀進度。
- **沒有聲音**　先確認點的是英文、日文或假名，檢查 Windows 音量混音器與輸出裝置。安裝版不使用網路語音服務。
- **更新與移除**　先用 ⋯ 或系統匣右鍵選擇「退出詞彙表」。重新執行新版安裝器即可更新。解除安裝請從 Windows「已安裝的應用程式」選擇三語詞彙表。免安裝版只需刪除執行檔。兩者都會保留 `%LOCALAPPDATA%\TrilingualPdfMemo` 內的位置記錄與曾開啟的 PDF 副本。

在下載目錄開啟 PowerShell 核對安裝包。

```powershell
Get-FileHash .\TrilingualMemo-Setup-x64.exe -Algorithm SHA256
```

[觀看有聲操作示範](https://later0978-sys.github.io/trilingual-pdf-memo/) · [查看三張截圖](README.md#安裝版畫面)

---

## 原始碼版

以下只適用於開發或需要即時語音合成的人。一般使用者完成上方安裝即可。

只看詞彙表可直接[開啟原始 PDF](vocabulary.pdf)。想在桌面上點擊發聲，請按下列步驟操作。以下使用 **Windows x64、Python 3.11 x64、PowerShell**。請在可寫入、路徑簡短的資料夾操作，不必用管理員身分執行。

## 1. 取得專案

先安裝 [Git for Windows](https://git-scm.com/download/win) 與 [Python 3.11](https://www.python.org/downloads/windows/)，保留 Python Launcher、pip、Tcl/Tk。

```powershell
git clone https://github.com/later0978-sys/trilingual-pdf-memo.git
cd trilingual-pdf-memo
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

沒有 Git 也可[下載 ZIP](https://github.com/later0978-sys/trilingual-pdf-memo/archive/refs/heads/main.zip)，解壓後在包含 `build.py` 的目錄開啟 PowerShell，從建立虛擬環境那行開始。下文所有指令都在此目錄執行。

## 2. 安裝桌面顯示程式

下載 [Rainmeter](https://www.rainmeter.net/) 的 Windows 安裝程式，選擇 **Portable installation**，安裝到專案下的 `Rainmeter` 資料夾，取消安裝完成後立即啟動。確認檔案位於 `Rainmeter\Rainmeter.exe`。請使用全新的可攜版目錄，避免覆蓋已有的桌面配置。

```powershell
Test-Path .\Rainmeter\Rainmeter.exe
.\.venv\Scripts\python.exe build.py
```

第一行應回傳 `True`，第二行會顯示 `17 strips; 2804 click regions`。程式會在 `Rainmeter\Skins\Vocabulary` 建立可用的面板。預設靠左、桌面層、寬 605 像素。若已存在 Rainmeter.ini，程式保留原設定，請從 Rainmeter 管理介面載入 `Vocabulary\Memo.ini` 並把位置設成桌面層。

## 3. 下載語音模型並測試

先閱讀 [README 的語音來源與使用條款](README.md#開源元件語音模型與標示)。模型檔案約 150 MiB，Python 套件、詞典與快取另計。下載會連線至 Hugging Face 與 GitHub。

```powershell
.\.venv\Scripts\python.exe download_models.py
.\.venv\Scripts\python.exe speech.py --test
```

第一行會核對 SHA-256 並解出 VOICEVOX 需要的 CPU 版 DLL。第二行會合成 `where`、`どこ` 和 `あ`，成功會印出三行 OK。這個測試不會出聲。

若想離線安裝，可從已完成下載的電腦複製整個 `models` 目錄。也可以設定 `MEMO_MODELS_DIR` 指向同樣結構的資料夾。預設結構如下。

```text
models/
  Kokoro-82M-v1.0-ONNX/
    tokenizer.json
    onnx/model_quantized.onnx
    voices/af_heart.bin
  VOICEVOX/
    0.vvm
    voicevox_onnxruntime.dll
```

## 4. 每次使用

```powershell
Start-Process .\Rainmeter\Rainmeter.exe
.\.venv\Scripts\python.exe speech.py
```

看到 `ready` 後保持 PowerShell 開啟。點擊桌面左側的英語或日語測試聲音。中文只會顯示提示。點「搜尋」輸入 `where`，按 Enter 跳到詞彙，點擊英文即可朗讀。按 Ctrl+C 停止點讀，在系統匣退出對應的 Rainmeter 可關閉面板。

### 常用調整

- 語速預設 1.0。要放慢可執行 `Set-Content -Encoding ascii speech-rate.txt 0.85`。有效範圍 0.6 至 1.4，下一次點擊就生效。
- 點右側捲軸可以跳轉。若需要按住拖曳，在 Visual Studio 的 x64 Native Tools Command Prompt 執行下列命令，然後重新執行 `build.py` 並重開 Rainmeter。

```bat
if not exist Rainmeter\Plugins mkdir Rainmeter\Plugins
cl /nologo /O2 /LD /GS- skin\MemoDrag.c user32.lib /link /NODEFAULTLIB /NOENTRY /OUT:Rainmeter\Plugins\MemoDrag.dll
```

## 5. 更新與疑難排解

- 更新前退出點讀服務與 Rainmeter，在專案目錄執行 `git pull --ff-only`，再執行安裝依賴、建置、下載與測試步驟。模型已存在且校驗正確就會跳過。重建會重置面板寬度及閱讀位置。
- **找不到面板**　檢查是否有兩層 Rainmeter 目錄、是否另開了其他 Rainmeter 實例，以及 `Vocabulary\Memo.ini` 是否已載入。
- **有高亮但沒聲音**　確認點擊的是英文或日文，檢查 Windows 輸出裝置及點讀服務的 PowerShell 視窗。服務只在本機 `127.0.0.1:8743` 回報狀態，同一時間只能有一個程式占用這個連接埠。
- **找不到 DLL 或模型**　先重跑下載指令，確認使用 Python 3.11 x64 與 [Microsoft Visual C++ x64 執行階段](https://aka.ms/vs/17/release/vc_redist.x64.exe)。若網路中斷可重跑，請勿略過檔案校驗。
- **搜尋按鈕失效**　搬動目錄或更換虛擬環境後，重新建立虛擬環境並執行 `build.py` 更新本機路徑。
- 面板、座標與詞條全部在本機生成。語音快取位於 `speech-cache`。關閉點讀程序後可自行清除，下次點擊會重建。

## 自行建置 Windows 離線版

完成上述 Python 套件及模型設定後，另備 [NSIS 3.11](https://sourceforge.net/projects/nsis/files/NSIS%203/3.11/)（含繁體中文語系）及 Windows 內建的 .NET Framework 4.x x64 C# 編譯器。將 makensis.exe 加入 PATH，或將環境變數 `MAKENSIS` 設成可執行檔的完整路徑。

```powershell
.\windows\build.cmd
```

會重建所有圖條、座標與語音。首次合成需要時間，後續可重用本機快取。輸出為 `dist\TrilingualMemo.exe` 和 `dist\TrilingualMemo-Setup-x64.exe`。桌面版不依賴已安裝的 Rainmeter。開發時若更換 PDF，需要依新文件調整 `vocabulary.py` 的定位規則與 `windows/pack.py` 的標題略過規則。
