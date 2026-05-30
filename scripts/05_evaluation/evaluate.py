"""
Kapsamli Degerlendirme Scripti
- Accuracy, Macro-F1, Weighted-F1
- Inference suresi (ms/ornek)
- Model boyutu (MB)
- GPU bellek kullanimi (GB)
- Hata analizi (ilk 10 yanlis siniflandirma)

Kullanim:
  python evaluate.py --model_dir ../../results/smollm2_seed42/final_model --data ../../data/dataset.csv --seed 42
"""
import argparse, json, os, time
import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, f1_score, classification_report, confusion_matrix
)
from transformers import AutoTokenizer, AutoModelForSequenceClassification

LABEL2ID = {
    "bug_raporu": 0,
    "performans_sikayet": 1,
    "ozellik_istegi": 2,
    "pozitif_geri_bildirim": 3,
}
ID2LABEL = {v: k for k, v in LABEL2ID.items()}


def load_test(csv_path, seed):
    df = pd.read_csv(csv_path)
    _, temp = train_test_split(df, test_size=0.2, stratify=df["label"], random_state=seed)
    _, test = train_test_split(temp, test_size=0.5, stratify=temp["label"], random_state=seed)
    test["label_id"] = test["label"].map(LABEL2ID)
    return test.reset_index(drop=True)


def predict(model, tokenizer, texts, batch_size=32, device="cpu"):
    model.eval()
    all_preds = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i: i + batch_size]
        enc = tokenizer(batch, padding=True, truncation=True, max_length=128, return_tensors="pt")
        enc = {k: v.to(device) for k, v in enc.items()}
        with torch.no_grad():
            logits = model(**enc).logits
        all_preds.extend(logits.argmax(-1).cpu().numpy().tolist())
    return all_preds


def measure_inference_speed(model, tokenizer, texts, device, n_runs=5):
    sample = texts[:min(20, len(texts))]
    enc = tokenizer(sample, padding=True, truncation=True, max_length=128, return_tensors="pt")
    enc = {k: v.to(device) for k, v in enc.items()}
    model.eval()
    # warm up
    with torch.no_grad():
        model(**enc)
    t0 = time.time()
    with torch.no_grad():
        for _ in range(n_runs):
            model(**enc)
    elapsed = (time.time() - t0) / n_runs
    return elapsed / len(sample) * 1000  # ms per sample


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_dir", required=True)
    parser.add_argument("--data",      default="../../data/dataset.csv")
    parser.add_argument("--seed",      type=int, default=42)
    parser.add_argument("--output",    default="evaluation_results.json")
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()

    print(f"Model dizini: {args.model_dir}")
    print(f"Cihaz: {device}")

    tokenizer = AutoTokenizer.from_pretrained(args.model_dir)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForSequenceClassification.from_pretrained(args.model_dir)
    model.to(device)
    model.eval()

    test_df = load_test(args.data, args.seed)
    texts  = test_df["text"].tolist()
    labels = test_df["label_id"].tolist()

    preds = predict(model, tokenizer, texts, device=device)

    # Metrikler
    acc         = accuracy_score(labels, preds)
    macro_f1    = f1_score(labels, preds, average="macro")
    weighted_f1 = f1_score(labels, preds, average="weighted")

    # Inference hizi
    inf_ms = measure_inference_speed(model, tokenizer, texts, device)

    # Model boyutu
    param_mb = sum(p.numel() * p.element_size() for p in model.parameters()) / 1e6

    # GPU bellek
    gpu_gb = 0.0
    if torch.cuda.is_available():
        gpu_gb = torch.cuda.max_memory_allocated() / 1e9

    # Hata analizi
    errors = []
    for i, (true, pred) in enumerate(zip(labels, preds)):
        if true != pred:
            errors.append({
                "text": texts[i],
                "true_label": ID2LABEL[true],
                "pred_label": ID2LABEL[pred],
            })

    print("\n" + "="*60)
    print("DEGERLENDIRME SONUCLARI")
    print("="*60)
    print(f"  Accuracy         : {acc:.4f}")
    print(f"  Macro-F1         : {macro_f1:.4f}")
    print(f"  Weighted-F1      : {weighted_f1:.4f}")
    print(f"  Inference (ms)   : {inf_ms:.2f}")
    print(f"  Model boyutu (MB): {param_mb:.1f}")
    print(f"  GPU bellek (GB)  : {gpu_gb:.2f}")
    print(f"  Hatali ornek     : {len(errors)} / {len(labels)}")

    print("\nClassification Report:")
    print(classification_report(labels, preds,
                                target_names=list(LABEL2ID.keys()),
                                zero_division=0))

    print("\nIlk 5 Hatali Ornek:")
    for i, e in enumerate(errors[:5], 1):
        print(f"  [{i}] Gercek: {e['true_label']}")
        print(f"       Tahmin: {e['pred_label']}")
        print(f"       Metin : {e['text'][:80]}...")
        print()

    results = {
        "accuracy":    round(acc, 4),
        "macro_f1":    round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "inference_ms_per_sample": round(inf_ms, 2),
        "model_size_mb": round(param_mb, 1),
        "gpu_memory_gb": round(gpu_gb, 2),
        "n_test": len(labels),
        "n_errors": len(errors),
        "error_examples": errors[:10],
    }

    out_path = os.path.join(args.model_dir, args.output)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Sonuclar kaydedildi: {out_path}")


if __name__ == "__main__":
    main()
