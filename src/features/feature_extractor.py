"""
Feature Engineering Engine: Combines Transaction Tabular Signals with Graph Topologies.
"""

import numpy as np
import pandas as pd
import networkx as nx
from typing import Tuple, Dict, Any
from ..graph.graph_builder import HeterogeneousGraphBuilder, normalize_ip_subnet, canonicalize_address
from ..graph.community_detector import CommunityRingDetector

FEATURE_COLUMNS = [
    "amount",
    "log_amount",
    "is_cod",
    "is_card",
    "is_upi",
    "hour",
    "day_of_week",
    "user_degree",
    "user_pagerank",
    "device_degree",
    "device_pagerank",
    "ip_degree",
    "merchant_degree",
    "payout_degree",
    "cluster_num_nodes",
    "cluster_num_users",
    "cluster_user_to_device_ratio",
    "cluster_device_to_user_ratio",
    "cluster_card_to_user_ratio",
    "cluster_total_volume",
    "cluster_avg_ticket"
]

class FeatureExtractor:
    def __init__(self):
        self.builder = HeterogeneousGraphBuilder()

    def extract_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, nx.Graph, Dict[str, Any]]:
        """
        Builds the graph, computes graph analytics, and outputs tabular feature matrix
        ready for ML models and financial cost evaluation.
        """
        # 1. Build Heterogeneous Graph
        graph = self.builder.build_graph_from_dataframe(df)
        
        # 2. Extract Community & Topological Metrics
        detector = CommunityRingDetector(graph)
        node_metrics = detector.get_node_topological_features()
        clusters = detector.extract_connected_components()
        
        # Map node to cluster info
        node_to_cluster = {}
        for c in clusters:
            for n in c["node_list"]:
                node_to_cluster[n] = c

        # 3. Construct Feature Matrix
        rows = []
        for _, row in df.iterrows():
            txn_id = row["transaction_id"]
            user_node = f"USR:{row['user_id']}"
            dev_node = f"DEV:{row['device_fingerprint']}"
            ip_node = f"IP:{normalize_ip_subnet(row['ip_address'])}"
            merch_node = f"MERCH:{row['merchant_id']}"
            payout_node = f"PAYOUT:{row['payout_bank_account']}"
            
            # Tabular features
            amt = float(row["amount"])
            log_amt = np.log1p(amt)
            pm = str(row["payment_method"]).upper()
            is_cod = 1 if pm == "COD" else 0
            is_card = 1 if "CARD" in pm else 0
            is_upi = 1 if pm == "UPI" else 0
            
            ts = pd.to_datetime(row["timestamp"])
            hour = ts.hour
            dow = ts.dayofweek
            
            # Node features
            u_deg = node_metrics.get(user_node, {}).get("degree", 1.0)
            u_pr = node_metrics.get(user_node, {}).get("pagerank", 0.0)
            d_deg = node_metrics.get(dev_node, {}).get("degree", 1.0)
            d_pr = node_metrics.get(dev_node, {}).get("pagerank", 0.0)
            ip_deg = node_metrics.get(ip_node, {}).get("degree", 1.0)
            m_deg = node_metrics.get(merch_node, {}).get("degree", 1.0)
            p_deg = node_metrics.get(payout_node, {}).get("degree", 1.0)
            
            # Cluster features
            cluster = node_to_cluster.get(user_node, {})
            c_nodes = cluster.get("num_nodes", 1)
            c_users = cluster.get("num_users", 1)
            c_u2d = cluster.get("user_to_device_ratio", 1.0)
            c_d2u = cluster.get("device_to_user_ratio", 1.0)
            c_c2u = cluster.get("card_to_user_ratio", 1.0)
            c_vol = cluster.get("total_volume", amt)
            c_avg = cluster.get("avg_ticket", amt)
            
            feat_dict = {
                "transaction_id": txn_id,
                "amount": amt,
                "log_amount": log_amt,
                "is_cod": is_cod,
                "is_card": is_card,
                "is_upi": is_upi,
                "hour": hour,
                "day_of_week": dow,
                "user_degree": u_deg,
                "user_pagerank": u_pr,
                "device_degree": d_deg,
                "device_pagerank": d_pr,
                "ip_degree": ip_deg,
                "merchant_degree": m_deg,
                "payout_degree": p_deg,
                "cluster_num_nodes": c_nodes,
                "cluster_num_users": c_users,
                "cluster_user_to_device_ratio": c_u2d,
                "cluster_device_to_user_ratio": c_d2u,
                "cluster_card_to_user_ratio": c_c2u,
                "cluster_total_volume": c_vol,
                "cluster_avg_ticket": c_avg,
                "is_fraud": int(row.get("is_fraud", 0)),
                "ring_id": str(row.get("ring_id", "NONE")),
                "ring_type": str(row.get("ring_type", "NONE"))
            }
            rows.append(feat_dict)

        feat_df = pd.DataFrame(rows)
        meta = {
            "num_clusters": len(clusters),
            "graph_nodes": graph.number_of_nodes(),
            "graph_edges": graph.number_of_edges()
        }
        return feat_df, graph, meta
