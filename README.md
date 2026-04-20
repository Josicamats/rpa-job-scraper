# RPA Bot Template

Template base para bots de automatización de escritorio con Python. Diseñado para integrarse con n8n, agentes de IA y sistemas legacy sin API.

## Stack

- Python 3.12
- pyautogui — control de mouse, teclado y detección por imagen
- pywinauto — inspección y control de ventanas Windows por nombre (sin coordenadas)
- pywin32 / win32com — integración con apps COM (Excel, Outlook, Office)
- FastAPI — exposición de bots como endpoints para n8n u otros orquestadores
- python-dotenv — configuración por entorno

## Estructura

```
rpa-bot-template/
├── bots/                   # un archivo por bot
│   └── reporte_bot.py
├── helpers/                # componentes reutilizables
│   ├── retry.py            # decorador de reintentos con backoff
│   ├── screenshot.py       # captura de pantalla ante errores
│   ├── excel_report.py     # creación de reportes Excel vía COM
│   ├── mailer.py           # envío de emails (OutlookMailer / SMTPMailer)
│   └── window_helper.py    # conexión a ventanas Windows legacy
├── tests/                  # tests de cada helper
├── main.py                 # estructura base init/process/end
├── api.py                  # endpoints FastAPI
├── config.py               # configuración central y excepciones de negocio
├── .env                    # credenciales (no se sube a git)
└── .env.example            # plantilla de variables de entorno
```

## Setup

**1. Clonar el repo**
```bash
git clone https://github.com/tu-usuario/rpa-bot-template.git
cd rpa-bot-template
```

**2. Crear el entorno virtual**
```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash
# o
.venv\Scripts\activate         # Windows CMD
```

**3. Instalar dependencias**
```bash
pip install pyautogui pywin32 opencv-python Pillow fastapi uvicorn python-dotenv pywinauto
```

**4. Configurar variables de entorno**
```bash
cp .env.example .env
```

**5. Correr el bot principal**
```bash
python main.py
```

**6. Levantar la API para n8n**
```bash
uvicorn api:app --reload
```

## Patrón init / process / end

Todos los bots siguen esta estructura en `main.py`:

- `init()` — valida configuración y precondiciones antes de arrancar
- `process(item)` — lógica de un item, se llama en loop
- `end()` — siempre se ejecuta, genera reporte y manda email

### Manejo de errores

Dos tipos de excepción definidos en `config.py`:

- **Business Exception** (`BE1_`, `BE2_`...) — error en los datos del item. El bot continúa con el siguiente y registra el error en el reporte.
- **System Exception** — error de infraestructura. El bot para, captura screenshot y manda email de error.

```python
except (BE1_CampoVacio, BE2_MontoInvalido) as e:
    # loguea y continúa
except Exception as e:
    # screenshot, para todo, manda email
```

## Helpers

### `retry`
Decorador de reintentos configurable. Usarlo en funciones específicas, no en el process completo.
```python
@retry(veces=3, espera=2.0)
def click_boton_guardar():
    ...
```

### `screenshot`
Captura pantalla ante errores y guarda en `logs/screenshots/` con timestamp.
```python
ruta = capturar_error("paso_critico")
```

### `ExcelReport`
Crea, completa y finaliza reportes Excel vía COM.
```python
reporte = ExcelReport("ventas")
reporte.agregar_encabezados(["Nombre", "Monto", "Estado"])
reporte.agregar_linea(["Carlos", 5000, "éxito"])
ruta = reporte.finalizar()
```

### `SMTPMailer` / `OutlookMailer`
Envío de emails de éxito y error con adjuntos. Intercambiables — ambos implementan `MailerBase`.
```python
mailer = SMTPMailer(destinatario, host, puerto, usuario, password)
mailer.enviar_exito("Proceso completado", "47 registros ok", adjuntos=[ruta])
mailer.enviar_error("paso_critico", excepcion, adjuntos=[ruta, screenshot])
```

### `window_helper`
Lanza y conecta a ventanas Windows por título. Compatible con apps legacy en Windows 11.
```python
app, ventana = lanzar_y_conectar("sistema.exe", ".*Nombre del Sistema.*")
ventana.child_window(title="Guardar", control_type="Button").click_input()
```

## API — integración con n8n

```bash
uvicorn api:app --reload
# docs en http://127.0.0.1:8000/docs
```

Cada endpoint recibe datos de n8n, ejecuta el bot y devuelve el resultado como JSON.