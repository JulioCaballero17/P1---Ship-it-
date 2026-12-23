"use strict";
/* Reproductor adaptativo (P2, ex5): lo usan player.html y la web (ex6).
   montarReproductor(caja, id) lo dibuja dentro de `caja` y devuelve una
   función para quitarlo. Necesita hls.js: https://github.com/video-dev/hls.js */

// kb/s de cada conexión. 0 = la real, sin límite.
const CONEXIONES = [["Sin límite", 0], ["Buena, 6 Mb/s", 6000], ["Normal, 3 Mb/s", 3000],
                    ["Floja, 1,5 Mb/s", 1500], ["Mala, 0,8 Mb/s", 800]];

const PLANTILLA = `
  <p class="aviso" data-r="error" role="alert" hidden></p>
  <div class="rejilla">
    <div class="principal">
      <div class="visor">
        <video data-r="video" controls muted playsinline></video>
        <div class="ahora" data-r="ahora" aria-live="polite" hidden></div>
      </div>
      <div class="datos">
        <span>Conexión medida: <b data-r="medida">sin medir</b></span>
        <span>Vídeo en el búfer: <b data-r="bufer">0,0 s</b></span>
        <span>Bajando: <b data-r="bajando">nada</b></span>
      </div>
      <h3>De qué versión viene cada trozo de 2 segundos</h3>
      <div class="mapa"><div class="trozos" data-r="trozos"></div></div>
      <p class="nota">Apagado: sin descargar. Encendido: descargado. Blanco: el que estás viendo.</p>
    </div>
    <div class="lateral">
      <div><h3>Conexión simulada</h3><div class="botones" data-r="conexion"></div></div>
      <div><h3>Calidad</h3><div class="botones" data-r="calidad"></div></div>
      <div><h3>Cambios</h3><ol class="registro" data-r="registro"></ol></div>
    </div>
  </div>`;

const mbps = (bps) => (bps / 1e6).toLocaleString("es", { maximumFractionDigits: 1 }) + " Mb/s";

function montarReproductor(caja, id) {
  caja.innerHTML = PLANTILLA;
  const $ = (nombre) => caja.querySelector(`[data-r="${nombre}"]`);
  const trozo = (alto, n) => caja.querySelector(`[data-t="${alto}-${n}"]`);
  const video = $("video");
  let limite = 0;
  let niveles = [];

  const fallo = (texto) => { $("error").textContent = texto; $("error").hidden = false; };

  function botones(grupo, opciones, alElegir) {
    for (const [texto, valor] of opciones) {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = texto;
      b.setAttribute("aria-pressed", String(grupo.childElementCount === 0));
      b.onclick = () => {
        for (const otro of grupo.children) otro.setAttribute("aria-pressed", String(otro === b));
        alElegir(valor);
      };
      grupo.append(b);
    }
  }

  function apuntar(texto) {
    const li = document.createElement("li");
    li.textContent = `${video.currentTime.toFixed(1).replace(".", ",")} s: ${texto}`;
    $("registro").prepend(li);
  }

  function dibujarMapa(total) {
    const mapa = $("trozos");
    if (mapa.childElementCount) return;
    mapa.style.gridTemplateColumns = `auto repeat(${total}, minmax(5px, 1fr))`;
    for (const n of [...niveles].reverse()) {
      const nombre = document.createElement("div");
      nombre.className = "nombre";
      nombre.textContent = n.height + "p";
      mapa.append(nombre);
      for (let i = 0; i < total; i++) {
        const t = document.createElement("div");
        t.className = "trozo";
        t.dataset.t = `${n.height}-${i}`;
        mapa.append(t);
      }
    }
  }

  // Simular una conexión lenta: se le pide al servidor que mande el trozo a
  // esa velocidad (?kbps=). hls.js no sabe nada: ve una descarga lenta de
  // verdad y decide él si cambia de calidad.
  function abrirPeticion(xhr, url) {
    xhr.open("GET", limite && url.endsWith(".ts") ? `${url}?kbps=${limite}` : url, true);
  }

  const url = `/streams/${id}/master.m3u8`;
  if (!window.Hls?.isSupported()) {
    // iPhone: Safari reproduce HLS sin ayuda, pero no deja ver los detalles.
    if (video.canPlayType("application/vnd.apple.mpegurl")) video.src = url;
    else fallo("No se puede reproducir: hls.js no se ha cargado. Comprueba que tienes internet y recarga la página.");
    return () => { caja.replaceChildren(); };
  }

  botones($("conexion"), CONEXIONES, (kbps) => {
    limite = kbps;
    apuntar(kbps ? `conexión a ${mbps(kbps * 1000)}` : "conexión sin límite");
  });

  const hls = new Hls({
    // Búfer corto para que el cambio se vea pronto (lo normal son 30 s).
    xhrSetup: abrirPeticion, maxBufferLength: 6, maxMaxBufferLength: 6,
    abrEwmaFastVoD: 1, abrEwmaSlowVoD: 3,   // se fía más de lo último que ha medido
  });
  hls.on(Hls.Events.MANIFEST_PARSED, (_, datos) => {
    niveles = datos.levels;
    botones($("calidad"), [["Automática", -1],
      ...niveles.map((n, i) => [`${n.height}p, ${mbps(n.bitrate)}`, i]).reverse()],
      (i) => { hls.nextLevel = i; });
    video.play().catch(() => {});
  });
  hls.on(Hls.Events.LEVEL_LOADED, (_, datos) => dibujarMapa(datos.details.fragments.length));
  hls.on(Hls.Events.FRAG_LOADING, (_, { frag }) => {
    $("bajando").textContent = `trozo ${frag.sn + 1} en ${niveles[frag.level].height}p`;
  });
  hls.on(Hls.Events.FRAG_LOADED, (_, { frag }) => {
    for (const n of niveles) trozo(n.height, frag.sn)?.classList.toggle("bajado", n === niveles[frag.level]);
    $("medida").textContent = mbps(hls.bandwidthEstimate);
  });
  hls.on(Hls.Events.FRAG_CHANGED, (_, { frag }) => {
    caja.querySelectorAll(".viendo").forEach((t) => t.classList.remove("viendo"));
    const alto = niveles[frag.level].height;
    trozo(alto, frag.sn)?.classList.add("viendo");
    if ($("ahora").textContent !== alto + "p") {
      $("ahora").textContent = alto + "p";
      $("ahora").hidden = false;
      apuntar(alto + "p");
    }
  });
  hls.on(Hls.Events.ERROR, (_, datos) => {
    if (datos.fatal) fallo(`No se puede reproducir este stream (${datos.details}). Puede que ya se haya borrado: vuelve a crearlo.`);
  });
  hls.loadSource(url);
  hls.attachMedia(video);

  const reloj = setInterval(() => {
    const b = video.buffered;
    let s = 0;
    for (let i = 0; i < b.length; i++) {
      if (b.start(i) <= video.currentTime + .1 && b.end(i) > video.currentTime) s = b.end(i) - video.currentTime;
    }
    $("bufer").textContent = s.toFixed(1).replace(".", ",") + " s";
  }, 250);

  return () => { clearInterval(reloj); hls.destroy(); caja.replaceChildren(); };
}
