# Requisitos:
# pip install pyvis networkx fitz==0.0.1 pyMuPDF transformers torch sentencepiece spacy
# pip install pdfplumber   # opcional
# python -m spacy download en_core_web_sm

import os
import re
from collections import defaultdict
import networkx as nx
from pyvis.network import Network

# PDF extraction: PyMuPDF (fitz)
try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except Exception:
    HAS_FITZ = False

# spaCy (optional but recomendable)
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    HAS_SPACY = True
except Exception:
    HAS_SPACY = False

# Transformers (BioBERT) - optional, si está instalado y hay internet local lo puede descargar
try:
    from transformers import AutoTokenizer, AutoModelForTokenClassification, pipeline
    HAS_TRANSFORMERS = True
except Exception:
    HAS_TRANSFORMERS = False

################################################################################
# Sample IEEE-style mini-article (English) - se usa como demo si no se pasa PDF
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

################################################################################
# Patterns for lightweight NER (demo). Estos patrones son deliberadamente simples
# y detectan las frases clave del dominio. En producción usar BioBERT o SciSpacy.
ENTITY_PATTERNS = {
    "Clinical Finding": [
        r"decreas(?:e|ing)\s+tubule\s+formation",
        r"tubule\s+formation\s+.*decreas",
        r"increas(?:e|ing)\s+nuclear\s+pleomorphism",
        r"increas(?:e|ing)\s+number\s+of\s+mitoses",
        r"mitotic\s+count",
        r"mitotic\s+activity",
        r"nuclear\s+pleomorphism",
    ],
    "Diagnosis/Grade": [
        r"malignancy\s+grade",
        r"histological\s+grade",
        r"tumor\s+grade",
    ],
    "Prognosis": [
        r"poor\W*prognosis",
        r"prognostic",
        r"aggressive\s+feature",
    ],
    "Technology": [
        r"deep\s+learning",
        r"convolutional\s+neural\s+network",
        r"cnn\b",
        r"digital\s+patholog",
        r"image\s+analysis",
        r"ai-assisted",
        r"artificial\s+intelligence",
    ],
    "Modifier": [
        r"increas(?:e|ing|es)",
        r"decreas(?:e|ing|es)",
        r"high",
        r"low",
        r"marked",
        r"severe",
    ],
    "Process/Action": [
        r"tumor\s+progression",
        r"cell\s+division",
    ]
}

# Normalize text for matching
def find_entities_regex(text):
    text_low = text.lower()
    found = []
    for ent_type, patterns in ENTITY_PATTERNS.items():
        for p in patterns:
            for m in re.finditer(p, text_low):
                span = m.group(0)
                # normalize casing from original text: find the span in original text roughly
                start = m.start()
                # take context around start to get original-case substring (approx)
                orig = text[max(0, start-40): start+len(span)+40]
                # append (label, phrase, position)
                found.append({"type": ent_type, "phrase": span, "start": m.start(), "match": m.group(0)})
    # Merge duplicates by phrase
    unique = {}
    for f in found:
        key = (f["phrase"], f["type"])
        if key not in unique or f["start"] < unique[key]["start"]:
            unique[key] = f
    return list(unique.values())

################################################################################
# Simple relation extraction: co-occurrence within the same sentence + verb/snippet extraction
def extract_relations_by_sentence(text, entities):
    # split sentences (simple)
    if HAS_SPACY:
        doc = nlp(text)
        sents = [sent.text for sent in doc.sents]
    else:
        sents = re.split(r'(?<=[\.\?\!])\s+', text)
    relations = []
    for sent in sents:
        sent_low = sent.lower()
        # find which entities appear in this sentence
        present = [e for e in entities if e["phrase"] in sent_low]
        if len(present) >= 2:
            # create pairwise relations
            for i in range(len(present)):
                for j in range(i+1, len(present)):
                    e1 = present[i]
                    e2 = present[j]
                    # try to find a verb between the two matches (fallback simple)
                    label = guess_relation_label(sent)
                    relations.append({
                        "source": e1["phrase"],
                        "target": e2["phrase"],
                        "label": label,
                        "sentence": sent.strip()
                    })
    return relations

def guess_relation_label(sentence):
    # heurística muy simple: buscar verbos clave
    v_map = {
        "associate": "associated with",
        "correlate": "correlates with",
        "increase": "increases",
        "decrease": "decreases",
        "support": "supports",
        "predict": "predicts",
        "use": "used for",
        "quantif": "quantified by"
    }
    s = sentence.lower()
    for k, lab in v_map.items():
        if k in s:
            return lab
    # default
    return "related to"

################################################################################
# Graph construction and visualization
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

def build_graph(entities, relations):
    G = nx.DiGraph()
    # add nodes
    for e in entities:
        label = format_entity_label(e)
        node_id = f"{e['phrase']}_{e['type']}"
        G.add_node(node_id, title=label, label=e['phrase'], type=e['type'])
    # add relations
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

def format_entity_label(e):
    return f"{e['phrase']} ({e['type']})"

def visualize_pyvis(G, output_path="article_graph.html", height="800px", width="100%"):
    net = Network(height=height, width=width, directed=True)
    net.force_atlas_2based()
    for node, data in G.nodes(data=True):
        typ = data.get("type", "Other")
        color = COLOR_MAP.get(typ, COLOR_MAP["Other"])
        # PyVis supports shape 'box' for rectangular nodes
        net.add_node(node, label=data.get("label"), title=data.get("title"), color=color, shape="box")
    for src, dst, d in G.edges(data=True):
        label = d.get("label", "")
        net.add_edge(src, dst, title=d.get("sentence", ""), label=label, color=COLOR_MAP["Relation"])
    # opciones visuales
    net.set_options("""
    var options = {
      "nodes": {"font": {"size": 14}},
      "edges": {"font": {"size": 12, "align":"top"}, "arrows": {"to": {"enabled": true}}},
      "physics": {"forceAtlas2Based": {"gravitationalConstant": -50}}
    }
    """)
    net.show(output_path)
    print(f"[+] Graph saved to {output_path}")

################################################################################
# High-level pipeline
def process_text_to_graph(text, out_html="article_graph.html"):
    # 1) Entities
    ents = find_entities_regex(text)
    # If transformers available and you want to use them, you can add a call here to enrich ents
    # 2) Relations
    rels = extract_relations_by_sentence(text, ents)
    # 3) Build graph
    G = build_graph(ents, rels)
    # 4) Visualize
    visualize_pyvis(G, output_path=out_html)
    return G, ents, rels

################################################################################
# Optional: read PDF text
def extract_text_from_pdf(path_pdf):
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF (fitz) not installed. Please pip install pymupdf")
    doc = fitz.open(path_pdf)
    text = ""
    for page in doc:
        text += page.get_text("text") + "\n"
    return text

################################################################################
# Run demo
if __name__ == "__main__":
    # Si quieres probar con un PDF:
    demo_pdf_path = "example_article.pdf"  # si tienes un PDF real
    if os.path.exists(demo_pdf_path):
        try:
            text = extract_text_from_pdf(demo_pdf_path)
            print("[+] Extracted text from PDF.")
        except Exception as e:
            print("[!] Error reading PDF, using sample text. Error:", e)
            text = SAMPLE_TEXT
    else:
        text = SAMPLE_TEXT

    G, ents, rels = process_text_to_graph(text, out_html="article_graph.html")
    print(f"Found entities: {len(ents)}")
    for e in ents:
        print("-", e["phrase"], "->", e["type"])
    print(f"Found relations: {len(rels)}")
    for r in rels:
        print("-", r["source"], "--", r["label"], "--", r["target"])
    print("Open article_graph.html in your browser to see the interactive graph.")
