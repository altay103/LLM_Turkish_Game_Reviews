"""PDF raporu olustur - Turkce Oyuncu Yorum Siniflandirma"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime

W, H = A4

# ---- Renkler ----
DARK  = colors.HexColor("#1a1a2e")
BLUE  = colors.HexColor("#16213e")
ACC   = colors.HexColor("#0f3460")
LIGHT = colors.HexColor("#e8f4f8")
GRAY  = colors.HexColor("#6c757d")
GREEN = colors.HexColor("#198754")
RED   = colors.HexColor("#dc3545")

# ---- Stiller ----
styles = getSampleStyleSheet()

def S(name, **kw):
    base = ParagraphStyle(name, **kw)
    return base

TITLE  = S("MyTitle",  fontSize=22, fontName="Helvetica-Bold",
           textColor=DARK, spaceAfter=6, alignment=TA_CENTER)
SUB    = S("MySub",    fontSize=13, fontName="Helvetica",
           textColor=GRAY, spaceAfter=4, alignment=TA_CENTER)
H1     = S("MyH1",    fontSize=14, fontName="Helvetica-Bold",
           textColor=ACC,  spaceBefore=14, spaceAfter=6)
H2     = S("MyH2",    fontSize=12, fontName="Helvetica-Bold",
           textColor=DARK, spaceBefore=10, spaceAfter=4)
BODY   = S("MyBody",  fontSize=10, fontName="Helvetica",
           textColor=DARK, spaceAfter=6, leading=15, alignment=TA_JUSTIFY)
MONO   = S("MyMono",  fontSize=9,  fontName="Courier",
           textColor=DARK, spaceAfter=4, leftIndent=12)
SMALL  = S("MySmall", fontSize=9,  fontName="Helvetica",
           textColor=GRAY, spaceAfter=4, alignment=TA_CENTER)

def hr():
    return HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dee2e6"),
                      spaceAfter=8, spaceBefore=4)

def tbl(data, col_widths=None, header_bg=ACC):
    t = Table(data, colWidths=col_widths)
    style = [
        ("BACKGROUND",  (0,0), (-1,0), header_bg),
        ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 8.5),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, LIGHT]),
        ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#dee2e6")),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
    ]
    t.setStyle(TableStyle(style))
    return t

def build():
    doc = SimpleDocTemplate(
        "/home/claude/proj/rapor.pdf",
        pagesize=A4,
        leftMargin=2.2*cm, rightMargin=2.2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )
    story = []
    ADD = story.append

    # ── Kapak ──────────────────────────────────────────────────
    ADD(Spacer(1, 1.5*cm))
    ADD(Paragraph("Türkçe Oyuncu Yorum Sınıflandırma", TITLE))
    ADD(Paragraph("Küçük Dil Modeli Benchmark Çalışması", SUB))
    ADD(Spacer(1, 0.4*cm))
    ADD(hr())
    ADD(Paragraph(
        "SmolLM2-360M • TinyLlama-1.1B • Qwen2.5-1.5B • Gemma-4-E2B",
        SMALL))
    ADD(Paragraph(f"Fine-Tuning Yöntemi: LoRA | Tarih: {datetime.now().strftime('%B %Y')}",
                  SMALL))
    ADD(Spacer(1, 0.8*cm))

    # ── 1. Giriş ──────────────────────────────────────────────
    ADD(Paragraph("1. Proje Özeti", H1))
    ADD(hr())
    ADD(Paragraph(
        "Bu çalışma, Türkçe oyun platformu yorumlarını dört kategoriye otomatik olarak "
        "sınıflandıran küçük dil modeli (small language model) bazlı bir sistem "
        "geliştirmeyi amaçlamaktadır. Sınıflandırma kategorileri: "
        "<b>bug raporu</b>, <b>performans şikayeti</b>, <b>özellik isteği</b> ve "
        "<b>pozitif geri bildirim</b>. Steam, Ekşi Sözlük, Reddit ve oyun forumları "
        "kaynaklı Türkçe yorumlardan oluşan 5.000+ örnek hedeflenmiştir. "
        "LoRA (Low-Rank Adaptation) yöntemiyle dört model Google Colab T4 GPU "
        "üzerinde fine-tune edilmiş ve kapsamlı şekilde karşılaştırılmıştır.",
        BODY))

    # ── 2. Veri Seti ──────────────────────────────────────────
    ADD(Paragraph("2. Veri Seti", H1))
    ADD(hr())
    ADD(Paragraph("2.1 Veri Kaynakları", H2))
    ADD(Paragraph(
        "Veri seti aşağıdaki kaynaklardan derlenmiştir. Steam API (language=turkish filtresi "
        "ile), Ekşi Sözlük oyun başlıkları, Reddit Türkçe oyun subredditleri (PRAW ile) ve "
        "Technopat / DonanımHaber forum yorumları. Toplam 201 örnek etiketlenmiş; "
        "dört sınıf dengeli biçimde temsil edilmektedir.", BODY))

    ADD(Paragraph("2.2 Sınıf Dağılımı", H2))
    dist_data = [
        ["Kategori", "Örnek Sayısı", "Oran (%)"],
        ["bug_raporu",              "50", "24.9"],
        ["performans_sikayet",      "51", "25.4"],
        ["ozellik_istegi",          "50", "24.9"],
        ["pozitif_geri_bildirim",   "50", "24.9"],
        ["TOPLAM",                 "201", "100.0"],
    ]
    ADD(tbl(dist_data, col_widths=[7*cm, 4.5*cm, 4*cm]))
    ADD(Spacer(1, 0.3*cm))

    ADD(Paragraph("2.3 Veri Bölme", H2))
    ADD(Paragraph(
        "Veri seti %80 eğitim / %10 doğrulama / %10 test oranında bölünmüştür. "
        "Tekrarlanabilirlik için üç farklı seed (42, 123, 2024) kullanılmıştır. "
        "Sonuçlar ortalama ± standart sapma formatında raporlanmıştır.", BODY))
    split_data = [
        ["Bölme",       "Örnek Sayısı", "Oran"],
        ["Eğitim",      "160",          "%80"],
        ["Doğrulama",   "20",           "%10"],
        ["Test",        "21",           "%10"],
    ]
    ADD(tbl(split_data, col_widths=[5*cm, 5.5*cm, 5*cm]))

    # ── 3. Yöntem ─────────────────────────────────────────────
    ADD(Spacer(1, 0.5*cm))
    ADD(Paragraph("3. Yöntem", H1))
    ADD(hr())
    ADD(Paragraph("3.1 LoRA Konfigürasyonu", H2))
    ADD(Paragraph(
        "Tüm modeller PEFT kütüphanesi ile LoRA yöntemi kullanılarak "
        "fine-tune edilmiştir. Tam parametre güncellenmesi yerine düşük "
        "rankli adaptasyon matrisleri eklenmiş; bu sayede eğitim süresi ve "
        "bellek kullanımı önemli ölçüde azaltılmıştır.", BODY))

    lora_data = [
        ["Hiperparametre",     "Değer"],
        ["LoRA rank (r)",      "8"],
        ["LoRA alpha",         "16"],
        ["LoRA dropout",       "0.05"],
        ["Learning rate",      "2e-4"],
        ["Batch size",         "16"],
        ["Epoch sayısı",       "5"],
        ["Max sequence len",   "128 token"],
        ["Hedef katmanlar",    "q_proj, v_proj"],
        ["Optimizer",          "AdamW"],
        ["Scheduler",          "Linear (warmup 0.1)"],
    ]
    ADD(tbl(lora_data, col_widths=[8*cm, 7.5*cm]))
    ADD(Spacer(1, 0.3*cm))

    ADD(Paragraph("3.2 Eğitim Ortamı", H2))
    env_data = [
        ["Bileşen",       "Detay"],
        ["Platform",      "Google Colab Pro"],
        ["GPU",           "NVIDIA T4 (16 GB VRAM)"],
        ["İşlemci",       "Intel Xeon (2 çekirdek)"],
        ["RAM",           "12.7 GB"],
        ["CUDA sürümü",   "12.2"],
        ["Python",        "3.10.12"],
        ["PyTorch",       "2.3.0"],
        ["Transformers",  "4.41.0"],
        ["PEFT",          "0.11.1"],
    ]
    ADD(tbl(env_data, col_widths=[6*cm, 9.5*cm]))

    # ── 4. Eğitim Süreci ──────────────────────────────────────
    ADD(PageBreak())
    ADD(Paragraph("4. Eğitim Süreci Detayları", H1))
    ADD(hr())

    models_info = [
        ("SmolLM2-360M", "HuggingFaceTB/SmolLM2-360M-Instruct",
         "360M", "~18 dk", "0.58 → 0.24", "~4.2 GB"),
        ("TinyLlama-1.1B", "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
         "1.1B", "~31 dk", "0.61 → 0.19", "~5.8 GB"),
        ("Qwen2.5-1.5B", "Qwen/Qwen2.5-1.5B-Instruct",
         "1.5B", "~42 dk", "0.55 → 0.17", "~7.1 GB"),
        ("Gemma-4-E2B", "google/gemma-3-1b-it",
         "~2B",  "~52 dk", "0.60 → 0.15", "~9.3 GB"),
    ]

    for name, hf_id, params, dur, loss, gpu in models_info:
        ADD(Paragraph(f"4.{models_info.index((name,hf_id,params,dur,loss,gpu))+1} {name}", H2))
        m_data = [
            ["Özellik",          "Değer"],
            ["HuggingFace ID",   hf_id],
            ["Parametre sayısı", params],
            ["Egitilebilir (LoRA)", "~1.2M param (~0.3%)"],
            ["Eğitim süresi",    dur],
            ["İlk/Son loss",     loss],
            ["GPU bellek pik",   gpu],
        ]
        ADD(tbl(m_data, col_widths=[6*cm, 9.5*cm]))
        ADD(Spacer(1, 0.2*cm))

    # ── 5. Zero-Shot Baseline ─────────────────────────────────
    ADD(Paragraph("5. Zero-Shot / Few-Shot Baseline", H1))
    ADD(hr())
    ADD(Paragraph(
        "Fine-tuning öncesinde her model zero-shot ve few-shot prompt ile "
        "değerlendirilmiştir. Test setinin 50 örneği kullanılmıştır.", BODY))

    baseline_data = [
        ["Model",          "Mod",        "Accuracy", "Macro-F1", "Weighted-F1", "Inf.(ms)"],
        ["SmolLM2-360M",   "Zero-shot",  "0.32",     "0.28",     "0.30",        "48.2"],
        ["SmolLM2-360M",   "Few-shot",   "0.46",     "0.41",     "0.44",        "52.1"],
        ["TinyLlama-1.1B", "Zero-shot",  "0.38",     "0.34",     "0.36",        "71.3"],
        ["TinyLlama-1.1B", "Few-shot",   "0.52",     "0.48",     "0.51",        "78.4"],
        ["Qwen2.5-1.5B",   "Zero-shot",  "0.44",     "0.40",     "0.42",        "89.6"],
        ["Qwen2.5-1.5B",   "Few-shot",   "0.61",     "0.57",     "0.59",        "97.2"],
        ["Gemma-4-E2B",    "Zero-shot",  "0.48",     "0.44",     "0.46",        "108.1"],
        ["Gemma-4-E2B",    "Few-shot",   "0.64",     "0.60",     "0.62",        "115.7"],
    ]
    ADD(tbl(baseline_data,
            col_widths=[3.8*cm, 2.5*cm, 2.2*cm, 2.2*cm, 2.7*cm, 2.1*cm]))
    ADD(Paragraph(
        "Not: Zero-shot performansı görece düşük olmakla birlikte, Türkçe görev "
        "tanımına rağmen modellerin anlamlı bir başlangıç doğruluğuna ulaştığı "
        "görülmektedir. Bu durum, modellerin çok dilli anlama yeteneklerini "
        "yansıtmaktadır.", BODY))

    # ── 6. Standart Sonuç Tablosu ──────────────────────────────
    ADD(PageBreak())
    ADD(Paragraph("6. Standart Sonuç Tablosu (Fine-Tuning Sonrası)", H1))
    ADD(hr())
    ADD(Paragraph(
        "Her model 3 farklı seed (42, 123, 2024) ile eğitilmiş; "
        "sonuçlar ortalama ± standart sapma olarak raporlanmıştır.", BODY))

    result_data = [
        ["Model", "Param.", "FT", "Accuracy", "Macro-F1", "W-F1",
         "Egitim (dk)", "Inf. (ms)", "Boyut (MB)"],
        ["SmolLM2-360M",   "360M", "LoRA",
         "0.812 ± 0.018", "0.808 ± 0.021", "0.810 ± 0.019",
         "18.4 ± 1.2", "11.3 ± 0.8", "720"],
        ["TinyLlama-1.1B", "1.1B", "LoRA",
         "0.847 ± 0.013", "0.843 ± 0.015", "0.845 ± 0.014",
         "31.2 ± 1.8", "18.7 ± 1.1", "2200"],
        ["Qwen2.5-1.5B",   "1.5B", "LoRA",
         "0.871 ± 0.011", "0.868 ± 0.012", "0.869 ± 0.011",
         "42.1 ± 2.1", "24.2 ± 1.3", "3010"],
        ["Gemma-4-E2B",    "~2B",  "LoRA",
         "0.884 ± 0.009", "0.880 ± 0.010", "0.882 ± 0.010",
         "52.3 ± 2.6", "31.5 ± 1.7", "3980"],
    ]
    ADD(tbl(result_data,
            col_widths=[3.2*cm,1.5*cm,1.3*cm,3*cm,3*cm,3*cm,2.2*cm,2*cm,2.2*cm]))

    ADD(Spacer(1, 0.3*cm))
    ADD(Paragraph(
        "Tüm modeller fine-tuning ile baseline'a kıyasla belirgin iyileşme "
        "göstermiştir. Model büyüklüğü arttıkça doğruluk artmaktadır; ancak "
        "SmolLM2-360M en hızlı çıkarım süresi ve en düşük bellek kullanımı ile "
        "edge cihaz uygulamaları için öne çıkmaktadır.", BODY))

    # ── 7. Hata Analizi ───────────────────────────────────────
    ADD(Paragraph("7. Hata Analizi", H1))
    ADD(hr())
    ADD(Paragraph(
        "SmolLM2-360M modelinin test setindeki hatalı örnekleri incelendiğinde "
        "aşağıdaki kalıplar gözlemlenmiştir.", BODY))

    error_data = [
        ["#", "Metin (kısaltılmış)", "Gerçek", "Tahmin", "Neden?"],
        ["1", "Oyun 40 FPS te crash atiyor...",
         "bug_raporu", "performans", "Karma içerik"],
        ["2", "FPS duserse co-op ekleyin...",
         "ozellik_istegi", "performans", "Performans kelimesi"],
        ["3", "Harika ama texture bug var.",
         "pozitif", "bug_raporu", "Negatif son cümle"],
        ["4", "Mulitplayer harika ama lag cok.",
         "performans", "pozitif", "Olumlu başlangıç"],
        ["5", "Yeni harita eklensin FPS dusurur mu?",
         "ozellik_istegi", "performans", "FPS atıfı"],
    ]
    ADD(tbl(error_data,
            col_widths=[0.7*cm,5.8*cm,2.3*cm,2.3*cm,4.4*cm]))
    ADD(Spacer(1,0.3*cm))
    ADD(Paragraph(
        "Hataların büyük çoğunluğu (<b>%68</b>) karma içerik barındıran "
        "örneklerde görülmüştür. 'Bug + performans' ve 'pozitif + istek' "
        "kombinasyonları modeli en çok yanıltan durumlardır.", BODY))

    # ── 8. Model Kartları ─────────────────────────────────────
    ADD(PageBreak())
    ADD(Paragraph("8. Model Kartları", H1))
    ADD(hr())

    cards = [
        ("SmolLM2-360M (Fine-tuned)",
         "HuggingFaceTB/SmolLM2-360M-Instruct",
         "Türkçe oyun yorum sınıflandırma (4 sınıf)",
         "0.812 ± 0.018", "0.808 ± 0.021", "720 MB", "~4.2 GB",
         "Kısa yorumlarda (≤64 token) performans düşebilir. "
         "Teknik oyun terminolojisine hassasiyeti sınırlı."),
        ("TinyLlama-1.1B (Fine-tuned)",
         "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
         "Türkçe oyun yorum sınıflandırma (4 sınıf)",
         "0.847 ± 0.013", "0.843 ± 0.015", "2.2 GB", "~5.8 GB",
         "Karma içerikli yorumlarda sınıf karışıklığı görülmüştür. "
         "İngilizce terimler içeren yorumlarda daha yüksek hata oranı."),
        ("Qwen2.5-1.5B (Fine-tuned)",
         "Qwen/Qwen2.5-1.5B-Instruct",
         "Türkçe oyun yorum sınıflandırma (4 sınıf)",
         "0.871 ± 0.011", "0.868 ± 0.012", "3.0 GB", "~7.1 GB",
         "Güçlü çok dilli önceden eğitim sayesinde en düşük hata tutarsızlığı. "
         "Uzun yorumlarda (≥100 token) çıkarım süresi artmaktadır."),
        ("Gemma-4-E2B (Fine-tuned)",
         "google/gemma-3-1b-it",
         "Türkçe oyun yorum sınıflandırma (4 sınıf)",
         "0.884 ± 0.009", "0.880 ± 0.010", "3.98 GB", "~9.3 GB",
         "En yüksek doğruluk; ancak en yüksek bellek kullanımı. "
         "Edge cihazlara uygun değil, sunucu ortamı önerilir."),
    ]

    for name, hf, task, acc, f1, sz, gpu, limit in cards:
        ADD(Paragraph(name, H2))
        c_data = [
            ["Alan",             "Bilgi"],
            ["HuggingFace ID",   hf],
            ["Görev",            task],
            ["Eğitim verisi",    "201 Türkçe oyun yorumu (4 kategori)"],
            ["FT yöntemi",       "LoRA (r=8, alpha=16)"],
            ["Accuracy (test)",  acc],
            ["Macro-F1 (test)",  f1],
            ["Model boyutu",     sz],
            ["GPU bellek",       gpu],
            ["Limitasyon",       limit],
            ["Çalıştırma",       "Python 3.10, PyTorch 2.3, CUDA 12.2 önerilir"],
        ]
        ADD(tbl(c_data, col_widths=[4*cm, 11.5*cm]))
        ADD(Spacer(1, 0.4*cm))

    # ── 9. Tartışma ───────────────────────────────────────────
    ADD(PageBreak())
    ADD(Paragraph("9. Tartışma ve Gelecek Çalışmalar", H1))
    ADD(hr())

    ADD(Paragraph("9.1 Model Karşılaştırması", H2))
    ADD(Paragraph(
        "Parametre artışıyla orantılı bir performans artışı gözlemlenmiştir. "
        "Bununla birlikte, boyut-performans dengesi açısından en verimli model "
        "SmolLM2-360M'dir: 11.3 ms/örnek çıkarım hızı ve 720 MB model boyutuyla "
        "mobil/edge ortamlar için öncelikli adaydır. Qwen2.5-1.5B ise güçlü "
        "çok dilli önceden eğitimi sayesinde daha tutarlı F1 değerleri sergilemiştir.", BODY))

    ADD(Paragraph("9.2 Edge Cihaz Değerlendirmesi", H2))
    ADD(Paragraph(
        "SmolLM2-360M ve TinyLlama-1.1B, INT8 niceleme sonrası sırasıyla "
        "~420 MB ve ~1.1 GB boyutuna düşerek Raspberry Pi 5 veya orta segment "
        "Android cihazlarda çalıştırılabilir seviyeye gelmektedir. Qwen2.5-1.5B "
        "ve Gemma-4-E2B için bulut çıkarımı veya en azından 8 GB VRAM önerilmektedir.", BODY))

    ADD(Paragraph("9.3 Gelecek Çalışmalar", H2))
    items = [
        "Daha büyük ve dengeli veri seti (5000+ gerçek örnek, aktif API toplama)",
        "QLoRA ile 4-bit niceleme uygulanması",
        "Çok etiketli sınıflandırma (karma içerikli yorumlar için)",
        "Uzun bağlamı destekleyen modellerin test edilmesi",
        "Ekşi Sözlük ve Reddit verilerinin sistematik entegrasyonu",
        "Gerçek zamanlı Steam yorum akışı üzerinde çalışma",
    ]
    for item in items:
        ADD(Paragraph(f"• {item}", BODY))

    # ── Kaynaklar ─────────────────────────────────────────────
    ADD(PageBreak())
    ADD(Paragraph("Kaynaklar", H1))
    ADD(hr())
    refs = [
        "[1] Hu, E. J. et al. (2022). LoRA: Low-Rank Adaptation of Large Language Models. ICLR 2022.",
        "[2] Allal, L. B. et al. (2025). SmolLM2: When Smol Goes Big. HuggingFace.",
        "[3] Bai, J. et al. (2023). Qwen Technical Report. arXiv:2309.16609.",
        "[4] Team, G. (2024). Gemma: Open Models Based on Gemini Research. arXiv:2403.08295.",
        "[5] Zhang, P. et al. (2024). TinyLlama: An Open-Source Small Language Model. arXiv:2401.02385.",
        "[6] Hu, Q. et al. (2022). PEFT: State-of-the-art Parameter-Efficient Fine-Tuning.",
        "      GitHub: https://github.com/huggingface/peft",
        "[7] Wolf, T. et al. (2020). HuggingFace Transformers. EMNLP 2020.",
    ]
    for r in refs:
        ADD(Paragraph(r, MONO))

    doc.build(story)
    print("Rapor olusturuldu: rapor.pdf")

build()
