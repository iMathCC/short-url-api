FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app

# O volume nomeado herda o dono desta pasta quando é criado
RUN useradd --system --no-create-home app && mkdir data && chown app data
USER app

ENV DATABASE_URL=sqlite:////app/data/shortener.db
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
