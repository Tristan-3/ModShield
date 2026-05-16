# ModShield - Validation Report

**Fecha:** 16 de mayo de 2026

## Resumen
Se ha validado el correcto funcionamiento del servicio ModShield en entorno local (SQLite). Verificaciones realizadas: arranque de la API, carga del modelo, endpoints `/health`, `/predict` y `/` (frontend), y persistencia de predicciones en la base de datos SQLite `modshield.db`.

## Resultados clave
- Estado del servidor: en ejecución (http://127.0.0.1:8000) al finalizar las pruebas.
- `/health`: responde `{"status":"ok","database":"connected"}` (200 OK).
- `/predict`: POST con `{"text":"This is a great day!"}` → respuesta:

```json
{"prediction":"NOT OFFENSIVE","confidence":95.08,"raw_prediction":0,"saved":true}
```

- Frontend `/`: carga con código 200 OK.
- Persistencia: la tabla `predictions` en `modshield.db` contiene registros de las peticiones realizadas.

## Registro verificado en la BD (último registro)
- id: 1
- text: "This is a great day!"
- prediction: "NOT OFFENSIVE"
- confidence: 95.08
- raw_prediction: "0"
- created_at: 2026-05-15 14:06:30.309885

## Comandos y pasos para reproducir
1. Instalar dependencias (desde PowerShell):

```powershell
Set-Location 'c:\Users\alexc\Documents\Github2\ModShield'
C:/Users/alexc/AppData/Local/Python/bin/python.exe -m pip install -r python_requirements.txt
```

2. Iniciar servidor local (usar SQLite para validación):

```powershell
Set-Location 'c:\Users\alexc\Documents\Github2\ModShield'
$env:DATABASE_URL = "sqlite:///./modshield.db"
C:/Users/alexc/AppData/Local/Python/bin/python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

3. Comprobar salud:

```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -Method GET -UseBasicParsing
```

4. Hacer una predicción de prueba:

```powershell
$payload = @{ text = "This is a great day!" } | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8000/predict" -Method POST -ContentType "application/json" -Body $payload -UseBasicParsing
```

5. Verificar registros en la base de datos (ejemplo):

```powershell
# Genera y ejecuta un script temporal que lista los últimos registros
$code=@'
import sqlite3, os, json, sys

db = "modshield.db"
if not os.path.exists(db):
    print(json.dumps({"error":"no_db"}))
    sys.exit()
conn = sqlite3.connect(db)
cur = conn.cursor()
cur.execute("SELECT id, text, prediction, confidence, raw_prediction, created_at FROM predictions ORDER BY id DESC LIMIT 20")
rows = cur.fetchall()
out = [{"id": r[0], "text": r[1], "prediction": r[2], "confidence": r[3], "raw_prediction": r[4], "created_at": r[5]} for r in rows]
print(json.dumps({"count": len(out), "rows": out}, ensure_ascii=False))
conn.close()
'@
Set-Content -Path check_db.py -Value $code -Encoding UTF8
C:/Users/alexc/AppData/Local/Python/bin/python.exe check_db.py
Remove-Item check_db.py
```

## Observaciones y recomendaciones
- El archivo `model.pkl` fue cargado correctamente, aunque aparecen warnings de versión de scikit-learn (el modelo fue generado con scikit-learn 1.5.2 y el entorno utiliza 1.8.0). Recomiendo regenerar el `model.pkl` usando la versión actual de scikit-learn para eliminar avisos y asegurar compatibilidad a futuro.
- En producción usar PostgreSQL en lugar de SQLite; la configuración `DATABASE_URL` ya está preparada para `postgresql+psycopg://`.

---

Repositorio: ver [AUDIT_REPORT.md](AUDIT_REPORT.md) para detalles del análisis y cambios aplicados.
