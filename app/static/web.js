"use strict";
/* La web (P2, ex6): sube el vídeo a POST /video/jobs, pregunta cómo va cada
   medio segundo y enseña el resultado. */

const MAX_MB = 100;
const SEGMENTOS = 48;
const SALIDAS = {
  vp8: ["VP8", "El más antiguo de los cuatro. Con el mismo bitrate es el que peor se ve, pero lo abre casi cualquier navegador."],
  vp9: ["VP9", "Se ve bastante mejor que VP8 con los mismos datos, y lo reproducen los navegadores actuales."],
  h265: ["H.265", "Empata con VP9 en calidad. No todos los navegadores lo reproducen; si el tuyo no puede, descarga el archivo."],
  av1: ["AV1", "El que mejor se ve con el mismo bitrate en nuestras pruebas, sobre todo con pocos datos."],
  ladder: ["Ladder", "Varias versiones a la vez. El reproductor pasa de una a otra según tu conexión. Nunca se amplía: solo salen las que caben en el original."],
};
// Bitrate de partida según el alto del vídeo: los de nuestra ladder (ex4).
const SUGERIDO = [[1080, 4000], [720, 1800], [480, 800], [0, 500]];

const $ = (id) => document.getElementById(id);
let archivo = null;
let trabajando = false;
let limpiar = () => {};

const coma = (n, d = 1) => n.toLocaleString("es", { maximumFractionDigits: d, minimumFractionDigits: d });
const megas = (bytes) => (bytes < 1e5 ? `${coma(bytes / 1e3, 0)} kB` : `${coma(bytes / 1e6)} MB`);
const salida = () => document.querySelector("input[name=salida]:checked").value;

/* --- Pantalla --- */

for (let i = 0; i < SEGMENTOS; i++) $("vumetro").append(document.createElement("i"));

function pantalla(mensaje, detalle = "", tanto = 0, mal = false) {
  $("mensaje").textContent = mensaje;
  $("detalle").textContent = detalle;
  $("cifra").textContent = Math.floor(tanto);
  $("pantalla").classList.toggle("mal", mal);
  $("vumetro").setAttribute("aria-valuenow", Math.floor(tanto));
  const on = Math.round(tanto / 100 * SEGMENTOS);
  [...$("vumetro").children].forEach((s, i) => s.classList.toggle("on", i < on));
}

/* --- Proceso --- */

for (const [valor, [nombre]] of Object.entries(SALIDAS)) {
  const tecla = document.createElement("label");
  tecla.className = "tecla";
  tecla.innerHTML = `<input type="radio" name="salida" value="${valor}"><span>${nombre}</span>`;
  $("teclas").append(tecla);
}
document.querySelector("input[value=av1]").checked = true;

// El fader es logarítmico, como el de una mesa: de 50 a 8000 kb/s.
const kbpsDe = (pos) => {
  const kbps = 50 * (8000 / 50) ** (pos / 1000);
  return kbps < 1000 ? Math.round(kbps / 10) * 10 : Math.round(kbps / 100) * 100;
};
const posicionDe = (kbps) => Math.round(1000 * Math.log(kbps / 50) / Math.log(8000 / 50));

function ponerBitrate(kbps) {
  $("bitrate").value = posicionDe(kbps);
  actualizar();
}

function actualizar() {
  const esLadder = salida() === "ladder";
  $("explica").textContent = SALIDAS[salida()][1];
  $("fader").hidden = esLadder;
  $("escalones").hidden = !esLadder;
  $("kbps").textContent = `${kbpsDe(+$("bitrate").value).toLocaleString("es")} kb/s`;
  $("bitrate").setAttribute("aria-valuetext", $("kbps").textContent);
  $("convertir").textContent = esLadder ? "Crear la ladder" : `Convertir a ${SALIDAS[salida()][0]}`;
  $("convertir").disabled = !archivo || trabajando;
}
$("teclas").onchange = actualizar;
$("bitrate").oninput = actualizar;
ponerBitrate(500);

/* --- Entrada --- */

function elegir(nuevo) {
  if (!nuevo || trabajando) return;
  if (nuevo.size > MAX_MB * 1024 * 1024) {
    pantalla("Ese vídeo es demasiado grande", `Pesa ${megas(nuevo.size)} y el máximo son ${MAX_MB} MB. Recórtalo y prueba otra vez.`, 0, true);
    return;
  }
  archivo = nuevo;
  $("nombre").textContent = archivo.name;
  $("ficha").textContent = megas(archivo.size);
  const mini = $("miniatura");
  URL.revokeObjectURL(mini.src);
  mini.src = URL.createObjectURL(archivo);
  // Si el navegador no abre ese formato no pasa nada: la API sí lo lee.
  mini.onloadedmetadata = () => {
    $("ficha").textContent = `${mini.videoWidth} x ${mini.videoHeight}, ${coma(mini.duration)} s, ${megas(archivo.size)}`;
    ponerBitrate(SUGERIDO.find(([alto]) => mini.videoHeight >= alto)[1]);
    mini.currentTime = Math.min(1, mini.duration / 2);
  };
  pantalla("Listo para convertir", archivo.name);
  actualizar();
}
$("archivo").onchange = (e) => elegir(e.target.files[0]);
const bandeja = $("bandeja");
bandeja.ondragover = (e) => { e.preventDefault(); bandeja.classList.add("encima"); };
bandeja.ondragleave = () => bandeja.classList.remove("encima");
bandeja.ondrop = (e) => { e.preventDefault(); bandeja.classList.remove("encima"); elegir(e.dataTransfer.files[0]); };

/* --- Convertir --- */

// XMLHttpRequest y no fetch: fetch no dice cuánto se lleva subido.
function subir(datos, alAvanzar) {
  return new Promise((bien, mal) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/video/jobs");
    xhr.responseType = "json";
    xhr.upload.onprogress = (e) => alAvanzar(100 * e.loaded / e.total);
    xhr.onload = () => (xhr.status === 202 ? bien(xhr.response)
      : mal(new Error(typeof xhr.response?.detail === "string" ? xhr.response.detail : `La API ha contestado ${xhr.status}.`)));
    xhr.onerror = () => mal(new Error("No se llega a la API. Comprueba que Docker sigue en marcha."));
    xhr.send(datos);
  });
}

const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

async function seguir(id, nombre) {
  for (let fallos = 0; ;) {
    let trabajo;
    try {
      const r = await fetch(`/video/jobs/${id}`);
      trabajo = await r.json();
      if (!r.ok) throw new Error(trabajo.detail);
      fallos = 0;
    } catch (error) {
      if (++fallos >= 5) throw error;
      await esperar(1000);
      continue;
    }
    if (trabajo.status === "done") return trabajo;
    if (trabajo.status === "error") throw new Error(trabajo.error);
    if (trabajo.status === "queued") pantalla("En cola", "Hay otro vídeo delante");
    else pantalla(nombre, `${coma(trabajo.elapsed_s, 0)} s trabajando`, trabajo.progress);
    await esperar(500);
  }
}

$("formulario").onsubmit = async (e) => {
  e.preventDefault();
  if (!archivo || trabajando) return;
  const que = salida();
  const original = archivo;
  trabajando = true;
  actualizar();
  limpiar();
  $("resultado").hidden = true;
  const datos = new FormData();
  datos.append("output", que);
  datos.append("bitrate", kbpsDe(+$("bitrate").value));
  datos.append("file", original);
  try {
    const creado = await subir(datos, (tanto) => pantalla("Subiendo el vídeo", original.name, tanto));
    const hecho = await seguir(creado.id, que === "ladder" ? "Creando la ladder" : `Codificando en ${SALIDAS[que][0]}`);
    pantalla(que === "ladder" ? "Ladder lista" : `${SALIDAS[que][0]} listo`, `Ha tardado ${coma(hecho.elapsed_s)} s`, 100);
    ensenar(que, original, hecho.result);
  } catch (error) {
    pantalla("No ha salido", error.message, 0, true);
  } finally {
    trabajando = false;
    actualizar();
  }
};

/* --- Resultado --- */

function comparacion(filas) {
  const mayor = Math.max(...filas.map(([, bytes]) => bytes));
  const lista = document.createElement("dl");
  lista.className = "comparacion";
  filas.forEach(([nombre, bytes], i) => {
    lista.insertAdjacentHTML("beforeend", `<dt>${nombre}</dt>
      <dd class="barra${i ? " nuevo" : ""}"><i style="width:${100 * bytes / mayor}%"></i></dd><dd>${megas(bytes)}</dd>`);
  });
  return lista;
}

function ensenar(que, original, r) {
  const caja = $("resultado");
  caja.replaceChildren();
  if (que === "ladder") {
    const reproductor = document.createElement("div");
    caja.append(reproductor,
      comparacion([["Original", original.size], ...r.renditions.map((v) => [v.name, v.size_bytes])]));
    limpiar = montarReproductor(reproductor, r.stream_id);
  } else {
    const video = document.createElement("video");
    video.controls = true;
    video.playsInline = video.muted = video.autoplay = true;
    video.src = r.url;
    const acciones = document.createElement("div");
    acciones.className = "acciones";
    const bajar = document.createElement("a");
    bajar.className = "boton chico";
    bajar.href = r.url;
    bajar.download = `${original.name.replace(/\.[^.]+$/, "")}_${que}.${r.media_type.split("/")[1]}`;
    bajar.textContent = "Descargar";
    acciones.append(bajar);
    video.onerror = () => {
      video.hidden = true;
      acciones.insertAdjacentHTML("beforeend", `<p class="aviso">Tu navegador no reproduce ${SALIDAS[que][0]}. El archivo está bien: descárgalo y ábrelo con VLC.</p>`);
    };
    caja.append(video, comparacion([["Original", original.size], [SALIDAS[que][0], r.size_bytes]]), acciones);
    limpiar = () => { video.onerror = null; video.removeAttribute("src"); video.load(); };
  }
  caja.hidden = false;
  caja.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "nearest" });
}
