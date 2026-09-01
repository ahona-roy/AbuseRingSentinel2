"""
Heterogeneous Graph Construction for Multi-Entity FinTech Abuse Ring Detection.
"""

import re
import networkx as nx
import pandas as pd
from typing import Dict, Any, Tuple

def normalize_ip_subnet(ip: str) -> str:
    """Extracts /24 subnet for IP clustering."""
    if not ip or ip == "N/A":
        return "UNKNOWN_IP"
    parts = ip.split(".")
    if len(parts) == 4:
        return f"subnet_{parts[0]}.{parts[1]}.{parts[2]}.0"
    return ip

def canonicalize_address(addr: str, pincode: str) -> str:
    """Normalizes address string to detect fuzzy variations."""
    if not addr or addr == "N/A":
        return f"ADDR_EMPTY_{pincode}"
    clean = re.sub(r"[^\w\s]", " ", addr.lower())
    tokens = [t for t in clean.split() if t not in ["near", "opp", "flat", "f", "no", "behind", "apt", "apartments", "pin", "road", "street"]]
    key = "_".join(sorted(tokens[:4]))
    return f"addr_{pincode}_{key}"

class HeterogeneousGraphBuilder:
    def __init__(self):
        self.graph = nx.Graph()

    def build_graph_from_dataframe(self, df: pd.DataFrame) -> nx.Graph:
        """
        Populates a NetworkX undirected heterogeneous graph with nodes representing
        entities and edges representing financial and digital interactions.
        """
        self.graph.clear()
        
        for _, row in df.iterrows():
            txn_id = str(row["transaction_id"])
            user_id = f"USR:{row['user_id']}"
            merch_id = f"MERCH:{row['merchant_id']}"
            device_id = f"DEV:{row['device_fingerprint']}"
            subnet_id = f"IP:{normalize_ip_subnet(row['ip_address'])}"
            payout_id = f"PAYOUT:{row['payout_bank_account']}"
            phone_id = f"PHONE:{row['user_phone']}"
            addr_id = f"ADDR:{canonicalize_address(row['delivery_address'], str(row['pincode']))}"
            
            # Add typed nodes
            self.graph.add_node(user_id, node_type="USER", raw_id=row['user_id'])
            self.graph.add_node(merch_id, node_type="MERCHANT", raw_id=row['merchant_id'])
            self.graph.add_node(device_id, node_type="DEVICE", raw_id=row['device_fingerprint'])
            self.graph.add_node(subnet_id, node_type="IP_SUBNET", raw_id=row['ip_address'])
            self.graph.add_node(payout_id, node_type="PAYOUT_ACCOUNT", raw_id=row['payout_bank_account'])
            self.graph.add_node(phone_id, node_type="PHONE", raw_id=row['user_phone'])
            self.graph.add_node(addr_id, node_type="ADDRESS", raw_id=row['delivery_address'])
            
            # Add entity-linking edges with transaction metadata
            edge_attrs = {
                "txn_id": txn_id,
                "amount": float(row["amount"]),
                "payment_method": row["payment_method"],
                "timestamp": str(row["timestamp"])
            }
            
            # User <-> Merchant
            self.graph.add_edge(user_id, merch_id, relation="TRANSACTED_WITH", **edge_attrs)
            # User <-> Device (Strong Hard Link)
            if row.get("device_fingerprint") and str(row["device_fingerprint"]).lower() not in ["n/a", "nan", "none", ""]:
                self.graph.add_edge(user_id, device_id, relation="USED_DEVICE", **edge_attrs)
                
            # User <-> Phone (Strong Hard Link)
            if row.get("user_phone") and str(row["user_phone"]).lower() not in ["n/a", "nan", "none", ""]:
                self.graph.add_edge(user_id, phone_id, relation="HAS_PHONE", **edge_attrs)
                
            # User <-> Address (Strong Hard Link - skip digital/empty placeholders)
            raw_addr = str(row.get("delivery_address", "")).lower()
            if raw_addr and raw_addr not in ["n/a", "nan", "none", ""] and "digital item" not in raw_addr:
                self.graph.add_edge(user_id, addr_id, relation="DELIVERY_TO", **edge_attrs)
                
            # Merchant <-> Payout Account (Strong Hard Link)
            if row.get("payout_bank_account") and str(row["payout_bank_account"]).lower() not in ["n/a", "nan", "none", ""]:
                self.graph.add_edge(merch_id, payout_id, relation="PAYOUT_DESTINATION", **edge_attrs)
            
            # Card Hash (if present and valid)
            card_val = str(row.get("card_bin_hash", "")).strip()
            if card_val and card_val.lower() not in ["n/a", "nan", "none", ""]:
                card_id = f"CARD:{card_val}"
                self.graph.add_node(card_id, node_type="CARD", raw_id=card_val)
                self.graph.add_edge(user_id, card_id, relation="PAID_WITH_CARD", **edge_attrs)
                
            # UPI VPA (if present and valid)
            upi_val = str(row.get("upi_vpa", "")).strip()
            if upi_val and upi_val.lower() not in ["n/a", "nan", "none", ""]:
                upi_id = f"UPI:{upi_val}"
                self.graph.add_node(upi_id, node_type="UPI_VPA", raw_id=upi_val)
                self.graph.add_edge(user_id, upi_id, relation="PAID_WITH_UPI", **edge_attrs)

        return self.graph

    def get_subgraph_for_entity(self, entity_node_id: str, depth: int = 2) -> nx.Graph:
        """Extracts ego-graph around an entity node for evidence forensics."""
        if entity_node_id not in self.graph:
            return nx.Graph()
        return nx.ego_graph(self.graph, entity_node_id, radius=depth)
