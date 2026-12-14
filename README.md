# 英日中三語桌面點讀詞彙表

把[含五十音的原始 PDF](vocabulary.pdf)放在 Windows 桌面左側。閱讀時可以直接點英語、日語或假名聽發音，中文保留為對照。安裝完成後，點讀在本機 CPU 執行，不需要語言模型伺服器或雲端 API。

**[從 GitHub 下載、安裝及使用 → QUICKSTART.md](QUICKSTART.md)**

## 使用方式

| 操作 | 效果 |
| --- | --- |
| 滾動滑鼠滾輪 | 平滑捲動，停在首尾，不循環 |
| 點選英語、日語、假名 | 標出命中位置，在標題列顯示詞彙並朗讀 |
| 點選中文 | 顯示選取提示，不播放語音 |
| 按「搜尋」 | 依中文、英文、日文或假名定位，Enter 跳轉，Esc 關閉 |
| 按 ＋、－ 或上一段、下一段 | 調整寬度或分段瀏覽 |
| 點右側滑動條 | 快速定位，選配 MemoDrag 外掛可連續拖曳 |

## 從 PDF 到語音

1. `build.py` 用 PyMuPDF 按 1100 像素寬度渲染原始 PDF，切成 17 個圖條。綁定的是本專案這份長頁 PDF 的文字顏色與欄位結構，其他 PDF 可能需要修改 `vocabulary.py`。
2. `vocabulary.py` 把文字位置映射到英文、日文、中文和五十音欄。2,804 個點擊區域包含換行及重複顯示的文字，並非相同數量的獨立單字。
3. Rainmeter 載入 `skin/` 的設定與 Lua 腳本。點擊時依捲動量和縮放比例換算座標，透過本機 `click.txt` 交給 `speech.py`。
4. 英文經 eSpeak NG 轉為音素，再由 Kokoro 合成。日文由 Open JTalk 與 VOICEVOX CORE 處理。音訊以 WAV 快取，保留尾音並補足結尾靜音。快速點選時僅保留最新待播項目。

## 開源元件、語音模型與標示

| 用途 | 採用的元件 | 來源與條款 |
| --- | --- | --- |
| Windows 桌面 | Rainmeter 4.5.28 x64、Lua、選用的 MemoDrag C 原始碼 | [Rainmeter](https://github.com/rainmeter/rainmeter) · GNU GPL，執行檔另行安裝 |
| PDF 解析及渲染 | PyMuPDF | [PyMuPDF](https://github.com/pymupdf/PyMuPDF) · AGPL 或商業授權 |
| 英文語音 | Kokoro-82M v1.0，量化 ONNX，`af_heart` 美式英語女聲 | [原始模型](https://huggingface.co/hexgrad/Kokoro-82M) · [ONNX 轉換版](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) · Apache-2.0 |
| 英文前處理 | phonemizer-fork、espeakng-loader | [Phonemizer](https://pypi.org/project/phonemizer-fork/) · [eSpeak NG](https://github.com/espeak-ng/espeak-ng) |
| 日文語音 | VOICEVOX CORE 0.17.1，`0.vvm`，四国めたん，ノーマル，style ID 2 | [VOICEVOX CORE](https://github.com/VOICEVOX/voicevox_core) · [VVM 模型條款](https://github.com/VOICEVOX/voicevox_vvm/blob/main/TERMS.txt) · [VOICEVOX 使用條款](https://voicevox.hiroshiba.jp/term/) |
| 日文詞典及推理 | pyopenjtalk-plus 內附詞典、VOICEVOX ONNX Runtime 1.17.3 | [pyopenjtalk-plus](https://pypi.org/project/pyopenjtalk-plus/) · [VOICEVOX Runtime](https://github.com/VOICEVOX/onnxruntime-builder) |
| 數值、推理與播放 | NumPy、ONNX Runtime CPU、Python winsound | [NumPy](https://numpy.org/) · [ONNX Runtime](https://github.com/microsoft/onnxruntime) |

日文音聲標示 **VOICEVOX:四国めたん**

第三方程式、模型、角色及生成音訊各有自己的條款。分享日語音訊時請保留標示，並確認相關使用規範。儲存庫不附模型權重、Rainmeter 執行檔、第三方 DLL 或預製語音。上游授權不會自動套用到本倉庫的 PDF 與自製程式碼。

## 專案檔案

- `vocabulary.pdf` 原始詞彙表
- `skin/` Rainmeter 範本、搜尋視窗、捲動與標示腳本
- `build.py`、`vocabulary.py` 產生桌面圖條與點擊索引
- `download_models.py` 從上游下載固定版本並核對 SHA-256
- `speech.py` 本機英文、日文點讀服務
- [快速入門及疑難排解](QUICKSTART.md)
