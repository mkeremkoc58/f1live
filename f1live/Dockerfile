FROM python:3.10-slim

RUN apt-get update && apt-get install -y ffmpeg fonts-dejavu-core && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY stream.py .

CMD ["python", "stream.py"]
