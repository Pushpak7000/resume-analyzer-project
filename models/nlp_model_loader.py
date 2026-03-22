"""
NLP Model Loader
Loads and caches the Sentence-BERT model (all-MiniLM-L6-v2).
Downloads ~90 MB on first use, then cached locally by sentence-transformers.
"""

import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from sentence_transformers import SentenceTransformer
import numpy as np

_MODEL_NAME     = "all-MiniLM-L6-v2"
_model_instance = None


def get_model() -> SentenceTransformer:
    """Return a cached Sentence-BERT model instance."""
    global _model_instance
    if _model_instance is None:
        print(f"[NLP] Loading model '{_MODEL_NAME}' ...")
        _model_instance = SentenceTransformer(_MODEL_NAME)
        print("[NLP] Model ready.")
    return _model_instance


def get_embedding(text: str) -> np.ndarray:
    """Return a 384-dim embedding for the given text."""
    # Truncate very long texts to avoid memory issues
    text = text[:10000] if len(text) > 10000 else text
    return get_model().encode(text, convert_to_numpy=True)
