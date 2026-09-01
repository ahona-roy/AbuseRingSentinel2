"""
Model Training and Cost-Weighted Financial Evaluation on Held-Out Test Benchmark.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix
)
from ..features.feature_extractor import FEATURE_COLUMNS

class CostEvaluator:
    def __init__(
        self,
        avg_fraud_loss_inr: float = 8500.0,
        false_positive_friction_cost_inr: float = 750.0
    ):
        self.avg_fraud_loss = avg_fraud_loss_inr
        self.fp_friction_cost = false_positive_friction_cost_inr

    def evaluate_cost_matrix(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray
    ) -> Dict[str, Any]:
        cm = confusion_matrix(y_true, y_pred)
        tn, fp, fn, tp = cm.ravel() if cm.shape == (2, 2) else (cm[0, 0], 0, 0, 0)
        
        total_fraud_count = int(tp + fn)
        baseline_unprotected_loss = total_fraud_count * self.avg_fraud_loss
        
        realized_fraud_leakage = fn * self.avg_fraud_loss
        realized_fp_penalty = fp * self.fp_friction_cost
        total_realized_cost = realized_fraud_leakage + realized_fp_penalty
        
        gross_fraud_prevented = tp * self.avg_fraud_loss
        net_financial_savings = gross_fraud_prevented - realized_fp_penalty
        
        precision = float(precision_score(y_true, y_pred, zero_division=0))
        recall = float(recall_score(y_true, y_pred, zero_division=0))
        f1 = float(f1_score(y_true, y_pred, zero_division=0))
        
        return {
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1, 4),
            "baseline_unprotected_loss_inr": round(baseline_unprotected_loss, 2),
            "fraud_prevented_inr": round(gross_fraud_prevented, 2),
            "false_positive_penalty_inr": round(realized_fp_penalty, 2),
            "net_financial_savings_inr": round(net_financial_savings, 2),
            "savings_percentage": round((net_financial_savings / max(1.0, baseline_unprotected_loss)) * 100, 2)
        }

    def sweep_thresholds(
        self,
        y_true: np.ndarray,
        y_prob: np.ndarray,
        thresholds: List[float] = None
    ) -> List[Dict[str, Any]]:
        if thresholds is None:
            thresholds = [round(t, 2) for t in np.arange(0.05, 0.96, 0.05)]
            
        results = []
        for t in thresholds:
            y_pred = (y_prob >= t).astype(int)
            res = self.evaluate_cost_matrix(y_true, y_pred)
            res["threshold"] = t
            results.append(res)
        return results


class AbuseRingModel:
    def __init__(self, random_state: int = 42):
        self.model = HistGradientBoostingClassifier(
            max_iter=150,
            learning_rate=0.08,
            max_depth=6,
            class_weight="balanced",
            random_state=random_state
        )
        self.evaluator = CostEvaluator()
        self.is_trained = False

    def train(self, train_features_df: pd.DataFrame):
        X_train = train_features_df[FEATURE_COLUMNS].values
        y_train = train_features_df["is_fraud"].values
        
        self.model.fit(X_train, y_train)
        self.is_trained = True

    def predict_proba(self, features_df: pd.DataFrame) -> np.ndarray:
        X = features_df[FEATURE_COLUMNS].values
        return self.model.predict_proba(X)[:, 1]

    def evaluate(
        self,
        test_features_df: pd.DataFrame,
        decision_threshold: float = 0.50
    ) -> Dict[str, Any]:
        y_true = test_features_df["is_fraud"].values
        y_prob = self.predict_proba(test_features_df)
        y_pred = (y_prob >= decision_threshold).astype(int)

        roc_auc = float(roc_auc_score(y_true, y_prob))
        pr_auc = float(average_precision_score(y_true, y_prob))

        metrics = self.evaluator.evaluate_cost_matrix(y_true, y_pred)
        metrics["roc_auc"] = round(roc_auc, 4)
        metrics["pr_auc"] = round(pr_auc, 4)
        metrics["decision_threshold"] = decision_threshold

        # Threshold sweep for optimal financial operating point
        sweep = self.evaluator.sweep_thresholds(y_true, y_prob)
        # Find threshold with maximum net savings
        best_threshold_point = max(sweep, key=lambda x: x["net_financial_savings_inr"])
        
        return {
            "metrics_at_threshold": metrics,
            "optimal_financial_operating_point": best_threshold_point,
            "threshold_sweep": sweep,
            "probabilities": y_prob
        }
