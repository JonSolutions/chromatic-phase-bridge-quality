FROM python:3.13-slim-bookworm
RUN pip install --no-cache-dir numpy==2.3.5 scipy==1.17.0
COPY app/recover.py /app/recover.py
COPY data/observations.json /app/data/observations.json
WORKDIR /app
