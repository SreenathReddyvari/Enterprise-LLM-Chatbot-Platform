FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONPATH=/app

EXPOSE 8060 8506

CMD ["uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "8060"]
