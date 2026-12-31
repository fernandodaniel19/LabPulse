# LabPulse · Soporte de laboratorios

Tablero local para priorizar reparaciones y reconocer fallas recurrentes. Al abrir una incidencia se muestra cuántas veces se reportó ese equipo, incluso si los casos anteriores ya se cerraron.

**JavaScript y HTML → API REST con FastAPI → SQLite**

## Inicio rápido

Con Python 3.11 o 3.12 desde la carpeta del proyecto:

```sh
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```

Abre [el tablero](http://127.0.0.1:8000) o [la documentación interactiva](http://127.0.0.1:8000/docs).

## Demostración en dos minutos

1. Registra una falla de red de prioridad alta para PC-08.
2. Pulsa **Resolver** y documenta el cambio de cable.
3. Registra otra falla para PC-08. Comprueba que el historial indica dos reportes.
4. Filtra por **Resueltas** y busca «cable» para recuperar la reparación anterior.

| Método | Ruta | Resultado |
|---|---|---|
| GET | /api/tickets | Lista ordenada con el total por equipo |
| POST | /api/tickets | Alta con código, problema y prioridad |
| PATCH | /api/tickets/{id}/resolve | Guarda la solución y la hora UTC en una sola operación |

El cierre condicional evita sobrescribir una solución si dos usuarios cierran el mismo caso. La API devuelve 409 si ya está resuelto, 404 si no existe y 422 si los datos son inválidos.

## Pruebas

```sh
python -m unittest
# Opcional, para verificar el navegador y generar preview.png
python -m pip install playwright
python -m playwright install chromium
python browser_test.py
```

Las pruebas usan bases temporales. Los registros normales se guardan en lab.sqlite3. Puedes cambiar la ruta con LABPULSE_DB.

**Alcance:** prototipo local sin autenticación. Mantén el servidor en localhost y utiliza datos ficticios. Para desplegarlo en una institución faltan control de acceso, copias de seguridad y una política de retención.
