from sentence_transformers import SentenceTransformer
from sentence_transformers import CrossEncoder
from groq import Groq
from huggingface_hub import InferenceClient
import os


def load_embed_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    

def load_rerank_model():
    return CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )

def load_groq_model():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not configured")
    
    return Groq(
        api_key=api_key
    )
    
def load_qwen_model():
    api_key = os.getenv('HF_TOKEN')
    if not api_key:
        raise ValueError("HF_TOKEN not configured")
    
    return InferenceClient(token=api_key)
