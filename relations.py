"""
Relation extraction functionality for the Proyecto Grafo.
"""
from typing import List, Dict, Any
import re

def extract_relations_by_sentence(text: str, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Extract relationships between entities based on co-occurrence in the same sentence.
    
    Args:
        text: The input text
        entities: List of entities found in the text
        
    Returns:
        A list of dictionaries containing relation information
    """
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text)
        sents = [sent.text for sent in doc.sents]
    except ImportError:
        # Fallback simple sentence splitting if spaCy is not available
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

def guess_relation_label(sentence: str) -> str:
    """
    Heuristically guess the relationship label based on verbs in the sentence.
    
    Args:
        sentence: The input sentence
        
    Returns:
        A string representing the relationship label
    """
    # Simple heuristic: look for key verbs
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
