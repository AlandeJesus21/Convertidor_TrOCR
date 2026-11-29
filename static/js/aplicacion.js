
const inputImagen = document.getElementById("imagen");
const preview = document.getElementById("preview");
const vistaPrevia = document.getElementById("vista-previa");

const btnReconocer = document.getElementById("btn-reconocer");

const resultado = document.getElementById("resultado");
const estado = document.getElementById("estado");

let imagenSeleccionada = null;

inputImagen.addEventListener("change", () => {

    const archivo = inputImagen.files[0];

    if (!archivo) return;

    imagenSeleccionada = archivo;

    preview.src = URL.createObjectURL(archivo);

    vistaPrevia.style.display = "block";

    btnReconocer.disabled = false;

    resultado.value = "";

    estado.textContent = "";
});


btnReconocer.addEventListener("click", async () => {

    if (!imagenSeleccionada) return;

    const datos = new FormData();

    datos.append("imagen", imagenSeleccionada);

    btnReconocer.disabled = true;

    estado.textContent = "Reconociendo escritura...";

    try {

        const respuesta = await fetch("/reconocer", {
            method: "POST",
            body: datos
        });

        const datosRespuesta = await respuesta.json();

        if (!respuesta.ok) {
            throw new Error(datosRespuesta.error);
        }

        resultado.value = datosRespuesta.texto;

        estado.textContent = "Reconocimiento completado.";

    } catch (error) {

        estado.textContent = "Error: " + error.message;

    } finally {

        btnReconocer.disabled = false;

    }

});
