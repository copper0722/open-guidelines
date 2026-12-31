# 臨床指引公開目錄 Open Guidelines Catalogue

免費、非商業的臨床指引目錄。可以跨指引直接搜尋逐條建議，也查得到書目、官方連結與轉載規則。

A free, non-commercial catalogue of clinical practice guidelines: citations, official links and each issuer's reuse rules. [English below](#english)

**網站：** <https://copper0722.github.io/open-guidelines/>

## 收什麼

- PubMed 標為臨床指引的文章，2015 年起，不分科別、國家與語言。每週自動更新。
- PubMed 沒標記的共識與指引，寫在 `data/include.txt`。目前以台灣為主。
- 沒登上期刊、只在官方網站的指引，寫在 `data/manual.jsonl`。

首頁以臨床問題為條目，每題並列各指引的條文，規則與範例在 [QUESTIONS.md](QUESTIONS.md)。條文原文在 `data/recs/`，一份指引一個檔。只收文件本身標明創用 CC 授權的，由 `tools/recs.py` 從原文摘出，`tools/verify.py` 逐字比對，對不上的不放；標示「禁止改作」的不翻譯也不改寫。其他指引只有書目與連結，不放摘要或圖表。查到的單位規則在 `data/issuers.json`。

## 已知限制

- PubMed 的標記有漏有誤。看到不是指引的，請回報。
- 發布單位由程式從標題與作者判斷，會漏判。
- 只在官方網站發表的指引，目前收得很少，這是最需要幫忙的地方。
- 授權規則是我們讀官方頁面的整理，不是法律意見。

本站不是醫療建議。診療請以發布單位的最新原文為準。

## 一起做

不會寫程式也可以：[填表](https://github.com/copper0722/open-guidelines/issues/new/choose)。想直接改資料，看 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 自己跑

只需要 Python 3.10 以上，不必安裝套件。

```sh
python3 tools/update.py --days 35         # 查 PubMed 最近 35 天
python3 tools/build.py                    # 檢查資料並產生 dist/
python3 -m http.server -d dist 8000       # 在 http://localhost:8000 看
```

完整資料可直接下載：網站的 `data/guidelines.jsonl`，一行一份。

## 授權

程式採 [MIT](LICENSE)。本專案自己整理的資料與文字採 [CC BY-NC 4.0](DATA_LICENSE.md)。指引本身的權利屬於各發布單位。

書目資料來自美國國家醫學圖書館（NLM）的 PubMed，不在上述授權範圍內，可能不是 NLM 最新、最正確的版本。NLM 未背書本專案。Bibliographic data courtesy of PubMed, US National Library of Medicine; it may not reflect the most current or accurate data available from NLM, and NLM does not endorse this project.

## English

Articles PubMed tags as guidelines since 2015, in any specialty, country or language, refreshed weekly, plus hand-added guidelines that never reached a journal. Recommendations are quoted word for word in `data/recs/`, only from documents that carry a Creative Commons licence themselves, extracted by `tools/recs.py` and compared with the source by `tools/verify.py`. Everything else is citation and link only. Most guidelines are free to read, but the issuer keeps the copyright; the rules we found are in `data/issuers.json`.

Most wanted: guidelines published only on issuer websites, and issuers' reuse terms. No coding needed, [use a form](https://github.com/copper0722/open-guidelines/issues/new/choose). This is not medical advice.
