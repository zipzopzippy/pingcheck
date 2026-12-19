FROM python:3.14-slim

WORKDIR /pingcheck

COPY requirements.txt .
COPY src/ ./src/

RUN --mount=type=cache,target=/var/cache/apt apt-get update && apt-get install -y --no-install-recommends iputils-ping

RUN pip install --no-cache-dir -r requirements.txt

CMD ["python", "-u", "src/pingcheck.py"]
