#small Linux image that already has Python
FROM python:3.14-slim

WORKDIR /code

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY app.py predictor.py ./
COPY model/ ./model/

# the port the API uses
EXPOSE 8000


CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]