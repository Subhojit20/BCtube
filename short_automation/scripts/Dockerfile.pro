FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir piper-tts==1.9.2 flask 'moviepy>=2,<3' requests faster-whisper
WORKDIR /scripts
