# Build Guide — kit API + worked skeleton

The build script is plain Node using `pptxgenjs` + the bundled `deck_helpers.js`. Copy `deck_helpers.js` into the work dir next to `build.js`.

## THEME object
```js
const THEME = {
  accent:"9F2B24", accentDk:"7A1E18",          // from inspect_template.py
  headFont:"黑体", bodyFont:"宋体",              // the confirmed unified pair
  assets:"assets/", wordmark:"wordmark.png", seal:"seal.png",  // reused template logos
  runningTitle:"演示文稿副标题",                 // footer center (optional)
  author:"作者 ｜ 单位",                         // footer left (optional)
  total:20,                                     // total slides for "n / total"
};
```
Defaults exist for every color, so you only must set `accent` + the two fonts. Tune `ink/body/sub/line/lgray/tint` only if the brand demands it.

## Kit API (one text box per call → editable)
| Call | Purpose |
|---|---|
| `kit.titleSlide({kicker,title,lines:[[label,val]],corner})` | cover; `title` may contain `\n` |
| `kit.divider("01","章节标题")` | section page "PART 01" |
| `kit.toc("目  录", items, page)` | items: `[[title, subtitle], ...]` |
| `s = kit.contentHeader(s0...)` — actually `kit.contentHeader(s, tag, title, page)` | header band on a content slide; returns slide |
| `kit.numberedPoints(s, points, opt)` | points: `[[label, 中心句, 支撑句], ...]`; bolds label+中心句, keeps 支撑句 normal, auto-fits |
| `kit.twoCol(s, left, right, opt)` | each col `{title, body, fill?}` |
| `kit.statPanel(s,x,y,w,h, heading, stats, perRow)` | stats: `[[label, big, small], ...]` |
| `kit.cards(s, [[head,body],...], {cols,y,h})` | 2×N card grid |
| `kit.bigTable(s, x, y, colW, rows, fs, hfs)` | **verbatim** table; rows[0]=header; colW sums to width |
| `kit.figure(s, path, [pxW,pxH], caption, {maxW,maxH,top})` | centered diagram + caption |
| `kit.banner(s, x, y, w, runs)` | conclusion bar; runs `[{text,options}]` |
| `kit.panel(s,x,y,w,h,fill)` | bare rounded panel |
| `kit.thankYou({en,cn,sub,corner})` | closing |
| `kit.S()` | raw new slide if you need a custom layout |

Geometry: 16:9, usable width ~`0.62 … 12.72`, content top ~`1.55`, footer line at `7.04`.

## Worked skeleton
```js
const pptxgen = require("pptxgenjs");
const { createKit } = require("./deck_helpers.js");
const THEME = { /* see above */ };
const p = new pptxgen();
const kit = createKit(p, THEME);
const A = THEME.assets;

// 1 title
kit.titleSlide({ kicker:"XX大学 ｜ 学位论文开题报告",
  title:"报告主标题\n（可换行的副标题）",
  lines:[["汇报人：","姓名    身份"],["导　师：","导师姓名"]], corner:"校训 · 口号" });

// 2 toc
kit.toc("目  录", [["背景和问题提出、研究意义","（1）现实背景 …"],
                   ["文献综述和研究框架","（4）文献综述 …"],
                   ["研究方法","（6）研究设计与技术路线"]], 2);

// 3 divider
kit.divider("01","背景和问题提出、研究意义");

// 4 content: numbered points, 中心句 verbatim+bold
let s = kit.contentHeader(kit.S(), "一、研究背景与问题提出", "研究意义（一）：理论意义", 8);
kit.numberedPoints(s, [
  ["（1）研究视角","“内容元素”向“视觉形式”的范式拓展。","既有旅游视觉研究多聚焦…默认视觉形式只是内容的外在容器。"],
  ["（2）研究内容","本文将长期处于学术盲区的 Live 图概念化为…独特理论位置。",""],
], { circle:false });

// 5 verbatim table — copy every cell from extract_pptx.py output
s = kit.contentHeader(kit.S(), "二、文献综述与述评", "视觉形式和心理机制", 12);
kit.bigTable(s, 0.62, 2.55, [2.4,2.9,3.5,3.3], [
  ["对比维度","静态图片","动态图片","短视频"],
  ["典型形态","照片、封面图、单帧海报","Live Photo、GIF、cinemagraph","短视频、Vlog 片段、直播切片"],
  // … every row, verbatim …
], 11, 12);

// 6 figure — reuse extracted diagram, pass its pixel size for aspect
s = kit.contentHeader(kit.S(), "三、理论框架与研究假设", "概念模型", 18);
kit.figure(s, A+"src_media/fig_model.png", [1284,980], "图 2　研究总体框架：…");

kit.thankYou({ cn:"恳请各位老师批评指正", sub:"单位 ｜ 姓名", corner:"校训 · 口号" });
kit.save("output_模版风格.pptx").then(f=>console.log("WROTE",f));
```

## Fitting dense content
- `numberedPoints`, `twoCol`, `banner`, `cards` already pass `fit:"shrink"` so text shrinks instead of overflowing — but shrinking too far is a smell. If a slide shrinks badly, it has too much text: split it or trim **trailing** sentences (never the 中心句).
- Big verbatim tables (6+ rows, long cells): start `fs` at 9, drop to 8.3 only if a row clips. Give the table most of the slide height.
- Image aspect: always pass the real `[pxW,pxH]` (PIL/`sips -g pixelWidth -g pixelHeight`) so figures aren't stretched.
