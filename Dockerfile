FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Container içindeki çalışma klasörü (yoksa oluşturur, "cd" gibi)
WORKDIR /app

# ÖNCE sadece requirements.txt'yi kopyala ve kur.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# SONRA kodu kopyala (en sık değişen şey en sona)
COPY src/ ./src/

# Konteyner çalışınca bu komut çalışır; docker run'a verdiğin argümanlar sonuna eklenir.
ENTRYPOINT ["python", "src/video_processor.py"]