"""
Main entry point for the Proyecto Grafo package.
"""
import os
import argparse
from typing import Tuple, Dict, Any, List

# Try relative imports first (when run as module), then absolute (when run directly)
try:
    from . import __version__
    from .entities import find_entities_regex
    from .relations import extract_relations_by_sentence
    from .graph_utils import build_graph, visualize_pyvis
    from .pdf_utils import load_text
    from .config import DEFAULT_OUTPUT_FILE, GRAPH_HEIGHT, GRAPH_WIDTH
except ImportError:
    # If relative imports fail, try absolute imports
    from entities import find_entities_regex
    from relations import extract_relations_by_sentence
    from graph_utils import build_graph, visualize_pyvis
    from pdf_utils import load_text
    from config import DEFAULT_OUTPUT_FILE, GRAPH_HEIGHT, GRAPH_WIDTH
    
    # Set a default version if __version__ is not available
    __version__ = "1.0.0"

def process_text_to_graph(
    text: str, 
    output_path: str = DEFAULT_OUTPUT_FILE,
    height: str = GRAPH_HEIGHT,
    width: str = GRAPH_WIDTH
) -> Tuple[Any, List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Process text to create a knowledge graph.
    
    Args:
        text: The input text to process
        output_path: Path to save the output graph
        height: Height of the visualization
        width: Width of the visualization
        
    Returns:
        A tuple containing (graph, entities, relations)
    """
    # 1) Extract entities
    entities = find_entities_regex(text)
    
    # 2) Extract relations
    relations = extract_relations_by_sentence(text, entities)
    
    # 3) Build graph
    graph = build_graph(entities, relations)
    
    # 4) Visualize
    visualize_pyvis(graph, output_path=output_path, height=height, width=width)
    
    return graph, entities, relations

def print_summary(entities: List[Dict[str, Any]], relations: List[Dict[str, Any]]) -> None:
    """Print a summary of extracted entities and relations."""
    print(f"Found entities: {len(entities)}")
    for e in entities:
        print(f"- {e['phrase']} -> {e['type']}")
    
    print(f"\nFound relations: {len(relations)}")
    for r in relations:
        print(f"- {r['source']} -- {r['label']} -- {r['target']}")
    
    print("\nOpen the generated HTML file in your browser to see the interactive graph.")

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Procesa texto o PDF para extraer entidades y relaciones, y genera un grafo de conocimiento."
    )
    parser.add_argument(
        "input_file", 
        nargs="?",
        help="Ruta al archivo de entrada (PDF o texto). Si no se especifica, se usará el texto de ejemplo.",
        default=None
    )
    parser.add_argument(
        "-o", "--output", 
        help=f"Ruta del archivo de salida HTML (predeterminado: {DEFAULT_OUTPUT_FILE})",
        default=DEFAULT_OUTPUT_FILE
    )
    parser.add_argument(
        "--height",
        help=f"Altura de la visualización (predeterminado: {GRAPH_HEIGHT})",
        default=GRAPH_HEIGHT
    )
    parser.add_argument(
        "--width",
        help=f"Ancho de la visualización (predeterminado: {GRAPH_WIDTH})",
        default=GRAPH_WIDTH
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    return parser.parse_args()

def main():
    """Main entry point for the command line interface."""
    args = parse_arguments()
    
    print(f"Proyecto Grafo v{__version__}")
    print("=" * 40)
    
    # Load text from file or use sample text
    text = load_text(args.input_file)
    
    # Process the text and generate the graph
    graph, entities, relations = process_text_to_graph(
        text,
        output_path=args.output,
        height=args.height,
        width=args.width
    )
    
    # Print a summary
    print_summary(entities, relations)

if __name__ == "__main__":
    main()
