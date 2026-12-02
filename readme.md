# Miniconda
Descarga: https://www.anaconda.com/download/success?reg=skipped-miniconda

**Instalación:**

- Marcar "Clear package cache upon completion"

# Requisitos
- con conda: 
    - `conda env create -f environment.yml`
    - `conda activate dixi-bot`
    - `conda env update -f environment.yml --prune`
- sin conda: `pip install -r requirements.txt`

**Comandos:**
| comando | descripción |
|--|--|
|`conda --version`|versión|
|`conda create --prefix ./env python=3.11 -y`|Crear ambiente en proyecto|
|`conda activate ./env`|Activar ambiente ya creado en proyecto|
|`conda env create -f environment.yml`|Crea ambiente en proyecto basado .yml|
|`conda activate dixi-bot`|Activar ambiente ya creado en proyecto|
|`conda deactivate`|Desactivar el ambiente|
|`conda env update -f environment.yml --prune`|Actualizar libs|


## Front
- `pip install -r requirements.txt`
- Iniciar la interfaz NiceGUI desde la raíz del proyecto:
    - Windows: `python ui/app.py`
    - https://app.dixibot.local:8501 o https://admin.dixibot.local:8501
- Configura Cognito en el `.env` local con las variables `COGNITO_WEBAPP_*` y `COGNITO_WEBADMIN_*`. En despliegues, define estas variables en el entorno o en el gestor de secretos.
- Para que las sesiones sigan siendo válidas tras reiniciar el servidor, define la variable de entorno `NICEGUI_STORAGE_SECRET` con una clave aleatoria persistente.

# Herramientas

## Database
- https://neon.com/