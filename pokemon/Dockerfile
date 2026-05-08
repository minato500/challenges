FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN useradd -m ctfuser

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY templates/ templates/
COPY app.py .
COPY flag.txt .

RUN cp flag.txt /flag.txt && \
    chmod 444 /flag.txt

RUN chown -R ctfuser:ctfuser /app

USER ctfuser

EXPOSE 5000

CMD ["python", "app.py"]
