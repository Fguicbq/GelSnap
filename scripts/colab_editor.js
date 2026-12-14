(() => {
  function panel(destino) {
    const root = document.createElement("section");
    root.style.cssText = "max-width:1050px;margin:12px 0;padding:12px;border:1px solid #8886;border-radius:8px;font:14px system-ui";
    document.getElementById(destino).replaceChildren(root);
    return root;
  }

  function elegirEntrada(destino) {
    const root = panel(destino);
    root.innerHTML = '<button type="button">Cargar mi gel</button> <button type="button">Probar con IMG_5280</button>';
    return new Promise((resolve) => {
      const [gel, ejemplo] = root.querySelectorAll("button");
      gel.onclick = () => { root.remove(); resolve("gel"); };
      ejemplo.onclick = () => { root.remove(); resolve("ejemplo"); };
    });
  }

  async function editarGel(destino, { vista, ancho, alto }) {
    const foto = new Image();
    foto.src = vista;
    await foto.decode();

    const root = panel(destino);
    root.innerHTML = `
      <style>
        .gelsnap-barra { display:flex; gap:8px 14px; flex-wrap:wrap; align-items:center; margin:8px 0 }
        .gelsnap-lienzo { display:block; width:100%; height:auto; background:#191919; touch-action:none; cursor:crosshair }
        .gelsnap-cantidad { width:5em }
        .gelsnap-mensaje { margin:8px 0; min-height:1.5em }
      </style>
      <div class="gelsnap-barra">
        <label><input name="espejo" type="checkbox"> Reflejar horizontalmente</label>
        <button type="button" name="recorte" disabled>Volver a encuadrar</button>
        <button type="button" name="deshacer" disabled>Deshacer</button>
      </div>
      <p class="gelsnap-mensaje" role="status"></p>
      <canvas class="gelsnap-lienzo" aria-label="Vista del gel para seleccionar el recorte y los pozos"></canvas>
      <div class="gelsnap-barra">
        <label>Marcador
          <select name="marcador">
            <option value="por confirmar">Por confirmar</option>
            <option value="1 kb">1 kb</option><option value="100 pb">100 pb</option><option value="λ">λ</option>
          </select>
        </label>
        <label>Total de pozos <input class="gelsnap-cantidad" name="cantidad" type="number" min="2" step="1" inputmode="numeric"></label>
        <button type="button" name="repartir" disabled>Repartir entre dos extremos</button>
      </div>
      <div class="gelsnap-barra">
        <label>Número original del primer pozo de esta vista
          <input class="gelsnap-cantidad" name="pozo" type="number" min="1" step="1" inputmode="numeric" placeholder="Opcional">
        </label>
        <button type="button" name="generar" disabled>Generar resultados</button>
        <button type="button" name="cancelar">Cancelar</button>
      </div>
    `;
    const control = (nombre) => root.querySelector(`[name="${nombre}"]`);
    const canvas = root.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    const mensaje = root.querySelector("[role=status]");
    const imagen = { x: 0, y: 0, w: ancho, h: alto };
    let recorte = null;
    let pozos = [];
    let gesto = null;
    const historial = [];

    function rectangulo(p, q) {
      const x = Math.min(p.x, q.x);
      const y = Math.min(p.y, q.y);
      return { x, y, w: Math.abs(p.x - q.x), h: Math.abs(p.y - q.y) };
    }

    function punto(evento) {
      const borde = canvas.getBoundingClientRect();
      const v = recorte ?? imagen;
      const fraccion = (pos, inicio, tamano) => Math.max(0, Math.min(1, (pos - inicio) / tamano));
      return {
        x: Math.round(v.x + v.w * fraccion(evento.clientX, borde.left, borde.width)),
        y: Math.round(v.y + v.h * fraccion(evento.clientY, borde.top, borde.height)),
      };
    }

    function posicionValida(x, indice) {
      return x > recorte.x && x < recorte.x + recorte.w &&
        !pozos.some((pozo, i) => i !== indice && pozo.x === x);
    }

    function repintar(aviso = "") {
      const v = recorte ?? imagen;
      const espejo = control("espejo").checked;
      const fx = foto.width / ancho;
      const fy = foto.height / alto;
      const origenX = espejo ? ancho - v.x - v.w : v.x;
      if (canvas.width !== Math.max(1, Math.round(v.w * fx)) ||
          canvas.height !== Math.max(1, Math.round(v.h * fy))) {
        canvas.width = Math.max(1, Math.round(v.w * fx));
        canvas.height = Math.max(1, Math.round(v.h * fy));
      }
      ctx.save();
      if (espejo) {
        ctx.translate(canvas.width, 0);
        ctx.scale(-1, 1);
      }
      ctx.drawImage(foto, origenX * fx, v.y * fy, v.w * fx, v.h * fy, 0, 0, canvas.width, canvas.height);
      ctx.restore();
      const sx = canvas.width / v.w;
      const sy = canvas.height / v.h;
      const escala = canvas.width / Math.max(1, canvas.getBoundingClientRect().width);
      ctx.strokeStyle = "#55e8ff";
      ctx.lineWidth = 2 * escala;
      if (!recorte && gesto) {
        const r = rectangulo(gesto.inicio, gesto.fin);
        ctx.strokeRect(r.x * sx, r.y * sy, r.w * sx, r.h * sy);
      }
      ctx.font = `bold ${14 * escala}px system-ui`;
      ctx.textAlign = "center";
      const ordenados = pozos.slice().sort((a, b) => a.x - b.x);
      ordenados.forEach((pozo, i) => {
        const x = (pozo.x - v.x) * sx;
        const y = (pozo.y - v.y) * sy;
        const color = i ? "#55e8ff" : "#ffd56b";
        ctx.strokeStyle = color;
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, canvas.height);
        ctx.stroke();
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(x, y, 5 * escala, 0, 2 * Math.PI);
        ctx.fill();
        ctx.strokeStyle = "#171717";
        ctx.lineWidth = 3 * escala;
        const etiqueta = i ? `M${i}` : "Marcador";
        const etiquetaY = Math.max(17 * escala, y - 9 * escala);
        const mitad = ctx.measureText(etiqueta).width / 2 + escala;
        const etiquetaX = Math.max(mitad, Math.min(canvas.width - mitad, x));
        ctx.strokeText(etiqueta, etiquetaX, etiquetaY);
        ctx.fillText(etiqueta, etiquetaX, etiquetaY);
        ctx.lineWidth = 2 * escala;
      });
      control("recorte").disabled = !recorte;
      control("espejo").disabled = Boolean(recorte);
      control("deshacer").disabled = !historial.length;
      control("repartir").disabled = pozos.length !== 2 || !control("cantidad").value;
      control("generar").disabled = !pozos.length;
      mensaje.textContent = aviso || (recorte
        ? `${pozos.length} pozo(s). Haz clic sobre cada pozo; puedes arrastrar un punto para corregirlo. El de más a la izquierda será el marcador.`
        : "Arrastra un rectángulo que incluya los pozos y las bandas más bajas. Si el marcador está a la derecha, refleja primero la imagen.");
    }

    canvas.onpointerdown = (evento) => {
      if (!evento.isPrimary || evento.button !== 0) return;
      const p = punto(evento);
      const borde = canvas.getBoundingClientRect();
      const indice = recorte ? pozos.findIndex((pozo) =>
        Math.hypot((pozo.x - p.x) * borde.width / recorte.w,
                   (pozo.y - p.y) * borde.height / recorte.h) <= 10) : -1;
      gesto = { id: evento.pointerId, inicio: p, fin: p, indice, previos: pozos.slice() };
      canvas.setPointerCapture(evento.pointerId);
    };
    canvas.onpointermove = (evento) => {
      if (gesto?.id !== evento.pointerId) return;
      gesto.fin = punto(evento);
      if (gesto.indice >= 0 && posicionValida(gesto.fin.x, gesto.indice)) pozos[gesto.indice] = gesto.fin;
      repintar();
    };
    canvas.onpointercancel = (evento) => {
      if (gesto?.id !== evento.pointerId) return;
      pozos = gesto.previos;
      gesto = null;
      repintar();
    };
    canvas.onpointerup = (evento) => {
      if (gesto?.id !== evento.pointerId) return;
      const { inicio, indice, previos } = gesto;
      const fin = punto(evento);
      gesto = null;
      if (!recorte) {
        const r = rectangulo(inicio, fin);
        if (r.w < 2 || r.h < 2) return repintar("Arrastra para delimitar un recorte.");
        recorte = r;
      } else if (indice >= 0) {
        if (posicionValida(fin.x, indice)) pozos[indice] = fin;
        if (pozos[indice].x !== previos[indice].x || pozos[indice].y !== previos[indice].y) historial.push(previos);
      } else if (posicionValida(fin.x, -1)) {
        historial.push(previos);
        pozos.push(fin);
      } else {
        return repintar("Marca un centro dentro del recorte y en una columna distinta.");
      }
      repintar();
    };
    function reiniciar() {
      recorte = gesto = null;
      pozos = [];
      historial.length = 0;
      repintar();
    }
    control("espejo").onchange = reiniciar;
    control("recorte").onclick = reiniciar;
    control("deshacer").onclick = () => { pozos = historial.pop(); repintar(); };
    control("cantidad").oninput = () => repintar();
    control("repartir").onclick = () => {
      const n = control("cantidad").valueAsNumber;
      const [primero, ultimo] = pozos.slice().sort((a, b) => a.x - b.x);
      if (!Number.isInteger(n) || n < 2 || n > ultimo.x - primero.x + 1) {
        return repintar("Indica un número de pozos válido, incluidos los dos extremos.");
      }
      historial.push(pozos);
      pozos = Array.from({ length: n }, (_, i) => {
        const t = i / (n - 1);
        return { x: Math.round(primero.x + t * (ultimo.x - primero.x)),
                 y: Math.round(primero.y + t * (ultimo.y - primero.y)) };
      });
      repintar("Revisa el reparto sobre la imagen. Puedes arrastrar cada punto para corregirlo.");
    };
    repintar();

    return new Promise((resolve) => {
      control("cancelar").onclick = () => { root.remove(); resolve(null); };
      control("generar").onclick = () => {
        const espejo = control("espejo").checked;
        const campo = control("pozo");
        const numerar = campo.value !== "";
        const inicial = campo.valueAsNumber;
        if (numerar && (!Number.isSafeInteger(inicial) || inicial < 1 ||
            (espejo && inicial < pozos.length) ||
            (!espejo && !Number.isSafeInteger(inicial + pozos.length - 1)))) {
          return repintar("Indica un número inicial que permita numerar consecutivamente todos los pozos.");
        }
        const carriles = pozos.slice().sort((a, b) => a.x - b.x).map((pozo, i) => {
          const carril = { x: pozo.x - recorte.x };
          if (i === 0) carril.marcador = control("marcador").value;
          if (numerar) carril.pozo_original = inicial + (espejo ? -i : i);
          return carril;
        });
        root.querySelectorAll("button, input, select").forEach((elemento) => { elemento.disabled = true; });
        canvas.onpointerdown = null;
        mensaje.textContent = `Recorte listo. Pozos seleccionados: ${carriles.length}.`;
        resolve({
          espejo,
          recorte: { centro: [recorte.x + recorte.w / 2, recorte.y + recorte.h / 2],
                     tamano: [recorte.w, recorte.h] },
          carriles,
        });
      };
    });
  }

  return { elegirEntrada, editarGel };
})()
