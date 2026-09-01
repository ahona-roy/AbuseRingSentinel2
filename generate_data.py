"""
Data Generation Script: Generates Train and Held-Out Benchmark Test Datasets.
"""

import os
import datetime
import pandas as pd
from src.generator.synthetic_generator import SyntheticDataGenerator

def main():
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(data_dir, exist_ok=True)
    
    print("=" * 70)
    print("[+] ABUSE-RING SENTINEL: SYNTHETIC DATA GENERATION PIPELINE")
    print("=" * 70)
    
    # 1. Generate Training Dataset (Simulating 10 days of FinTech activity)
    print("\n[1/2] Generating Training Stream with Injected Fraud Rings...")
    gen_train = SyntheticDataGenerator(random_seed=42)
    df_train, train_rings = gen_train.generate_full_dataset(
        num_legit_users=1500,
        num_legit_txns=6000,
        num_device_farms=8,
        num_cashout_rings=6,
        num_card_testing_rings=6,
        num_rto_rings=6,
        start_time=datetime.datetime(2026, 8, 1, 0, 0, 0)
    )
    
    train_path = os.path.join(data_dir, "train_transactions.csv")
    df_train.to_csv(train_path, index=False)
    print(f"  -> Saved {len(df_train):,} training transactions to: {train_path}")
    print(f"  -> Legitimate: {(df_train['is_fraud'] == 0).sum():,} | Fraudulent Ring Txns: {(df_train['is_fraud'] == 1).sum():,}")
    print(f"  -> Injected Abuse Rings: {len(train_rings)}")

    # 2. Generate Held-Out Test Benchmark (Different seed, different users/devices)
    print("\n[2/2] Generating Held-Out Benchmark Test Set (Strictly Unseen)...")
    gen_test = SyntheticDataGenerator(random_seed=1337)
    df_test, test_rings = gen_test.generate_full_dataset(
        num_legit_users=800,
        num_legit_txns=2500,
        num_device_farms=4,
        num_cashout_rings=3,
        num_card_testing_rings=3,
        num_rto_rings=3,
        start_time=datetime.datetime(2026, 8, 15, 0, 0, 0)
    )
    
    test_path = os.path.join(data_dir, "test_benchmark.csv")
    df_test.to_csv(test_path, index=False)
    print(f"  -> Saved {len(df_test):,} held-out test transactions to: {test_path}")
    print(f"  -> Legitimate: {(df_test['is_fraud'] == 0).sum():,} | Fraudulent Ring Txns: {(df_test['is_fraud'] == 1).sum():,}")
    print(f"  -> Injected Test Abuse Rings: {len(test_rings)}")

    print("\n" + "=" * 70)
    print("[SUCCESS] DATA GENERATION COMPLETE: Benchmark splits ready for Sentinel Pipeline.")
    print("=" * 70)

if __name__ == "__main__":
    main()
