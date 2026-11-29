
import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

RUTA_MODELO = "./modelos/trocr-spanish-handwritten"

dispositivo = "cuda" if torch.cuda.is_available() else "cpu"

print("Dispositivo:", dispositivo)
print("Cargando modelo español...")

processor = TrOCRProcessor.from_pretrained(
    RUTA_MODELO,
    local_files_only=True
)

model = VisionEncoderDecoderModel.from_pretrained(
    RUTA_MODELO,
    local_files_only=True
).to(dispositivo)

model.eval()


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
