FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home appuser
COPY app.py curriculum.py run.py ./
COPY static ./static
RUN mkdir /app/data && chown -R appuser:appuser /app/data
USER appuser
ENV HOST=0.0.0.0 PORT=8000 DEUTSCHZEIT_DB=/app/data/deutschzeit.sqlite3
EXPOSE 8000
VOLUME ["/app/data"]
CMD ["python","run.py"]
