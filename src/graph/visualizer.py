"""
Interactive Graph Visualizer for Forensic Evidence and Hackathon Live Demos.
Generates self-contained HTML network visualizations using Vis.js.
"""

import json
import os
import networkx as nx
from typing import Dict, Any, List

NODE_COLOR_MAP = {
    "USER": {"background": "#3B82F6", "border": "#1D4ED8", "highlight": "#60A5FA"},
    "DEVICE": {"background": "#EF4444", "border": "#B91C1C", "highlight": "#F87171"},
    "MERCHANT": {"background": "#10B981", "border": "#047857", "highlight": "#34D399"},
    "CARD": {"background": "#F59E0B", "border": "#B45309", "highlight": "#FBBF24"},
    "PAYOUT_ACCOUNT": {"background": "#8B5CF6", "border": "#6D28D9", "highlight": "#A78BFA"},
    "ADDRESS": {"background": "#EC4899", "border": "#BE185D", "highlight": "#F472B6"},
    "IP_SUBNET": {"background": "#6B7280", "border": "#374151", "highlight": "#9CA3AF"}
}

class GraphVisualizer:
    @staticmethod
    def export_subgraph_to_html(
        subgraph: nx.Graph,
        output_filepath: str,
        title: str = "Abuse Ring Forensic Evidence Subgraph",
        incident_metadata: Dict[str, Any] = None
    ) -> str:
        """
        Converts a NetworkX subgraph into a rich, self-contained interactive HTML file.
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_filepath)), exist_ok=True)
        
        nodes_data = []
        for n, d in subgraph.nodes(data=True):
            ntype = d.get("node_type", "ENTITY")
            color_info = NODE_COLOR_MAP.get(ntype, {"background": "#94A3B8", "border": "#475569", "highlight": "#CBD5E1"})
            
            # Short label for clean UI
            label = n.split(":")[-1]
            if len(label) > 18:
                label = label[:8] + "..." + label[-6:]
                
            nodes_data.append({
                "id": n,
                "label": f"[{ntype}]\n{label}",
                "title": f"<b>Node:</b> {n}<br><b>Type:</b> {ntype}<br><b>Degree:</b> {subgraph.degree(n)}",
                "color": color_info,
                "font": {"color": "#FFFFFF", "size": 12, "face": "system-ui, sans-serif"},
                "shape": "box" if ntype in ["MERCHANT", "PAYOUT_ACCOUNT"] else "ellipse",
                "margin": 10
            })

        edges_data = []
        for u, v, d in subgraph.edges(data=True):
            rel = d.get("relation", "CONNECTED_TO")
            amt = d.get("amount", "")
            amt_str = f" (Rs. {float(amt):,.2f})" if amt != "" else ""
            edges_data.append({
                "from": u,
                "to": v,
                "label": f"{rel}{amt_str}",
                "title": f"Relation: {rel}<br>Amount: {amt_str}<br>Txn ID: {d.get('txn_id', 'N/A')}",
                "color": {"color": "#94A3B8", "highlight": "#EF4444"},
                "arrows": "to" if "PAYOUT" in rel or "WITH_CARD" in rel else ""
            })

        meta_json = json.dumps(incident_metadata or {})
        
        html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: #0F172A;
            color: #F8FAFC;
            display: flex;
            height: 100vh;
            overflow: hidden;
        }}
        #sidebar {{
            width: 380px;
            background-color: #1E293B;
            border-right: 1px solid #334155;
            padding: 24px;
            box-sizing: border-box;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}
        #network-container {{
            flex: 1;
            height: 100%;
            position: relative;
        }}
        h1 {{
            font-size: 1.25rem;
            margin: 0 0 4px 0;
            color: #38BDF8;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: bold;
            text-transform: uppercase;
        }}
        .badge-critical {{ background-color: #7F1D1D; color: #FCA5A5; border: 1px solid #DC2626; }}
        .badge-medium {{ background-color: #78350F; color: #FDE68A; border: 1px solid #D97706; }}
        .card {{
            background-color: #0F172A;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 14px;
        }}
        .card-title {{
            font-size: 0.8rem;
            text-transform: uppercase;
            color: #94A3B8;
            letter-spacing: 0.05em;
            margin-bottom: 6px;
        }}
        .legend {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            font-size: 0.78rem;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .dot {{
            width: 10px;
            height: 10px;
            border-radius: 50%;
        }}
        .btn {{
            background: #2563EB;
            color: white;
            border: none;
            padding: 8px 12px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 500;
            margin-top: 8px;
        }}
        .btn:hover {{ background: #1D4ED8; }}
    </style>
</head>
<body>
    <div id="sidebar">
        <div>
            <span class="badge badge-critical">Abuse Ring Detected</span>
            <h1>{title}</h1>
            <p style="font-size: 0.85rem; color: #94A3B8; margin: 4px 0 0 0;">Multi-Entity Collusion Network Forensics</p>
        </div>

        <div class="card">
            <div class="card-title">Graph Topology Metrics</div>
            <div style="font-size: 0.9rem; line-height: 1.6;">
                <div><b>Total Entities:</b> {subgraph.number_of_nodes()}</div>
                <div><b>Linkages (Edges):</b> {subgraph.number_of_edges()}</div>
                <div><b>User Accounts:</b> {len([n for n in subgraph.nodes() if 'USR:' in n])}</div>
                <div><b>Shared Hardware/Cards:</b> {len([n for n in subgraph.nodes() if 'DEV:' in n or 'CARD:' in n])}</div>
            </div>
        </div>

        <div class="card">
            <div class="card-title">Entity Type Legend</div>
            <div class="legend">
                <div class="legend-item"><div class="dot" style="background:#3B82F6;"></div> User Account</div>
                <div class="legend-item"><div class="dot" style="background:#EF4444;"></div> Shared Device</div>
                <div class="legend-item"><div class="dot" style="background:#10B981;"></div> Merchant</div>
                <div class="legend-item"><div class="dot" style="background:#F59E0B;"></div> Card Bin/Hash</div>
                <div class="legend-item"><div class="dot" style="background:#8B5CF6;"></div> Payout Account</div>
                <div class="legend-item"><div class="dot" style="background:#EC4899;"></div> Address Cluster</div>
            </div>
        </div>

        <div class="card">
            <div class="card-title">Automated Defense Action</div>
            <p style="font-size: 0.85rem; line-height: 1.5; margin: 0; color: #FCA5A5;">
                Quarantine active transactions. Escrow freeze placed on merchant payout beneficiary.
            </p>
            <button class="btn" onclick="network.fit()">Center Network View</button>
        </div>
    </div>

    <div id="network-container"></div>

    <script type="text/javascript">
        const nodes = new vis.DataSet({json.dumps(nodes_data)});
        const edges = new vis.DataSet({json.dumps(edges_data)});
        const container = document.getElementById('network-container');
        const data = {{ nodes: nodes, edges: edges }};
        const options = {{
            physics: {{
                stabilization: true,
                barnesHut: {{
                    gravitationalConstant: -3500,
                    springConstant: 0.04,
                    springLength: 120
                }}
            }},
            interaction: {{
                hover: true,
                navigationButtons: true,
                keyboard: true
            }}
        }};
        const network = new vis.Network(container, data, options);
    </script>
</body>
</html>
"""
        with open(output_filepath, "w", encoding="utf-8") as f:
            f.write(html_template)
            
        return output_filepath
