FROM python:3.7-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /orderapp

COPY requirements.txt /orderapp/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . /orderapp

RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser \
    && chown -R appuser:appgroup /orderapp
USER appuser

EXPOSE 5003

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5003/api/orders', timeout=3)" || exit 1

CMD ["python", "entrypoint.py"]
