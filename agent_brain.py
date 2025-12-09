import json
import ollama

# --- UPDATED SYSTEM PROMPT WITH EXAMPLES ---
SYSTEM_PROMPT = """
You are an expert OpenSearch Query Engineer. 
Your goal is to map natural language to a Hybrid Search DSL.

**Schema:**
- `title` (text) -> Use `match`
- `description` (text) -> Use `neural`
- `author` (keyword) -> Use `term`
- `year` (integer) -> Use `term`

**CRITICAL SYNTAX RULES:**
1. **NO NESTED OBJECTS FOR VALUES**:
   - WRONG: { "match": { "description": { "value": "space" } } }
   - RIGHT: { "match": { "description": "space" } }
   - WRONG: { "term": { "year": { "value": 1984 } } }
   - RIGHT: { "term": { "year": 1984 } }

2. **Hybrid Structure**:
   Use `hybrid` query with `queries` array containing `neural` and `match`/`term` clauses.

**Example:**
User: "Space politics books"
JSON:
{
  "thought_process": "User wants concept search.",
  "dsl": {
    "query": {
      "hybrid": {
        "queries": [
          { "neural": { "embedding": { "query_text": "Space politics", "k": 5 } } },
          { "match": { "title": "Space politics" } }
        ]
      }
    }
  }
}
"""

def conductor_agent(user_query, model_name="llama3.2"):
    """
    The reasoning engine using Ollama.
    """
    response = ollama.chat(
        model=model_name,
        messages=[
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_query},
        ],
        format='json', # Forces strict JSON mode
        options={'temperature': 0.1} # Low temp for precision
    )
    
    return json.loads(response['message']['content'])

def get_embedding(text):
    """
    Generates embeddings using local Nomic model.
    """
    # Clean newlines to prevent embedding errors
    clean_text = text.replace("\n", " ")
    response = ollama.embeddings(model='nomic-embed-text', prompt=clean_text)
    return response['embedding']