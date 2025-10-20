"""
Entity extraction functionality for the Proyecto Grafo.
"""
import re
from typing import List, Dict, Any

# Patterns for lightweight NER (demo). These patterns are deliberately simple
# and detect key domain phrases. In production, use BioBERT or SciSpacy.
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

def find_entities_regex(text: str) -> List[Dict[str, Any]]:
    """
    Find entities in the given text using regex patterns.
    
    Args:
        text: The input text to search for entities
        
    Returns:
        A list of dictionaries containing entity information
    """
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

def format_entity_label(entity: Dict[str, Any]) -> str:
    """Format an entity as a human-readable label."""
    return f"{entity['phrase']} ({entity['type']})"
