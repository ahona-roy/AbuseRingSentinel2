"""
Abuse-Ring Sentinel: Dedicated Graph Detection & Forensics Engine.
Scans multi-entity transaction networks, detects abuse rings, and exports interactive HTML visual graphs.
"""

import os
import argparse
import pandas as pd
import networkx as nx
from src.graph.graph_builder import HeterogeneousGraphBuilder
from src.graph.community_detector import CommunityRingDetector
from src.graph.ring_detection_algorithms import AdvancedGraphDetectors
from src.graph.visualizer import GraphVisualizer

def run_graph_engine(csv_path: str, output_dir: str = "reports/graphs"):
    base_dir = os.path.dirname(__file__)
    full_csv_path = os.path.join(base_dir, csv_path)
    full_out_dir = os.path.join(base_dir, output_dir)
    os.makedirs(full_out_dir, exist_ok=True)

    print("=" * 80)
    print("[+] ABUSE-RING SENTINEL: GRAPH DETECTION & FORENSICS ENGINE")
    print("=" * 80)
    print(f"Loading transaction stream from: {full_csv_path}")

    df = pd.read_csv(full_csv_path)
    print(f"Total Transactions Ingested: {len(df):,}")

    # 1. Build Multi-Entity Heterogeneous Graph
    print("\n[Step 1] Constructing Heterogeneous Entity Graph...")
    builder = HeterogeneousGraphBuilder()
    graph = builder.build_graph_from_dataframe(df)
    print(f"  -> Total Graph Nodes : {graph.number_of_nodes():,}")
    print(f"  -> Total Graph Edges : {graph.number_of_edges():,}")

    # Count nodes by type
    type_counts = {}
    for _, d in graph.nodes(data=True):
        nt = d.get("node_type", "OTHER")
        type_counts[nt] = type_counts.get(nt, 0) + 1
    for nt, cnt in sorted(type_counts.items()):
        print(f"     - {nt:<16} : {cnt:,}")

    # 2. Run Advanced Graph Ring Mining Algorithms
    print("\n[Step 2] Executing Multi-Modal Ring Detection Algorithms...")
    detectors = AdvancedGraphDetectors(graph)
    
    dense_rings = detectors.find_dense_subgraphs(min_users=3)
    collusive_loops = detectors.detect_collusive_payout_loops()
    temporal_bursts = detectors.calculate_temporal_velocity_bursts()

    print(f"  -> Dense Subgraph Syndicates Found : {len(dense_rings):,}")
    print(f"  -> Collusive Merchant Payout Loops : {len(collusive_loops):,}")
    print(f"  -> High-Velocity Device Bursts     : {len(temporal_bursts):,}")

    # 3. Export Top Abuse Rings to Interactive HTML Visualizations
    print("\n[Step 3] Exporting Interactive Forensic Graph Visualizations...")
    exported_files = []

    for i, ring in enumerate(dense_rings[:5]):
        ring_nodes = ring["nodes"]
        subg = graph.subgraph(ring_nodes)
        
        filename = f"abuse_ring_{i+1:02d}_{ring['ring_candidate_id']}.html"
        out_path = os.path.join(full_out_dir, filename)
        
        title = f"Syndicate Ring #{i+1} ({ring['num_users']} Users, Rs. {ring['total_volume_inr']:,.2f})"
        GraphVisualizer.export_subgraph_to_html(subg, out_path, title=title, incident_metadata=ring)
        exported_files.append((title, out_path))

    print(f"  -> Successfully generated {len(exported_files)} interactive HTML graph dossiers in '{output_dir}/'")

    # 4. Print Summary Report
    print("\n" + "=" * 80)
    print("[SUMMARY] TOP FLAGGED ABUSE RINGS DETECTED BY GRAPH ENGINE")
    print("=" * 80)

    for i, ring in enumerate(dense_rings[:5]):
        print(f"\n[RING #{i+1}] ID: {ring['ring_candidate_id']}")
        print(f"  * Users Linked         : {ring['num_users']}")
        print(f"  * Shared Hardware/Cards: {ring['num_devices']} Devices | {ring['num_cards']} Cards | {ring['num_payouts']} Payout Accs")
        print(f"  * Total Volume Exposed : Rs. {ring['total_volume_inr']:,.2f}")
        print(f"  * Shared Infra Ratio   : {ring['shared_infra_ratio']:.2f} (Users per Infrastructure Node)")
        print(f"  * Interactive Graph    : file:///{exported_files[i][1].replace(chr(92), '/')}")

    print("\n" + "=" * 80)
    print("[SUCCESS] Graph Detection Engine Run Complete.")
    print("=" * 80)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Abuse-Ring Sentinel Graph Detection Engine")
    parser.add_argument("--data", type=str, default="data/test_benchmark.csv", help="Path to CSV dataset")
    parser.add_argument("--out", type=str, default="reports/graphs", help="Output directory for visual HTML graphs")
    args = parser.parse_args()
    
    run_graph_engine(args.data, args.out)
