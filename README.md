
-----

# 🎻 Agentic Hybrid Retrieval (Glass Box Demo)

A transparent, "Glass Box" demonstration of **Agentic RAG** using **OpenSearch** and **Local LLMs** (Ollama). Can work with both open sourced and legacy models.

This project demonstrates how to orchestrate a "Conductor" (an LLM Agent) to dynamically control an "Orchestra" (OpenSearch Hybrid Search Pipeline). It visualizes the chain-of-thought reasoning, query translation, and the specific weights used to retrieve results.

-----

## 🌟 Features

  * **100% Local & Open Source**: Runs on **OpenSearch** (Docker) and **Ollama** (Llama 3.2 / Mistral). No external API keys required.
  * **Agentic Orchestration**: The LLM analyzes user intent to decide between Keyword (Lexical), Semantic (Neural), or Hybrid search strategies.
  * **"Glass Box" Observability**: The UI highlights exactly *why* a result was returned, showing the generated DSL, the reasoning trace, and the pipeline weights.
  * **Synthetic Data Generator**: Auto-generates a sci-fi book dataset to demonstrate capabilities immediately.

-----

## 🏗 Architecture

1.  **The Conductor (Agent)**: A Python-based agent (using `ollama`) that converts natural language into OpenSearch DSL.
2.  **The Orchestra (Search Engine)**: OpenSearch running in Docker, configured with a custom **Normalization Pipeline** for hybrid score merging.
3.  **The Interface**: A Streamlit app that visualizes the entire process.

-----

## 🛠 Prerequisites

Before running the demo, ensure you have the following installed:

1.  **Docker Desktop** (for running OpenSearch).
2.  **Python 3.10+**.
3.  **Ollama** (for running the local LLM). [Download here](https://ollama.com).

-----

## 🚀 Installation Guide

### 1\. Clone the Repository

```bash
git clone https://github.com/your-username/agentic-hybrid-retrieval.git
cd agentic-hybrid-retrieval
```

### 2\. Set up the Python Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

**Create a `requirements.txt` file with:**

```text
streamlit
opensearch-py
ollama
pandas
python-dotenv
```

### 3\. Prepare the Local Models (Ollama)

We need a reasoning model (Conductor) and an embedding model (for Vectors). Run these commands in your terminal:

```bash
ollama pull llama3.2         # The Brain (3B params, fast)
ollama pull nomic-embed-text # The Embeddings (768 dimensions)
```

### 4\. Start OpenSearch (Docker)

We use the official OpenSearch image with the security plugin enabled. Run this command to start the container:

```bash
docker run -d \
  -p 9200:9200 \
  -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "OPENSEARCH_INITIAL_ADMIN_PASSWORD=AgenticSearch2025!" \
  opensearchproject/opensearch:latest
```

> **Note**: The password `AgenticSearch2025!` is hardcoded in `setup_stage.py`. If you change it here, update the Python file as well.

-----

## ▶️ Running the Demo

1.  **Ensure Ollama is running**:
      * Launch the Ollama app, OR run `ollama serve` in a terminal.
2.  **Launch the App**:
    ```bash
    streamlit run app.py
    ```
3.  **Initialize Data**:
      * Go to the browser (usually `http://localhost:8501`).
      * In the Sidebar, click **"🎻 Initialize & Ingest Data"**.
      * Wait for the progress bar to finish indexing the synthetic documents.
4.  **Search**:
      * Enter a query (e.g., *"Cyberpunk books from 1984"*).
      * Click **"🚀 Execute Agentic Search"**.

-----

## 📂 Project Structure

  * `app.py`: The main entry point. Handles the UI, visualization, and executes the search against OpenSearch.
  * `agent_brain.py`: Contains the logic for the LLM "Conductor". It performs Chain-of-Thought reasoning and generates JSON DSL.
  * `setup_stage.py`: Handles database connection, index creation (mapping), pipeline registration, and synthetic data generation.

-----

## 🔧 Troubleshooting & Common Errors

If you encounter issues, check this list of common errors we resolved during development:

### 1\. `ConnectionRefusedError: [Errno 61]`

  * **Cause**: The Python script cannot find OpenSearch.
  * **Solution**: Ensure your Docker container is running. Run `docker ps`. If empty, run the Docker command in the Installation section.

### 2\. `AuthenticationException(401, '')`

  * **Cause**: The password in `setup_stage.py` does not match the Docker environment variable.
  * **Solution**: Ensure `OPENSEARCH_INITIAL_ADMIN_PASSWORD` in your Docker command matches the `http_auth` tuple in `setup_stage.py`.

### 3\. `RequestError: mapper_parsing_exception ... nmslib engine is deprecated`

  * **Cause**: You are using a newer version of OpenSearch (2.17+ or 3.0) where `nmslib` is removed.
  * **Solution**: We use `"engine": "faiss"` or `"engine": "lucene"` in the `setup_stage.py` index mappings.

### 4\. `RequestError: pipeline with id [nlp-search-pipeline] does not exist`

  * **Cause**: This error occurs if you try to set a *Search* pipeline as the *Default* (Ingest) pipeline in index settings.
  * **Solution**: The pipeline is applied at **query time** in `app.py` via `params={"search_pipeline": "nlp-search-pipeline"}`, not in the index settings.

### 5\. `ConnectionError: Failed to connect to Ollama`

  * **Cause**: The Ollama background service is not running.
  * **Solution**: Open the Ollama application or run `ollama serve` in a separate terminal.

### 6\. No Results Found (after clicking Execute)

  * **Cause**: The index might have been reset by the script logic, or the data wasn't initialized.
  * **Solution**: Click the **Initialize & Ingest Data** button in the sidebar *once*. Then, ensure `app.py` uses `get_client()` instead of `setup_opensearch()` inside the search button logic (already fixed in current code).

-----

## 📜 License

Distributed under the Apache 2.0 License. See `LICENSE` for more information.

-----

*Built for OpenSearchCon 2025* 🎻
