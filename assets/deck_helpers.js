// deck_helpers.js — reusable pptxgenjs design-system kit for template-styled decks.
// Usage:
//   const pptxgen = require("pptxgenjs");
//   const { createKit } = require("./deck_helpers.js");
//   const p = new pptxgen();
//   const kit = createKit(p, THEME);   // THEME described below
//   kit.titleSlide({...}); kit.divider("01","背景"); ... ; kit.save("out.pptx");
//
// THEME fields (all optional except accent + fonts):
//   accent, accentDk           brand color + darker shade   ("9F2B24","7A1E18")
//   ink, body, sub             text colors                  ("232323","3D3D3D","707070")
//   line, lgray, tint, white   structural colors            ("DADADA","F4F2F0","F7ECEB","FFFFFF")
//   headFont, bodyFont         the unified pair             ("黑体","宋体")
//   assets                     dir prefix for images        ("assets/")
//   wordmark, seal             header logo / big seal filenames (in assets dir; optional)
//   runningTitle, author       footer center + left text
//   total                      total slide count for "n / total"
//
// Layout is 16:9 (13.333 x 7.5 in). Every text call is one text box (editable).

function createKit(p, T) {
  p.defineLayout({ name: "W", width: 13.333, height: 7.5 });
  p.layout = "W";
  const W = 13.333, H = 7.5;
  const A   = T.assets || "assets/";
  const ACC = T.accent || "9F2B24";
  const ACD = T.accentDk || "7A1E18";
  const INK = T.ink || "232323";
  const BODY= T.body || "3D3D3D";
  const SUB = T.sub || "707070";
  const LINE= T.line || "DADADA";
  const LG  = T.lgray || "F4F2F0";
  const TINT= T.tint || "F7ECEB";
  const WHT = T.white || "FFFFFF";
  const HEAD= T.headFont || "黑体";
  const FONT= T.bodyFont || "宋体";
  const RUN = T.runningTitle || "";
  const TOTAL = T.total || 0;

  const rect = (s,o)=> s.addShape(p.ShapeType.rect, o);
  const rrect= (s,o)=> s.addShape(p.ShapeType.roundRect, Object.assign({rectRadius:0.07},o));
  const rtri = (s,o)=> s.addShape(p.ShapeType.rtTriangle, o);
  const ell  = (s,o)=> s.addShape(p.ShapeType.ellipse, o);
  const slide= ()=>{ const s=p.addSlide(); s.background={color:WHT}; return s; };
  const has  = (f)=> !!f;

  function heroDeco(s){ // angular brand shards for title / thank-you
    rtri(s,{x:0,y:H-2.7,w:4.3,h:2.7,fill:{color:LG},line:{type:"none"},flipH:true});
    rtri(s,{x:0,y:H-2.0,w:3.0,h:2.0,fill:{color:ACC},line:{type:"none"},flipH:true});
    rtri(s,{x:W-2.2,y:0,w:2.2,h:1.5,fill:{color:TINT},line:{type:"none"}});
  }
  function footer(s,page){
    rect(s,{x:0.6,y:7.04,w:W-1.2,h:0.012,fill:{color:LINE},line:{type:"none"}});
    if(T.author) s.addText(T.author,{x:0.6,y:7.08,w:4.5,h:0.3,fontFace:FONT,fontSize:9,color:SUB,align:"left",valign:"middle"});
    if(RUN)      s.addText(RUN,{x:4.4,y:7.08,w:4.5,h:0.3,fontFace:FONT,fontSize:9,color:SUB,align:"center",valign:"middle"});
    if(page)     s.addText((TOTAL?`${page} / ${TOTAL}`:String(page)),{x:8.2,y:7.08,w:4.5,h:0.3,fontFace:FONT,fontSize:9,color:SUB,align:"right",valign:"middle"});
  }
  // content-slide header: section tag + bold title + corner wordmark. Returns the slide.
  function contentHeader(s, tag, title, page){
    if(has(T.wordmark)) s.addImage({path:A+T.wordmark,x:11.18,y:0.42,w:1.55,h:0.44});
    rect(s,{x:0.62,y:0.52,w:0.12,h:0.62,fill:{color:ACC},line:{type:"none"}});
    if(tag) s.addText(tag,{x:0.86,y:0.42,w:9,h:0.3,fontFace:HEAD,fontSize:12,color:ACC,bold:true,charSpacing:1,align:"left",valign:"middle"});
    s.addText(title,{x:0.84,y:0.72,w:10.1,h:0.62,fontFace:HEAD,fontSize:22,color:INK,bold:true,align:"left",valign:"middle",fit:"shrink"});
    footer(s,page);
    return s;
  }
  function panel(s,x,y,w,h,fill){ rrect(s,{x,y,w,h,fill:{color:fill||WHT},line:{color:LINE,width:1}}); }
  // conclusion bar with brand left-tab. runs = array of {text,options}.
  function banner(s,x,y,w,runs,fs){
    const h=0.62;
    rrect(s,{x,y,w,h,fill:{color:TINT},line:{color:ACC,width:0.75}});
    rect(s,{x,y,w:0.09,h,fill:{color:ACC},line:{type:"none"}});
    s.addText(runs,{x:x+0.28,y,w:w-0.5,h,fontFace:FONT,fontSize:fs||13,color:ACD,align:"left",valign:"middle",lineSpacingMultiple:1.05,fit:"shrink"});
  }

  const kit = {
    pptx:p, S:slide, rect, rrect, rtri, ell, panel, banner, contentHeader, footer, heroDeco,
    C:{ACC,ACD,INK,BODY,SUB,LINE,LG,TINT,WHT,HEAD,FONT}, W,H,

    // --- TITLE ---
    titleSlide(o){ // {kicker,title(\n ok),lines:[[label,val],...],corner}
      const s=slide(); heroDeco(s);
      if(has(T.seal)) s.addImage({path:A+T.seal,x:10.7,y:0.7,w:1.9,h:1.9});
      if(o.kicker) s.addText(o.kicker,{x:0.95,y:1.5,w:9,h:0.4,fontFace:HEAD,fontSize:14,color:ACC,bold:true,charSpacing:2,align:"left"});
      s.addText(o.title,{x:0.95,y:2.05,w:10.4,h:1.9,fontFace:HEAD,fontSize:o.titleSize||38,color:INK,bold:true,align:"left",valign:"top",lineSpacingMultiple:1.12});
      (o.lines||[]).forEach((ln,i)=> s.addText([
        {text:ln[0],options:{bold:true,color:ACC}},{text:ln[1],options:{color:INK}}
      ],{x:0.97,y:5.0+i*0.36,w:9,h:0.34,fontFace:FONT,fontSize:15,align:"left"}));
      if(o.corner) s.addText(o.corner,{x:W-2.6,y:6.95,w:2.0,h:0.3,fontFace:HEAD,fontSize:11,color:ACC,bold:true,charSpacing:2,align:"right"});
      return s;
    },

    // --- SECTION DIVIDER ("PART 0X" + title) ---
    divider(numEN, title){
      const s=slide();
      rect(s,{x:0,y:0,w:5.1,h:H,fill:{color:ACC},line:{type:"none"}});
      rtri(s,{x:5.1,y:0,w:1.5,h:H,fill:{color:ACD},line:{type:"none"}});
      rect(s,{x:0,y:0,w:5.1,h:0.16,fill:{color:ACD},line:{type:"none"}});
      s.addText("PART",{x:0.7,y:2.35,w:4,h:0.6,fontFace:HEAD,fontSize:30,color:"E7C9C6",bold:true,charSpacing:6,align:"left"});
      s.addText(numEN,{x:0.66,y:2.85,w:4,h:1.5,fontFace:HEAD,fontSize:96,color:WHT,bold:true,align:"left"});
      if(has(T.seal)) s.addImage({path:A+T.seal,x:10.6,y:5.3,w:1.6,h:1.6,transparency:88});
      rect(s,{x:5.95,y:3.05,w:1.0,h:0.05,fill:{color:ACC},line:{type:"none"}});
      s.addText(title,{x:5.92,y:3.15,w:6.7,h:1.2,fontFace:HEAD,fontSize:28,color:INK,bold:true,align:"left",valign:"top",lineSpacingMultiple:1.12});
      return s;
    },

    // --- TABLE OF CONTENTS --- items: [[title, subtitle], ...]
    toc(title, items, page){
      const s=slide();
      rect(s,{x:0,y:0,w:0.3,h:H,fill:{color:ACC},line:{type:"none"}});
      if(has(T.wordmark)) s.addImage({path:A+T.wordmark,x:11.18,y:0.42,w:1.55,h:0.44});
      s.addText(title||"目  录",{x:0.7,y:0.55,w:6,h:0.7,fontFace:HEAD,fontSize:30,bold:true,color:INK,align:"left"});
      s.addText("CONTENTS",{x:0.74,y:1.22,w:6,h:0.3,fontFace:HEAD,fontSize:12,color:ACC,bold:true,charSpacing:4,align:"left"});
      const n=items.length, slot=Math.min(1.25, (5.1)/n), y0=2.1;
      items.forEach((it,i)=>{
        const y=y0+i*slot;
        s.addText("0"+(i+1),{x:0.7,y:y,w:1.3,h:0.9,fontFace:HEAD,fontSize:42,bold:true,color:ACC,align:"left",valign:"middle"});
        rect(s,{x:2.1,y:y+0.14,w:0.045,h:0.62,fill:{color:ACC},line:{type:"none"}});
        s.addText(it[0],{x:2.35,y:y+0.08,w:9.5,h:0.5,fontFace:HEAD,fontSize:20,bold:true,color:INK,align:"left",valign:"middle"});
        if(it[1]) s.addText(it[1],{x:2.37,y:y+0.6,w:9.8,h:0.34,fontFace:FONT,fontSize:13,color:SUB,align:"left",valign:"middle"});
      });
      footer(s,page);
      return s;
    },

    // --- NUMBERED POINTS --- points: [ [label, centralSentence, support?], ... ] or [string,...]
    // central sentence is bolded and kept verbatim; support stays normal. Auto-fits to area.
    numberedPoints(s, points, opt){
      opt=opt||{}; const x=opt.x||0.62, top=opt.top||1.56, bottom=opt.bottom||(opt.banner?5.4:6.95);
      const w=opt.w||11.85, n=points.length, slot=(bottom-top)/n, circle=opt.circle!==false;
      points.forEach((pt,i)=>{
        const y=top+i*slot, arr=Array.isArray(pt)?pt:["",pt,""];
        const label=arr[0], central=arr[1]!==undefined?arr[1]:arr[0], support=arr[2]||"";
        if(circle){
          ell(s,{x,y:y+0.02,w:0.52,h:0.52,fill:{color:ACC},line:{type:"none"}});
          s.addText(String(i+1),{x,y:y+0.02,w:0.52,h:0.52,fontFace:HEAD,fontSize:18,bold:true,color:WHT,align:"center",valign:"middle"});
        } else {
          rect(s,{x,y:y+0.02,w:0.1,h:slot-0.28,fill:{color:ACC},line:{type:"none"}});
        }
        const tx=circle?x+0.78:x+0.28;
        const runs=[];
        if(label) runs.push({text:label+"　",options:{bold:true,color:ACC,fontFace:HEAD}});
        runs.push({text:central,options:{bold:true,color:INK,fontFace:FONT}});
        if(support) runs.push({text:support,options:{color:BODY,fontFace:FONT}});
        s.addText(runs,{x:tx,y,w:w-(tx-x),h:slot-0.1,fontSize:opt.fontSize||13,align:"left",valign:opt.valign||"top",lineSpacingMultiple:1.22,fit:"shrink"});
      });
    },

    // --- TWO-COLUMN COMPARE --- each col {title, fill, head, body(\n ok) or runs}
    twoCol(s, left, right, opt){
      opt=opt||{}; const y=opt.y||1.65, h=opt.h||4.4, cw=5.95;
      [[0.62,left,ACC],[6.78,right,opt.rightHead||INK]].forEach(([x,col,headFill])=>{
        panel(s,x,y,cw,h,col.fill||WHT);
        rect(s,{x,y,w:cw,h:0.6,fill:{color:headFill},line:{type:"none"}});
        s.addText(col.title,{x,y,w:cw,h:0.6,fontFace:HEAD,fontSize:16,bold:true,color:WHT,align:"center",valign:"middle"});
        s.addText(col.body||col.runs,{x:x+0.3,y:y+0.8,w:cw-0.6,h:h-1.0,fontFace:FONT,fontSize:opt.fontSize||13.5,color:BODY,align:"left",valign:"top",lineSpacingMultiple:1.3,fit:"shrink"});
      });
    },

    // --- STAT CALLOUTS --- stats: [[label, big, small],...] laid in a panel
    statPanel(s, x, y, w, h, heading, stats, perRow){
      panel(s,x,y,w,h,WHT);
      rect(s,{x,y,w,h:0.5,fill:{color:ACC},line:{type:"none"}});
      s.addText(heading,{x:x+0.2,y,w:w-0.4,h:0.5,fontFace:HEAD,fontSize:14,bold:true,color:WHT,align:"left",valign:"middle"});
      const pr=perRow||3, sw=(w-0.45)/pr, sh=1.6, sx=x+0.25, sy=y+0.7;
      stats.forEach((st,i)=>{
        const c=i%pr, r=Math.floor(i/pr), bx=sx+c*sw, by=sy+r*(sh+0.05);
        s.addText(st[1],{x:bx,y:by,w:sw,h:0.55,fontFace:HEAD,fontSize:23,bold:true,color:ACC,align:"left",valign:"bottom"});
        s.addText(st[0],{x:bx,y:by+0.58,w:sw,h:0.3,fontFace:HEAD,fontSize:12,bold:true,color:INK,align:"left"});
        if(st[2]) s.addText(st[2],{x:bx,y:by+0.86,w:sw,h:0.3,fontFace:FONT,fontSize:11,color:SUB,align:"left"});
      });
    },

    // --- CARDS GRID --- cards:[[head, body],...]  cols default 2
    cards(s, cardsArr, opt){
      opt=opt||{}; const cols=opt.cols||2, x0=0.62, y0=opt.y||1.65, gx=0.21, gy=0.25;
      const cw=(12.1-(cols-1)*gx)/cols, ch=opt.h||2.1;
      cardsArr.forEach((c,i)=>{
        const col=i%cols, row=Math.floor(i/cols), x=x0+col*(cw+gx), y=y0+row*(ch+gy);
        panel(s,x,y,cw,ch, (i%2===0)?WHT:LG);
        ell(s,{x:x+0.25,y:y+0.28,w:0.5,h:0.5,fill:{color:ACC},line:{type:"none"}});
        s.addText(String(i+1),{x:x+0.25,y:y+0.28,w:0.5,h:0.5,fontFace:HEAD,fontSize:18,bold:true,color:WHT,align:"center",valign:"middle"});
        s.addText(c[0],{x:x+0.9,y:y+0.28,w:cw-1.1,h:0.5,fontFace:HEAD,fontSize:16,bold:true,color:ACD,align:"left",valign:"middle"});
        s.addText(c[1],{x:x+0.3,y:y+0.95,w:cw-0.6,h:ch-1.1,fontFace:FONT,fontSize:12.5,color:BODY,align:"left",valign:"top",lineSpacingMultiple:1.25,fit:"shrink"});
      });
    },

    // --- VERBATIM TABLE --- rows[0] is header. colW sums to table width. Keeps content as-is.
    bigTable(s, x, y, colW, rows, fs, hfs){
      const tb = rows.map((r,ri)=> r.map((c,ci)=>({
        text: c==null?"":String(c),
        options:{
          fill:{color: ri===0?ACC:(ri%2===0?LG:WHT)},
          color: ri===0?WHT:(ci===0?ACD:BODY),
          bold: ri===0||ci===0,
          fontFace: (ri===0||ci===0)?HEAD:FONT,
          fontSize: ri===0?(hfs||fs+1):fs,
          align:"left", valign:"middle",
        }
      })));
      s.addTable(tb,{x,y,w:colW.reduce((a,b)=>a+b,0),colW,border:{type:"solid",color:LINE,pt:0.75},autoPage:false,margin:[2,4,2,4]});
    },

    // --- FIGURE PAGE --- centers an image with a caption. imgWH = [pxW,pxH] for aspect.
    figure(s, imgPath, imgWH, caption, opt){
      opt=opt||{}; const maxW=opt.maxW||9.0, top=opt.top||1.55, maxH=opt.maxH||(opt.caption?4.9:5.2);
      let iw=maxW, ih=iw*imgWH[1]/imgWH[0];
      if(ih>maxH){ ih=maxH; iw=ih*imgWH[0]/imgWH[1]; }
      s.addImage({path:imgPath,x:(W-iw)/2,y:top,w:iw,h:ih});
      if(caption) s.addText(caption,{x:0.62,y:top+ih+0.05,w:12.1,h:0.4,fontFace:FONT,fontSize:11.5,italic:true,color:SUB,align:"center"});
    },

    // --- THANK YOU ---
    thankYou(o){
      const s=slide(); heroDeco(s);
      if(has(T.seal)) s.addImage({path:A+T.seal,x:9.9,y:1.05,w:2.4,h:2.4});
      s.addText(o.en||"THANK YOU",{x:0.95,y:2.5,w:9,h:0.7,fontFace:HEAD,fontSize:30,bold:true,color:ACC,charSpacing:6,align:"left"});
      s.addText(o.cn||"恳请各位老师批评指正",{x:0.95,y:3.35,w:9,h:1.0,fontFace:HEAD,fontSize:40,bold:true,color:INK,align:"left"});
      if(o.sub) s.addText(o.sub,{x:0.97,y:4.7,w:9,h:0.4,fontFace:FONT,fontSize:15,color:SUB,align:"left"});
      if(o.corner) s.addText(o.corner,{x:W-2.6,y:6.95,w:2.0,h:0.3,fontFace:HEAD,fontSize:11,color:ACC,bold:true,charSpacing:2,align:"right"});
      return s;
    },

    save(fileName){ return p.writeFile({fileName}); },
  };
  return kit;
}

module.exports = { createKit };
