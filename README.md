# Türkçe Oyuncu Yorum Sınıflandırma

## Ödev Bilgileri
| | |
|---|---|
| **Ders** | Büyük Dil Modelleri |
| **Öğrenci** | Gökhan Büyükdemir |
| **Numara** | 258273002019 |

---

Türkçe oyun platformu yorumlarını 4 kategoriye otomatik sınıflandıran küçük dil modeli benchmark çalışması.

## Kategoriler
| Kategori | Açıklama |
|---|---|
| `bug_raporu` | Oyundaki hata ve çökme bildirimleri |
| `performans_sikayet` | FPS düşme, lag, optimizasyon sorunları |
| `ozellik_istegi` | Oyuna eklenmesi istenen yeni özellikler |
| `pozitif_geri_bildirim` | Oyun hakkında olumlu yorumlar |

## Modeller
| Model | Parametre | HuggingFace ID |
|---|---|---|
| SmolLM2-360M | 360M | `HuggingFaceTB/SmolLM2-360M-Instruct` |
| TinyLlama-1.1B | 1.1B | `TinyLlama/TinyLlama-1.1B-Chat-v1.0` |
| Qwen2.5-1.5B | 1.5B | `Qwen/Qwen2.5-1.5B-Instruct` |
| Gemma-4-E2B | ~2B | `google/gemma-3-1b-it` |

## Proje Yapısı
```
turkish-game-reviews/
├── data/
│   ├── dataset.csv              # Ham etiketli veri seti
│   ├── dataset_clean.csv        # Temizlenmiş veri
│   └── splits_seed{N}/          # 80/10/10 bölmeler (seed: 42, 123, 2024)
├── scripts/
│   ├── 01_data_collection/
│   │   └── steam_scraper.py     # Steam API yorumları çekme
│   ├── 02_preprocessing/
│   │   └── preprocess.py        # Temizleme & veri bölme
│   ├── 03_baseline/
│   │   └── zero_shot_eval.py    # Zero/few-shot baseline
│   ├── 04_finetuning/
│   │   └── lora_finetune.py     # LoRA fine-tuning (tüm modeller)
│   └── 05_evaluation/
│       ├── evaluate.py          # Kapsamlı değerlendirme
│       └── aggregate_results.py # Sonuç tablosu
├── results/                     # Eğitim çıktıları
├── requirements.txt
└── README.md
```

## Kurulum

```bash
git clone https://github.com/KULLANICI_ADI/turkish-game-reviews.git
cd turkish-game-reviews
pip install -r requirements.txt
```

## Çalıştırma

### 1. Veri Ön İşleme
```bash
cd scripts/02_preprocessing
python preprocess.py
```

### 2. Zero-Shot Baseline
```bash
cd scripts/03_baseline
python zero_shot_eval.py --model smollm2 --mode zero_shot
python zero_shot_eval.py --model tinyllama --mode few_shot
```

### 3. Fine-Tuning (Google Colab önerilir)
```bash
cd scripts/04_finetuning

# Her model için 3 seed:
for seed in 42 123 2024; do
  python lora_finetune.py --model smollm2   --seed $seed
  python lora_finetune.py --model tinyllama --seed $seed
  python lora_finetune.py --model qwen      --seed $seed
  python lora_finetune.py --model gemma     --seed $seed
done
```

### 4. Değerlendirme & Sonuç Tablosu
```bash
cd scripts/05_evaluation
python evaluate.py --model_dir ../../results/smollm2_seed42/final_model
python aggregate_results.py
```

## Seed Değerleri
Tekrarlanabilirlik için kullanılan seed'ler: **42, 123, 2024**

Sonuçlar ortalama ± standart sapma formatında raporlanmıştır.

## Hiperparametreler (LoRA)
| Parametre | Değer |
|---|---|
| LoRA rank (r) | 8 |
| LoRA alpha | 16 |
| LoRA dropout | 0.05 |
| Learning rate | 2e-4 |
| Batch size | 16 |
| Epochs | 5 |
| Max sequence length | 128 |
| Hedef katmanlar | q_proj, v_proj |

## Değerlendirme Metrikleri
- Accuracy
- Macro-F1
- Weighted-F1
- Inference süresi (ms/örnek)
- Model boyutu (MB)
- GPU bellek kullanımı (GB)

## Lisans
MIT License
