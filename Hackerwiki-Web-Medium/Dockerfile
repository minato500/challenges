FROM python:3.9-slim

WORKDIR /app
RUN groupadd -r ctf-player && \
    useradd -r -g ctf-player -s /sbin/nologin -c "CTF Player User" ctf-player

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mv flag.txt /flag.txt && \
    chown root:root /flag.txt && \
    chmod 0444 /flag.txt

RUN chown -R ctf-player:ctf-player /app
USER ctf-player
RUN python -c "from app import init_db; init_db()"

EXPOSE 5000

CMD ["python", "app.py"]
