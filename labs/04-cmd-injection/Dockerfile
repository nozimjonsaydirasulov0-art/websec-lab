FROM python:3.12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends iputils-ping \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir flask==3.0.3
RUN useradd -m -u 1000 app && mkdir -p /flag && chown app:app /flag
WORKDIR /srv
COPY app/ ./app/
COPY secure/ ./secure/
USER app
ENV VARIANT=app
EXPOSE 5000
CMD ["sh", "-c", "case \"$VARIANT\" in app|secure) exec python \"$VARIANT/app.py\";; *) echo \"VARIANT noto'g'ri: $VARIANT\"; exit 1;; esac"]
