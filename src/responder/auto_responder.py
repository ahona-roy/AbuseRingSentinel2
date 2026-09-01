"""
Defense Auto-Responder & Explainability Engine for Flagged Abuse Rings.
"""

from typing import Dict, Any, List
import pandas as pd
import networkx as nx

class DefenseAutoResponder:
    def __init__(
        self,
        high_risk_threshold: float = 0.80,
        medium_risk_threshold: float = 0.45
    ):
        self.high_thresh = high_risk_threshold
        self.med_thresh = medium_risk_threshold

    def evaluate_incident(
        self,
        txn_row: pd.Series,
        risk_score: float,
        graph: nx.Graph = None
    ) -> Dict[str, Any]:
        """
        Generates an actionable defense report with human-readable reason codes,
        sub-graph evidence references, and automated policy actions.
        """
        reason_codes = []
        
        # 1. Inspect Topological & Transaction Rules
        u2d = float(txn_row.get("cluster_user_to_device_ratio", 1.0))
        d_deg = float(txn_row.get("device_degree", 1.0))
        c_users = int(txn_row.get("cluster_num_users", 1))
        c_cards = float(txn_row.get("cluster_card_to_user_ratio", 1.0))
        amt = float(txn_row.get("amount", 0.0))
        is_cod = bool(txn_row.get("is_cod", 0))
        
        if u2d > 4.0 or d_deg > 5:
            reason_codes.append(f"DEVICE_FARM_DETECTED: {int(d_deg)} entity linkages on device ID with {u2d:.1f} user-to-device ratio.")
            
        if c_cards > 3.0:
            reason_codes.append(f"CARD_TESTING_VELOCITY: Elevated card-to-user churn ratio ({c_cards:.1f}) in cluster.")
            
        if amt > 15000 and u2d > 2.0:
            reason_codes.append(f"HIGH_TICKET_COLLUSION_RISK: High-value ticket (₹{amt:,.2f}) within multi-account syndicate.")
            
        if is_cod and u2d > 3.0:
            reason_codes.append("RTO_EXHAUSTION_RISK: High COD volume across shared device/address cluster.")

        if not reason_codes and risk_score > self.med_thresh:
            reason_codes.append("GRAPH_ANOMALY: High structural centrality and multi-entity clustering.")

        # 2. Determine Defense Policy Action
        if risk_score >= self.high_thresh:
            risk_level = "CRITICAL"
            decision = "QUARANTINE_HOLD_PAYOUT" if amt > 5000 else "BLOCK_SYNDICATE"
            recommended_action = (
                "Immediately quarantine linked transactions. Place a 72-hour escrow hold on merchant "
                "payouts and flag the device fingerprint for platform-wide syndicate blacklisting."
            )
        elif risk_score >= self.med_thresh:
            risk_level = "MEDIUM"
            decision = "CHALLENGE_2FA_TOKEN"
            recommended_action = (
                "Apply dynamic checkout friction: Enforce biometric UPI intent authorization or require "
                "a refundable ₹49 token advance for COD orders to verify buyer authenticity."
            )
        else:
            risk_level = "LOW"
            decision = "APPROVE"
            recommended_action = "Standard frictionless processing."

        # 3. Extract Evidence Nodes
        user_node = f"USR:{txn_row['user_id']}"
        linked_entities = []
        if graph and user_node in graph:
            for neighbor in graph.neighbors(user_node):
                ntype = graph.nodes[neighbor].get("node_type", "ENTITY")
                linked_entities.append({"node": neighbor, "type": ntype})

        return {
            "transaction_id": str(txn_row["transaction_id"]),
            "risk_score": round(float(risk_score), 4),
            "risk_level": risk_level,
            "decision": decision,
            "reason_codes": reason_codes,
            "recommended_action": recommended_action,
            "linked_entities_count": len(linked_entities),
            "linked_entities": linked_entities[:10]  # top 10 for display
        }
