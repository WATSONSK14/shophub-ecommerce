# Python 3.11 tabanlı hafif bir imaj kullanıyoruz
FROM python:3.11-slim

# Çalışma dizinini ayarla
WORKDIR /app

# Python'un pyc dosyaları üretmesini ve çıktıları tamponlamasını engelle (Loglar anlık görünsün)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=run.py

# Sistem bağımlılıklarını kur (Gerekirse build araçları buraya eklenir)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Bağımlılıkları kopyala ve kur
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Gunicorn'u üretim sunucusu olarak ekle
RUN pip install --no-cache-dir gunicorn

# Proje dosyalarını kopyala (instance/ içindeki DB dahil)
COPY . .

# Log klasörünün varlığından emin ol
RUN mkdir -p logs

# Portu dışarı aç (Render genelde PORT env değişkenini kullanır)
EXPOSE 5000

# Uygulamayı gunicorn ile başlat (4 core, host 0.0.0.0, port 5000)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "run:app"]
