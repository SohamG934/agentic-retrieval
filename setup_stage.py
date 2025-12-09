import random
from opensearchpy import OpenSearch, RequestsHttpConnection

# Configuration
INDEX_NAME = "scifi-books-index"
PIPELINE_NAME = "nlp-search-pipeline"

# --- SYNTHETIC DATA GENERATOR ---
def generate_synthetic_data(n=60):
    """
    Generates a larger, more realistic dataset for the demo.
    """
    adjectives = ["Dark", "Galactic", "Neon", "Cyber", "Silent", "Lost", "Infinite", "Broken", "Artificial", "Last"]
    nouns = ["Empire", "Protocol", "Dream", "Signal", "Horizon", "Winter", "Memory", "Paradox", "City", "Star"]
    themes = [
        "A political drama set in a crumbling space station.",
        "A cyberpunk thriller about memory hackers.",
        "First contact with a silicon-based lifeform.",
        "A time travel paradox involving the year 1984.",
        "An AI uprising on a mining colony.",
        "The heat death of the universe and one man's hope.",
        "Genetically modified soldiers fighting a forgotten war."
    ]
    authors = ["Frank Herbert", "William Gibson", "Isaac Asimov", "Ursula K. Le Guin", "Philip K. Dick", "Cixin Liu"]
    
    data = []
    
    # Manually ensure we have '1984' hits for your specific query
    data.append({"title": "1984", "description": "A dystopian novel about totalitarianism and surveillance.", "author": "George Orwell", "year": 1949})
    data.append({"title": "Neuromancer", "description": "The quintessential cyberpunk novel about a hacker.", "author": "William Gibson", "year": 1984})
    data.append({"title": "The 1984 Protocol", "description": "A time traveler gets stuck in the year 1984.", "author": "Synthetic AI", "year": 1984})

    for _ in range(n):
        title = f"{random.choice(adjectives)} {random.choice(nouns)}"
        doc = {
            "title": title,
            "description": random.choice(themes),
            "author": random.choice(authors),
            "year": random.randint(1950, 2025)
        }
        data.append(doc)
    
    return data

def get_client():
    return OpenSearch(
        hosts=[{'host': 'localhost', 'port': 9200}],
        http_auth=('admin', 'AgenticSearch2025!'), 
        use_ssl=True,
        verify_certs=False,
        connection_class=RequestsHttpConnection
    )

def setup_opensearch():
    client = get_client()
    
    # 1. Create Search Pipeline
    pipeline_body = {
        "description": "Post-processor for hybrid search normalization",
        "phase_results_processors": [
            {
                "normalization-processor": {
                    "normalization": { "technique": "min_max" },
                    "combination": {
                        "technique": "arithmetic_mean",
                        "parameters": { "weights": [0.4, 0.6] } # 0.4 Keyword, 0.6 Semantic
                    }
                }
            }
        ]
    }
    try:
        client.transport.perform_request("PUT", f"/_search/pipeline/{PIPELINE_NAME}", body=pipeline_body)
    except Exception:
        pass

    # 2. Create Index
    index_body = {
        "settings": { "index.knn": True },
        "mappings": {
            "properties": {
                "title": {"type": "text"},
                "description": {"type": "text"},
                "author": {"type": "keyword"},
                "year": {"type": "integer"},
                "embedding": {
                    "type": "knn_vector",
                    "dimension": 768, 
                    "method": { "name": "hnsw", "engine": "faiss" }
                }
            }
        }
    }

    if client.indices.exists(index=INDEX_NAME):
        client.indices.delete(index=INDEX_NAME)
    
    client.indices.create(index=INDEX_NAME, body=index_body)
    return client