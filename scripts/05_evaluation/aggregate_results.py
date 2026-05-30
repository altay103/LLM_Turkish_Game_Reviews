"""
Sonuc Tablosu Olusturucu
Tum model sonuclarini tek tabloda gosterir.
Kullanim: python aggregate_results.py
"""
import json, os, glob
import pandas as pd

RESULTS_DIR = "../../results"

MODEL_INFO = {
    "smollm2":   {"full_name": "SmolLM2-360M",    "params": "360M",  "ft": "LoRA"},
    "tinyllama": {"full_name": "TinyLlama-1.1B",  "params": "1.1B",  "ft": "LoRA"},
    "qwen":      {"full_name": "Qwen2.5-1.5B",    "params": "1.5B",  "ft": "LoRA"},
    "gemma":     {"full_name": "Gemma-4-E2B",      "params": "2B",    "ft": "LoRA"},
}

SEEDS = [42, 123, 2024]

def load_seed_results(model_key):
    rows = []
    for seed in SEEDS:
        path = os.path.join(RESULTS_DIR, f"{model_key}_seed{seed}", "results.json")
        if os.path.exists(path):
            with open(path) as f:
                r = json.load(f)
            rows.append(r)
    return rows

def agg(values):
    import statistics
    if not values:
        return "N/A"
    if len(values) == 1:
        return f"{values[0]:.3f}"
    return f"{statistics.mean(values):.3f} ± {statistics.stdev(values):.3f}"

def main():
    rows = []
    for key, info in MODEL_INFO.items():
        seed_results = load_seed_results(key)
        if not seed_results:
            print(f"[!] {key} icin sonuc bulunamadi, atlaniyor.")
            continue

        row = {
            "Model":            info["full_name"],
            "Parametreler":     info["params"],
            "FT Yontemi":       info["ft"],
            "Accuracy":         agg([r.get("test_accuracy", r.get("accuracy", 0)) for r in seed_results]),
            "Macro-F1":         agg([r.get("test_macro_f1", r.get("macro_f1", 0)) for r in seed_results]),
            "Weighted-F1":      agg([r.get("test_weighted_f1", r.get("weighted_f1", 0)) for r in seed_results]),
            "Egitim Suresi (dk)": agg([r.get("train_time_sec", 0)/60 for r in seed_results]),
            "Inference (ms/ornek)": agg([r.get("inference_ms_per_sample", 0) for r in seed_results]),
            "Model Boyutu (MB)": seed_results[0].get("model_size_mb", "N/A"),
            "GPU Bellek (GB)":   seed_results[0].get("gpu_memory_gb", "N/A"),
        }
        rows.append(row)

    if not rows:
        print("Hic sonuc bulunamadi. Once modelleri egitip evaluate.py calistirin.")
        return

    df = pd.DataFrame(rows)
    print("\n" + "="*100)
    print("STANDART SONUC TABLOSU")
    print("="*100)
    print(df.to_string(index=False))
    print("="*100)

    df.to_csv(os.path.join(RESULTS_DIR, "summary_table.csv"), index=False)
    df.to_markdown(os.path.join(RESULTS_DIR, "summary_table.md"), index=False)
    print(f"\nTablo kaydedildi: {RESULTS_DIR}/summary_table.csv")

if __name__ == "__main__":
    main()
