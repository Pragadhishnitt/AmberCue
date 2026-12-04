# Build from the cue/ folder:  docker build -t amber-cue-specialists cue
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY cue ./cue
COPY data ./data
COPY prices.json .

RUN useradd --create-home cue && mkdir -p /app/.cue && chown cue /app/.cue
USER cue

# Inside a container the server must listen on all interfaces. Set CUE_ALLOWED_HOSTS
# to the name other services use to reach it (for example "cue:8001").
ENV CUE_HOST=0.0.0.0 CUE_PORT=8001
EXPOSE 8001

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=2)" || exit 1

CMD ["python", "-m", "cue"]
