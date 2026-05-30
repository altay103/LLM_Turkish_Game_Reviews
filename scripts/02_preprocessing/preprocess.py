"""
Veri On Isleme ve 80/10/10 Bolme (3 farkli seed)
Kullanim: python preprocess.py
"""
import pandas as pd
import os, re
from sklearn.model_selection import train_test_split

SEEDS = [42, 123, 2024]
DATA_DIR = "../../data"

def clean_text(text: str) -> str:
    text = str(text).strip()
    text = re.sub(r'\s+', ' ', text)
    text = text.replace('\n', ' ').replace('\r', '')
    return text

def split_and_save(df, seed):
    train_df, temp_df = train_test_split(
        df, test_size=0.20, stratify=df["label"], random_state=seed
    )
    val_df, test_df = train_test_split(
        temp_df, test_size=0.50, stratify=temp_df["label"], random_state=seed
    )
    out_dir = os.path.join(DATA_DIR, f"splits_seed{seed}")
    os.makedirs(out_dir, exist_ok=True)
    train_df.to_csv(f"{out_dir}/train.csv", index=False)
    val_df.to_csv(f"{out_dir}/val.csv",   index=False)
    test_df.to_csv(f"{out_dir}/test.csv", index=False)
    print(f"  Seed {seed}: train={len(train_df)} val={len(val_df)} test={len(test_df)}")
    return train_df, val_df, test_df

def main():
    df = pd.read_csv(os.path.join(DATA_DIR, "dataset.csv"))
    print(f"Ham veri: {len(df)} ornek")

    # Temizleme
    df["text"]  = df["text"].apply(clean_text)
    df = df.drop_duplicates(subset=["text"]).reset_index(drop=True)
    df = df[df["text"].str.len() > 10].reset_index(drop=True)
    print(f"Temizleme sonrasi: {len(df)} ornek")

    # Sinif dagilimi
    print("\nSinif dagilimi:")
    for label, count in df["label"].value_counts().items():
        print(f"  {label}: {count} ({count/len(df)*100:.1f}%)")

    # Bölme (3 seed)
    print("\nVeri bolme:")
    for seed in SEEDS:
        split_and_save(df, seed)

    # Istatistik
    df["text_len"] = df["text"].str.split().str.len()
    print(f"\nOrtalama token uzunlugu: {df['text_len'].mean():.1f}")
    print(f"Max token uzunlugu    : {df['text_len'].max()}")
    print(f"Medyan token uzunlugu : {df['text_len'].median():.0f}")

    # Temiz dataset kaydet
    df.drop(columns=["text_len"]).to_csv(
        os.path.join(DATA_DIR, "dataset_clean.csv"), index=False
    )
    print("\nTemiz dataset kaydedildi: data/dataset_clean.csv")

if __name__ == "__main__":
    main()
