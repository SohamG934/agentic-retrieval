import streamlit as st
import time
import json
import pandas as pd
import warnings
from urllib3.exceptions import InsecureRequestWarning
# FIX 1: Import get_client to connect without resetting
from setup_stage import setup_opensearch, generate_synthetic_data, get_client, INDEX_NAME
from agent_brain import conductor_agent, get_embedding

# Clean logs
warnings.filterwarnings("ignore", category=InsecureRequestWarning)

# --- PAGE CONFIG ---
st.set_page_config(page_title="Agentic Hybrid Retrieval", page_icon="🎻", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0E1117; color: #FAFAFA; }
    .agent-thought { border-left: 4px solid #76B900; padding-left: 15px; margin: 10px 0; color: #BDC3C7; font-style: italic; font-family: 'Courier New'; }
    .metric-box { border: 1px solid #444; padding: 10px; border-radius: 5px; text-align: center; }
    .highlight { color: #76B900; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://opensearch.org/assets/brand/SVG/Logo-Mark/OpenSearch-Logo-Mark-Color.svg", width=50)
    st.header("Orchestration Setup")
    
    model_choice = st.selectbox("Conductor Model", ["llama3.2", "mistral", "qwen2.5"], index=0)
    
    # INITIALIZE BUTTON (This wipes and reloads data)
    if st.button("🎻 Initialize & Ingest Data"):
        with st.spinner("Provisioning Index..."):
            client = setup_opensearch() # This resets the index
            
            # --- INGEST SYNTHETIC DATA ---
            raw_data = generate_synthetic_data(n=50)
            
            progress_bar = st.progress(0, text="Embedding & Indexing 50+ Documents...")
            
            for i, doc in enumerate(raw_data):
                # Embed description for semantic search
                doc['embedding'] = get_embedding(doc['description'])
                client.index(index=INDEX_NAME, body=doc)
                
                # Update progress
                progress_bar.progress((i + 1) / len(raw_data))
                
            st.success(f"Ingestion Complete! {len(raw_data)} Documents Ready.")
            
            # Cache data for display
            st.session_state['kb_data'] = raw_data

# --- MAIN STAGE ---
st.title("The Conductor & The Orchestra")
st.subheader("Agentic Hybrid Retrieval (Glass Box Demo)")

# 1. KNOWLEDGE BASE INSPECTOR
with st.expander("📂 View Ingested Knowledge Base (Live Data)", expanded=False):
    if 'kb_data' in st.session_state:
        df = pd.DataFrame(st.session_state['kb_data'])
        # Drop vector column for cleanliness
        st.dataframe(df.drop(columns=['embedding']), use_container_width=True)
    else:
        st.info("Knowledge Base is empty. Click 'Initialize' in the sidebar.")

# 2. QUERY INPUT
col1, col2 = st.columns([3, 1])
with col1:
    user_input = st.text_input("Ask the Knowledge Base:", value="Cyberpunk books from 1984")
with col2:
    st.write("") # Spacer
    st.write("") 
    run_btn = st.button("🚀 Execute Agentic Search", type="primary")

if run_btn and user_input:
    # FIX 2: Use get_client() instead of setup_opensearch()
    # This ensures we connect to the EXISTING index instead of wiping it.
    client = get_client() 
    
    # --- PHASE 1: THE CONDUCTOR ---
    st.markdown("### 🧠 Phase 1: The Conductor (Reasoning)")
    
    with st.spinner(f"Agent is reasoning with {model_choice}..."):
        start_time = time.time()
        try:
            agent_response = conductor_agent(user_input, model_choice)
            thought_process = agent_response.get('thought_process', 'No reasoning trace.')
            dsl_query = agent_response.get('dsl', {})
        except Exception as e:
            st.error(f"Agent Failed: {e}")
            st.stop()

    # Visualization of Thought
    c1, c2 = st.columns([2, 1])
    with c1:
        st.markdown(f"**Reasoning Trace:**")
        st.markdown(f"<div class='agent-thought'>{thought_process}</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("**Generated Strategy:**")
        is_hybrid = "hybrid" in dsl_query.get("query", {})
        if is_hybrid:
            st.info("⚡ HYBRID DETECTED")
        else:
            st.warning("⚠ SINGLE MODE")
            
    with st.expander("View Generated DSL Code"):
        st.code(json.dumps(dsl_query, indent=2), language="json")

    # --- PHASE 2: THE ORCHESTRA ---
    st.markdown("### 🎻 Phase 2: The Orchestra (Execution)")
    
    hits = []
    try:
        # Pre-process Neural -> k-NN
        if "hybrid" in dsl_query.get("query", {}):
            queries = dsl_query["query"]["hybrid"]["queries"]
            for q in queries:
                if "neural" in q:
                    text_to_embed = q["neural"]["embedding"]["query_text"]
                    q["knn"] = {
                        "embedding": { # Field name in index
                            "vector": get_embedding(text_to_embed),
                            "k": 5
                        }
                    }
                    del q["neural"]
                # Sanitize Match
                if "match" in q:
                    for field, val in q["match"].items():
                        if isinstance(val, dict): q["match"][field] = val.get("value", str(val))
                # Sanitize Term
                if "term" in q:
                     for field, val in q["term"].items():
                        if isinstance(val, dict): q["term"][field] = val.get("value", val)

        # Execute with Pipeline
        response = client.search(
            index=INDEX_NAME, 
            body=dsl_query,
            params={"search_pipeline": "nlp-search-pipeline"}
        )
        hits = response['hits']['hits']
        
    except Exception as e:
        st.error(f"Execution Error: {e}")

    # --- PHASE 3: THE EXPLAINABILITY ENGINE ---
    st.markdown("### 🎼 Phase 3: The Symphony (Explainability & Results)")
    
    if hits:
        # 3a. Explainability Dashboard
        st.markdown("#### 📊 Decision Weights & Rationale")
        
        ex_col1, ex_col2, ex_col3 = st.columns(3)
        with ex_col1:
            st.markdown(f"<div class='metric-box'><b>Total Hits</b><br><span class='highlight'>{len(hits)}</span></div>", unsafe_allow_html=True)
        with ex_col2:
            st.markdown(f"<div class='metric-box'><b>Keyword Weight</b><br>0.4 (Precision)</div>", unsafe_allow_html=True)
        with ex_col3:
            st.markdown(f"<div class='metric-box'><b>Semantic Weight</b><br>0.6 (Recall)</div>", unsafe_allow_html=True)
        
        st.markdown("")
        # Dynamic Reasoning Output
        rationale = "The system utilized a **Hybrid Strategy**."
        if any("term" in str(q) for q in dsl_query["query"]["hybrid"]["queries"]):
            rationale += " <br>• **Keyword Boost:** A `term` filter was applied because specific entities (Year/Author) were detected."
        if any("knn" in str(q) for q in dsl_query["query"]["hybrid"]["queries"]):
             rationale += " <br>• **Semantic Expansion:** Vector search was used to capture thematic relevance beyond exact words."
        
        st.info(rationale)

        # 3b. Results
        st.markdown("#### 🏆 Top Results")
        for hit in hits:
            score = hit['_score']
            source = hit['_source']
            with st.container():
                cols = st.columns([0.1, 0.9])
                with cols[0]:
                    st.image("https://img.icons8.com/ios/50/FFFFFF/book.png", width=40)
                with cols[1]:
                    st.markdown(f"**{source['title']}** ({source['year']})")
                    st.caption(f"Author: {source['author']}")
                    st.write(source['description'])
                    st.progress(min(score, 1.0), text=f"Hybrid Score: {score:.4f}")
                st.divider()
    else:
        st.warning("No results found. Try clicking 'Initialize' in the sidebar to ensure data is loaded.")