FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PROJECT_ROOT=/app \
    HF_HOME=/opt/hf \
    TOKENIZERS_PARALLELISM=false

WORKDIR /app

# CPU-only PyTorch FIRST. The default wheel pulls several GB of NVIDIA CUDA libraries.
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml .
COPY src ./src
RUN pip install --no-cache-dir .

COPY configs ./configs
COPY scripts ./scripts
COPY app ./app
COPY data/raw ./data/raw
COPY artifacts/mmm/results.json ./artifacts/mmm/results.json

# Build-time data steps: cleaned data, then the SQLite database
RUN python scripts/data_load.py && python scripts/build_db.py

# Build-time knowledge base (needs internet): download docs, fail if too few arrived,
# build the FAISS index, and cache the re-ranker model too (ingest only loads the embedder)
RUN python scripts/download_meridian_docs.py \
 && python -c "import pathlib,sys; n=len(list(pathlib.Path('data/knowledge_base').rglob('*.md'))); print(n,'docs'); sys.exit(0 if n>50 else 1)" \
 && python scripts/ingest_docs.py \
 && python -c "from sentence_transformers import CrossEncoder; CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')"

ENV HF_HUB_OFFLINE=1

RUN useradd -m appuser && mkdir -p /app/logs && chown -R appuser /app/logs /opt/hf
USER appuser

EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request as u; u.urlopen('http://localhost:8501/_stcore/health')" || exit 1

CMD ["streamlit", "run", "app/streamlit_app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true", \
     "--server.fileWatcherType=none", "--browser.gatherUsageStats=false"]