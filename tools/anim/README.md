# 熊博士動畫工具包（tools/anim）

金融科普動畫用：熊博士（Dr. Bear）當講者，16:9 長片（5–10 分鐘）與 9:16 Shorts 都用**同一份場景 JSON** 算出來。
全部用程式畫（Pillow＋numpy），影格直接用管線餵給 ffmpeg，不需要瀏覽器、不需要外部圖庫。

- **三種熊（`"character"`）**：
  - `plush`（預設，2026-11-25 起）：v2 真實絨毛熊（條紋 T 恤＋紅緞帶），來源是 `assets/bear/photos/` 的 6 張實拍照（`plush2.py`）。
    用到 front（正面主持，rest／explain／think）、front_wave（揮手：只取舉起的手掌合成到正面人偶上，人手已移除）、
    side_point（point：轉向黑板，人手移除後背部收成弧線）、side_left（look：側身看黑板，左右翻轉朝向黑板）。
    說話＝依旁白音量點頭／歪頭；姿勢之間 0.38 秒交叉溶接；所有照片先對齊正面照的毛色再統一調暖。設定表 `assets/bear/plush_v2_sheet.png`；分件 `assets/bear/plush/v2/`。
  - `plush_v1`（備案）：舊的窗邊單張照片人偶（沒穿 T 恤，`plush.py`），設定表 `assets/bear/plush_sheet.png`。
  - `cartoon`（備案）：程式畫的卡通熊，設定表 `assets/bear/character_sheet.png`。
  - 三種都可加 `"glasses": true`（金色細框眼鏡，v2 每張照片各自對位）。
- 真實熊模式下背景自動加柔光、紋理、顆粒與輕微景深（`"realistic_bg": false` 可關），圖表與字卡仍然清楚銳利。
- 範例：`data/anim/demo.json` → `data/anim/demo_16x9.mp4`、`data/anim/demo_9x16.mp4`。

## 指令（專案根目錄）

```
.venv\Scripts\python.exe tools\anim_bear.py render data\anim\demo.json --aspect both     # 16:9 和 9:16 都算
.venv\Scripts\python.exe tools\anim_bear.py render <場景.json> --aspect 16:9 --out data\anim\ep01.mp4 --workers 4
.venv\Scripts\python.exe tools\anim_bear.py preview <場景.json> --aspect 9:16 --t 3 --t 8.5   # 只算幾格 PNG，調版面用
.venv\Scripts\python.exe tools\anim_bear.py render data\anim\demo.json --aspect 16:9 --glasses --out data\anim\demo_16x9_glasses.mp4
.venv\Scripts\python.exe tools\anim_bear.py render <場景.json> --character cartoon     # 改用卡通熊
.venv\Scripts\python.exe tools\anim_bear.py sheet --force        # 重出兩張設定表（真實＋卡通）
.venv\Scripts\python.exe tools\anim_bear.py sprites --force      # 重新去背／拆件＋重畫卡通分件
```

- 輸出預設 `data/anim/<json 檔名>_16x9.mp4`／`_9x16.mp4`；暫存在 `data/anim/work/`，旁白快取在 `data/anim/cache/tts/`（都可刪）。
- 速度（8 核心、4 個行程，穩定段）：真實絨毛熊約 **1.4 秒算 1 秒影片**（10 分鐘片約 14 分鐘）；卡通熊約 0.6 秒。短片因為每個行程要先建快取會慢一些（約 2 秒）。
- 算完自動在 `data/learning/produced.jsonl` 記一筆（name＝輸出檔名，例 `demo_16x9`），可直接 `learn.py score "demo_16x9" 14`。
- 文字換行（bullets、timeline、quote、text、title）：優先在標點／空白後斷，英數字串與「數字＋單位」（「1992 年 9 月 16 日」「10 億」「15%」）不拆，不留 1–2 個字的行，各行長度盡量平均。沒有詞庫，純中文長句沒有標點時仍可能斷在詞中間，需要的話在 JSON 文字裡寫 `\n` 手動換行。字幕切句同樣不拆日期與數字。
- 算完一定跑 `tools\gap_check.py <mp4>`（數位靜音檢查），並抽格用眼睛看。

## 場景 JSON

```jsonc
{
  "title": "第 1 集",
  "character": "plush",             // plush（真實絨毛熊，預設）／cartoon（卡通備案）；場景也可各自寫
  "glasses": false,                 // 真實熊戴金框細眼鏡（場景也可各自寫）
  "voice": "zh-CN-YunyangNeural",   // 預設；和 make_short 同一套 edge-tts＋assets/tts_pronunciation.json
  "rate": "+0%",
  "bgm": {"mood": "calm", "name": "Deliberate Thought"},   // 或 {"file": "assets/bgm/..."}；false＝不要配樂
  "bgm_volume": 0.14,               // 旁白時自動壓低（ducking）
  "loudness": -14,                  // 整支響度目標 LUFS（預設 -14；線性增益＋限幅，true peak 約 -1 dBTP；null＝不正規化）
  "sub_max_chars": 18,              // 每句字幕最多幾字（9:16 預設 12）
  "transition_sfx": true,           // 轉場自動加 whoosh
  "scenes": [ { ...場景... } ]
}
```

### 場景

| 欄位 | 說明 |
|---|---|
| `background` | `study`（書房＋黑板）／`board`（黑板特寫）／`trading`（交易大廳＋跑馬燈底座）／`gradient`，或 `{"type": "gradient", "colors": [[28,44,86],[12,18,38]]}` |
| `say` | 旁白文字（繁中）。自動合成語音、對嘴、燒字幕。字幕切句依標點，時間來自 edge-tts 逐詞時間 |
| `audio`＋`text` | 改用現成的旁白音檔（沒有逐詞時間，字幕依字數平均分配） |
| `say_delay` / `tail` | 旁白前留白（預設 0.35 秒）／旁白後留白（預設 0.6 秒） |
| `duration` | 指定場景長度；比旁白短會自動延長 |
| `transition` / `transition_seconds` | 進入本場景的轉場：`cut`／`fade`／`dip`（經過黑畫面）／`slide_left`／`slide_up`；預設 fade 0.6 秒 |
| `camera` | `{"zoom": [1.0, 1.06], "center": [[0.5,0.5],[0.6,0.4]], "ease": "inout"}`：整場慢慢推近＋平移（只影響背景、熊與黑板上的元件） |
| `bear` | 熊博士（見下）；不寫就不出場 |
| `elements` | 資訊圖表元件清單（見下） |
| `sfx` | `[{"t": 2.0, "file": "ding", "volume": 0.5}]`（assets/sfx 的檔名或路徑） |
| `bgm` | 從這個場景開始換配樂，直到下一個有寫 `bgm` 的場景：`{"mood": "epic", "name": "Crossing the Chasm"}`、`{"file": "assets/bgm/…mp3"}`、可加 `"volume": 0.8`（相對 `bgm_volume` 的倍率）；`false`＝這段開始不放配樂。換曲點在轉場中間，前後 1.2 秒交叉淡化；同一首連續不會重頭放 |
| `subtitles` | `false` 可關掉本場景字幕 |

### 熊博士 `bear`

```json
{"x": 0.2, "y": 0.86, "height": 0.78, "facing": "right",
 "enter": "slide_left", "enter_seconds": 0.7, "exit": "none",
 "poses": [{"t": 0, "pose": "wave", "brows": "raised"},
           {"t": 2.4, "pose": "point", "brows": "serious", "tilt": 3}]}
```

- `x` 是身體中線、`y` 是腳底位置、`height` 是整隻熊（含耳朵）佔畫面高度的比例。
- `facing: "left"` 整隻左右翻轉（站在右邊、往左指的時候用）。
- `pose`：`rest` 待機／`point` 教鞭指示（指向右上方）／`explain` 攤手解說／`think` 托下巴思考／`wave` 揮手（自動兩格交替）。
- `brows`：`neutral`／`raised`／`serious`；`eyes` 可強制 `half`；`tilt` 頭的傾斜角度（度）。
- 自動：呼吸起伏、隨機眨眼、說話時輕微點頭、換姿勢時小彈跳；**嘴型依旁白每格音量選閉／小開／大開**。
- `enter`／`exit`：`slide_left`／`slide_right`／`slide_up`／`fade`／`pop`／`none`。

**真實絨毛熊（plush）** 的位置意義不同，建議寫在 `bear.plush` 裡（只有 plush 模式會套用；`bear.cartoon` 同理）：

```json
"bear": {"x": 0.2, "y": 0.86, "height": 0.78, "poses": [...],
         "plush": {"x": 0.25, "y": 0.8, "height": 0.82,
                   "vertical": {"x": 0.5, "y": 0.86, "height": 0.48}}}
```

- `x`＝熊身體中線；`y`＝**桌面線**（書桌上緣）；`height`＝整張去背照片的高度佔畫面比例（桌面以上約佔 82%）。
- `desk`（預設 true）、`desk_width`（相對熊寬，預設 1.25）、`desk_shift`。
- 姿勢一樣用 `rest／point／explain／think／wave`：point＝右手舉起、手握細木教鞭指向右上；explain＝右手微抬；
  think＝歪頭；wave＝右手舉高擺動；v2 另有 `look`（側身看黑板）。v1 換姿勢有 0.45 秒過渡、v2 是照片交叉溶接。`brows`／`eyes` 在 plush 模式會被忽略；`tilt` 可強制頭的角度。
- 說話時：旁白音量 → 點頭（往前下 2–3 度）＋慢速歪頭＋身體微晃；不說話時只有呼吸與極小的擺動。
- 進場：`slide_left`／`slide_right`（熊從桌子後面滑進來，桌子不動）、`slide_up`（從桌後冒出）、`fade`；`pop` 會改成淡入。

### 元件 `elements`（共通欄位）

`type`、`start`／`end`（場景內秒數，end 可省略＝留到場景結束）、`box`（`[x, y, w, h]`，0–1 正規化；或 `"board"`＝背景的黑板／主內容區）、
`in`（`fade`／`up`／`left`／`right`／`pop`／`wipe`／`none`）、`out`（`fade`／`none`）、`style`（`light` 白卡／`dark` 深藍卡／`chalk` 粉筆字（黑板用）／`plain` 白字描邊）、
`layer`（`world` 跟著運鏡／`overlay` 固定在最上層；放黑板上的預設 world）、`sfx`＋`sfx_offset`＋`sfx_volume`。

| type | 專屬欄位 |
|---|---|
| `title` | `text`、`sub`、`size`（字高佔畫面短邊比例，預設 0.085）；底線會 wipe 出來 |
| `bullets` | `items`、`interval`（每行間隔秒）或 `at`（每行出現秒數）、`size`（預設 16:9 0.055、9:16 0.045，放不下自動縮）；內容少時自動拉開行距並垂直置中 |
| `linechart` | `data` `[[標籤, 數值], …]`、`title`、`flags`（標題前國旗，如 `["UK","DE"]`）、`unit`、`draw_seconds`、`draw_delay`、`decimals`、`y_min`／`y_max`、`x_ticks`（要顯示的索引）、`annotations` `[{"i": 7, "text": "1992/9/16", "pos": "above"}]`、`color`（預設：下跌紅、上漲綠） |
| `counter` | `value`、`from`、`decimals`、`prefix`、`suffix`（如 `"億美元"`）、`label`、`count_seconds`、`size`；數到底會彈一下 |
| `timeline` | `events` `[{"date": "1990/10", "text": "英國加入 ERM"}]`、`interval` 或 `at`、`orient`（`auto`／`vertical`／`horizontal`）、`size`／`date_size`（預設 16:9 0.05／0.055、9:16 0.045／0.05，放不下自動縮） |
| `cycle` | 循環圖（3–5 個節點）：`{"type": "cycle", "nodes": ["看法", "行動", "價格", "基本面"], "start": 1.0, "box": "board", "direction": "cw", "color": [255, 196, 64], "interval": 0.7, "spin_seconds": 3, "highlight_last": true, "center_text": "反身性"}`；節點依序彈出、弧形箭頭連起來、全部出現後亮點沿圈轉。`"down": true`＝紅色「反向螺旋」版（整圈微微下沉＋中央向下箭頭）。中央文字放不下時自動省略 |
| `flags` | `items` `[{"code": "UK", "label": "英鎊"}]`，國旗代碼：UK DE US JP FR EU CH（自己畫的簡化旗） |
| `quote` | `text`、`author`、`size` |
| `text` | `text`、`size`、`color`、`align`、`valign` |
| `tag` | 小標籤（例：「示意圖」）：`text`、`bg`、`opacity`、`anchor`（topleft／topright／bottomleft／bottomright） |
| `ticker` | 跑馬燈 `items`（含 ▼ 自動紅、▲ 自動綠）、`speed`；交易大廳的底座位置 16:9 是 `[0, 0.7, 1, 0.055]`、9:16 是 `[0, 0.745, 1, 0.055]` |
| `image` | `path`（PNG，等比放進 box） |

### 一份 JSON 出兩種比例

任何物件（場景、`bear`、元件、`camera`）都可以加 `"vertical": {…}`，算 9:16 時用裡面的欄位覆寫；
元件加 `"only": "16:9"` 或 `"only": "9:16"` 只在該比例出現。背景與 `"box": "board"` 會自動依比例排版
（9:16 的黑板在上半部、熊站下半部）。字幕固定在畫面最下方 15% 之內。

## 規則提醒

- 圖表數字、金額要有具名來源與日期（`.agents/rules/claude-sync.md`）；還沒有正式數據時一定加 `tag`「示意圖」。
- 配樂是 Kevin MacLeod（CC BY 4.0），上架說明要帶授權行。

## 擴充

### 真實絨毛熊 v2：照片設定
- `plush2.py` 的 `POSES`：每張照片的 `desk`（桌面線）、`top`（耳朵頂）、`cx`（中線）、`neck`（頭／身體分界）、`pivot`、`hand`（人手多邊形，整塊移除）、`cutback`／`fill`／`erase`／`erase_bg`、`glasses`（鏡片位置）。姿勢對照在 `POSE_OF`。
- 改完把 `VERSION` 換新字串，跑 `anim_bear.py sheet` 看 `plush_v2_sheet.png`。

### 真實絨毛熊 v1：去背與拆件
- `plush_cut.py`：參數只針對這張照片調過（窗台斜線、頭左側背光暗毛的範圍、`ERASE` 人工清掉的背景碎片）。換照片要重調；
  輸出 `assets/bear/plush/bear_full.png`（去背）、`hard_mask.png`。
- `plush.py`：`NECK`（頭／身體分界折線）、`ARM_R`／`ARM_L`（手臂多邊形）、各支點 `*_PIVOT` 都是 `bear_full.png` 的像素座標。
  右手原位置用附近身體的毛紋理補（`_fur_fill`），所以手舉起來不會破洞。新姿勢＝在 `POSE_ARM`（右手角度）與 `POSE_TILT`（頭角度）加一筆，
  `POSES` 加名字。改了任何座標就把 `VERSION` 換新字串（快取重建），再跑 `anim_bear.py sheet` 看設定表。
- 眼鏡在 `draw_glasses()`（近側鏡片圍住看得到的那隻眼睛，遠側鏡片因 3/4 側臉壓扁）；教鞭在 `draw_pointer()`。

### 卡通熊：加一個姿勢
1. `tools/anim/bear.py`：在 `POSES` 加名字（多格動作在 `POSE_FRAMES` 寫格數）。
2. 在 `BearArtist.arms()` 加一個分支：用 `self._sleeve(L, [肩, 肘, 腕])` 畫袖子、`self._paw(L, x, y, open_palm=…, angle=…)` 畫手掌
   （座標是 1400×1320 單位畫布，身體中線 x=700，肩膀在 (518, 672)／(882, 672)）。
3. 把 `VERSION` 改一個新字串（讓分件快取重建），跑 `anim_bear.py sheet --force` 看設定表。

表情同理：眼睛 `eyes()`、嘴 `mouth()`、眉毛 `brows()`，名字加進 `EYES`／`MOUTHS`／`BROWS`。

### 加一個背景
在 `tools/anim/backgrounds.py` 寫一個 `def 名字(W, H, seed=…) -> Image`（先在 `SS` 倍大小上畫，最後 `_down()` 縮回），
加進 `BACKGROUNDS`，並在 `layout()` 定義它的 `board`（主內容區，正規化座標）與 `floor`（地板線）。16:9 與 9:16 要各排一次版。

### 加一種元件
在 `tools/anim/elements.py` 繼承 `Element`，實作 `content(t) -> (RGBA 圖, 是否已靜止)`（t＝元件出現後的秒數；靜止後會自動快取），
有進場動畫以外的時間長度就覆寫 `anim_done_at()`，最後加進 `TYPES`。
