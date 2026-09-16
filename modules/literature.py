import os
import requests
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
import numpy as np

S2_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
S2_API_KEY = os.getenv("S2_API_KEY", "")

_specter_model = None

def get_specter_model():
    global _specter_model
    if _specter_model is None:
        # Load SPECTER2
        _specter_model = SentenceTransformer('allenai/specter2_base')
    return _specter_model

def get_embedding(text):
    model = get_specter_model()
    return model.encode(text).tolist()

def reconstruct_abstract(inverted_index):
    if not inverted_index:
        return ""
    try:
        max_idx = max([max(pos) for pos in inverted_index.values()])
        words = [""] * (max_idx + 1)
        for word, positions in inverted_index.items():
            for pos in positions:
                words[pos] = word
        return " ".join(words)
    except:
        return ""

def search_openalex(query, limit=20):
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": limit,
        "mailto": "paperforge@example.com" # OpenAlex polite pool
    }
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        papers = []
        for item in data.get("results", []):
            papers.append({
                "title": item.get("title", "Unknown title") or "Unknown title",
                "year": item.get("publication_year", "N/A"),
                "citations": item.get("cited_by_count", 0),
                "doi": item.get("doi"),
                "type": item.get("type", "Unknown").capitalize(),
                "abstract": reconstruct_abstract(item.get("abstract_inverted_index", {}))
            })
        return papers
    except Exception as e:
        return {"error": f"OpenAlex Fallback Error: {str(e)}"}

def search_semantic_scholar(query, limit=20):
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,year,citationCount,url,abstract,publicationTypes"
    }
    
    headers = {}
    if S2_API_KEY:
        headers["x-api-key"] = S2_API_KEY
        
    try:
        response = requests.get(S2_URL, params=params, headers=headers, timeout=15)
        
        if response.status_code == 429:
            print("[DEBUG] Semantic Scholar Rate Limited (429). Falling back to OpenAlex API...")
            return search_openalex(query, limit)
            
        response.raise_for_status()
        data = response.json()
        
        papers = []
        for item in data.get("data", []):
            papers.append({
                "title": item.get("title", "Unknown title"),
                "year": item.get("year", "N/A"),
                "citations": item.get("citationCount", 0),
                "doi": item.get("url"), 
                "type": (item.get("publicationTypes") or ["Unknown"])[0],
                "abstract": item.get("abstract", "") or ""
            })
        return papers
    except Exception as e:
        return {"error": f"Semantic Scholar Error: {str(e)}"}

def search_papers(query, limit=8, use_hybrid=True):
    papers = search_semantic_scholar(query, limit=20)
    
    if isinstance(papers, dict) and "error" in papers:
        return papers
        
    if not papers:
        return []

    if not use_hybrid:
        return papers[:limit]
        
    try:
        corpus = [p["title"] + " " + p["abstract"] for p in papers]
        tokenized_corpus = [doc.lower().split() for doc in corpus]
        
        # BM25
        bm25 = BM25Okapi(tokenized_corpus)
        tokenized_query = query.lower().split()
        bm25_scores = bm25.get_scores(tokenized_query)
        if max(bm25_scores) > 0:
            bm25_scores = bm25_scores / max(bm25_scores)
            
        # SPECTER2
        query_emb = get_embedding(query)
        doc_embs = get_specter_model().encode(corpus)
        
        query_emb_np = np.array(query_emb)
        norms = np.linalg.norm(doc_embs, axis=1) * np.linalg.norm(query_emb_np)
        norms[norms == 0] = 1 
        specter_scores = np.dot(doc_embs, query_emb_np) / norms
        
        # Hybrid
        alpha = 0.5
        hybrid_scores = alpha * bm25_scores + (1 - alpha) * specter_scores
        
        ranked_indices = np.argsort(hybrid_scores)[::-1]
        ranked_papers = [papers[i] for i in ranked_indices[:limit]]
        
        return ranked_papers
    except Exception as e:
        # Fallback
        return papers[:limit]

def search_gap_papers(gap, limit=8):
    query = f"{gap} research methodology improvement"
    return search_papers(query, limit=limit)