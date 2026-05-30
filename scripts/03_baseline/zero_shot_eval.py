"""
Zero-Shot / Few-Shot Baseline Degerlendirme
Kullanim:
  python zero_shot_eval.py --model smollm2 --mode zero_shot
  python zero_shot_eval.py --model qwen     --mode few_shot
"""
import argparse, json, time
import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM

MODEL_MAP = {
    "smollm2":   "HuggingFaceTB/SmolLM2-360M-Instruct",
    "tinyllama": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    "qwen":      "Qwen/Qwen2.5-1.5B-Instruct",
    "gemma":     "google/gemma-3-1b-it",
}

LABELS = ["bug_raporu", "performans_sikayet", "ozellik_istegi", "pozitif_geri_bildirim"]

ZERO_SHOT_PROMPT = """Asagidaki Turkce oyun yorumunu 4 kategoriden birine siniflandir:
- bug_raporu: Oyundaki hata ve cokme sorunlari
- performans_sikayet: FPS dusme, lag, optimizasyon sorunlari
- ozellik_istegi: Oyuna eklenmesini istedigi yeni ozellikler
- pozitif_geri_bildirim: Oyun hakkinda olumlu yorumlar

Yorum: {text}

Sadece kategori adini yaz, baska hicbir sey yazma:"""

FEW_SHOT_PROMPT = """Asagidaki Turkce oyun yorumlarini kategorilere gore siniflandir.

Ornekler:
Yorum: "Oyun crash atiyor hic acilmiyor." -> bug_raporu
Yorum: "FPS surekli dusuyor optimizasyon yok." -> performans_sikayet
Yorum: "Co-op modu eklensin arkadaslarla oynayalim." -> ozellik_istegi
Yorum: "Harika bir oyun cok begendim." -> pozitif_geri_bildirim

Siniflandirilacak yorum: {text}

Sadece kategori adini yaz:"""


def predict_label(text, pipe, prompt_template):
    prompt = prompt_template.format(text=text)
    out = pipe(prompt, max_new_tokens=20, do_sample=False, temperature=None, top_p=None)
    response = out[0]["generated_text"][len(prompt):].strip().lower()
    for label in LABELS:
        if label in response:
            return label
    # fallback: en uzun overlap
    scores = {l: sum(w in response for w in l.split("_")) for l in LABELS}
    return max(scores, key=scores.get)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, choices=MODEL_MAP.keys())
    parser.add_argument("--mode",  default="zero_shot", choices=["zero_shot", "few_shot"])
    parser.add_argument("--data",  default="../../data/dataset.csv")
    parser.add_argument("--seed",  type=int, default=42)
    parser.add_argument("--n_test", type=int, default=50)
    parser.add_argument("--output_dir", default="../../results")
    args = parser.parse_args()

    import os
    os.makedirs(args.output_dir, exist_ok=True)

    model_name = MODEL_MAP[args.model]
    prompt_template = ZERO_SHOT_PROMPT if args.mode == "zero_shot" else FEW_SHOT_PROMPT

    print(f"Model: {model_name}")
    print(f"Mode : {args.mode}")

    # Load test subset
    df = pd.read_csv(args.data)
    _, test_df = train_test_split(df, test_size=0.2, stratify=df["label"], random_state=args.seed)
    test_df, _ = train_test_split(test_df, test_size=0.5, stratify=test_df["label"], random_state=args.seed)
    test_df = test_df.sample(min(args.n_test, len(test_df)), random_state=args.seed).reset_index(drop=True)

    # Load model
    device = 0 if torch.cuda.is_available() else -1
    pipe = pipeline(
        "text-generation",
        model=model_name,
        device=device,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    )

    # Inference
    preds, truths = [], []
    t0 = time.time()
    for _, row in test_df.iterrows():
        pred = predict_label(row["text"], pipe, prompt_template)
        preds.append(pred)
        truths.append(row["label"])
    elapsed = time.time() - t0

    acc        = accuracy_score(truths, preds)
    macro_f1   = f1_score(truths, preds, average="macro", labels=LABELS, zero_division=0)
    weighted_f1= f1_score(truths, preds, average="weighted", labels=LABELS, zero_division=0)
    inf_ms     = elapsed / len(test_df) * 1000

    results = {
        "model": args.model,
        "mode": args.mode,
        "n_test": len(test_df),
        "accuracy": round(acc, 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "inference_ms_per_sample": round(inf_ms, 2),
    }

    print("\nRESULTS:")
    for k, v in results.items():
        print(f"  {k}: {v}")

    out_path = f"{args.output_dir}/{args.model}_{args.mode}_baseline.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nKaydedildi: {out_path}")


if __name__ == "__main__":
    main()
