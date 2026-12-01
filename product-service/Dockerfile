FROM python:3.7-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /productapp

COPY requirements.txt /productapp/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . /productapp

RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser \
    && chown -R appuser:appgroup /productapp
USER appuser

EXPOSE 5002

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5002/api/products', timeout=3)" || exit 1

CMD ["python", "entrypoint.py"]
