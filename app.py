
from flask import Flask, render_template, request, jsonify
from PIL import Image
from io import BytesIO

from modelo import reconocer_imagen

app = Flask(__name__)

@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/reconocer", methods=["POST"])
def reconocer():

    if "imagen" not in request.files:
        return jsonify({"error": "No se recibió ninguna imagen"}), 400

    archivo = request.files["imagen"]

    if not archivo.filename:
        return jsonify({"error": "Selecciona una imagen"}), 400

    try:
        imagen = Image.open(BytesIO(archivo.read())).convert("RGB")

        texto = reconocer_imagen(imagen)

        return jsonify({
            "texto": texto
        })

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
