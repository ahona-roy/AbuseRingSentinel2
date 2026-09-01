"""
Community and Fraud Ring Cluster Detection on Heterogeneous Entity Graph.
"""

import networkx as nx
from typing import List, Dict, Any, Set
import numpy as np

class CommunityRingDetector:
    def __init__(self, graph: nx.Graph):
        self.graph = graph

    def extract_connected_components(self) -> List[Dict[str, Any]]:
        """
        Extracts all connected components on identity/infrastructure linkages
        (Devices, Cards, IPs, Addresses, Payouts, and Shell Merchants)
        to isolate individual abuse rings from the global graph.
        """
        # Create infrastructure subgraph by removing mega-hub merchant nodes with degree > 100
        infra_nodes = [
            n for n in self.graph.nodes()
            if not (self.graph.nodes[n].get("node_type") == "MERCHANT" and self.graph.degree(n) > 50)
        ]
        infra_graph = self.graph.subgraph(infra_nodes)
        components = list(nx.connected_components(infra_graph))
        clusters = []

        for idx, comp_nodes in enumerate(components):
            subg = infra_graph.subgraph(comp_nodes)
            
            # Count typed nodes
            node_types = {}
            for n in comp_nodes:
                ntype = self.graph.nodes[n].get("node_type", "UNKNOWN")
                node_types[ntype] = node_types.get(ntype, 0) + 1

            num_users = node_types.get("USER", 0)
            num_devices = node_types.get("DEVICE", 0)
            num_merchants = node_types.get("MERCHANT", 0)
            num_cards = node_types.get("CARD", 0)
            num_payouts = node_types.get("PAYOUT_ACCOUNT", 0)
            num_ips = node_types.get("IP_SUBNET", 0)
            num_addrs = node_types.get("ADDRESS", 0)

            # Ratios
            device_to_user_ratio = num_devices / max(1, num_users)
            user_to_device_ratio = num_users / max(1, num_devices)
            card_to_user_ratio = num_cards / max(1, num_users)
            
            # Extract transaction amounts and timestamps on edges
            edge_amounts = [d.get("amount", 0.0) for _, _, d in subg.edges(data=True) if "amount" in d]
            total_volume = sum(edge_amounts)
            avg_ticket = np.mean(edge_amounts) if edge_amounts else 0.0

            clusters.append({
                "cluster_id": f"CLUSTER_{idx:05d}",
                "num_nodes": len(comp_nodes),
                "num_edges": subg.number_of_edges(),
                "num_users": num_users,
                "num_devices": num_devices,
                "num_merchants": num_merchants,
                "num_cards": num_cards,
                "num_payouts": num_payouts,
                "num_ips": num_ips,
                "num_addrs": num_addrs,
                "user_to_device_ratio": user_to_device_ratio,
                "device_to_user_ratio": device_to_user_ratio,
                "card_to_user_ratio": card_to_user_ratio,
                "total_volume": round(total_volume, 2),
                "avg_ticket": round(avg_ticket, 2),
                "node_list": list(comp_nodes)
            })

        return clusters

    def get_node_topological_features(self) -> Dict[str, Dict[str, float]]:
        """Computes PageRank and degree centrality for all entity nodes."""
        pageranks = nx.pagerank(self.graph, max_iter=200)
        degrees = dict(self.graph.degree())

        node_features = {}
        for node in self.graph.nodes():
            node_features[node] = {
                "degree": float(degrees.get(node, 0)),
                "pagerank": float(pageranks.get(node, 0.0))
            }
        return node_features
