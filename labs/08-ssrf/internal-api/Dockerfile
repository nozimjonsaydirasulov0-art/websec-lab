FROM python:3.12-slim
RUN pip install --no-cache-dir flask==3.0.3
RUN useradd -m -u 1000 app
WORKDIR /srv
COPY app.py .
USER app
EXPOSE 5000
CMD ["python", "app.py"]
