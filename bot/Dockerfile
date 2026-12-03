FROM python:3.12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium chromium-driver fonts-dejavu-core \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir flask==3.0.3 selenium==4.25.0
RUN useradd -m -u 1000 bot
WORKDIR /srv
COPY bot.py .
USER bot
EXPOSE 5000
CMD ["python", "bot.py"]
