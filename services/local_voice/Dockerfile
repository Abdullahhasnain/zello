FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends espeak-ng \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY services/local_voice/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/local_voice/main.py ./main.py
EXPOSE 8002
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
