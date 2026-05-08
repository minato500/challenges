FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY y0uc4nts3em3.py .
COPY templates/ ./templates/

RUN mkdir -p uploads

COPY uploads/ ./uploads/

RUN chmod -R 755 /app
RUN chmod -R 777 /app/uploads

EXPOSE 5000

CMD ["python", "/app/y0uc4nts3em3.py"]
