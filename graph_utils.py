"""
Graph construction and visualization utilities for the Proyecto Grafo.
"""
import networkx as nx
from pyvis.network import Network
from typing import Dict, List, Any, Tuple, Optional
import json
import os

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

def _add_sidebar_html(net: Network) -> None:
    """Add custom HTML/CSS/JavaScript for the sidebar."""
    # Custom HTML template with sidebar
    html = """
    <style>
        #sidebar {
            position: fixed;
            right: 0;
            top: 0;
            width: 300px;
            height: 100%;
            background: #f8f9fa;
            box-shadow: -2px 0 5px rgba(0,0,0,0.1);
            padding: 20px;
            overflow-y: auto;
            z-index: 1000;
            transition: transform 0.3s ease;
        }
        #sidebar.hidden {
            transform: translateX(100%);
        }
        #sidebar h2 {
            margin-top: 0;
            color: #333;
            border-bottom: 1px solid #ddd;
            padding-bottom: 10px;
        }
        #node-details {
            margin-top: 20px;
        }
        .sentence {
            background: white;
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            font-size: 14px;
            line-height: 1.5;
        }
        .property {
            margin: 10px 0;
        }
        .property strong {
            display: block;
            color: #555;
            font-size: 14px;
        }
        .property span {
            display: block;
            padding: 5px;
            background: white;
            border-radius: 3px;
            margin-top: 2px;
        }
    </style>
    <div id="sidebar" class="hidden">
        <h2>Detalles del Nodo</h2>
        <div id="node-details">
            <p>Selecciona un nodo para ver los detalles</p>
        </div>
    </div>
    <script>
        // Store node data for the sidebar
        const nodeData = {{NODE_DATA}};
        const sidebar = document.getElementById('sidebar');
        
        // Function to update the sidebar with node information
        function updateSidebar(nodeId) {
            const detailsDiv = document.getElementById('node-details');
            const node = nodeData[nodeId];
            
            if (!node) {
                detailsDiv.innerHTML = '<p>No se encontró información para este nodo</p>';
                return;
            }
            
            // Create HTML for node details
            let html = `
                <div class="property">
                    <strong>Frase:</strong>
                    <span>${node.label || node.id}</span>
                </div>
                <div class="property">
                    <strong>Tipo:</strong>
                    <span>${node.type || 'No especificado'}</span>
                </div>`;
            
            // Add sentences where this node appears
            if (node.sentences && node.sentences.length > 0) {
                html += `
                <div class="property">
                    <strong>Aparece en:</strong>`;
                
                node.sentences.forEach(sentence => {
                    html += `
                    <div class="sentence">
                        ${sentence}
                    </div>`;
                });
                
                html += `
                </div>`;
            }
            
            detailsDiv.innerHTML = html;
            
            // Show the sidebar if it's hidden
            sidebar.classList.remove('hidden');
        }
        
        // Add click event listener to the network
        network.on("click", function(params) {
            if (params.nodes.length > 0) {
                const nodeId = params.nodes[0];
                updateSidebar(nodeId);
            } else if (!params.nodes.length && !params.edges.length) {
                // Clicked on empty space - hide sidebar
                sidebar.classList.add('hidden');
            }
        });
        
        // Close sidebar when clicking outside
        document.addEventListener('click', function(event) {
            if (!sidebar.contains(event.target) && !event.target.closest('.vis-network')) {
                sidebar.classList.add('hidden');
            }
        });
        
        // Prevent clicks inside the sidebar from propagating to the document
        sidebar.addEventListener('click', function(event) {
            event.stopPropagation();
        });
    </script>
    """
    
    # Add the custom HTML to the network
    net.html = html

def visualize_pyvis(
    G: nx.DiGraph, 
    output_path: str = "article_graph.html", 
    height: str = "100vh", 
    width: str = "100%"
) -> None:
    """
    Visualize the graph using PyVis with an interactive sidebar.
    
    Args:
        G: The graph to visualize
        output_path: Path to save the HTML output
        height: Height of the visualization
        width: Width of the visualization
    """
    # Create a new network
    net = Network(height=height, width=width, directed=True, notebook=False)
    net.force_atlas_2based()
    
    # Prepare node data for the sidebar
    node_data = {}
    
    # Add nodes with styling
    for node, data in G.nodes(data=True):
        typ = data.get("type", "Other")
        color = COLOR_MAP.get(typ, COLOR_MAP["Other"])
        node_id = str(node)  # Ensure node_id is a string
        
        net.add_node(
            node_id,
            label=data.get("label"),
            title=data.get("title"),
            color=color,
            shape="box"
        )
        
        # Store additional node data for the sidebar
        node_data[node_id] = {
            "id": node_id,
            "label": data.get("label", node_id),
            "type": data.get("type", "Unknown"),
            "sentences": []
        }
    
    # Add edges with styling and collect sentences for nodes
    for src, dst, data in G.edges(data=True):
        label = data.get("label", "")
        sentence = data.get("sentence", "")
        
        # Add edge to the visualization
        net.add_edge(
            src,
            dst,
            label=label,
            title=sentence,
            color=COLOR_MAP["Relation"]
        )
        
        # Add sentence to source and target nodes for the sidebar
        if sentence:
            if src in node_data and sentence not in node_data[src]["sentences"]:
                node_data[src]["sentences"].append(sentence)
            if dst in node_data and sentence not in node_data[dst]["sentences"]:
                node_data[dst]["sentences"].append(sentence)
    
    # Ensure a valid CSS height string (accept numeric px or unit strings)
    if isinstance(height, (int, float)):
        height_css = f"{int(height)}px"
    else:
        height_css = str(height)
    
    # Generate the HTML with a custom template using the dynamic height
    # Use a placeholder __HEIGHT_CSS__ (not an f-string) to avoid f-string errors with JS/Jinja braces
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Grafo de Conocimiento</title>
        <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
        <style type="text/css">
            /* Reserve space for the right sidebar (300px width + padding) so the graph is fully visible */
            #mynetwork {
                width: calc(100% - 320px);
                height: __HEIGHT_CSS__;
                border: 1px solid #ddd;
            }
            #sidebar {
                position: fixed;
                right: 0;
                top: 0;
                width: 300px;
                height: 100%;
                background: #f8f9fa;
                box-shadow: -2px 0 5px rgba(0,0,0,0.1);
                padding: 20px;
                overflow-y: auto;
                z-index: 1000;
                transition: transform 0.3s ease;
            }
            #sidebar.hidden {
                transform: translateX(100%);
            }
            #sidebar h2 {
                margin-top: 0;
                color: #333;
                border-bottom: 1px solid #ddd;
                padding-bottom: 10px;
            }
            #node-details {
                margin-top: 20px;
            }
            .sentence {
                background: white;
                padding: 10px;
                margin: 10px 0;
                border-radius: 5px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                font-size: 14px;
                line-height: 1.5;
            }
            .property {
                margin: 10px 0;
            }
            .property strong {
                display: block;
                margin-bottom: 5px;
                color: #555;
            }
            .property span {
                display: block;
                background: white;
                padding: 8px;
                border-radius: 4px;
                border-left: 4px solid #4CAF50;
            }
            .close-btn {
                position: absolute;
                top: 10px;
                right: 10px;
                background: none;
                border: none;
                font-size: 20px;
                cursor: pointer;
                color: #666;
            }
            .close-btn:hover {
                color: #000;
            }
        </style>
    </head>
    <body>
        <div id="mynetwork"></div>
        <div id="sidebar" class="hidden">
            <button class="close-btn" onclick="closeSidebar()">×</button>
            <h2>Detalles del Nodo</h2>
            <div id="node-details">
                <p>Selecciona un nodo para ver más detalles</p>
            </div>
        </div>

        <script type="text/javascript">
            // Node data with sentences
            const nodeData = {{ node_data|tojson|safe }};
            
            // Create a network with initial zoom
            const container = document.getElementById('mynetwork');
            const nodesDS = new vis.DataSet({{ nodes|tojson|safe }});
            const edgesDS = new vis.DataSet({{ edges|tojson|safe }});
            const data = { nodes: nodesDS, edges: edgesDS };
             
            // Asegurar que el contenedor ocupe todo el ancho disponible
            // Por defecto el contenedor ocupará ancho menos el sidebar; updateContainerWidth() ajustará según visibilidad
            container.style.height = '__HEIGHT_CSS__';  // Altura dinámica configurada desde Python
            
            function updateContainerWidth() {
                const sidebar = document.getElementById('sidebar');
                if (sidebar.classList.contains('hidden')) {
                    // Sidebar oculto => usar todo el ancho
                    container.style.width = '100%';
                } else {
                    // Sidebar visible => reservar espacio para el panel lateral
                    container.style.width = 'calc(100% - 320px)';
                }
                // Force redraw after adjusting size
                if (typeof network !== 'undefined') {
                    network.redraw();
                }
            }
            // Call initially to set correct width (will be called again after network init)
            
            // Forzar un redimensionamiento del contenedor
            window.addEventListener('resize', function() {
                updateContainerWidth();
            });
            
            // Configuración inicial del visor para que haga zoom automáticamente
            const options = {
                nodes: {
                    shape: 'box',
                    font: {
                        size: 16,
                        face: 'Arial',
                        align: 'center'
                    },
                    size: 36,                 // más grande visualmente
                    scaling: {
                        min: 18,
                        max: 60
                    },
                    borderWidth: 3,
                    borderWidthSelected: 4,
                    widthConstraint: {
                        minimum: 120,
                        maximum: 240
                    },
                    heightConstraint: {
                        minimum: 36,
                        maximum: 80,
                        valign: 'middle'
                    },
                    shapeProperties: {
                        borderRadius: 6
                    }
                },
                edges: {
                    width: 2.5,               // aristas más gruesas
                    smooth: {
                        type: 'cubicBezier',
                        forceDirection: 'horizontal',
                        roundness: 0.4
                    },
                    font: {
                        size: 14,
                        align: 'middle'
                    },
                    arrows: {
                        to: {
                            enabled: true,
                            scaleFactor: 1.0,  // flechas más grandes
                            type: 'arrow'
                        }
                    },
                    color: {
                        color: '#666666',
                        highlight: '#2B7CE9',
                        hover: '#2B7CE9',
                        opacity: 0.9
                    }
                },
                physics: {
                    barnesHut: {
                        gravitationalConstant: -1200,
                        centralGravity: 0.12,
                        springLength: 120,
                        springConstant: 0.04,
                        nodeDistance: 120,
                        damping: 0.45
                    },
                    minVelocity: 0.3,
                    solver: 'forceAtlas2Based',
                    stabilization: {
                        enabled: true,
                        iterations: 300,
                        updateInterval: 25,
                        fit: false
                    }
                },
                interaction: {
                    hover: true,
                    tooltipDelay: 100,
                    navigationButtons: true,
                    keyboard: {
                        enabled: true,
                        speed: {x: 10, y: 10, zoom: 0.1}
                    },
                    zoomView: true,
                    dragView: true
                },
                layout: {
                    randomSeed: 42,
                    improvedLayout: true
                },
                configure: {
                    enabled: false,
                    filter: 'nodes,edges'
                }
            };
             
            const network = new vis.Network(container, data, options);
            // Ensure correct width after network is created
            updateContainerWidth();
            // Set an initial, immediate scale so the graph appears larger without any animation
            // (no sudden zooms because duration is 0)
            try {
                network.moveTo({scale: 1.6, animation: {duration: 0}});
            } catch (e) {
                // moveTo may not be available on some older vis versions; ignore silently
            }
              
            // Handle node selection
            network.on('selectNode', function(params) {
                const nodeId = params.nodes[0];
                updateSidebar(nodeId);
            });
             
            // Close sidebar when clicking on canvas
            network.on('click', function(params) {
                if (params.nodes.length === 0) {
                    closeSidebar();
                }
            });
             
            // Update sidebar with node information
            function updateSidebar(nodeId) {
                const sidebar = document.getElementById('sidebar');
                const nodeDetails = document.getElementById('node-details');
                const data = nodeData[nodeId];

                if (!data) {
                    nodeDetails.innerHTML = '<p>No hay información disponible para este nodo.</p>';
                    sidebar.classList.remove('hidden');
                    return;
                }

                let html = `
                    <div class="property">
                        <strong>Entidad:</strong>
                        <span>${data.label || 'N/A'}</span>
                    </div>
                    <div class="property">
                        <strong>Tipo:</strong>
                        <span>${data.type || 'No especificado'}</span>
                    </div>`;

                if (data.sentences && data.sentences.length > 0) {
                    html += `
                    <div class="property">
                        <strong>Aparece en:</strong>
                        ${data.sentences.map(s =>
                            `<div class="sentence">${s}</div>`
                        ).join('')}
                    </div>`;
                }

                nodeDetails.innerHTML = html;
                sidebar.classList.remove('hidden');
            }
             
            // Close sidebar
            function closeSidebar() {
                document.getElementById('sidebar').classList.add('hidden');
                updateContainerWidth();
            }
            // Open sidebar helper (in case you want to open programmatically)
            function openSidebar() {
                document.getElementById('sidebar').classList.remove('hidden');
                updateContainerWidth();
            }
             
            // Close sidebar when clicking outside
            document.addEventListener('click', function(event) {
                const sidebar = document.getElementById('sidebar');
                const isClickInside = sidebar.contains(event.target);
                const isNode = event.target.closest('#mynetwork');
                
                if (!isClickInside && !isNode) {
                    closeSidebar();
                }
            });
        </script>
    </body>
    </html>
    """
    # Replace the placeholder with the actual CSS height string
    html = html.replace("__HEIGHT_CSS__", height_css)
    
    # Prepare node data for the template
    import json
    from jinja2 import Template
    
    # Convert network data to serializable format
    nodes_data = []
    for n in net.get_network_data()[0]:
        node = {
            'id': str(n['id']),
            'label': str(n.get('label', '')),
            'color': str(n.get('color', '#97C2FC')),  # Default light blue
            'shape': str(n.get('shape', 'dot'))
        }
        nodes_data.append(node)
    
    # Convert edges data to serializable format
    edges_data = []
    for e in net.get_network_data()[1]:
        edge = {
            'from': str(e.get('from', '')),
            'to': str(e.get('to', '')),
            'label': str(e.get('label', '')),
            'title': str(e.get('title', '')),
            'arrows': str(e.get('arrows', 'to'))
        }
        edges_data.append(edge)
    
    # Prepare node data for the sidebar
    serializable_node_data = {}
    for k, v in node_data.items():
        serializable_node_data[str(k)] = {
            'id': str(v.get('id', '')),
            'label': str(v.get('label', '')),
            'type': str(v.get('type', '')),
            'sentences': [str(s) for s in v.get('sentences', [])]
        }
    
    # Render the template with the prepared data
    template = Template(html)
    rendered_html = template.render(
        nodes=nodes_data,
        edges=edges_data,
        node_data=json.dumps(serializable_node_data, ensure_ascii=False)
    )
    
    # Save the HTML to a file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(rendered_html)
    
    print(f"[+] Graph with interactive sidebar saved to {output_path}")
    print(f"[!] Note: The visualization requires an internet connection to load the vis-network library")
