# Convertidor TrOCR

Aplicación web local para reconocer escritura manuscrita en español a partir de una imagen. Permite seleccionar una imagen, ver su vista previa y mostrar la transcripción generada por el modelo TrOCR.

## Cómo funciona

La aplicación está construida con Flask. El navegador envía la imagen al servidor, que la prepara con el procesador del modelo y ejecuta la inferencia con PyTorch. El modelo usado es [`ifesther/trocr-spanish-handwritten`](https://huggingface.co/ifesther/trocr-spanish-handwritten), un ajuste de `microsoft/trocr-base-handwritten` para escritura contemporánea en español.

```mermaid
flowchart LR
    A[Imagen manuscrita] --> B[Procesador TrOCR]
    B --> C[Preparación de píxeles]
    C --> D[Codificador visual ViT]
    D --> E[Representación visual]
    E --> F[Decodificador de texto autoregresivo]
    F --> G[Tokens reconocidos]
    G --> H[Texto en español]
    H --> I[Resultado mostrado en el navegador]
```

En cada paso de generación, el decodificador predice el siguiente token usando la imagen y los tokens generados anteriormente; el proceso termina al alcanzar el token final o el límite configurado.

## Requisitos

- Python instalado y disponible como `python` en la terminal.
- Conexión a Internet para instalar las dependencias y descargar el modelo.
- Espacio libre para el modelo: el archivo de pesos incluido ocupa aproximadamente 1,34 GB.
- CPU compatible con PyTorch. CUDA se utiliza automáticamente cuando está disponible; en CPU la inferencia puede ser más lenta.

## Instalación y descarga

Abre PowerShell en la carpeta del proyecto y, de ser posible, crea un entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instala las dependencias:

```powershell
python -m pip install --upgrade pip
python -m pip install flask pillow torch torchvision transformers huggingface_hub
```

Descarga el modelo desde Hugging Face:

```powershell
python download_model.py
```

El script guarda el modelo en `modelos/trocr-spanish-handwritten`. Esta descarga se realiza una sola vez; la aplicación carga el modelo desde esa carpeta y no necesita conectarse a Hugging Face al reconocer imágenes.

## Ejecutar la aplicación

Desde la carpeta del proyecto, con el entorno virtual activado:

```powershell
python app.py
```

Abre [http://127.0.0.1:5000](http://127.0.0.1:5000) en el navegador. El modelo se carga al iniciar el servidor. Para detenerlo, presiona `Ctrl+C` en la terminal.

## Uso

1. Selecciona una imagen en el panel izquierdo.
2. Revisa la vista previa y presiona **Reconocer escritura**.
3. La transcripción aparecerá en el panel derecho.

Se aceptan imágenes PNG, JPG, JPEG y WEBP. El texto se muestra en la página y no se descarga automáticamente.

## Alcance y limitaciones

- El modelo está diseñado principalmente para imágenes de una línea de texto manuscrito. Puede reconocer mal imágenes borrosas, escritura difícil o texto muy pequeño.
- No se incluye detección ni segmentación de líneas: para una página completa, recorta primero cada línea y procesa las líneas por separado.
- Los resultados son una predicción automática y pueden requerir corrección manual.
- Los pesos descargados se guardan localmente; una vez instaladas las dependencias y descargado el modelo, el reconocimiento puede ejecutarse sin Internet.

## Archivos principales

- `app.py`: servidor Flask y endpoint que recibe la imagen.
- `modelo.py`: carga el procesador/modelo local y genera la transcripción.
- `download_model.py`: descarga el checkpoint desde Hugging Face.
- `templates/index.html`: estructura de la interfaz.
- `static/css/estilos.css`: presentación adaptable a pantallas grandes y móviles.
- `static/js/aplicacion.js`: selección, vista previa y petición de reconocimiento.
- `modelos/trocr-spanish-handwritten/`: archivos del modelo descargado.