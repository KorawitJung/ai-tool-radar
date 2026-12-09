"use strict";

const TEXT = {
  th: {
    headline: "เครื่องมือ AI ที่คนพูดถึงมากที่สุดสัปดาห์นี้",
    lede: "จัดอันดับใหม่ทุกวันจากจำนวนข่าว AI และยอดคนเข้าไปหาข้อมูลเครื่องมือนั้นบน Wikipedia พร้อมรีวิวสั้นๆ สำหรับมือใหม่",
    stamp: (d) => `อัปเดต ${d.updated} · ข่าวถึง ${d.news} · ยอดเข้าชมถึง ${d.views}`,
    boardTitle: "อันดับทั้งหมด",
    all: "ทั้งหมด",
    cat: { chat: "แชตบอต", image: "ภาพ", video: "วิดีโอ", audio: "เสียง", code: "เขียนโค้ด", work: "ทำงาน" },
    colRank: "อันดับ", colTool: "เครื่องมือ", colScore: "คะแนน", colNews: "ข่าว 7 วัน", colViews: "ยอดเข้าชม 7 วัน", colTrend: "28 วันล่าสุด",
    newsLabel: "ข่าว", viewsLabel: "เข้าชม",
    noWiki: "ยังไม่มีหน้า Wikipedia ของตัวเอง คะแนนจึงมาจากข่าวอย่างเดียว", noWikiShort: "ไม่มีหน้า Wiki",
    place: (n) => `อันดับ ${n}`,
    why: (t) => `${t.mentions_7d} ข่าวใน 7 วัน · ยอดเข้าชม ${pct(t.views_7d, t.views_prev_7d)}`,
    thTrend: "ติดเทรนด์ค้นหาไทย",
    review: "รีวิวสั้น", reviewPending: "รีวิวกำลังรอทีมงานตรวจ",
    latest: "ข่าวล่าสุด", noNews: "ไม่มีข่าวในช่วงนี้",
    visit: "เว็บไซต์", tryIt: "ลองใช้", aff: "ลิงก์พันธมิตร",
    legendViews: "ยอดเข้าชม Wikipedia", legendNews: "จำนวนข่าว",
    loading: "กำลังโหลด…", failed: "โหลดข้อมูลไม่สำเร็จ ลองรีเฟรชอีกครั้ง", none: "ไม่มีเครื่องมือในหมวดนี้",
    methodTitle: "คะแนนมาจากไหน",
    m1Title: "ข่าว (50%)", m1: "นับพาดหัวข่าว AI ที่เอ่ยชื่อเครื่องมือใน 7 วันล่าสุด จากคลังข่าว AI Daily ซึ่งเก็บข่าวจากสำนักข่าวไทยและต่างประเทศราว 12 แหล่งทุกวัน ข่าวที่หลายสำนักลงตรงกันนับน้ำหนักมากขึ้น",
    m2Title: "ความสนใจ (50%)", m2: "ยอดคนเปิดอ่านหน้า Wikipedia ของเครื่องมือนั้นทั้งภาษาอังกฤษและไทยใน 7 วัน ใช้แทนความสนใจในการค้นหา เพราะเป็นข้อมูลเปิดที่ตรวจสอบได้",
    m3Title: "สเกลแบบ log", m3: "ทั้งสองส่วนเทียบกับเครื่องมือที่สูงสุดแบบ log เพื่อให้ตัวใหญ่อย่าง ChatGPT ไม่กลบตัวอื่นจนหมด ลูกศรบอกว่าอันดับขยับเท่าไรจาก 7 วันก่อนหน้า",
    disclosure: "บางปุ่ม \"ลองใช้\" เป็นลิงก์พันธมิตร (affiliate) ถ้าคุณสมัครผ่านลิงก์นั้น เว็บนี้อาจได้ค่าตอบแทนโดยคุณไม่ต้องจ่ายเพิ่ม และไม่มีผลต่ออันดับ อันดับคำนวณจากข้อมูลเท่านั้น",
    reviewNote: "รีวิวเขียนด้วยความช่วยเหลือของ AI และผ่านการตรวจโดยคนก่อนเผยแพร่ทุกครั้ง ราคาและฟีเจอร์เปลี่ยนบ่อย ควรเช็กที่เว็บไซต์ของเครื่องมือก่อนสมัคร",
    sources: "ข้อมูล: คลังข่าว AI Daily · Wikimedia Pageviews · Google Trends ประเทศไทย",
  },
  en: {
    headline: "The AI tools people are talking about this week",
    lede: "Re-ranked every day from AI news headlines and how many people look each tool up on Wikipedia, with short reviews for beginners.",
    stamp: (d) => `Updated ${d.updated} · news to ${d.news} · views to ${d.views}`,
    boardTitle: "Full ranking",
    all: "All",
    cat: { chat: "Chatbots", image: "Images", video: "Video", audio: "Audio", code: "Coding", work: "Work" },
    colRank: "Rank", colTool: "Tool", colScore: "Score", colNews: "News 7d", colViews: "Views 7d", colTrend: "Last 28 days",
    newsLabel: "News", viewsLabel: "Views",
    noWiki: "No Wikipedia article of its own yet, so the score comes from news only", noWikiShort: "no wiki page",
    place: (n) => `No. ${n}`,
    why: (t) => `${t.mentions_7d} headlines in 7 days · views ${pct(t.views_7d, t.views_prev_7d)}`,
    thTrend: "Trending in Thai search",
    review: "Quick review", reviewPending: "Review awaiting editor check",
    latest: "Latest headlines", noNews: "No headlines in this period",
    visit: "Website", tryIt: "Try it", aff: "partner link",
    legendViews: "Wikipedia views", legendNews: "Headlines",
    loading: "Loading…", failed: "Couldn't load the data. Please refresh.", none: "No tools in this category",
    methodTitle: "Where the score comes from",
    m1Title: "News (50%)", m1: "Headlines naming the tool in the last 7 days, from the AI Daily archive, which saves about 12 Thai and international outlets every day. Stories carried by several outlets count more.",
    m2Title: "Interest (50%)", m2: "Human views of the tool's English and Thai Wikipedia pages over 7 days, standing in for search interest because it is open and checkable.",
    m3Title: "Log scale", m3: "Both parts are compared with the top tool on a log scale, so a giant like ChatGPT doesn't flatten everyone else. Arrows show the move from the previous 7 days.",
    disclosure: "Some \"Try it\" buttons are affiliate links. If you sign up through one, this site may earn a commission at no extra cost to you. It never affects the ranking, which comes only from the data.",
    reviewNote: "Reviews are written with AI help and checked by a person before they go live. Prices and features change often, so check the tool's own site before you subscribe.",
    sources: "Data: AI Daily news archive · Wikimedia Pageviews · Google Trends Thailand",
  },
};

let lang = localStorage.getItem("radar-lang") || (navigator.language.startsWith("th") ? "th" : "en");
let filter = "all";
let data = null;
const openIds = new Set();

function pct(now, before) {
  if (!before) return now ? (lang === "th" ? "ใหม่" : "new") : "0%";
  const p = Math.round(((now - before) / before) * 100);
  return `${p > 0 ? "+" : ""}${p}%`;
}

function fmt(n) {
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)}M`;
  if (n >= 1e4) return `${Math.round(n / 1e3)}k`;
  if (n >= 1e3) return `${(n / 1e3).toFixed(1)}k`;
  return String(n);
}

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v);
  }
  for (const kid of kids.flat()) if (kid != null) el.append(kid);
  return el;
}

const SVG = "http://www.w3.org/2000/svg";
function svg(tag, attrs = {}) {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  return el;
}

function spark(tool, height) {
  const W = 100, H = height, views = tool.views_daily, news = tool.mentions_daily;
  const root = svg("svg", { class: "spark", viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: "none", role: "img",
    "aria-label": `${TEXT[lang].legendViews} / ${TEXT[lang].legendNews}` });
  const vMax = Math.max(...views, 1), nMax = Math.max(...news, 1), step = W / (views.length - 1);
  const top = 2, base = H * 0.72;
  const pts = views.map((v, i) => [i * step, base - (v / vMax) * (base - top)]);
  const line = pts.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(2)},${y.toFixed(2)}`).join("");
  if (tool.wiki_en) {
    root.append(svg("path", { class: "va", d: `${line}L${W},${base}L0,${base}Z` }));
    root.append(svg("path", { class: "v", d: line }));
  }
  const bw = W / news.length;
  news.forEach((n, i) => {
    if (!n) return;
    const bh = Math.max((n / nMax) * (H - base - 1), 1.5);
    root.append(svg("rect", { class: "n", x: (i * bw + bw * 0.15).toFixed(2), y: (H - bh).toFixed(2), width: (bw * 0.7).toFixed(2), height: bh.toFixed(2) }));
  });
  return root;
}

function delta(change) {
  if (change > 0) return h("span", { class: "delta up", title: "rank up" }, `▲${change}`);
  if (change < 0) return h("span", { class: "delta down", title: "rank down" }, `▼${-change}`);
  return h("span", { class: "delta flat" }, "–");
}

function toolButtons(tool) {
  const t = TEXT[lang];
  const out = [];
  if (tool.affiliate_url) {
    out.push(h("a", { class: "btn primary", href: tool.affiliate_url, target: "_blank", rel: "sponsored nofollow noopener" },
      t.tryIt, h("span", { class: "aff" }, `(${t.aff})`)));
  }
  out.push(h("a", { class: tool.affiliate_url ? "btn" : "btn primary", href: tool.website, target: "_blank", rel: "noopener" }, `${t.visit} ↗`));
  return h("div", { class: "actions" }, out);
}

function renderLeaders(tools) {
  const t = TEXT[lang];
  const box = document.getElementById("leaders");
  box.replaceChildren(...tools.slice(0, 3).map((tool) =>
    h("button", { class: "leader", type: "button", onclick: () => focusRow(tool.id) },
      h("div", { class: "place" }, t.place(tool.rank)),
      h("div", { class: "name" }, tool.name),
      h("div", { class: "maker" }, `${tool.maker} · ${t.cat[tool.category]}`),
      h("div", { class: "big" }, String(tool.score), h("small", {}, "/100")),
      h("div", { class: "why" }, t.why(tool)),
      spark(tool, 46))));
}

function renderRow(tool) {
  const t = TEXT[lang];
  const id = `d-${tool.id}`;
  const open = openIds.has(tool.id);
  const li = h("li", { class: `row${open ? " open" : ""}`, id: `r-${tool.id}` });
  const main = h("button", { class: "row-main", type: "button", "aria-expanded": String(open), "aria-controls": id,
    onclick: () => { openIds.has(tool.id) ? openIds.delete(tool.id) : openIds.add(tool.id); render(); } },
    h("span", { class: "rank" }, String(tool.rank), delta(tool.rank_change)),
    h("span", { class: "tool" }, h("div", { class: "nm" }, tool.name),
      h("div", { class: "meta" }, h("span", {}, tool.maker), h("span", { class: "tag" }, t.cat[tool.category]),
        tool.thai_trends.length ? h("span", { class: "th-trend", title: tool.thai_trends.join(", ") }, `🔥 ${t.thTrend}`) : null)),
    h("span", { class: "score" }, h("span", { class: "bar" }, h("i", { style: `width:${tool.score}%` })), String(tool.score)),
    h("span", { class: "num news", "data-label": t.newsLabel }, String(tool.mentions_7d),
      h("small", { class: tool.mentions_7d >= tool.mentions_prev_7d ? "delta up" : "delta down" }, pct(tool.mentions_7d, tool.mentions_prev_7d))),
    tool.wiki_en
      ? h("span", { class: "num views", "data-label": t.viewsLabel }, fmt(tool.views_7d),
          h("small", { class: tool.views_7d >= tool.views_prev_7d ? "delta up" : "delta down" }, pct(tool.views_7d, tool.views_prev_7d)))
      : h("span", { class: "num views", "data-label": t.viewsLabel, title: t.noWiki }, "–", h("small", {}, t.noWikiShort)),
    h("span", { class: "trend" }, spark(tool, 34)));

  const review = tool.review
    ? h("p", {}, tool.review[lang])
    : h("p", { class: "review-pending" }, t.reviewPending);
  const heads = tool.headlines.length
    ? h("ul", { class: "heads" }, tool.headlines.map((x) =>
        h("li", {}, h("a", { href: x.url, target: "_blank", rel: "noopener" }, x.title), h("span", {}, `${x.source} · ${x.date}`))))
    : h("p", { class: "review-pending" }, t.noNews);
  const detail = h("div", { class: "detail", id },
    h("div", {}, h("h4", {}, t.review), review, toolButtons(tool),
      h("div", { class: "legend" },
        h("span", {}, h("i", { style: "background:var(--accent)" }), t.legendViews),
        h("span", {}, h("i", { style: "background:var(--news)" }), t.legendNews))),
    h("div", {}, h("h4", {}, t.latest), heads));
  li.append(main, detail);
  return li;
}

function focusRow(id) {
  filter = "all";
  openIds.add(id);
  render();
  const row = document.getElementById(`r-${id}`);
  row.scrollIntoView({ behavior: "smooth", block: "center" });
  row.querySelector(".row-main").focus({ preventScroll: true });
}

function renderFilters() {
  const t = TEXT[lang];
  const cats = ["all", ...Object.keys(t.cat).filter((c) => data.tools.some((x) => x.category === c))];
  document.getElementById("filters").replaceChildren(...cats.map((c) =>
    h("button", { type: "button", "aria-pressed": String(filter === c), onclick: () => { filter = c; render(); } },
      c === "all" ? t.all : t.cat[c])));
}

function render() {
  const t = TEXT[lang];
  document.documentElement.lang = lang;
  for (const b of document.querySelectorAll(".lang button")) b.setAttribute("aria-pressed", String(b.dataset.lang === lang));
  for (const el of document.querySelectorAll("[data-i18n]")) {
    const v = t[el.dataset.i18n];
    if (typeof v === "string") el.textContent = v;
  }
  const status = document.getElementById("status");
  if (!data) return;
  const updated = new Date(data.generated_at).toLocaleString(lang === "th" ? "th-TH" : "en-GB",
    { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Bangkok" });
  document.getElementById("stamp").textContent = t.stamp({ updated, news: data.sources.news_latest, views: data.sources.views_latest });
  renderLeaders(data.tools);
  renderFilters();
  const shown = data.tools.filter((x) => filter === "all" || x.category === filter);
  document.getElementById("rows").replaceChildren(...shown.map(renderRow));
  status.textContent = shown.length ? "" : t.none;
}

for (const b of document.querySelectorAll(".lang button")) {
  b.addEventListener("click", () => { lang = b.dataset.lang; localStorage.setItem("radar-lang", lang); render(); });
}

render();
fetch("data/radar.json", { cache: "no-cache" })
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then((d) => { data = d; render(); })
  .catch(() => { document.getElementById("status").textContent = TEXT[lang].failed; });
