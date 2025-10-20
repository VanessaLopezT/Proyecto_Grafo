"""
Configuration and constants for the Proyecto Grafo.
"""

# Color mapping for different entity types in the graph visualization
COLOR_MAP = {
    "Clinical Finding": "#E74C3C",
    "Modifier": "#3498DB",
    "Relation": "#2C3E50",
    "Diagnosis/Grade": "#27AE60",
    "Prognosis": "#9B59B6",
    "Process/Action": "#E67E22",
    "Technology": "#16A085",
    "Other": "#95A5A6"
}

# Sample IEEE-style mini-article (English) - used as demo if no PDF is provided
SAMPLE_TEXT = """
Abstract—This study investigates histopathological markers in canine mammary carcinoma,
with emphasis on Decreasing Tubule Formation, Increasing Nuclear Pleomorphism, and
Increasing Number of Mitoses. We propose an AI-assisted image analysis pipeline
that quantifies these features from digitized histology slides, employing convolutional
neural networks and feature-level explainability. Our approach correlates quantified
histological findings with histological malignancy grade and preliminary prognostic indicators.

I. Introduction
Canine mammary carcinoma is a clinically significant tumor in veterinary oncology.
Accurate quantification of morphological hallmarks such as tubule formation, nuclear
pleomorphism and mitotic activity is essential for tumor grading. Recent advances in
digital pathology and deep learning enable automated detection and quantification,
potentially improving reproducibility and throughput.

II. Methods
We applied a lightweight pipeline for demonstration: text extraction, NER-like
detection for key histological findings, simple relation extraction by sentence-level
co-occurrence and verb clues, and graph construction. In production this NER/RE module
would be replaced by a fine-tuned BioBERT model.

III. Results (excerpt)
Decreasing tubule formation was observed to associate with higher histological
malignancy grade. Increasing nuclear pleomorphism correlated with aggressive
features and poorer prognosis. The number of mitoses showed a positive correlation
with malignancy grade. Digital image analysis modules (CNN-based) supported the
automated quantification of these findings.

IV. Discussion
The inclusion of AI-assisted histopathology tools enhanced detection sensitivity in
our tests. The pipeline demonstrates how clinical findings and technology-related
concepts can be represented in a semantic graph for downstream analysis.
"""

# Default output file for the graph visualization
DEFAULT_OUTPUT_FILE = "article_graph.html"

# Default graph visualization dimensions
GRAPH_HEIGHT = "800px"
GRAPH_WIDTH = "100%"
