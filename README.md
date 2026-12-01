# Convertidor TrOCR

## Descripción de la aplicación

Convertidor TrOCR es una aplicación web local para transcribir escritura manuscrita en español a partir de una imagen. El usuario selecciona una imagen, consulta su vista previa y recibe el texto reconocido en la misma página.

La aplicación utiliza el modelo [`ifesther/trocr-spanish-handwritten`](https://huggingface.co/ifesther/trocr-spanish-handwritten), ajustado a partir de `microsoft/trocr-base-handwritten`. Está orientado principalmente a imágenes recortadas de una línea de texto manuscrito; no segmenta automáticamente páginas ni varias líneas.

## Herramientas, librerías y frameworks

| Herramienta o dependencia | Versión | Uso |
|---|---|---|
| Python | 3.11.9 | Lenguaje del servidor, la carga del modelo y la descarga de sus archivos. |
| Flask |  | Servidor web, página principal y endpoint `/reconocer`. |
| Pillow | | Abrir la imagen recibida y convertirla a RGB. |
| PyTorch (`torch`) |  | Ejecutar la inferencia; usa CUDA si está disponible y CPU en caso contrario. |
| Torchvision |  | Dependencia de soporte para el entorno de visión por computadora instalado junto a PyTorch. |
| Hugging Face Transformers | `5.16.1`|
| Hugging Face Hub (`huggingface_hub`) | | Descargar el modelo con `download_model.py`. |
| HTML, CSS y JavaScript | Estándares web; sin framework ni versión de librería fijada | Construir, presentar y dotar de interacción a la interfaz en el navegador. |

El proyecto no incluye un archivo de dependencias con versiones fijadas. Los comandos de instalación de abajo instalan las versiones que `pip` resuelva para el Python del entorno.

## Proceso de conversión

```mermaid
flowchart TD
    A[Usuario selecciona una imagen] --> B[JavaScript muestra la vista previa]
    B --> C[El navegador envía la imagen como multipart/form-data]
    C --> D[Flask recibe POST /reconocer]
    D --> E[Pillow abre la imagen y la convierte a RGB]
    E --> F[TrOCRProcessor prepara los píxeles]
    F --> G[El codificador visual ViT extrae características]
    G --> H[El decodificador genera tokens de texto]
    H --> I[El procesador convierte los tokens a texto]
    I --> J[Flask responde con JSON]
    J --> K[JavaScript muestra la transcripción]
```

Al iniciar el servidor, `modelo.py` carga desde `modelos/trocr-spanish-handwritten` el procesador y el modelo, y selecciona CUDA cuando está disponible. Si no, utiliza CPU. Para cada imagen, TrOCR genera hasta 128 tokens con búsqueda por haces (`num_beams=4`); la generación también puede detenerse antes si se alcanza el token final.

La ruta del servidor valida que se haya enviado un archivo y devuelve la transcripción o un error:

```python
def reconocer():
    if "imagen" not in request.files:
        return jsonify({"error": "No se recibió ninguna imagen"}), 400

    archivo = request.files["imagen"]

    if not archivo.filename:
        return jsonify({"error": "Selecciona una imagen"}), 400

    try:
        imagen = Image.open(BytesIO(archivo.read())).convert("RGB")
        texto = reconocer_imagen(imagen)
        return jsonify({"texto": texto})
    except Exception as error:
        return jsonify({"error": str(error)}), 500
```

La función de inferencia prepara la imagen, genera los tokens y los decodifica como texto:

```python
def reconocer_imagen(imagen):
    imagen = imagen.convert("RGB")

    pixel_values = processor(
        images=imagen,
        return_tensors="pt"
    ).pixel_values.to(dispositivo)

    with torch.inference_mode():
        generated_ids = model.generate(
            pixel_values,
            max_new_tokens=128,
            num_beams=4,
            early_stopping=True
        )

    texto = processor.batch_decode(
        generated_ids,
        skip_special_tokens=True
    )[0]

    return texto
```

## Ejecución y uso

### Requisitos

- Python disponible como `python` en PowerShell.
- Conexión a Internet para instalar dependencias y, si hace falta, descargar el modelo.
- Espacio suficiente para los archivos del modelo. Si no están en `modelos/trocr-spanish-handwritten`, el script los descarga desde Hugging Face.
- El reconocimiento se puede ejecutar en CPU; CUDA se utiliza automáticamente si PyTorch la detecta.

### Instalación

Desde la carpeta del proyecto, crea y activa un entorno virtual e instala las dependencias:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install flask pillow transformers huggingface_hub
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

La instalación anterior usa PyTorch para CPU y no descarga los componentes de CUDA. Si el equipo no tiene una GPU NVIDIA, no necesitas hacer nada más: la aplicación reconocerá imágenes usando el procesador.

#### Instalación opcional para GPU NVIDIA

Solo si tienes una GPU NVIDIA y quieres acelerar el reconocimiento, instala la versión de PyTorch compatible con tu controlador. En [la página oficial de instalación de PyTorch](https://pytorch.org/get-started/locally/), selecciona **Windows**, **Pip**, **Python** y la versión de CUDA compatible; ejecuta el comando que aparece en tu entorno virtual. Ese comando sustituye la instalación de CPU. No necesitas instalar CUDA Toolkit por separado. Si no tienes GPU NVIDIA, omite este paso.

Comprueba qué dispositivo detecta PyTorch:

```powershell
python -c "import torch; print('CUDA disponible:', torch.cuda.is_available())"
```

Si muestra `False`, la aplicación seguirá funcionando con CPU.

Si la carpeta `modelos/trocr-spanish-handwritten` no contiene el modelo, descárgalo:

```powershell
python download_model.py
```

### Iniciar el servidor

Desde la carpeta del proyecto y con el entorno virtual activado:

```powershell
python app.py
```

Abre [http://127.0.0.1:5000](http://127.0.0.1:5000). El servidor carga el modelo al iniciarse. Para detenerlo, presiona `Ctrl+C` en la terminal.

### Utilizar la aplicación

1. Selecciona una imagen PNG, JPG, JPEG o WEBP.
2. Comprueba la vista previa y pulsa **Reconocer escritura**.
3. Espera a que termine el reconocimiento; la transcripción aparecerá en el panel **Texto reconocido**.

El resultado se muestra en la página y no se descarga automáticamente. Para una página con varias líneas, recorta cada línea y procésala por separado.

### Archivos principales

- `app.py`: servidor Flask y endpoint que recibe la imagen.
- `modelo.py`: carga el modelo y ejecuta la inferencia.
- `download_model.py`: descarga el checkpoint desde Hugging Face.
- `templates/index.html`: estructura de la interfaz.
- `static/js/aplicacion.js`: selección, vista previa y solicitud de reconocimiento.
- `static/css/estilos.css`: presentación de la interfaz.
- `modelos/trocr-spanish-handwritten/`: archivos del modelo local.
