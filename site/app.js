"use strict";
const T = {
zh: {ctx:"本站補註：",name:"臨床指引公開目錄",nav_recs:"臨床問題",nav_list:"查指引",rh1:"臨床問題",rlead:"從問題出發，看各份指引怎麼說。同一題底下並列各指引的條文原文，附等級、出處與授權。",rph:"搜尋問題或條文，例如 血壓、SGLT2、haemodialysis",qn:(n,r)=>`${n} 題，連到 ${r} 條條文`,qnone:"還沒有這個主題的問題。",qm:(r,g)=>`${r} 條・${g} 份指引`,qcover:(d,n)=>`臨床問題陸續整理中，已歸類 ${d} 條，共 ${n} 條。還沒歸類的條文也搜得到，條文是英文，請用英文關鍵字。`,rsec:"條文搜尋結果",qnote:"問題由本站擬定，用來歸類，不代表指引原題。條文依年份排列，沒有排名也沒有綜合結論。各指引的對象、國家與年代不同，建議可能不一致，請看原文。",qnf:"沒有這一題。",qother:"同主題的問題",
 rn:(n,g)=>`${n} 條，來自 ${g} 份指引`,rnone:"沒有符合的條文。條文目前是英文，請用英文關鍵字；也可以到「查指引」找整份指引。",rcover:(n,g,t)=>`目前收錄 ${n} 條、${g} 份指引。另有 ${t} 份指引只有書目與連結。`,rtext:"條文原文",rnote:"條文由程式從原文摘出，逐字比對過，只省略文獻與註解編號；可能漏收，也可能少了上下文。用之前請看原文。",rgo:"到原文",nav_issuers:"發布單位",nav_about:"關於與參與",other:"English",
 h1:"查臨床指引",lead:"各國臨床指引的書目與官方連結，每週更新。免費，不作商業使用。",
 ph:"搜尋標題、期刊、DOI 或 PMID",search:"搜尋",spec:"科別",iss:"發布單位",yr:"年份",sort:"排序",all:"全部",s_new:"最近收錄",s_year:"發表年份",
 n:n=>`${n} 份`,loadingOlder:"正在載入較早的資料，數字還會增加",olderFail:"較早的資料沒有載入成功，目前只列近期。",retry:"重試",more:"再列 50 份",none:"沒有符合的指引。換個英文關鍵字，或清除篩選。",clear:"清除篩選",rss:"用 RSS 追蹤",
 retracted:"已撤回",erratum:"有勘誤",updated:"已有新版",free:"PMC 可免費閱讀",back:"回到清單",
 f_orig:"其他標題",f_iss:"發布單位",f_j:"期刊或出版者",f_y:"年份",f_s:"科別",f_added:"PubMed 收錄日",f_lang:"語言",f_lic:"這份文件的授權",f_reuse:"發布單位的一般規則",item:"這是單位的一般規則，不是這一份的授權。使用前請看原文件的標示。",notid:"未辨識",unspec:"未分類",
 shelf:"NCBI Bookshelf 免費全文",official:"官方網頁",doi:"出版社原文",pubmed:"PubMed",pmc:"PMC 免費全文",newer:"看新版",report:"回報這一筆有錯",
 notfound:"目錄裡沒有這一筆。",ititle:"發布單位與轉載規則",
 ilead:"多數指引免費可讀，但著作權屬於發布單位。這裡記錄我們查到的規則。沒查清楚的，只列書目與連結。",
 ft:{open:"註明出處即可轉載",translate:"多數可非商業轉載與翻譯，須附條件",verbatim:"非商業可原樣轉載，不可改作",marked:"只有標示授權的項目可轉載",link:"不可轉載，只放連結",unknown:"尚未查清，只放連結"},
 terms:"官方條款",checked:"查核日",site:"官方網站",cat:n=>`目錄內 ${n} 份`,
 fail:"資料載入失敗，請重新整理。",
 foot:(d,t)=>`最後核對 PubMed：${d}。共 ${t} 份。`,disc:"本站是目錄，不是醫療建議。診療請以發布單位的最新原文為準。",nlm:"書目資料來自美國國家醫學圖書館（NLM）的 PubMed，可能不是 NLM 最新、最正確的版本。NLM 未背書本站。",
 about:r=>`<h1>關於與參與</h1><p>這是一個公開、非商業的專案，想把各科臨床指引集中在一個查得到的地方。做法參考已停止服務的美國 National Guideline Clearinghouse。</p>
<h2>收什麼</h2><p>PubMed 標為臨床指引的文章，從 2015 年起，不分科別、國家與語言。沒登上期刊的指引由人工加入，目前還很少。發布單位由程式從標題與作者判斷，會有漏判。</p>
<h2>條文怎麼來</h2><p>只有文件本身標明創用 CC 授權的指引，才放條文原文。條文由程式從原文摘出，再由另一支程式和原文逐字比對，對不上的不放；只省略文獻與註解編號。程式會漏收，也可能收到說明文字，看到請回報。標示「禁止改作」的不翻譯也不改寫。其他指引只列書目與連結，不放摘要或圖表。</p>
<h2>臨床問題怎麼來</h2><p>問題由本站擬定，每條條文只歸到它直接回答的一題。<a href="${r}/blob/main/QUESTIONS.md">規則與範例</a>都公開，歡迎一起歸題。</p>
<h2>怎麼更新</h2><p>程式每週查一次 PubMed，回看 35 天。查詢失敗時不會改動資料，頁尾日期會停在上次成功的那天。</p>
<h2>一起做</h2><p>最需要的是三件事：補上沒登上期刊的指引、查清發布單位的轉載規則、挑出誤收的文章。不會寫程式也可以，填表就好。</p>
<div class="links"><a href="${r}/issues/new/choose">填表回報或新增</a><a href="${r}">GitHub 專案</a><a href="data/recommendations.jsonl" download>下載條文</a><a href="data/guidelines.jsonl" download>下載書目</a></div>`},
en: {ctx:"Added by this site: ",name:"Open Guidelines Catalogue",nav_recs:"Clinical questions",nav_list:"Find guidelines",rh1:"Clinical questions",rlead:"Start from a question and see what each guideline says, quoted as published, with grade, source and licence.",rph:"Search questions or recommendations, e.g. blood pressure, SGLT2",qn:(n,r)=>`${n} questions, ${r} recommendations`,qnone:"No question on this topic yet.",qm:(r,g)=>`${r} recommendations · ${g} guidelines`,qcover:(d,n)=>`Questions are being added: ${d} of ${n} recommendations sorted so far. The rest can still be found by search.`,rsec:"Recommendations found",qnote:"Questions are written by this site to group recommendations; they are not the guidelines' own. Items are listed by year, without ranking or synthesis. Populations, countries and dates differ, so guidelines may disagree. Check the source.",qnf:"This question does not exist.",qother:"More on this topic",
 rn:(n,g)=>`${n} recommendations from ${g} guidelines`,rnone:"No recommendations match. Try other keywords, or look for the whole guideline under Find guidelines.",rcover:(n,g,t)=>`Covers ${n} recommendations from ${g} guidelines. Another ${t} guidelines have citation and link only.`,rtext:"Recommendations, as published",rnote:"Quoted by a program and compared word for word with the source; only reference and footnote numbers are dropped. Some recommendations are missed and context can be lost, so check the source before use.",rgo:"Source",nav_issuers:"Issuers",nav_about:"About & contribute",other:"中文",
 h1:"Find a clinical guideline",lead:"Citations and official links for clinical guidelines worldwide, updated weekly. Free and non-commercial.",
 ph:"Search title, journal, DOI or PMID",search:"Search",spec:"Specialty",iss:"Issuer",yr:"Year",sort:"Sort by",all:"All",s_new:"Recently added",s_year:"Publication year",
 n:n=>`${n} guidelines`,loadingOlder:"Loading earlier records; the count will grow",olderFail:"Earlier records did not load. Showing recent ones only.",retry:"Retry",more:"Show 50 more",none:"No guidelines match. Try another keyword or clear the filters.",clear:"Clear filters",rss:"Follow by RSS",
 retracted:"Retracted",erratum:"Has erratum",updated:"Newer version exists",free:"Free in PMC",back:"Back to list",
 f_orig:"Other title",f_iss:"Issuer",f_j:"Journal or publisher",f_y:"Year",f_s:"Specialty",f_added:"Added to PubMed",f_lang:"Language",f_lic:"Licence of this document",f_reuse:"Issuer's general rule",item:"This is the issuer's general rule, not a licence for this document. Check the document itself before reuse.",notid:"Not identified",unspec:"Unclassified",
 shelf:"Free full text (NCBI Bookshelf)",official:"Official page",doi:"Publisher",pubmed:"PubMed",pmc:"Free full text (PMC)",newer:"See newer version",report:"Report an error in this entry",
 notfound:"This entry is not in the catalogue.",ititle:"Issuers and reuse rules",
 ilead:"Most guidelines are free to read, but the issuer keeps the copyright. These are the rules we found. Where a rule is unclear, we list the citation and link only.",
 ft:{open:"Reuse with attribution",translate:"Most titles: non-commercial sharing and translation, with conditions",verbatim:"Non-commercial sharing, unchanged only",marked:"Only items marked with a licence",link:"No reproduction; link only",unknown:"Not yet checked; link only"},
 terms:"Official terms",checked:"Checked",site:"Official site",cat:n=>`${n} in catalogue`,
 fail:"The data did not load. Please refresh.",
 foot:(d,t)=>`PubMed last checked: ${d}. ${t} guidelines.`,disc:"This is a catalogue, not medical advice. Rely on the issuer's current original text for care.",nlm:"Bibliographic data courtesy of PubMed, US National Library of Medicine (NLM). They may not reflect the most current or accurate data available from NLM. NLM does not endorse this site.",
 about:r=>`<h1>About & contribute</h1><p>A public, non-commercial project to make clinical guidelines from every specialty findable in one place, inspired by the discontinued US National Guideline Clearinghouse.</p>
<h2>What is included</h2><p>Articles PubMed tags as guidelines, from 2015 on, in any specialty, country or language. Guidelines not published in journals are added by hand; there are few so far. Issuers are detected from titles and authors by a program, which misses some.</p>
<h2>Where the recommendations come from</h2><p>We quote recommendations only from documents that carry a Creative Commons licence themselves. A program extracts them, and a second one compares each with the source word for word and leaves out any that differ; only reference and footnote numbers are dropped. Extraction misses some and may pick up explanatory text; please report what you see. NoDerivatives documents are never translated or reworded. For all other guidelines we list citation and link only, with no abstracts or figures.</p>
<h2>Where the questions come from</h2><p>We write the questions and place each recommendation under the one it answers directly. The <a href="${r}/blob/main/QUESTIONS.md">rules and a worked example</a> are public; help is welcome.</p>
<h2>Updates</h2><p>A program queries PubMed weekly and looks back 35 days. If a query fails, the data stay unchanged and the date in the footer stays at the last success.</p>
<h2>Contribute</h2><p>Most needed: guidelines not published in journals, issuers' reuse rules, and entries that are not guidelines. No coding required; there are forms.</p>
<div class="links"><a href="${r}/issues/new/choose">Report or add</a><a href="${r}">GitHub project</a><a href="data/recommendations.jsonl" download>Download recommendations</a><a href="data/guidelines.jsonl" download>Download citations</a></div>`}
};
const EN_SPEC = {nephrology:"Nephrology",cardiology:"Cardiovascular",endocrine:"Endocrine & metabolism",oncology:"Oncology",infection:"Infection",pulmonary:"Respiratory",gastro:"Gastroenterology & liver",neurology:"Neurology",psychiatry:"Psychiatry",rheumatology:"Rheumatology & musculoskeletal",hematology:"Haematology",obgyn:"Obstetrics & gynaecology",pediatrics:"Paediatrics",critical:"Emergency & critical care",surgery:"Surgery & anaesthesia",urology:"Urology",derm:"Dermatology",eye_ent:"Eye & ENT",imaging:"Imaging & laboratory",prevention:"Prevention & public health"};
// row columns
const ID=0,TI=1,TO=2,J=3,Y=4,AD=5,DOI=6,PMC=7,SP=8,IS=9,FL=10,LA=11,UP=12,URL_=13;
const $ = s => document.querySelector(s), main = $("#main");
const esc = s => String(s).replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
let C = { sources: [], rows: [] }, Q = { sorted: 0, questions: [] }, mode = "/", D, rows = [], olderState = "loading", shown = 50, listScroll = 0;
let lang = "zh"; try { lang = localStorage.getItem("lang") || (/^zh/i.test(navigator.language) ? "zh" : "en"); } catch {}
if (!T[lang]) lang = "zh";
const t = k => T[lang][k];
const num = n => n.toLocaleString("en-US");
const specName = n => lang === "zh" ? D.specialties[n][1] : EN_SPEC[D.specialties[n][0]];
const issName = i => lang === "zh" ? i.zh : i.en;
const state = { q: "", s: "", i: "", y: "", o: "" };

function parse() {
  const [path, qs] = (location.hash.slice(1) || "/").split("?");
  return { path, p: new URLSearchParams(qs || "") };
}
function listHash() {
  const p = new URLSearchParams();
  for (const k in state) if (state[k]) p.set(k, state[k]);
  return "#" + mode + (p.size ? "?" + p : "");
}
const sIndex = id => D.specialties.findIndex(s => s[0] === id);
const iIndex = id => D.issuers.findIndex(s => s.id === id);
function filtered() {
  const words = fold(state.q).split(/\s+/).filter(Boolean), s = sIndex(state.s), i = iIndex(state.i), y = +state.y;
  const r = rows.filter(r => (s < 0 || r[SP].includes(s)) && (i < 0 || r[IS].includes(i)) && (!y || r[Y] === y) && (!words.length || words.every(w => hay(r).includes(w))));
  return state.o === "year" ? r.sort((a, b) => b[Y] - a[Y] || (a[AD] < b[AD] ? 1 : -1)) : r;
}
function hay(r) {
  return r.h || (r.h = fold([r[TI], r[TO], r[J], r[DOI], r[ID], r[PMC], ...r[IS].map(n => D.issuers[n].zh + " " + D.issuers[n].en), ...r[SP].map(n => D.specialties[n][1])].join(" ")));
}
const flags = r => [["R", "retracted"], ["U", "updated"], ["E", "erratum"]].filter(f => r[FL].includes(f[0])).map(f => `<span class="flag">${t(f[1])}</span>`);
function item(r) {
  const m = [...flags(r), ...r[IS].map(n => esc(issName(D.issuers[n]))), r[J] && esc(r[J]) + " " + r[Y], ...r[SP].slice(0, 3).map(specName), r[PMC] && t("free"), /\/books\//.test(r[URL_]) && t("shelf")].filter(Boolean);
  return `<li><span class="date">${r[AD] || r[Y]}</span><div><a class="title" href="#/g/${encodeURIComponent(r[ID])}">${esc(r[TI])}</a><div class="meta">${m.join("、").replaceAll("、", lang === "zh" ? "・" : " · ")}</div></div></li>`;
}
// "SGLT-2" = "sglt2", "haemodialysis" = "hemodialysis", "< 30" = "<30"
const fold = s => s.toLowerCase().replace(/[-\u2010-\u2015]/g, "").replace(/[ao]e/g, "e").replace(/([<>≤≥=])\s+/g, "$1");
const loose = w => [...w].map(c => c === "e" ? "[ao]?e" : c.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + (/[<>≤≥=]/.test(c) ? "\\s*" : "")).join("[-\\u2010-\\u2015]?");
const hl = (s, words) => { // mark matches on the plain text, then escape every piece
  const re = words.length && new RegExp("(" + words.map(loose).join("|") + ")", "gi");
  return re ? s.split(re).map((x, i) => i % 2 ? `<mark>${esc(x)}</mark>` : esc(x)).join("") : esc(s);
};
function recItem(c, words, inDetail, note) {
  const [g, lic, url, src] = C.sources[c[0]];
  return `<li class="rec"><div><p class="rtext">${hl(c[1], words)}</p>${c[2] ? `<p class="grade">${esc(c[2])}</p>` : ""}${note ? `<p class="ctx">${t("ctx")}${esc(note[lang === "zh" ? 0 : 1])}</p>` : ""}${inDetail ? "" :
    `<div class="meta"><a href="#/g/${g[ID]}">${esc(g[TI])}</a><br>${[...g[IS].map(n => esc(issName(D.issuers[n]))), esc(g[J]) + " " + g[Y]].join(lang === "zh" ? "・" : " · ")}　<a href="${esc(src)}" rel="noopener">${t("rgo")}</a>　<a href="${esc(url)}" rel="noopener license">${esc(lic)}</a></div>`}</div></li>`;
}
const zhq = q => lang === "zh" ? [q[1], q[3]] : [q[2], q[4]];
const guides = q => new Set(q[6].map(n => C.rows[n][0])).size;
const qItem = (q, words) => `<li class="q"><a class="title" href="#/q/${q[0]}">${hl(zhq(q)[0], words)}</a><div class="meta">${t("qm")(q[6].length, guides(q))}</div></li>`;
function qResults(words, s, src) {
  const hit = Q.questions.filter(q => (s < 0 || q[5] === s) && q[6].some(n => src[C.rows[n][0]]) &&
    words.every(w => (q[7] || (q[7] = fold(q.slice(1, 5).join(" ")))).includes(w)));
  const by = new Map();
  hit.forEach(q => { const k = zhq(q)[1]; by.has(k) ? by.get(k).push(q) : by.set(k, [q]); });
  return (hit.length ? `<div class="count"><strong role="status">${t("qn")(num(hit.length), num(hit.reduce((a, q) => a + q[6].length, 0)))}</strong></div>` : `<p>${t("qnone")}</p>`) +
    [...by].map(([k, v]) => `<section class="topic"><h2>${esc(k)}</h2><ul class="list">${v.map(q => qItem(q, words)).join("")}</ul></section>`).join("") +
    `<p class="muted">${t("qcover")(num(Q.sorted), num(C.rows.length))}</p>`;
}
function question(id) {
  const q = Q.questions.find(q => q[0] === id);
  if (!q) { main.innerHTML = `<p>${t("qnf")}</p><p><a href="#/">${t("back")}</a></p>`; return; }
  const by = new Map();
  q[6].forEach(n => { const c = [...C.rows[n], n]; by.has(c[0]) ? by.get(c[0]).push(c) : by.set(c[0], [c]); });
  const more = Q.questions.filter(o => o !== q && o[3] === q[3]);
  main.innerHTML = `<p><a href="${listHash()}">${t("back")}</a></p><h1>${esc(zhq(q)[0])}</h1><p class="muted">${lang === "zh" ? `<span lang="en">${esc(q[2])}</span><br>` : ""}${t("qm")(q[6].length, by.size)}</p>` +
    [...by].map(([n, cs]) => { const [g, lic, url, src] = C.sources[n];
      return `<section class="guide"><h2><a href="#/g/${g[ID]}">${esc(g[TI])}</a></h2><p class="meta">${[...g[IS].map(i => esc(issName(D.issuers[i]))), esc(g[J]) + " " + g[Y]].join(lang === "zh" ? "・" : " · ")}　<a href="${esc(src)}" rel="noopener">${t("rgo")}</a>　<a href="${esc(url)}" rel="noopener license">${esc(lic)}</a></p>${flags(g).length ? `<p>${flags(g).join(" ")}</p>` : ""}<ul class="list">${cs.map(c => recItem(c, [], true, (Q.context || {})[c[3]])).join("")}</ul></section>`; }).join("") +
    `<p class="muted">${t("qnote")} ${t("rnote")}</p><p><a href="${D.repo}/issues/new?template=2-correction.yml&title=${encodeURIComponent("[" + q[0] + "] ")}">${t("report")}</a></p>` +
    (more.length ? `<h2>${t("qother")}</h2><ul class="list">${more.map(o => qItem(o, [])).join("")}</ul>` : "");
}
function recResults() {
  const words = fold(state.q).split(/\s+/).filter(Boolean), s = sIndex(state.s), i = iIndex(state.i), y = +state.y;
  const src = C.sources.map(([g]) => (s < 0 || g[SP].includes(s)) && (i < 0 || g[IS].includes(i)) && (!y || g[Y] === y));
  const asked = qResults(words, s, src);
  if (!words.length && s < 0 && i < 0 && !y) { $("#results").innerHTML = asked; return; }
  const low = C.low || (C.low = C.rows.map(c => fold(c[1] + " " + c[2])));
  const hit = []; // words found in the recommendation itself rank before words found only in the guideline's title or issuer
  C.rows.forEach((c, n) => {
    if (!src[c[0]]) return;
    const own = words.filter(w => low[n].includes(w)).length;
    if (own === words.length || words.every(w => low[n].includes(w) || hay(C.sources[c[0]][0]).includes(w))) hit.push([own, c]);
  });
  hit.sort((a, b) => b[0] - a[0]);
  $("#results").innerHTML = asked + `<h2>${t("rsec")}</h2><div class="count"><strong role="status">${t("rn")(num(hit.length), num(new Set(hit.map(h => h[1][0])).size))}</strong></div>` +
    (hit.length ? `<ol class="list">${hit.slice(0, shown).map(h => recItem(h[1], words)).join("")}</ol>` : `<p class="more">${t("rnone")}</p>`) + pager(hit.length) +
    `<p class="muted">${t("rcover")(num(C.rows.length), num(C.sources.length), num(D.total - C.sources.length))} ${t("rnote")}</p>`;
  buttons();
}
const pager = n => `<p class="more">${n > shown ? `<button id="more" type="button">${t("more")}</button> ` : ""}${Object.values(state).some(Boolean) ? `<button id="clear" type="button">${t("clear")}</button>` : ""}</p>`;
function buttons() {
  $("#more") && ($("#more").onclick = () => { const n = shown; shown += 50; results(); document.querySelectorAll(".list > li")[n]?.querySelector("a")?.focus({ preventScroll: true }); });
  $("#clear") && ($("#clear").onclick = () => { for (const k in state) state[k] = ""; shown = 50; history.replaceState(null, "", "#" + mode); render(); });
}
function results() {
  if (mode === "/") return recResults();
  const r = filtered();
  const note = olderState === "loading" ? t("loadingOlder") : olderState === "failed" ? `${t("olderFail")} <button id="retry" type="button">${t("retry")}</button>` : "";
  const rss = state.s ? `feeds/${state.s}.xml` : "feed.xml";
  $("#results").innerHTML = `<div class="count"><strong role="status">${t("n")(num(r.length))}</strong><span class="muted">${note}</span><a href="${rss}">${t("rss")}</a></div>` +
    (r.length ? `<ol class="list">${r.slice(0, shown).map(item).join("")}</ol>` : `<p class="more">${t("none")}</p>`) +
    pager(r.length);
  buttons();
  $("#retry") && ($("#retry").onclick = loadOlder);
}
function list(p) {
  for (const k in state) state[k] = p.get(k) || "";
  const opt = (v, l, c) => `<option value="${esc(v)}"${v === c ? " selected" : ""}>${esc(l)}</option>`;
  const years = []; for (let y = D.years[1]; y >= D.years[0]; y--) years.push(String(y));
  const iss = D.issuers.filter(i => i.count).sort((a, b) => (b.region === "TW") - (a.region === "TW") || issName(a).localeCompare(issName(b), lang === "zh" ? "zh-Hant-TW" : "en"));
  const R = mode === "/", used = new Set(C.sources.flatMap(x => x[0][IS]));
  main.innerHTML = `<h1>${t(R ? "rh1" : "h1")}</h1><p class="muted">${t(R ? "rlead" : "lead")}</p>
<input class="search" id="q" type="search" aria-label="${t("search")}" placeholder="${t(R ? "rph" : "ph")}" value="${esc(state.q)}">
<div class="filters">
<label>${t("spec")}<select id="s">${opt("", t("all"), state.s)}${D.specialties.map((s, n) => opt(s[0], specName(n), state.s)).join("")}</select></label>
<label>${t("iss")}<select id="i">${opt("", t("all"), state.i)}${iss.filter(i => !R || used.has(D.issuers.indexOf(i))).map(i => opt(i.id, R ? issName(i) : `${issName(i)} (${i.count})`, state.i)).join("")}</select></label>
<label>${t("yr")}<select id="y">${opt("", t("all"), state.y)}${years.map(y => opt(y, y, state.y)).join("")}</select></label>
${R ? "" : `<label>${t("sort")}<select id="o">${opt("", t("s_new"), state.o)}${opt("year", t("s_year"), state.o)}</select></label>`}
</div><div id="results"></div>`;
  let timer;
  for (const k in state) {
    if (!$("#" + k)) continue;
    const go = () => { state[k] = $("#" + k).value.trim(); shown = 50; history.replaceState(null, "", listHash()); results(); };
    $("#" + k).addEventListener(k === "q" ? "input" : "change", () => { clearTimeout(timer); k === "q" ? timer = setTimeout(go, 150) : go(); });
  }
  results();
}
function detail(id) {
  const c = C.sources.findIndex(x => x[0][ID] === id), r = rows.find(r => r[ID] === id) || C.sources[c]?.[0];
  if (!r) { main.innerHTML = olderState === "loading" ? `<p class="muted">${t("loadingOlder")}</p>` : `<p>${t("notfound")}</p><p><a href="${listHash()}">${t("back")}</a></p>`; return; }
  const links = [];
  if (r[URL_]) links.push([r[URL_], t(/\/books\//.test(r[URL_]) ? "shelf" : "official")]);
  if (r[DOI]) links.push(["https://doi.org/" + encodeURI(r[DOI]).replace(/[?#]/g, encodeURIComponent), t("doi")]);
  if (r[PMC]) links.push([`https://pmc.ncbi.nlm.nih.gov/articles/${r[PMC]}/`, t("pmc")]);
  if (/^\d+$/.test(r[ID])) links.push([`https://pubmed.ncbi.nlm.nih.gov/${r[ID]}/`, t("pubmed")]);
  if (/^\d+$/.test(r[UP])) links.push([`https://pubmed.ncbi.nlm.nih.gov/${r[UP]}/`, t("newer")]);
  const iss = r[IS].map(n => D.issuers[n]), row = (k, v) => v ? `<dt>${t(k)}</dt><dd>${v}</dd>` : "";
  main.innerHTML = `<p><a href="${listHash()}">${t("back")}</a></p><h1>${esc(r[TI])}</h1>${flags(r).length ? `<p>${flags(r).join(" ")}</p>` : ""}
<div class="links">${links.map(l => `<a href="${esc(l[0])}" rel="noopener">${l[1]}</a>`).join("")}</div>
<dl>${row("f_orig", esc(r[TO]))}${row("f_iss", iss.map(i => `<a href="#/guidelines?i=${i.id}">${esc(issName(i))}</a>`).join("<br>") || t("notid"))}${row("f_j", esc(r[J]))}${row("f_y", r[Y])}${row("f_s", r[SP].map(specName).join(lang === "zh" ? "、" : ", ") || t("unspec"))}${row("f_added", r[AD])}${row("f_lang", esc(r[LA]))}${c >= 0 ? row("f_lic", `<a href="${esc(C.sources[c][2])}" rel="noopener license">${esc(C.sources[c][1])}</a>`) : row("f_reuse", iss.map(i => (iss.length > 1 ? esc(issName(i)) + (lang === "zh" ? "：" : ": ") : "") + t("ft")[i.full_text] + (i.terms ? ` (<a href="${esc(i.terms)}" rel="noopener">${t("terms")}</a>)` : "")).join("<br>") + (iss.length ? `<br><span class="muted">${t("item")}</span>` : t("ft").unknown))}</dl>
<p><a href="${D.repo}/issues/new?template=2-correction.yml&title=${encodeURIComponent("[" + r[ID] + "] ")}">${t("report")}</a></p>` + (c < 0 ? "" : `<h2>${t("rtext")}</h2><p class="muted">${t("rnote")} <a href="${esc(C.sources[c][2])}" rel="noopener license">${esc(C.sources[c][1])}</a></p><ol class="list">${C.rows.filter(x => x[0] === c).map(x => recItem(x, [], true)).join("")}</ol>`);
}
function issuers() {
  const rank = i => ({ TW: 0, INTL: 1 })[i.region] ?? 2, sorted = [...D.issuers].sort((a, b) => rank(a) - rank(b) || (a.full_text === "unknown") - (b.full_text === "unknown"));
  main.innerHTML = `<h1>${t("ititle")}</h1><p>${t("ilead")}</p>` + sorted.map(i => `<section class="issuer"><h3>${esc(issName(i))}</h3>
<p class="${["open", "translate", "verbatim"].includes(i.full_text) ? "yes" : ""}">${t("ft")[i.full_text]}</p>${i.note_zh ? `<p class="muted">${esc(lang === "zh" ? i.note_zh : i.note_en)}</p>` : ""}
<p>${[i.url && `<a href="${esc(i.url)}" rel="noopener">${t("site")}</a>`, i.terms && `<a href="${esc(i.terms)}" rel="noopener">${t("terms")}</a>`, i.count && `<a href="#/guidelines?i=${i.id}">${t("cat")(num(i.count))}</a>`, i.checked && `<span class="muted">${t("checked")} ${i.checked}</span>`].filter(Boolean).join("　")}</p></section>`).join("");
}
function render() {
  const { path, p } = parse();
  document.documentElement.lang = lang === "zh" ? "zh-Hant-TW" : "en";
  document.querySelectorAll("[data-i]").forEach(e => e.textContent = t(e.dataset.i));
  const b = $("#lang"); b.textContent = t("other"); b.lang = lang === "zh" ? "en" : "zh-Hant-TW";
  if (path === "/" || path === "/guidelines") mode = path;
  const cur = path === "/issuers" ? "issuers" : path === "/about" ? "about" : path === "/" || path.startsWith("/q/") ? "recs" : "list";
  document.querySelectorAll("[data-nav]").forEach(a => a.dataset.nav === cur ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  if (path.startsWith("/g/")) detail(decodeURIComponent(path.slice(3)));
  else if (path.startsWith("/q/")) question(path.slice(3));
  else if (path === "/issuers") issuers();
  else if (path === "/about") main.innerHTML = T[lang].about(D.repo);
  else list(p);
  const h = main.querySelector("h1"); document.title = (path === "/" || !h ? "" : h.textContent + " | ") + t("name");
  $("#foot").innerHTML = `<p>${t("foot")(D.status.last_success.slice(0, 10), num(D.total))}</p><p>${t("disc")}</p><p>${t("nlm")}</p>`;
}
async function loadOlder() {
  olderState = "loading";
  if ($("#results")) results();
  try {
    const r = await fetch("data/older.json"); if (!r.ok) throw 0;
    rows = D.rows.concat(await r.json()); olderState = "done";
  } catch { olderState = "failed"; }
  const { path } = parse();
  if (path.startsWith("/g/")) detail(decodeURIComponent(path.slice(3))); else if ($("#results")) results();
}
$("#lang").onclick = () => { lang = lang === "zh" ? "en" : "zh"; try { localStorage.setItem("lang", lang); } catch {} if (D) render(); };
let wasList = true;
addEventListener("hashchange", () => {
  if (location.hash === "#main") { main.focus(); return; }
  if (!D) return;
  const isList = !/^#\/([gq]\/|issuers|about)/.test(location.hash);
  if (wasList && !isList) listScroll = lastY;
  render(); scrollTo(0, isList ? listScroll : 0); if (!isList) main.focus({ preventScroll: true });
  wasList = isList;
});
let lastY = 0; addEventListener("click", () => lastY = scrollY, true);
Promise.all(["data/recent.json", "data/recs.json", "data/questions.json"].map(u => fetch(u).then(r => { if (!r.ok) throw 0; return r.json(); }))).then(([d, c, q]) => { D = d; C = c; Q = q; rows = d.rows; wasList = !/^#\/([gq]\/|issuers|about)/.test(location.hash); render(); loadOlder(); })
  .catch(() => { main.innerHTML = `<p>${t("fail")}</p>`; });
