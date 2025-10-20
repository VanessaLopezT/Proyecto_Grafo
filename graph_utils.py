"""
Graph construction and visualization utilities for the Proyecto Grafo.
"""
import networkx as nx
from pyvis.network import Network
from typing import Dict, List, Any, Tuple

from .config import COLOR_MAP

def build_graph(entities: List[Dict[str, Any]], relations: List[Dict[str, Any]]) -> nx.DiGraph:
    """
    Build a directed graph from entities and relations.
    
    Args:
        entities: List of entity dictionaries
        relations: List of relation dictionaries
        
    Returns:
        A NetworkX DiGraph object
    """
    G = nx.DiGraph()
    
    # Add nodes
    for e in entities:
        from .entities import format_entity_label
        label = format_entity_label(e)
        node_id = f"{e['phrase']}_{e['type']}"
        G.add_node(node_id, title=label, label=e['phrase'], type=e['type'])
    
    # Add edges (relations)
    for r in relations:
        # find nodes by phrase (pick first matching node)
        src_candidates = [n for n, d in G.nodes(data=True) if r["source"] in n]
        tgt_candidates = [n for n, d in G.nodes(data=True) if r["target"] in n]
        if not src_candidates or not tgt_candidates:
            continue
        src = src_candidates[0]
        tgt = tgt_candidates[0]
        G.add_edge(src, tgt, label=r["label"], sentence=r["sentence"])
    
    return G

def visualize_pyvis(
    G: nx.DiGraph, 
    output_path: str = "article_graph.html", 
    height: str = "800px", 
    width: str = "100%"
) -> None:
    """
    Visualize the graph using PyVis.
    
    Args:
        G: The graph to visualize
        output_path: Path to save the HTML output
        height: Height of the visualization
        width: Width of the visualization
    """
    net = Network(height=height, width=width, directed=True)
    net.force_atlas_2based()
    
    # Add nodes with styling
    for node, data in G.nodes(data=True):
        typ = data.get("type", "Other")
        color = COLOR_MAP.get(typ, COLOR_MAP["Other"])
        net.add_node(
            node, 
            label=data.get("label"), 
            title=data.get("title"), 
            color=color, 
            shape="box"
        )
    
    # Add edges with styling
    for src, dst, data in G.edges(data=True):
        label = data.get("label", "")
        net.add_edge(
            src, 
            dst, 
            title=data.get("sentence", ""), 
            label=label, 
            color=COLOR_MAP["Relation"]
        )
    
    # Set visualization options
    net.set_options("""
    var options = {
      "nodes": {"font": {"size": 14}},
      "edges": {"font": {"size": 12, "align":"top"}, "arrows": {"to": {"enabled": true}}},
      "physics": {"forceAtlas2Based": {"gravitationalConstant": -50}}
    }
    """)
    
    # Save the visualization
    net.show(output_path)
    print(f"[+] Graph saved to {output_path}")
