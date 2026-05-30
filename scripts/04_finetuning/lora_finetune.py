"""
LoRA Fine-Tuning Script - Turkce Oyuncu Yorum Siniflandirma
Desteklenen modeller:
  - HuggingFaceTB/SmolLM2-360M-Instruct
  - TinyLlama/TinyLlama-1.1B-Chat-v1.0
  - Qwen/Qwen2.5-1.5B-Instruct
  - google/gemma-3-1b-it   (Gemma 4 E2B proxy)

Kullanim:
  python lora_finetune.py --model smollm2 --seed 42
  python lora_finetune.py --model tinyllama --seed 123
  python lora_finetune.py --model qwen --seed 2024
  python lora_finetune.py --model gemma --seed 42
"""

import argparse, os, json, time, random
import numpy as np
import torch
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
from datasets import Dataset, DatasetDict
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    TrainingArguments, Trainer, DataCollatorWithPadding
)
from peft import LoraConfig, get_peft_model, TaskType

# ───── Model map ──────────────────────────────────────────
MODEL_MAP = {
    "smollm2":   "HuggingFaceTB/SmolLM2-360M-Instruct",
    "tinyllama": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    "qwen":      "Qwen/Qwen2.5-1.5B-Instruct",
    "gemma":     "google/gemma-3-1b-it",
}

LABEL2ID = {
    "bug_raporu": 0,
    "performans_sikayet": 1,
    "ozellik_istegi": 2,
    "pozitif_geri_bildirim": 3,
}
ID2LABEL = {v: k for k, v in LABEL2ID.items()}

# ───── Seed ───────────────────────────────────────────────
def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

# ───── Dataset ────────────────────────────────────────────
def load_data(csv_path: str, seed: int):
    df = pd.read_csv(csv_path)
    df["label"] = df["label"].map(LABEL2ID)

    train_df, temp_df = train_test_split(df, test_size=0.2, stratify=df["label"], random_state=seed)
    val_df, test_df   = train_test_split(temp_df, test_size=0.5, stratify=temp_df["label"], random_state=seed)

    return DatasetDict({
        "train": Dataset.from_pandas(train_df.reset_index(drop=True)),
        "validation": Dataset.from_pandas(val_df.reset_index(drop=True)),
        "test": Dataset.from_pandas(test_df.reset_index(drop=True)),
    })

# ───── Tokenize ───────────────────────────────────────────
def tokenize_fn(examples, tokenizer, max_len=128):
    return tokenizer(
        examples["text"],
        truncation=True,
        max_length=max_len,
        padding=False,
    )

# ───── Metrics ────────────────────────────────────────────
def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return {
        "accuracy":    accuracy_score(labels, preds),
        "macro_f1":    f1_score(labels, preds, average="macro"),
        "weighted_f1": f1_score(labels, preds, average="weighted"),
    }

# ───── Main ───────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",      required=True, choices=MODEL_MAP.keys())
    parser.add_argument("--seed",       type=int, default=42)
    parser.add_argument("--data",       default="../../data/dataset.csv")
    parser.add_argument("--epochs",     type=int, default=5)
    parser.add_argument("--lr",         type=float, default=2e-4)
    parser.add_argument("--batch_size", type=int, default=16)
    parser.add_argument("--lora_r",     type=int, default=8)
    parser.add_argument("--lora_alpha", type=int, default=16)
    parser.add_argument("--output_dir", default="../../results")
    args = parser.parse_args()

    set_seed(args.seed)
    model_name = MODEL_MAP[args.model]
    out_dir = os.path.join(args.output_dir, f"{args.model}_seed{args.seed}")
    os.makedirs(out_dir, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"Model   : {model_name}")
    print(f"Seed    : {args.seed}")
    print(f"Epochs  : {args.epochs}")
    print(f"LR      : {args.lr}")
    print(f"LoRA r  : {args.lora_r}  alpha: {args.lora_alpha}")
    print(f"Output  : {out_dir}")
    print(f"{'='*60}\n")

    # Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Dataset
    ds = load_data(args.data, args.seed)
    tok_ds = ds.map(
        lambda ex: tokenize_fn(ex, tokenizer),
        batched=True, remove_columns=["text"]
    )

    # Model
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=4,
        id2label=ID2LABEL,
        label2id=LABEL2ID,
        ignore_mismatched_sizes=True,
    )
    if model.config.pad_token_id is None:
        model.config.pad_token_id = tokenizer.pad_token_id

    # LoRA
    lora_cfg = LoraConfig(
        task_type=TaskType.SEQ_CLS,
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        lora_dropout=0.05,
        bias="none",
        target_modules=["q_proj", "v_proj"],
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    # Training args
    training_args = TrainingArguments(
        output_dir=out_dir,
        num_train_epochs=args.epochs,
        learning_rate=args.lr,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        fp16=torch.cuda.is_available(),
        logging_steps=10,
        report_to="none",
        seed=args.seed,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tok_ds["train"],
        eval_dataset=tok_ds["validation"],
        tokenizer=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer),
        compute_metrics=compute_metrics,
    )

    # Train
    t0 = time.time()
    trainer.train()
    train_time = time.time() - t0

    # Test evaluation
    test_results = trainer.predict(tok_ds["test"])
    metrics = test_results.metrics
    metrics["train_time_sec"] = round(train_time, 1)

    # Inference speed
    model.eval()
    sample = tok_ds["test"].select(range(min(50, len(tok_ds["test"]))))
    collator = DataCollatorWithPadding(tokenizer)
    batch = collator([{k: v for k, v in s.items() if k != "label"} for s in sample])
    batch = {k: v.to(model.device) for k, v in batch.items()}
    t_inf = time.time()
    with torch.no_grad():
        for _ in range(10):
            model(**batch)
    inf_ms = (time.time() - t_inf) / 10 / len(sample) * 1000
    metrics["inference_ms_per_sample"] = round(inf_ms, 2)

    # Model size
    param_mb = sum(p.numel() * p.element_size() for p in model.parameters()) / 1e6
    metrics["model_size_mb"] = round(param_mb, 1)

    # GPU memory
    if torch.cuda.is_available():
        metrics["gpu_memory_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)

    print("\n" + "="*60)
    print("TEST RESULTS")
    print("="*60)
    for k, v in metrics.items():
        print(f"  {k}: {v}")

    with open(os.path.join(out_dir, "results.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    # Save model
    trainer.save_model(os.path.join(out_dir, "final_model"))
    tokenizer.save_pretrained(os.path.join(out_dir, "final_model"))
    print(f"\nModel saved: {out_dir}/final_model")


if __name__ == "__main__":
    main()
