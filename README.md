# ModShield
# Offensive Text Detector

## Requisitos
- Docker y Docker Compose
- Python 3.12

## Ejecutar localmente
1. Copia `model.pkl` dentro de `project/`
2. Ejecuta `docker compose up --build`
3. Abre `http://localhost:8000`

## Endpoints
- `GET /health` -> estado del servicio y conexión a PostgreSQL
- `POST /predict` -> predice texto y guarda resultado
- `GET /` -> frontend estático

## Variables de entorno
- `DATABASE_URL`: URL de PostgreSQL
- `MODEL_PATH`: ruta al modelo pickle
