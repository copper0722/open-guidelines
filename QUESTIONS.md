# 臨床問題怎麼訂、條文怎麼歸

首頁以臨床問題為條目，每題底下並列各指引的條文。一題對多條，一條只歸一題。
English summary at the end.

## 資料放哪裡

| 檔案 | 內容 |
|---|---|
| `data/questions/<科別>.jsonl` | 一行一題：`id`、`zh`、`en`、`topic_zh`、`topic_en` |
| `data/links/<PMID>.json` | 這份指引的每一條歸到哪一題：`{"條文 id": "問題 id"}`，另記 `by`（誰歸的）、`checked_by`（誰檢查的）、`complete`（整份是否歸完） |
| `data/recs/<PMID>.json` | 條文原文。歸題時不改這裡 |

條文 id 由 PMID 和條文原文算出，原文改了 id 就跟著改，舊連結會被檢查程式擋下。

## 步驟（以一份指引為單位）

1. 印出條文：`python3 tools/questions.py sheet <PMID>`
2. 看已有的問題：`python3 tools/questions.py list <科別>`。相關科別也要看，例如糖尿病腎病變同時看 `nephrology` 和 `endocrine`。
3. 逐條決定：歸到已有的題、開新題，或標為非條文。
4. 寫 `data/links/<PMID>.json`。全部歸完才把 `complete` 設成 `true`。
5. 跑 `python3 tools/build.py --check` 和 `python3 -m unittest discover tests`，都通過再送出。
6. 另一個人或另一個模型檢查後，填 `checked_by`。不能是 `by` 本人。

## 問題怎麼訂

一題只問一個臨床決定，由「哪種病人」加「要決定什麼」組成。

| 規則 | 對 | 錯 |
|---|---|---|
| 問決定，不問主題 | 血液透析病人的血壓目標是多少？ | 透析高血壓的處理？ |
| 對象不同、答案可能不同，就分開 | 血液透析、腹膜透析各一題 | 透析病人的血壓目標是多少？ |
| 不把答案寫進問題 | eGFR 多少可以開始用 SGLT2 抑制劑？ | eGFR 20 以上該用 SGLT2 抑制劑嗎？ |
| 同一件事只有一題 | 換個說法的，併入已有的題 | 「目標值」和「控制在多少」各一題 |
| 自己擬題，不翻譯條文 | 磷結合劑選哪一類？ | 把某一條的中文翻譯加上問號 |

- 中文用台灣醫學用語，50 字以內，以「？」結尾。英文與中文同義，以 `?` 結尾。藥名用英文學名或通用縮寫。
- 兒童、懷孕、移植的答案通常不同，各自開題。條文沒有特別指明對象，歸到一般成人的題。
- 只有一份指引回答的題也可以開。先找過已有的題再開。
- `id` 用英文小寫加連字號，順序是對象、主題、決定，例如 `hd-bp-target`。上線後不改。
- `topic` 是首頁的分組，一組大約 5 到 20 題。先用已有的分組。

## 條文怎麼歸

- 歸到它**直接回答**的那一題。只是提到同一個藥或同一個病，不算。
- 一條同時回答兩題時，歸到條文主要在講的那一題；分不出主次，歸到先提到的對象。
- 指引之間互相矛盾，照樣歸在同一題，不刪、不調和、不排名。
- 「證據不足，無法建議」也是答案，要歸。
- 不是條文的，用下面三種標記，不會出現在問題底下，但仍搜得到。

| 標記 | 用在 |
|---|---|
| `x:background` | 背景說明、研究結果，或轉述別份指引的建議 |
| `x:fragment` | 缺了對象或上下文，單獨看不懂 |
| `x:method` | 講這份指引怎麼訂出來的 |

`x:fragment` 太多，表示摘錄有問題，請回報，不要硬歸。

## 怎樣算合格

1. 檢查程式與測試全過。
2. 整份指引每一條都有去處，沒有漏。
3. 檢查者抽 10%，至少 20 條，不足 20 條就全看。另外，新開的題全部要看。
4. 只要有一條會讓人看錯對象、劑量或方向（例如把「不建議」歸到讓人以為建議的題），整份退回。
5. 其他歸錯的比例超過 5%，也整份退回重做。沒超過就改掉錯的，記下幾條錯幾條。

## 範例

[`data/questions/nephrology.jsonl`](data/questions/nephrology.jsonl) 有 13 題。

**一份指引從頭做到尾**：[`data/links/43035656.json`](data/links/43035656.json)，英國腎臟學會心房顫動抗凝血指引，16 條全部歸完。

| 條文在講 | 歸到 | 為什麼 |
|---|---|---|
| 可以考慮用抗凝血劑 | `ckd-af-anticoag-start` | 回答「要不要用」 |
| 不用抗凝血劑也是選項 | `ckd-af-anticoag-start` | 方向相反，但回答同一題 |
| 第 4 期可選哪四種藥 | `ckd-af-anticoag-choice` | 回答「選哪一種」，另開一題 |
| 等候移植者用維生素 K 拮抗劑 | `ckd-af-anticoag-choice` | 對象較窄，但問的仍是選藥 |
| 劑量依 Cockcroft-Gault 計算 | `ckd-anticoag-dose-renal-function` | 靜脈栓塞指引有同樣建議，所以題目不限心房顫動 |
| INR 怎麼驗、控制品質怎麼看、不佳怎麼辦 | `ckd-warfarin-monitoring` | 三條是同一個決定的步驟，不拆 |

**一題看多份指引**：`hd-bp-target`。英國給收縮壓範圍，巴西給上限，韓國說證據不足，三份並列。巴西那份另有一條是轉述 KDOQI 2005 的目標，標 `x:background`，不算巴西的建議。同一份的腹膜透析目標歸到 `pd-bp-target`。

## English summary

The home page lists clinical questions; each question shows the recommendations that answer it, from every guideline we may quote. One question has many recommendations; a recommendation belongs to one question. A question is one decision for one population, does not hint at the answer, and is written by us, never translated from a recommendation. Link a recommendation only if it answers the question directly; conflicting advice and "insufficient evidence" stay side by side, without ranking. Set aside text that is background or a report of another guideline (`x:background`), unreadable alone (`x:fragment`) or about methods (`x:method`). Work one guideline at a time: `tools/questions.py sheet`, `list`, then write `data/links/<PMID>.json`. Someone other than the author checks 10% (at least 20) and all new questions; any link that could mislead on population, dose or direction, or more than 5% other errors, sends the whole guideline back.
