# 三語詞彙表 · Windows 桌面點讀

在桌面左側閱讀[英日中詞彙表與五十音](vocabulary.pdf)。點英文聽美式發音，點日文或假名聽日語，中文保留作對照。原 PDF 的欄位和字體都保留下來。

**[下載 Windows x64 一鍵安裝版](https://github.com/later0978-sys/trilingual-pdf-memo/releases/latest/download/TrilingualMemo-Setup-x64.exe)**　·　[免安裝單檔版](https://github.com/later0978-sys/trilingual-pdf-memo/releases/latest/download/TrilingualMemo.exe)　·　[快速入門](QUICKSTART.md)

Windows 10 / 11 x64，需 .NET Framework 4.8。安裝包約 55 MiB，內含 1,831 段英日發音。毋須安裝 Python、Git、Rainmeter 或語音模型。下載後可離線使用。

**[開啟三語詞彙管理器的設定說明](QUICKSTART.md#三語詞彙管理器)**　原始碼版支援連續新增、AI 補全、整句翻譯和自訂 PDF。Windows 離線安裝包使用內建詞表，沒有編輯器。

## 點一下，聽發音

**[▶ 觀看有聲示範](https://later0978-sys.github.io/trilingual-pdf-memo/)**　·　[下載 MP4](https://github.com/later0978-sys/trilingual-pdf-memo/releases/latest/download/click-to-speak.mp4)

點擊「あ」→ 搜尋 `where` → 點擊 `where` 和「どこ」。下方是無聲動圖，點圖可開啟有聲版。影片使用程式實際載入的三段音訊，依點擊時點同步，另加游標和點擊圓圈。

<a href="https://later0978-sys.github.io/trilingual-pdf-memo/"><img src="docs/preview.gif" width="386" alt="五十音、搜尋和英日點讀示範，點此觀看有聲版"></a>

## 安裝版畫面

| 五十音 | 即時搜尋 | 點讀高亮 |
| :---: | :---: | :---: |
| [![五十音](docs/desktop.png)](docs/desktop.png) | [![搜尋 where](docs/search.png)](docs/search.png) | [![點讀 where](docs/click.png)](docs/click.png) |

## 日常操作

| 操作 | 效果 |
| --- | --- |
| 點選英文、日文或假名 | 顯示黃色提示並朗讀。高亮期間點底部詞彙可重播 |
| 點選中文 | 顯示詞義，不播放語音 |
| Ctrl + F | 依中文、英文、日文或假名搜尋。上下鍵選擇，Enter 定位，Esc 清除 |
| 滾輪、拖曳右側滑動條 | 平滑捲動，到達頭尾即停 |
| ＋、－、Ctrl + 滾輪 | 調整寬度，點百分比重設為 100% |
| 拖曳標題列 | 移動面板，正常退出時記住位置、大小和進度 |
| 點右上角 ⋯ 或右鍵 | 開啟原始 PDF、回到開頭、重設位置或退出 |
| 點系統匣書本圖示 | 將面板帶回前景 |

## 兩種版本

- **Windows 離線版** 由 C#、Windows Forms 和 NSIS 建置。將 PDF 圖條、點擊區域及英文、日文預合成 WAV 一併內嵌，使用 Windows SoundPlayer 播放。面板以一般桌面視窗執行，失焦時移到下層。安裝版只讀取內建詞表。
- **Rainmeter 原始碼版** 使用 Python、Lua 與本機 TTS，在點擊時合成，可自訂語速。詳見[原始碼設定與重建說明](QUICKSTART.md#原始碼版)。

## 新增詞彙或只翻譯

在同一張表單的中文、英文或日文欄輸入文字。輸入句子時，模型會依上下文翻譯整句。兩個按鈕各有用途。

- **AI 補全** 只建議空白欄位，包括日文讀音和分類。按「確認並填入」檢查後，再按「儲存詞彙」。新增成功後表單自動清空，游標回到原文欄，可以直接輸入下一筆。點選清單中的舊詞才會進入編輯模式。
- **只翻譯** 顯示另外兩種語言的譯文，可以分別複製。原表單與詞庫都不會被改寫。輸入多欄時，可指定其中一欄作為原文。

管理器可獨立使用，手動編輯與匯出 PDF 無須啟動模型。AI 功能使用自行啟動的本機 Qwen 服務。安裝 Rainmeter 原始碼版後，可在面板標題按右鍵開啟管理器，按「同步桌面」更新點讀內容。詳見[操作與設定](QUICKSTART.md#三語詞彙管理器)。

## Rainmeter 原始碼版如何點讀

1. `build.py` 用 PyMuPDF 按 1100 像素寬度渲染原始 PDF，切成 17 個圖條。綁定的是本專案這份長頁 PDF 的文字顏色與欄位結構，其他 PDF 可能需要修改 `vocabulary.py`。
2. `vocabulary.py` 把文字位置映射到英文、日文、中文和五十音欄。2,804 個點擊區域包含換行及重複顯示的文字，並非相同數量的獨立單字。
3. Rainmeter 載入 `skin/` 的設定與 Lua 腳本。點擊時依捲動量和縮放比例換算座標，透過本機 `click.txt` 交給 `speech.py`。
4. 英文經 eSpeak NG 轉為音素，再由 Kokoro 合成。日文由 Open JTalk 與 VOICEVOX CORE 處理。音訊以 WAV 快取，保留尾音並補足結尾靜音。快速點選時僅保留最新待播項目。

## 開源元件、語音模型與標示

| 用途 | 採用的元件 | 來源與條款 |
| --- | --- | --- |
| Windows 桌面 | Rainmeter 4.5.28 x64、Lua、選用的 MemoDrag C 原始碼 | [Rainmeter](https://github.com/rainmeter/rainmeter) · GNU GPL，執行檔另行安裝 |
| PDF 解析及渲染 | PyMuPDF | [PyMuPDF](https://github.com/pymupdf/PyMuPDF) · AGPL 或商業授權 |
| 詞庫與翻譯 | Python SQLite、本機 Qwen，透過 llama.cpp 的相容 API 連線 | [llama.cpp](https://github.com/ggml-org/llama.cpp) · [Qwen](https://github.com/QwenLM) · 語言模型另備 |
| 英文語音 | Kokoro-82M v1.0，量化 ONNX，`af_heart` 美式英語女聲 | [原始模型](https://huggingface.co/hexgrad/Kokoro-82M) · [ONNX 轉換版](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) · Apache-2.0 |
| 英文前處理 | phonemizer-fork、espeakng-loader | [Phonemizer](https://pypi.org/project/phonemizer-fork/) · [eSpeak NG](https://github.com/espeak-ng/espeak-ng) |
| 日文語音 | VOICEVOX CORE 0.17.1，`0.vvm`，四国めたん，ノーマル，style ID 2 | [VOICEVOX CORE](https://github.com/VOICEVOX/voicevox_core) · [VVM 模型條款](https://github.com/VOICEVOX/voicevox_vvm/blob/main/TERMS.txt) · [VOICEVOX 使用條款](https://voicevox.hiroshiba.jp/term/) |
| 日文詞典及推理 | pyopenjtalk-plus 內附詞典、VOICEVOX ONNX Runtime 1.17.3 | [pyopenjtalk-plus](https://pypi.org/project/pyopenjtalk-plus/) · [VOICEVOX Runtime](https://github.com/VOICEVOX/onnxruntime-builder) |
| 數值、推理與播放 | NumPy、ONNX Runtime CPU、Python winsound | [NumPy](https://numpy.org/) · [ONNX Runtime](https://github.com/microsoft/onnxruntime) |

日文音聲標示 **VOICEVOX:四国めたん**

第三方程式、模型、角色及生成音訊各有自己的條款。分享日語音訊時請保留標示，並確認相關使用規範。安裝包、免安裝版和示範影片包含生成音訊。使用或再授權語音時須遵守各音聲庫條款，並請要求後續獲授權者也遵守相同義務。專案不附模型權重、Rainmeter 執行檔或第三方 DLL。上游授權不會自動套用到本倉庫的 PDF 與自製程式碼。

## 專案檔案

- `windows/` 離線閱讀器、音檔打包工具與 [NSIS](https://nsis.sourceforge.io/) 安裝腳本
- `editor/` 本機三語詞彙管理器、AI 補全、只翻譯、PDF 匯出與桌面同步
- `vocabulary.pdf` 原始詞彙表
- `skin/` Rainmeter 範本、搜尋視窗、捲動與標示腳本
- `build.py`、`vocabulary.py` 產生桌面圖條與點擊索引
- `download_models.py` 從上游下載固定版本並核對 SHA-256
- `speech.py` 本機英文、日文點讀服務
- [快速入門及疑難排解](QUICKSTART.md)
