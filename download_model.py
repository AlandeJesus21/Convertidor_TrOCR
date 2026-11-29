from huggingface_hub import snapshot_download

modelo = "ifesther/trocr-spanish-handwritten" #sacado de https://huggingface.co/ifesther/trocr-spanish-handwritten

ruta = snapshot_download(
    repo_id=modelo,
    local_dir="./modelos/trocr-spanish-handwritten"
)

print("Modelo descargado correctamente:")
print(ruta)