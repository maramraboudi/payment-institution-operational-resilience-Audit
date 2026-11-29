FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    P42_CONTAINER=1 \
    P42_DATA_DIR=/tmp/p42-data

WORKDIR /opt/p42

COPY audit/tools/requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && useradd --uid 10001 --create-home app

RUN mkdir -p /tmp/p42-data \
    && chown app:app /tmp/p42-data

COPY audit/tools/api.py audit/tools/p4_2_lab.py audit/tools/streamlit_app.py ./
COPY audit/tools/data/ ./data/

USER app

EXPOSE 5000 8501

CMD ["python", "api.py"]
