FROM python:3.12-slim
RUN pip install --no-cache-dir flask==3.0.3 markdown==3.7
RUN useradd -m -u 1000 app && mkdir -p /data && chown app:app /data
WORKDIR /srv
COPY . .
USER app
EXPOSE 5000
CMD ["python", "app.py"]
