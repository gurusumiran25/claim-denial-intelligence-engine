# One image for both the Streamlit app and the API. Needs the demo/ folder (python -m src.serving.make_demo_bundle).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# LightGBM needs the OpenMP runtime, which the slim image does not include.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt requirements-app.txt ./
RUN pip install -r requirements-app.txt

COPY src ./src
COPY app ./app
COPY knowledge ./knowledge
COPY demo ./demo
COPY .streamlit ./.streamlit
# The Project Assistant indexes these committed Markdown sources at runtime.
COPY README.md ./README.md
COPY docs ./docs

ENV APP_DATA_DIR=/app/demo \
    MODELS_DIR=/app/demo/model \
    FEEDBACK_PATH=/app/feedback/feedback.csv

RUN useradd --create-home appuser \
    && mkdir -p /app/feedback \
    && chown -R appuser /app
USER appuser

EXPOSE 8501 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
