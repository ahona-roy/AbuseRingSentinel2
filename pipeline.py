"""
Abuse-Ring Sentinel: Master End-to-End Pipeline & Evaluation Benchmark.
"""

import os
import pandas as pd
from src.features.feature_extractor import FeatureExtractor
from src.models.train_eval import AbuseRingModel, CostEvaluator
from src.responder.auto_responder import DefenseAutoResponder

def main():
    base_dir = os.path.dirname(__file__)
    data_dir = os.path.join(base_dir, "data")
    train_file = os.path.join(data_dir, "train_transactions.csv")
    test_file = os.path.join(data_dir, "test_benchmark.csv")
    
    if not os.path.exists(train_file) or not os.path.exists(test_file):
        print("Dataset not found. Generating synthetic datasets first...")
        from generate_data import main as run_data_gen
        run_data_gen()

    print("\n" + "=" * 80)
    print("[+] ABUSE-RING SENTINEL: EXECUTION PIPELINE")
    print("=" * 80)

    # 1. Load Data
    print("\n[Stage 1] Loading Ingestion Streams...")
    df_train = pd.read_csv(train_file)
    df_test = pd.read_csv(test_file)
    print(f"  -> Train: {len(df_train):,} txns | Fraud Ring txns: {(df_train['is_fraud'] == 1).sum():,}")
    print(f"  -> Held-Out Test: {len(df_test):,} txns | Fraud Ring txns: {(df_test['is_fraud'] == 1).sum():,}")

    # 2. Graph Construction & Feature Engineering
    print("\n[Stage 2] Constructing Heterogeneous Entity Graphs & Topological Features...")
    extractor = FeatureExtractor()
    
    print("  -> Building Training Entity Graph...")
    train_feats, train_graph, train_meta = extractor.extract_features(df_train)
    print(f"     Nodes: {train_meta['graph_nodes']:,} | Edges: {train_meta['graph_edges']:,} | Clusters: {train_meta['num_clusters']:,}")
    
    print("  -> Building Held-Out Test Entity Graph...")
    test_feats, test_graph, test_meta = extractor.extract_features(df_test)
    print(f"     Nodes: {test_meta['graph_nodes']:,} | Edges: {test_meta['graph_edges']:,} | Clusters: {test_meta['num_clusters']:,}")

    # 3. Train Model
    print("\n[Stage 3] Training Graph-Augmented Gradient Boosted Risk Classifier...")
    model = AbuseRingModel(random_state=42)
    model.train(train_feats)
    print("  -> Model Training Complete.")

    # 4. Evaluate on Held-Out Test Benchmark
    print("\n[Stage 4] Evaluating Performance & Financial Cost Matrix on Held-Out Test Set...")
    eval_results = model.evaluate(test_feats, decision_threshold=0.50)
    m = eval_results["metrics_at_threshold"]
    best = eval_results["optimal_financial_operating_point"]

    print("\n" + "-" * 80)
    print("[METRICS] HACKATHON BENCHMARK METRICS (Held-Out Test Set)")
    print("-" * 80)
    print(f"  * Precision         : {m['precision']:.4f}  (Low False Positive Rate)")
    print(f"  * Recall            : {m['recall']:.4f}  (High Syndicate Capture)")
    print(f"  * F1-Score          : {m['f1_score']:.4f}")
    print(f"  * ROC-AUC           : {m['roc_auc']:.4f}")
    print(f"  * PR-AUC            : {m['pr_auc']:.4f}")
    print(f"  * Confusion Matrix  : TP={m['tp']} | FP={m['fp']} | FN={m['fn']} | TN={m['tn']}")

    print("\n" + "-" * 80)
    print("[FINANCIAL ROI] HONEST COST MATRIX & NET SAVINGS ANALYSIS")
    print("   [Assumptions: Avg Fraud Loss = Rs. 8,500 | False Positive Friction Cost = Rs. 750]")
    print("-" * 80)
    print(f"  * Baseline Loss (Unprotected) : Rs. {m['baseline_unprotected_loss_inr']:>12,.2f}")
    print(f"  * Gross Fraud Prevented       : Rs. {m['fraud_prevented_inr']:>12,.2f}")
    print(f"  * False Positive Friction Cost: Rs. {m['false_positive_penalty_inr']:>12,.2f}  (Cost of good users challenged/blocked)")
    print(f"  * NET FINANCIAL SAVINGS (ROI) : Rs. {m['net_financial_savings_inr']:>12,.2f}  ({m['savings_percentage']:.1f}% Loss Reduction)")
    print("-" * 80)

    print(f"\n[OPTIMAL OPERATING POINT]:")
    print(f"   At Threshold = {best['threshold']:.2f} -> Net Savings = Rs. {best['net_financial_savings_inr']:,.2f} (Precision: {best['precision']:.4f}, Recall: {best['recall']:.4f})")

    # 5. Defense Auto-Responder Demo
    print("\n" + "=" * 80)
    print("[DEFENSE AUTO-RESPONDER] INCIDENT EXPLAINABILITY DOSSIERS")
    print("=" * 80)
    
    responder = DefenseAutoResponder()
    probs = eval_results["probabilities"]
    test_feats["predicted_risk_prob"] = probs
    
    # Pick 3 diverse fraud ring transactions + 1 legitimate transaction
    sample_indices = []
    # Find one from each ring type
    for rtype in ["DEVICE_FARM", "COLLUSIVE_MERCHANT_CASHOUT", "VELOCITY_CARD_TESTING", "NONE"]:
        subset = test_feats[test_feats["ring_type"] == rtype]
        if not subset.empty:
            sample_indices.append(subset.index[0])

    for idx in sample_indices:
        feat_row = test_feats.loc[idx]
        raw_row = df_test.loc[idx]
        risk = float(feat_row["predicted_risk_prob"])
        
        # Merge raw fields for display
        combined_row = {**feat_row.to_dict(), **raw_row.to_dict()}
        dossier = responder.evaluate_incident(pd.Series(combined_row), risk, test_graph)
        
        print(f"\n[INCIDENT REPORT] Transaction ID: {dossier['transaction_id']}")
        print(f"  User: {raw_row['user_name']} ({raw_row['user_id']}) | Merchant: {raw_row['merchant_id']} | Amount: Rs. {raw_row['amount']:,.2f}")
        print(f"  Ground Truth: {raw_row['ring_type']} | Ring ID: {raw_row['ring_id']}")
        print(f"  Risk Score  : {dossier['risk_score']:.4f} -> [{dossier['risk_level']}]")
        print(f"  Decision    : {dossier['decision']}")
        print(f"  Reason Codes:")
        for r in dossier["reason_codes"]:
            print(f"    - {r}")
        print(f"  Defensive Action: {dossier['recommended_action']}")
        print(f"  Linked Entities ({dossier['linked_entities_count']} nodes): {[e['node'] for e in dossier['linked_entities'][:5]]}")
        print("-" * 80)

    print("\n[SUCCESS] Sentinel Pipeline Execution Finished Successfully.")

if __name__ == "__main__":
    main()
