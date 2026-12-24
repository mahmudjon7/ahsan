FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "gunicorn>=23,<27" && useradd -u 10001 -M ahsan && mkdir -p /db /media /static && chown ahsan /db /media /static
COPY . .
USER ahsan
CMD ["gunicorn","config.wsgi:application","--bind","0.0.0.0:8000","--workers","2","--access-logfile","-"]
