FROM python:3.13-slim
WORKDIR /app
RUN pip install redis "psycopg[binary]"
COPY . .
ENV PYTHONUNBUFFERED=1
CMD ["python", "main.py"]