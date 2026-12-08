FROM python:3.13-slim
WORKDIR /app/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY frontend/src/ /app/frontend/src/
COPY frontend/offline/ /app/frontend/offline/
ENV KAIREZ_DATA=/data
RUN mkdir /data && useradd -m -u 10001 kairez && chown -R kairez:kairez /data /app
USER kairez
EXPOSE 8000
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000","--workers","1"]
