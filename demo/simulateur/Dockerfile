# Simulateur d'UHome et outil de mise en service de la démonstration (contexte : dossier demo/).
FROM python:3.13-slim
RUN pip install --no-cache-dir aiohttp==3.12.15
WORKDIR /app
COPY simulateur /app/simulateur
COPY provisionner.py /app/provisionner.py
ENV PYTHONUNBUFFERED=1
EXPOSE 8099
CMD ["python", "-m", "simulateur"]
