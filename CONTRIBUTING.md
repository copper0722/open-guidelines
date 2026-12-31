# 參與方式 Contributing

中文或英文都可以。Chinese or English, both are fine.

## 填表就好

到 [Issues](https://github.com/copper0722/open-guidelines/issues/new/choose) 選一種：新增指引、更正資料、補授權規則。

## 直接改資料

| 想做的事 | 改哪個檔 |
|---|---|
| 加一份 PubMed 有、但沒標成指引的文章 | `data/include.txt`，一行一個 PMID |
| 移除不是指引的文章 | `data/exclude.txt`，PMID 後面用 `#` 寫原因 |
| 加一份只在官方網站的指引 | `data/manual.jsonl` |
| 補發布單位、官方網址或轉載規則 | `data/issuers.json` |
| 訂臨床問題、把條文歸到問題 | `data/questions/`、`data/links/`，先看 [QUESTIONS.md](QUESTIONS.md) |

`data/pubmed/` 由程式產生，請不要手改。

`manual.jsonl` 一行一份：

```json
{"id": "issuer-topic-2026", "title": "原文標題", "title_en": "English title", "issuers": ["who"], "year": 2026, "url": "https://官方頁面", "specialties": ["nephrology"], "checked": "2026-12-30"}
```

`issuers.json` 的 `full_text`：

| 值 | 意思 |
|---|---|
| `open` | 註明出處即可轉載 |
| `translate` | 非商業可轉載與翻譯 |
| `verbatim` | 非商業可原樣轉載，不可改作 |
| `marked` | 只有標示授權的項目可轉載 |
| `link` | 不可轉載，只放連結 |
| `unknown` | 還沒查清，只放連結 |

除了 `link` 與 `unknown`，都要附官方條款網址 `terms` 和查核日 `checked`。

送出前先跑：

```sh
python3 tools/build.py --check
python3 -m unittest discover tests
```

## 不收

- 沒有創用 CC 授權的指引條文，以及任何摘要、圖表或 PDF。有授權的條文放 `data/recs/<PMID>.json`，照原文一字不改。
- 需要登入才看得到的內容，或繞過登入的連結。
- 任何病人資料。

送出就表示你同意貢獻依本專案授權公開。By contributing you agree to release your work under this project's licences.
