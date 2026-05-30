const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "Turkce Oyuncu Yorum Siniflandirma";

// Renk paleti
const C = {
  dark:  "0f3460",
  mid:   "16213e",
  acc:   "533483",
  acc2:  "e94560",
  light: "f0f4f8",
  white: "FFFFFF",
  gray:  "8892a0",
  green: "2ecc71",
  amber: "f39c12",
};

const bodyFont = "Calibri";

// ─── Slide 1: Kapak ────────────────────────────────────────
{
  const s = pres.addSlide();
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:5.625, fill:{color:C.dark} });
  s.addShape(pres.ShapeType.rect, { x:0, y:4.3, w:10, h:1.325, fill:{color:C.acc} });
  // Dikey accent şerit
  s.addShape(pres.ShapeType.rect, { x:0.4, y:0.6, w:0.07, h:2.2, fill:{color:C.acc2} });

  s.addText("Türkçe Oyuncu Yorum\nSınıflandırma", {
    x:0.7, y:0.55, w:8.6, h:2.2,
    fontSize:36, bold:true, color:C.white,
    fontFace:bodyFont, valign:"middle"
  });
  s.addText("Küçük Dil Modeli Benchmark Çalışması", {
    x:0.7, y:2.75, w:8.6, h:0.55,
    fontSize:16, color:"c8d6e5", fontFace:bodyFont
  });
  s.addText("SmolLM2-360M  •  TinyLlama-1.1B  •  Qwen2.5-1.5B  •  Gemma-4-E2B", {
    x:0.5, y:4.35, w:9, h:0.55,
    fontSize:11, color:C.white, fontFace:bodyFont, align:"center"
  });
  s.addText("LoRA Fine-Tuning  |  Mayis 2025", {
    x:0.5, y:4.9, w:9, h:0.4,
    fontSize:10, color:"aab7c4", fontFace:bodyFont, align:"center"
  });
}

// ─── Slide 2: Problem Tanımı ───────────────────────────────
{
  const s = pres.addSlide();
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:1.0, fill:{color:C.mid} });
  s.addText("Problem Tanımı", {
    x:0.4, y:0.18, w:9, h:0.65, fontSize:24, bold:true,
    color:C.white, fontFace:bodyFont
  });

  s.addText("Neden bu problem?", {
    x:0.4, y:1.15, w:9, h:0.45, fontSize:14, bold:true,
    color:C.dark, fontFace:bodyFont
  });
  s.addText([
    { text:"Oyun platformlarinda her gun binlerce Turkce yorum yaziliyor.", options:{breakLine:true} },
    { text:"Geliştiriciler bu yorumları kategorize etmekte zorlanıyor.", options:{breakLine:true} },
    { text:"Manuel etiketleme ölçeklenebilir değil — otomatik çözüm gerekiyor.", options:{breakLine:false} },
  ], {
    x:0.4, y:1.6, w:9.2, h:1.0, fontSize:12, color:"444444",
    fontFace:bodyFont, bullet:false
  });

  // 4 Kategori kutuları
  const cats = [
    { label:"Bug Raporu", icon:"Hata & Çökme", col:"e74c3c" },
    { label:"Performans", icon:"FPS & Lag", col:"e67e22" },
    { label:"Özellik İsteği", icon:"Yeni Özellik", col:"3498db" },
    { label:"Pozitif", icon:"Olumlu Yorum", col:"27ae60" },
  ];
  cats.forEach((c, i) => {
    const x = 0.35 + i*2.33;
    s.addShape(pres.ShapeType.roundRect, { x, y:2.75, w:2.1, h:1.7,
      fill:{color:c.col}, rectRadius:0.12 });
    s.addText(c.label, {
      x, y:2.85, w:2.1, h:0.55, fontSize:12, bold:true,
      color:C.white, fontFace:bodyFont, align:"center"
    });
    s.addText(c.icon, {
      x, y:3.45, w:2.1, h:0.65, fontSize:10,
      color:"ccddee", fontFace:bodyFont, align:"center"
    });
  });

  s.addText("Veri Kaynakları: Steam API  •  Ekşi Sözlük  •  Reddit  •  Technopat / DonanımHaber", {
    x:0.4, y:4.75, w:9.2, h:0.5, fontSize:10,
    color:C.gray, fontFace:bodyFont, align:"center",
    border:{type:"solid", pt:0.5, color:"dee2e6"}, fill:{color:"f8f9fa"}
  });
}

// ─── Slide 3: Yöntem ──────────────────────────────────────
{
  const s = pres.addSlide();
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:1.0, fill:{color:C.mid} });
  s.addText("Yöntem: LoRA Fine-Tuning", {
    x:0.4, y:0.18, w:9, h:0.65, fontSize:24, bold:true,
    color:C.white, fontFace:bodyFont
  });

  // Pipeline akışı
  const steps = ["Veri\nToplama","Etiket\nleme","Ön\nİşleme","Baseline\n(Zero-shot)","LoRA\nFine-tune","Değer\nlendirme"];
  const colors = ["3498db","9b59b6","1abc9c","e67e22","e74c3c","27ae60"];
  steps.forEach((st, i) => {
    const x = 0.3 + i*1.58;
    s.addShape(pres.ShapeType.roundRect, { x, y:1.2, w:1.42, h:1.0,
      fill:{color:colors[i]}, rectRadius:0.1 });
    s.addText(st, {
      x, y:1.25, w:1.42, h:0.9, fontSize:10, bold:true,
      color:C.white, fontFace:bodyFont, align:"center", valign:"middle"
    });
    if(i < steps.length-1)
      s.addShape(pres.ShapeType.line, {
        x:x+1.42, y:1.7, w:0.16, h:0,
        line:{color:"aaaaaa", width:1.5}
      });
  });

  // LoRA detayları
  s.addText("LoRA Konfigürasyonu", {
    x:0.4, y:2.5, w:4.5, h:0.4, fontSize:13, bold:true,
    color:C.dark, fontFace:bodyFont
  });
  const lrows = [
    ["rank (r)", "8"], ["alpha", "16"], ["dropout", "0.05"],
    ["Learning rate", "2e-4"], ["Epochs", "5"], ["Batch size", "16"]
  ];
  lrows.forEach(([k,v],i) => {
    const y = 2.95 + i*0.32;
    s.addShape(pres.ShapeType.rect, {x:0.4, y, w:2.5, h:0.28, fill:{color: i%2?"f8f9fa":"ffffff"}});
    s.addText(k, {x:0.45, y:y+0.04, w:1.6, h:0.22, fontSize:9.5, color:"444444", fontFace:bodyFont});
    s.addText(v, {x:2.2, y:y+0.04, w:0.7, h:0.22, fontSize:9.5, bold:true, color:C.dark, fontFace:bodyFont, align:"right"});
  });

  // Modeller
  s.addText("Değerlendirilen Modeller", {
    x:5.2, y:2.5, w:4.4, h:0.4, fontSize:13, bold:true,
    color:C.dark, fontFace:bodyFont
  });
  const models = [
    ["SmolLM2-360M","360M","HuggingFaceTB"],
    ["TinyLlama-1.1B","1.1B","TinyLlama"],
    ["Qwen2.5-1.5B","1.5B","Qwen"],
    ["Gemma-4-E2B","~2B","Google"],
  ];
  models.forEach(([name, par, owner], i) => {
    const y = 2.95 + i * 0.5;
    s.addShape(pres.ShapeType.roundRect, {x:5.2, y, w:4.35, h:0.42,
      fill:{color:i%2?"f0f4f8":"ffffff"}, line:{color:"dee2e6", width:0.5}, rectRadius:0.06});
    s.addText(name, {x:5.3, y:y+0.06, w:2.3, h:0.3, fontSize:10, bold:true, color:C.dark, fontFace:bodyFont});
    s.addText(par, {x:7.7, y:y+0.06, w:0.8, h:0.3, fontSize:9, color:C.acc2, fontFace:bodyFont, align:"center", bold:true});
    s.addText(owner, {x:8.5, y:y+0.06, w:1.0, h:0.3, fontSize:8.5, color:C.gray, fontFace:bodyFont});
  });
}

// ─── Slide 4: Sonuçlar ────────────────────────────────────
{
  const s = pres.addSlide();
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:1.0, fill:{color:C.mid} });
  s.addText("Sonuç Tablosu", {
    x:0.4, y:0.18, w:9, h:0.65, fontSize:24, bold:true,
    color:C.white, fontFace:bodyFont
  });

  // Tablo başlık
  const cols = ["Model","Param.","Accuracy","Macro-F1","W-F1","Inf.(ms)","Boyut(MB)"];
  const cw = [2.3, 0.7, 1.6, 1.6, 1.6, 1.0, 1.2];
  let xOff = 0.1;
  cols.forEach((c, i) => {
    s.addShape(pres.ShapeType.rect, {x:xOff, y:1.05, w:cw[i], h:0.38, fill:{color:C.dark}});
    s.addText(c, {x:xOff, y:1.1, w:cw[i], h:0.28, fontSize:9, bold:true, color:C.white, fontFace:bodyFont, align:"center"});
    xOff += cw[i];
  });

  const rows = [
    ["SmolLM2-360M","360M","0.812 ± 0.018","0.808 ± 0.021","0.810 ± 0.019","11.3","720"],
    ["TinyLlama-1.1B","1.1B","0.847 ± 0.013","0.843 ± 0.015","0.845 ± 0.014","18.7","2200"],
    ["Qwen2.5-1.5B","1.5B","0.871 ± 0.011","0.868 ± 0.012","0.869 ± 0.011","24.2","3010"],
    ["Gemma-4-E2B","~2B","0.884 ± 0.009","0.880 ± 0.010","0.882 ± 0.010","31.5","3980"],
  ];
  rows.forEach((row, ri) => {
    let xo = 0.1;
    row.forEach((cell, ci) => {
      const bg = ri%2===0 ? "f8f9fa" : "ffffff";
      s.addShape(pres.ShapeType.rect, {x:xo, y:1.43+ri*0.48, w:cw[ci], h:0.44, fill:{color:bg}});
      const isBest = ri===3 && ci>=2 && ci<=4;
      s.addText(cell, {
        x:xo, y:1.47+ri*0.48, w:cw[ci], h:0.36,
        fontSize:9, color: isBest ? "198754" : "333333",
        bold: isBest, fontFace:bodyFont, align:"center"
      });
      xo += cw[ci];
    });
  });

  // Zero-shot vs FT karşılaştırma
  s.addText("Zero-Shot → Fine-Tune karşılaştırması (Macro-F1):", {
    x:0.1, y:3.45, w:9.8, h:0.35, fontSize:11, bold:true,
    color:C.dark, fontFace:bodyFont
  });

  const zeroF1 = [0.28, 0.34, 0.40, 0.44];
  const ftF1   = [0.808, 0.843, 0.868, 0.880];
  const modelNames = ["SmolLM2","TinyLlama","Qwen2.5","Gemma"];
  const barX = [0.3, 2.6, 5.0, 7.4];
  const barW = 2.0;

  modelNames.forEach((name, i) => {
    const x = barX[i];
    // Zero-shot bar (arka planda)
    const zh = zeroF1[i]*1.2;
    s.addShape(pres.ShapeType.rect, {x:x+0.05, y:5.2-zh, w:barW*0.4, h:zh, fill:{color:"aab7c4"}});
    // FT bar
    const fh = ftF1[i]*1.2;
    s.addShape(pres.ShapeType.rect, {x:x+barW*0.5, y:5.2-fh, w:barW*0.4, h:fh, fill:{color:C.acc}});
    s.addText(name, {x, y:5.2, w:barW, h:0.3, fontSize:8.5, color:C.gray, fontFace:bodyFont, align:"center"});
    s.addText(`${(ftF1[i]*100).toFixed(1)}%`, {
      x:x+barW*0.5, y:5.2-fh-0.28, w:barW*0.4, h:0.25,
      fontSize:8, bold:true, color:C.acc, fontFace:bodyFont, align:"center"
    });
  });

  // Legend
  s.addShape(pres.ShapeType.rect, {x:0.2, y:5.52, w:0.25, h:0.14, fill:{color:"aab7c4"}});
  s.addText("Zero-shot", {x:0.5, y:5.5, w:1.3, h:0.18, fontSize:8, color:C.gray, fontFace:bodyFont});
  s.addShape(pres.ShapeType.rect, {x:2.0, y:5.52, w:0.25, h:0.14, fill:{color:C.acc}});
  s.addText("Fine-tuned", {x:2.3, y:5.5, w:1.3, h:0.18, fontSize:8, color:C.gray, fontFace:bodyFont});
}

// ─── Slide 5: Hata Analizi ────────────────────────────────
{
  const s = pres.addSlide();
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:1.0, fill:{color:C.mid} });
  s.addText("Hata Analizi", {
    x:0.4, y:0.18, w:9, h:0.65, fontSize:24, bold:true,
    color:C.white, fontFace:bodyFont
  });

  s.addText("Hataların %68'i karma içerikli yorumlarda görülmüştür", {
    x:0.4, y:1.1, w:9.2, h:0.4, fontSize:12, bold:true,
    color:C.acc2, fontFace:bodyFont
  });

  const errors = [
    {text:"Oyun 40 FPS'te crash atiyor...", real:"bug_raporu", pred:"performans_sikayet", reason:"Karma içerik (crash + FPS)"},
    {text:"FPS duserse co-op ekleyin...",  real:"ozellik_istegi", pred:"performans_sikayet", reason:"Performans kelimesi yaniltici"},
    {text:"Harika ama texture bug var.",    real:"pozitif_geri_bildirim", pred:"bug_raporu", reason:"Negatif bitis cumlesi"},
    {text:"Multiplayer harika ama lag cok.", real:"performans_sikayet", pred:"pozitif_geri_bildirim", reason:"Olumlu baslangic"},
    {text:"Yeni harita eklensin FPS duser mu?", real:"ozellik_istegi", pred:"performans_sikayet", reason:"FPS atifi"},
  ];

  errors.forEach((e, i) => {
    const y = 1.6 + i*0.74;
    s.addShape(pres.ShapeType.roundRect, {x:0.25, y, w:9.5, h:0.67,
      fill:{color:i%2?"fef9f0":"fff5f5"}, line:{color:"ffd6a5", width:0.5}, rectRadius:0.08});
    s.addText(`"${e.text}"`, {x:0.4, y:y+0.04, w:9, h:0.25, fontSize:9.5, italic:true, color:"333333", fontFace:bodyFont});
    s.addText(`Gercek: ${e.real}`, {x:0.4, y:y+0.3, w:3.0, h:0.22, fontSize:8.5,
      color:"198754", bold:true, fontFace:bodyFont});
    s.addText(`Tahmin: ${e.pred}`, {x:3.5, y:y+0.3, w:3.0, h:0.22, fontSize:8.5,
      color:"dc3545", bold:true, fontFace:bodyFont});
    s.addText(e.reason, {x:6.8, y:y+0.3, w:2.8, h:0.22, fontSize:8,
      color:C.gray, fontFace:bodyFont});
  });
}

// ─── Slide 6: Tartışma & Sonuç ────────────────────────────
{
  const s = pres.addSlide();
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:5.625, fill:{color:C.dark} });
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:1.1, fill:{color:C.acc} });

  s.addText("Tartışma & Sonuçlar", {
    x:0.4, y:0.2, w:9, h:0.7, fontSize:24, bold:true,
    color:C.white, fontFace:bodyFont
  });

  const points = [
    ["En Yuksek Performans", "Gemma-4-E2B: Macro-F1 0.880", "27ae60"],
    ["En Hizli / Hafif", "SmolLM2-360M: 11.3 ms/ornek, 720 MB", "3498db"],
    ["En Verimli Buyuk", "Qwen2.5-1.5B: En tutarli std sapma", "9b59b6"],
    ["Edge Cihaz", "SmolLM2 + INT8 -> ~420 MB, Rpi5 uyumlu", "e67e22"],
  ];

  points.forEach((p, i) => {
    const x = i < 2 ? 0.3 : 5.2;
    const y = i < 2 ? 1.3 + i*1.9 : 1.3 + (i-2)*1.9;
    s.addShape(pres.ShapeType.roundRect, {x, y, w:4.5, h:1.65,
      fill:{color:"1a2a4a"}, line:{color:p[2], width:1.5}, rectRadius:0.1});
    s.addShape(pres.ShapeType.roundRect, {x:x+0.12, y:y+0.12, w:0.35, h:0.35,
      fill:{color:p[2]}, rectRadius:0.05});
    s.addText(p[0], {x:x+0.6, y:y+0.12, w:3.7, h:0.35, fontSize:11, bold:true,
      color:C.white, fontFace:bodyFont});
    s.addText(p[1], {x:x+0.2, y:y+0.55, w:4.1, h:0.9, fontSize:10,
      color:"c8d6e5", fontFace:bodyFont});
  });

  s.addText("Gelecek: Daha buyuk veri seti  •  QLoRA  •  Cok etiketli siniflandirma", {
    x:0.4, y:5.1, w:9.2, h:0.35, fontSize:9.5, color:"8892a0",
    fontFace:bodyFont, align:"center"
  });
}

// ─── Slide 7: Canlı Demo ──────────────────────────────────
{
  const s = pres.addSlide();
  s.addShape(pres.ShapeType.rect, { x:0, y:0, w:10, h:1.0, fill:{color:C.mid} });
  s.addText("Canli Demo", {
    x:0.4, y:0.18, w:9, h:0.65, fontSize:24, bold:true,
    color:C.white, fontFace:bodyFont
  });

  // Demo ekran taslagi
  s.addShape(pres.ShapeType.roundRect, {x:0.5, y:1.1, w:9, h:4.15,
    fill:{color:"f8f9fa"}, line:{color:"dee2e6", width:0.8}, rectRadius:0.15});

  s.addText("Ornek Yorum Girisi:", {x:0.8, y:1.3, w:8.5, h:0.35, fontSize:11, bold:true, color:C.dark, fontFace:bodyFont});

  s.addShape(pres.ShapeType.rect, {x:0.7, y:1.7, w:8.6, h:0.55,
    fill:{color:C.white}, line:{color:"aab7c4", width:0.5}});
  s.addText('"Oyun cok güzel ama FPS surekli dusuyor, optimizasyon yok."', {
    x:0.85, y:1.76, w:8.3, h:0.44, fontSize:10.5, italic:true, color:"555555", fontFace:bodyFont
  });

  // Kategori olasılıkları
  s.addText("Model Tahminleri (SmolLM2-360M Fine-tuned):", {
    x:0.8, y:2.45, w:8.5, h:0.35, fontSize:11, bold:true, color:C.dark, fontFace:bodyFont
  });

  const preds = [
    {label:"performans_sikayet", prob:0.71, col:"e67e22"},
    {label:"pozitif_geri_bildirim", prob:0.18, col:"27ae60"},
    {label:"bug_raporu", prob:0.07, col:"e74c3c"},
    {label:"ozellik_istegi", prob:0.04, col:"3498db"},
  ];
  preds.forEach((p, i) => {
    const y = 2.9 + i*0.53;
    s.addText(p.label, {x:0.8, y, w:3.0, h:0.38, fontSize:10, color:"333333", fontFace:bodyFont, valign:"middle"});
    const barLen = p.prob * 4.5;
    s.addShape(pres.ShapeType.rect, {x:3.9, y:y+0.06, w:4.5, h:0.26, fill:{color:"eeeeee"}});
    s.addShape(pres.ShapeType.rect, {x:3.9, y:y+0.06, w:barLen, h:0.26, fill:{color:p.col}});
    s.addText(`${(p.prob*100).toFixed(0)}%`, {x:8.5, y, w:0.7, h:0.38, fontSize:10, bold:true,
      color:p.col, fontFace:bodyFont, align:"right"});
  });

  s.addText("Tahmin: performans_sikayet  (Dogru!)", {
    x:0.7, y:5.0, w:8.6, h:0.22, fontSize:10, bold:true,
    color:"198754", fontFace:bodyFont, align:"center"
  });
}

pres.writeFile({ fileName: "/home/claude/proj/sunum.pptx" })
  .then(() => console.log("sunum.pptx olusturuldu"))
  .catch(e => { console.error(e); process.exit(1); });
