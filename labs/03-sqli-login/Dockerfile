FROM python:3.12-slim
RUN pip install --no-cache-dir flask==3.0.3
RUN useradd -m -u 1000 app
WORKDIR /srv
COPY app/ ./app/
COPY secure/ ./secure/
USER app
ENV VARIANT=app
EXPOSE 5000
# VARIANT=app -> zaif versiya, VARIANT=secure -> tuzatilgan versiya
CMD ["sh", "-c", "case \"$VARIANT\" in app|secure) exec python \"$VARIANT/app.py\";; *) echo \"VARIANT noto'g'ri: $VARIANT\"; exit 1;; esac"]
