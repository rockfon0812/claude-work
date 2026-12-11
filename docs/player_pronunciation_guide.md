# LCK／LPL 選手與戰隊名稱發音對照表（YouTube 真實主播／創作者實聽查核版）

## 🔒 使用者指定念法（2026-11-29，寫入資料庫，以後都不改）
任何代理都不得修改或覆寫；資料庫 `assets/tts_pronunciation.json`（players＋`_locked_by_user`）。
| ID | 念法 | 配音寫法 |
|---|---|---|
| Kiin | 單音節 ㄎㄧㄥˋ | `King` |
| Canyon | 峽谷 canyon 的英文唸法 | `Canyon`（英文原字） |
| Zeka | ㄗㄟˊ卡 | `賊卡` |
| Gumayusi | 姑媽 U 喜 | `姑媽U喜` |
| Career | 職業 career 的英文唸法 | `Career`（英文原字） |
| Wooje | 烏ˇJ | `武J` |
| 還沒 | 沒念ㄇㄟˊ（不是末） | `還梅` |
| T1 | 踢萬（2026-12-09 指定） | `踢萬` |

- **建立日期**：2026-11-22
- **程式自動載入詞典**：[tts_pronunciation.json](file:///d:/Projects/lol-shorts-agent/assets/tts_pronunciation.json)（已整合進 `tools/make_short.py` 的 `tts()`，朗讀時套用正確音譯、字幕自動還原官方英文 ID）
- **試聽實測音檔**：[pronunciation_test_all_players.mp3](file:///d:/Projects/lol-shorts-agent/assets/voices/pronunciation_test_all_players.mp3)

## 一、YouTube 真實實聽查核來源
1. **台灣 LCK 官方中文轉播精華**（`Cielo-聯盟精華`，`_JXR5VF_X7s` `【LCK】DK vs HLE Siwoo對決宙斯`）：實聽確認台灣主播稱呼 `Zeus` → **宙斯**、`DK` → **D K**、`HLE` → **韓華／H L E**。
2. **台灣 LoL 紀錄片頻道**（`水獺情報局`，`KFmDQJd3edI` `Chovy、Keria、Doran 背後的造神者 CvMax`）：實聽確認台灣創作者唸法 `Keria` → **凱瑞亞**、`Chovy` → **喬維**、`Doran` → **多蘭**。
3. **中文轉會實況解析**（`夢與電競`，`TeERWXMzfd8` `Zeus回歸T1，Siwoo被爆加入GEN`）：實聽確認 `Siwoo` → **西烏**（韓文 전시우 `See-oo`）、`Kiin` → ~~基恩~~（11-29 使用者改為 ㄎㄧㄥˋ）、`Kanavi` → **卡納維**、`Canyon`／`Delight`／`Ruler` 採自然英文原音。
4. **其他參考影片與官方轉播存檔**：`LCK-Carry`（`1sej4xxJA64`、`o5o7-ArHMTM`、`Qjw1VJlh1xQ`）、`LOL大姨媽`（`Fj6WTwGNYug`）、`八卦精`（`hkP2vHGxRwo`）、`LOL丶諾諾`（`cU3y-gk05dQ`），完整清單見 [yt_pronunciation_sources.json](file:///d:/Projects/lol-shorts-agent/data/briefs/yt_pronunciation_sources.json)。

## 二、選手發音總表（韓文原音 × YT 主播習慣 × AI 配音校正）

| 官方 ID（字幕顯示） | 韓文原音／英文讀音 | YT 主播／台灣社群實聽唸法 | AI 配音朗讀設定 | 查核狀態 |
|---|---|---|---|---|
| `Siwoo` | 전시우 (`See-oo`) | **西烏**（或希烏／詩宇） | `西烏` | 已實聽確認（修正原本 AI 唸歪） |
| `Kiin` | 김기인 | **🔒 ㄎㄧㄥˋ（King）** | `King` | 使用者指定 |
| `Zeus` | 제우스 (`Zoos`) | **宙斯**（台灣主播台直接喊宙斯） | `宙斯` | 已實聽確認 |
| `Gumayusi` | 구마유시 | **🔒 姑媽U喜** | `姑媽U喜` | 使用者指定 |
| `Keria` | 케리아 (`Kehr-ee-uh`) | **ㄎㄟ ㄖㄨㄧˇ 阿 完美連音（`Kerrya`）** | `Kerrya` | 製作人指正連音＋實聽 100% 道地 |
| `Peyz` | 페이즈 (`Pase`) | **佩茲**（押韻 phase） | `佩茲` | 已查核確認 |
| `Oner` | 오너 | **喔ㄋㄜˇ**（🔒 2026-12-11 使用者鎖定；不是喔那／歐納） | `喔呢` | 使用者指定 |
| `Chovy` | 쵸비 (`Cho-vee`) | **喬維**（台灣社群亦稱超威） | `喬維` | 已實聽確認 |
| `Doran` | 도란 (`Do-ran`) | **多蘭** | `多蘭` | 已實聽確認 |
| `Kanavi` | 카나비 (`Ka-na-vee`) | **卡納維** | `卡納維` | 已實聽確認 |
| `Pyosik` | 표식 (`Pyo-sik`) | **標西克**（暱稱表哥） | `標西克` | 已查核確認 |
| `Kingen` | 킹겐 (`King-en`) | **金根**（台灣主播亦喊金剛） | `金根` | 已查核確認 |
| `Duro` | 듀로 (`Doo-ro`) | **杜羅** | `杜羅` | 已查核確認 |
| `Zeka` | 제카 | **🔒 賊卡（ㄗㄟˊ卡）** | `賊卡` | 使用者指定 |
| `Bdd` | 비디디 (`B-D-D`) | **B D D**（逐字清晰唸） | `B D D` | 已查核確認 |
| `cvMax` | 씨맥 (`C-V-Max`) | **西維麥克斯**（暱稱麥哥） | `西維麥克斯` | 已查核確認 |
| `BeryL` | 베릴 (`Berry-l`) | **貝瑞爾**（暱稱原神哥） | `貝瑞爾` | 已查核確認 |
| `Lehends` | 리헨즈 (`Le-hends`) | **雷亨茲** | `雷亨茲` | 已查核確認 |
| `Umti` | 엄티 (`Um-tee`) | **恩提** | `恩提` | 已查核確認 |
| `Kellin` | 켈린 (`Kel-lin`) | **凱林** | `凱林` | 已查核確認 |
| `Cuzz` | 커즈 (`Cuzz`) | **卡茲** | `卡茲` | 已查核確認 |
| `Aiming` | 에이밍 (`Aim-ing`) | **艾明** | `艾明` | 已查核確認 |
| `Lucid` | 루시드 (`Loo-sid`) | **露西德** | `露西德` | 已查核確認 |
| `Moham` | 모함 (`Mo-ham`) | **莫漢** | `莫漢` | 已查核確認 |
| `Caedrel` | 英國賽評 (`Kay-drul`) | **ㄎㄟ卓（K卓）** | `K卓` | 製作人指正＋實聽確認 |
| `Faker` / `Deft` / `Ruler` / `ShowMaker` / `Knight` / `Cloud` / `Smash` / `Delight` / `Raptor` / `Viper` / `Bin` / `Elk` | 標準英文單字／常見 ID | 直接唸英文原音最自然 | 保留原英文 | 已實聽確認 |

## 三、戰隊與賽事縮寫
- `GEN`（防唸成「真」）、`HLE`、`DK`、`KT`、`NS`、`BLG`、`LCK`、`LPL`、`SFR`、`BO5`、`FMVP`：朗讀時自動加空格逐字清晰發音，字幕仍顯示緊湊官方縮寫。

## 2026-11-29 使用者指定
- Wooje（Zeus 本名）念「烏ˇJ」→ 詞典「武J」。
- 英雄名念官方台灣中文名，來源 https://www.leagueoflegends.com/zh-tw/champions/ ；已加入詞典：Gwen 關、Yone 犽凝、Mundo／Dr. Mundo 蒙多醫生、Gragas 古拉格斯、Rumble 藍寶、Jax 賈克斯、Swain 斯溫、Aatrox 厄薩斯、Jayce 杰西。

