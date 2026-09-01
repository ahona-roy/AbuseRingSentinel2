"""
Advanced Graph Mining & Multi-Modal Abuse Ring Detection Algorithms.
"""

import networkx as nx
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Set, Tuple
import datetime

class AdvancedGraphDetectors:
    def __init__(self, graph: nx.Graph):
        self.graph = graph

    def find_dense_subgraphs(self, min_users: int = 3, min_density: float = 0.25) -> List[Dict[str, Any]]:
        """
        Detects dense bipartite subgraphs and quasi-cliques where a small set
        of infrastructure nodes (devices/cards/payouts) links a cluster of users.
        """
        # Exclude massive marketplace hubs
        candidate_nodes = [
            n for n in self.graph.nodes()
            if not (self.graph.nodes[n].get("node_type") == "MERCHANT" and self.graph.degree(n) > 50)
        ]
        subg = self.graph.subgraph(candidate_nodes)
        components = list(nx.connected_components(subg))
        dense_rings = []

        for idx, comp in enumerate(components):
            if len(comp) < 4:
                continue

            comp_subg = subg.subgraph(comp)
            users = [n for n in comp if comp_subg.nodes[n].get("node_type") == "USER"]
            devices = [n for n in comp if comp_subg.nodes[n].get("node_type") == "DEVICE"]
            cards = [n for n in comp if comp_subg.nodes[n].get("node_type") == "CARD"]
            payouts = [n for n in comp if comp_subg.nodes[n].get("node_type") == "PAYOUT_ACCOUNT"]
            merchants = [n for n in comp if comp_subg.nodes[n].get("node_type") == "MERCHANT"]

            if len(users) < min_users:
                continue

            # Calculate network density
            n_nodes = comp_subg.number_of_nodes()
            n_edges = comp_subg.number_of_edges()
            density = (2 * n_edges) / max(1, n_nodes * (n_nodes - 1))

            # Ratio of users sharing infrastructure
            shared_infra_ratio = len(users) / max(1, (len(devices) + len(payouts)))

            if shared_infra_ratio >= 2.0 or len(cards) >= 3 * max(1, len(users)):
                total_volume = sum(
                    d.get("amount", 0.0) 
                    for _, _, d in comp_subg.edges(data=True) 
                    if "amount" in d
                )
                
                dense_rings.append({
                    "ring_candidate_id": f"DENSE_RING_{idx:04d}",
                    "num_users": len(users),
                    "num_devices": len(devices),
                    "num_cards": len(cards),
                    "num_payouts": len(payouts),
                    "num_merchants": len(merchants),
                    "density": round(float(density), 4),
                    "shared_infra_ratio": round(float(shared_infra_ratio), 2),
                    "total_volume_inr": round(float(total_volume), 2),
                    "nodes": list(comp)
                })

        # Sort by user count and financial volume
        dense_rings.sort(key=lambda x: (x["num_users"], x["total_volume_inr"]), reverse=True)
        return dense_rings

    def detect_collusive_payout_loops(self) -> List[Dict[str, Any]]:
        """
        Detects collusive money routes where multiple users funnel payments 
        to a merchant that immediately funnels to a concentrated payout beneficiary.
        """
        payout_nodes = [n for n, d in self.graph.nodes(data=True) if d.get("node_type") == "PAYOUT_ACCOUNT"]
        collusive_rings = []

        for payout in payout_nodes:
            merchants = [
                nbr for nbr in self.graph.neighbors(payout) 
                if self.graph.nodes[nbr].get("node_type") == "MERCHANT"
            ]
            for merch in merchants:
                # Find all users transacting with this merchant
                buyers = [
                    nbr for nbr in self.graph.neighbors(merch) 
                    if self.graph.nodes[nbr].get("node_type") == "USER"
                ]
                
                if len(buyers) >= 5:
                    # Check if buyers share devices or IP subnets
                    buyer_devices = set()
                    buyer_subnets = set()
                    total_amount = 0.0
                    
                    for b in buyers:
                        for nbr in self.graph.neighbors(b):
                            ntype = self.graph.nodes[nbr].get("node_type")
                            if ntype == "DEVICE":
                                buyer_devices.add(nbr)
                            elif ntype == "IP_SUBNET":
                                buyer_subnets.add(nbr)
                        
                        # Edge weight
                        if self.graph.has_edge(b, merch):
                            edge_data = self.graph.get_edge_data(b, merch)
                            total_amount += edge_data.get("amount", 0.0)

                    # Collusion indicator: high buyer-to-device ratio
                    if len(buyers) / max(1, len(buyer_devices)) >= 2.0 or total_amount > 50000:
                        collusive_rings.append({
                            "payout_account": payout,
                            "merchant": merch,
                            "num_buyers": len(buyers),
                            "num_devices": len(buyer_devices),
                            "num_subnets": len(buyer_subnets),
                            "total_inflow_volume_inr": round(float(total_amount), 2),
                            "buyer_list": buyers
                        })

        return collusive_rings

    def calculate_temporal_velocity_bursts(self, time_window_minutes: int = 15) -> List[Dict[str, Any]]:
        """
        Detects rapid bursts of transaction edges arriving across shared hardware IDs.
        """
        device_nodes = [n for n, d in self.graph.nodes(data=True) if d.get("node_type") == "DEVICE"]
        bursts = []

        for dev in device_nodes:
            users = [
                nbr for nbr in self.graph.neighbors(dev) 
                if self.graph.nodes[nbr].get("node_type") == "USER"
            ]
            if len(users) >= 4:
                timestamps = []
                for u in users:
                    if self.graph.has_edge(u, dev):
                        edge_data = self.graph.get_edge_data(u, dev)
                        ts_str = edge_data.get("timestamp")
                        if ts_str:
                            try:
                                ts = pd.to_datetime(ts_str)
                                timestamps.append(ts)
                            except Exception:
                                pass

                if len(timestamps) >= 4:
                    timestamps.sort()
                    delta = (timestamps[-1] - timestamps[0]).total_seconds() / 60.0
                    if delta <= time_window_minutes:
                        bursts.append({
                            "device_id": dev,
                            "num_transactions": len(timestamps),
                            "time_span_minutes": round(float(delta), 2),
                            "txn_per_minute": round(float(len(timestamps) / max(0.1, delta)), 2),
                            "user_count": len(users)
                        })

        bursts.sort(key=lambda x: x["txn_per_minute"], reverse=True)
        return bursts
