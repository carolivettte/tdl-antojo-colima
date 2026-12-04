/* Observatorio Antojo Colima · sitio público.
   Lee datos/datos.json (lo genera scripts/exportar_web.py después de cada captura). */

const C = {
  tinta: "#17302b", tinta2: "#4a5c57", tinta3: "#7b8985", linea: "#e6ebe9",
  verde: "#1e7a55", naranja: "#c9501f", oro: "#e0a12b", azul: "#2f6f8f",
};
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
const MES_C = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];
const TIPOS = {
  "Zona concurrida y taquera": { color: C.naranja, texto: "Mucha gente y muchos taqueros. La zona más disputada: cuida tu margen cuando suben los insumos." },
  "Centro comercial de muchos giros": { color: C.azul, texto: "Hay clientes, pero el taco compite con pizza, café y comida rápida. Diferénciate por precio o rapidez." },
  "Barrio de taquerías pequeñas": { color: C.verde, texto: "Competencia directa pero local: el cliente es fiel al taquero de su cuadra." },
  "Periferia con poca oferta": { color: C.oro, texto: "Poca oferta. Es oportunidad si hay escuelas o clínicas cerca." },
};
const PUNTOS = { taqueria_fija: C.naranja, taqueria_semifija: C.oro, escuela: C.azul, salud: C.verde };

const $ = (s) => document.querySelector(s);
const peso = (n) => "$" + Math.round(n).toLocaleString("es-MX");
const pct = (n, dec = 0) => (n > 0 ? "+" : n < 0 ? "−" : "") + Math.abs(n).toFixed(dec) + " %";
const clase = (n) => (n > 0 ? "sube" : n < 0 ? "baja" : "");
const mesLargo = (m) => MESES[+m.slice(5) - 1] + " " + m.slice(0, 4);
const mesCorto = (m) => MES_C[+m.slice(5) - 1] + " " + m.slice(2, 4);
const cambio = (a, b) => (a / b - 1) * 100;

Chart.defaults.font.family = "Inter, system-ui, sans-serif";
Chart.defaults.color = C.tinta2;
Chart.defaults.plugins.legend.display = false;
Chart.defaults.maintainAspectRatio = false;
const tooltipBase = {
  backgroundColor: "#ffffff", titleColor: C.tinta, bodyColor: C.tinta2, footerColor: C.tinta3,
  borderColor: C.linea, borderWidth: 1, padding: 12, cornerRadius: 10, displayColors: false,
  titleFont: { weight: "600" }, footerFont: { weight: "400", size: 11 },
};
const ejeX = { grid: { display: false }, ticks: { maxRotation: 0, autoSkipPadding: 18 }, border: { color: C.linea } };
const ejeY = (cb) => ({ grid: { color: C.linea }, border: { display: false }, ticks: { callback: cb } });

fetch("datos/datos.json")
  .then((r) => r.json())
  .then((d) => {
    hero(d);
    calculadora(d);
    canasta(d);
    insumos(d);
    calendario(d);
    pronostico(d);
    mapa(d);
    confianza(d);
  });

/* ---------- Hero ---------- */
function hero(d) {
  const serie = d.canasta;
  const hoy = serie.at(-1);
  const antes = serie.at(-2);
  const haceAnio = serie.find((r) => r.mes === String(+hoy.mes.slice(0, 4) - 1) + hoy.mes.slice(4));
  $("#hero-costo").textContent = peso(hoy.costo);
  const cm = cambio(hoy.costo, antes.costo);
  $("#hero-mes").textContent = pct(cm);
  $("#hero-mes").className = clase(cm);
  if (haceAnio) {
    const ca = cambio(hoy.costo, haceAnio.costo);
    $("#hero-anio").textContent = pct(ca);
    $("#hero-anio").className = clase(ca);
  }
  $("#hero-nota").textContent = `Precio de ${mesLargo(hoy.mes)} (mes en curso, se actualiza con cada captura).`;
  const f = new Date(d.confianza.ultima_captura_utc);
  if (!isNaN(f)) {
    $("#actualizado").textContent = "· Datos actualizados el " + f.toLocaleString("es-MX", {
      timeZone: "America/Mexico_City", day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit",
    });
  }
}

/* ---------- Calculadora del costo de un taco ---------- */
function calculadora(d) {
  const R = d.recetas;
  const dinero = (n) => "$" + n.toLocaleString("es-MX", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const num = (id) => { const v = parseFloat($(id).value); return isNaN(v) ? 0 : v; };
  const porInsumo = Object.fromEntries(d.insumos.map((i) => [i.clave, i]));
  const precioHoy = (clave) => porInsumo[clave]?.serie.at(-1)[1] ?? 0;
  const mesVerduras = d.insumos[0].serie.at(-1)[0];
  const tortSerie = d.tortilla.serie;
  const tortHoy = tortSerie.at(-1);
  const COL = { carne: C.naranja, tortilla: C.oro, verduras: C.verde, extras: "#8aa39b" };
  let tipo = Object.keys(R.tacos)[0];

  // Tipos de taco
  $("#calc-tipos").innerHTML = Object.entries(R.tacos).map(([k, t]) =>
    `<button type="button" class="chip${k === tipo ? " activo" : ""}" data-taco="${k}">${t.nombre}</button>`).join("");

  // Tortilla: dato oficial del SNIIM (o lo pone el taquero si aún no hay captura)
  if (tortHoy) {
    $("#c-precio-tortilla").value = tortHoy[1];
    $("#ayuda-tortilla").textContent = `Precio oficial del kilo en tortillerías de Colima (SNIIM, ${mesLargo(tortHoy[0])}). El SNIIM no separa la tortilla taquera: si la tuya cuesta distinto, cámbialo.`;
  } else {
    $("#etq-tortilla").className = "etiqueta tu";
    $("#etq-tortilla").textContent = "la pones tú";
    $("#ayuda-tortilla").textContent = "Todavía no hay precio oficial capturado: escribe lo que pagas por kilo.";
  }
  $("#c-tort-kg").value = R.tortilla.piezas_por_kg;
  $("#c-extras").value = R.extras_pct;
  $("#c-objetivo").value = R.costo_objetivo_pct;
  $("#ayuda-verduras").textContent = `Precios oficiales del SNIIM en las centrales de abasto de Colima (mayoreo, ${mesLargo(mesVerduras)}).`;

  const cargarTipo = (k) => {
    tipo = k;
    const t = R.tacos[k];
    document.querySelectorAll("[data-taco]").forEach((b) => b.classList.toggle("activo", b.dataset.taco === k));
    const conCarne = !!t.carne;
    $("#grupo-carne").classList.toggle("oculto", !conCarne);
    $("#c-precio-carne").value = t.precio_carne_ejemplo || "";
    $("#c-tacos-kg").value = t.tacos_por_kg_carne || "";
    $("#ayuda-carne").innerHTML = conCarne
      ? `Pusimos <b>$${t.precio_carne_ejemplo}/kg</b> solo como ejemplo de ${t.carne.toLowerCase()}: cámbialo por lo que tú pagas. Con ${t.tacos_por_kg_carne} tacos por kilo, cada taco lleva unos ${Math.round(1000 / t.tacos_por_kg_carne)} g de carne cruda.`
      : "";
    $("#c-tort-taco").value = t.piezas_tortilla || R.tortilla.piezas_por_taco;
    $("#c-verduras").innerHTML = Object.entries(t.gramos).map(([v, g]) =>
      `<label>${porInsumo[v]?.nombre || v} <small>${peso(precioHoy(v))}/kg</small><span class="entrada"><input type="number" min="0" step="1" data-verdura="${v}" value="${g}"><i>g</i></span></label>`).join("");
    document.querySelectorAll("[data-verdura]").forEach((x) => x.addEventListener("input", calcular));
    calcular();
  };

  // El costo de un taco con precios dados (sirve para hoy y para la historia)
  const costo = (precios, tortillaKg) => {
    const t = R.tacos[tipo];
    const carne = t.carne && num("#c-tacos-kg") > 0 ? num("#c-precio-carne") / num("#c-tacos-kg") : 0;
    const tortilla = num("#c-tort-kg") > 0 ? num("#c-tort-taco") * (tortillaKg / num("#c-tort-kg")) : 0;
    const lineasV = [...document.querySelectorAll("[data-verdura]")].map((x) => {
      const g = parseFloat(x.value) || 0;
      const p = precios(x.dataset.verdura);
      return { clave: x.dataset.verdura, g, p, costo: (g / 1000) * p };
    });
    const verduras = lineasV.reduce((a, l) => a + l.costo, 0);
    const extras = ((carne + tortilla + verduras) * num("#c-extras")) / 100;
    return { carne, tortilla, verduras, extras, lineasV, total: carne + tortilla + verduras + extras };
  };

  function calcular() {
    const t = R.tacos[tipo];
    const c = costo(precioHoy, num("#c-precio-tortilla"));
    $("#r-costo").textContent = dinero(c.total);
    const partes = [["carne", "Carne", c.carne], ["tortilla", "Tortilla", c.tortilla], ["verduras", "Verduras y salsa", c.verduras], ["extras", "Extras", c.extras]].filter((x) => x[2] > 0);
    $("#r-barra").innerHTML = partes.map(([k, , v]) => `<span style="width:${(v / c.total) * 100}%;background:${COL[k]}"></span>`).join("");
    $("#r-ley").innerHTML = partes.map(([k, n, v]) => `<li><i style="background:${COL[k]}"></i>${n} <b>${dinero(v)} · ${Math.round((v / c.total) * 100)} %</b></li>`).join("");

    const obj = num("#c-objetivo") || 35;
    const sugerido = c.total / (obj / 100);
    $("#r-sugerido").textContent = dinero(sugerido);
    $("#r-sugerido-txt").textContent = `Costo ÷ ${obj} %. Es una regla común en restaurantes: lo que gastas en insumos debe ser cerca de un tercio del precio, porque el resto paga renta, sueldos, luz y tu ganancia.`;

    const venta = num("#c-venta");
    const caja = $("#r-venta");
    caja.classList.toggle("oculto", !venta);
    if (venta) {
      const gana = venta - c.total;
      const pctIns = (c.total / venta) * 100;
      caja.innerHTML = gana > 0
        ? `Si lo vendes a <b>${dinero(venta)}</b>, a cada taco le quedan <b>${dinero(gana)}</b> después de insumos: <b>${dinero(gana * 100)}</b> por cada 100 tacos. Tus insumos son el <b>${pctIns.toFixed(0)} %</b> del precio${pctIns > obj ? ", más de lo recomendado: revisa tu precio o tus porciones" : ", dentro de lo recomendado"}.`
        : `A <b>${dinero(venta)}</b> pierdes <b>${dinero(-gana)}</b> por taco: el precio no alcanza ni para los insumos.`;
    }

    const filas = [];
    if (t.carne) filas.push(["Carne", "tu", `$${num("#c-precio-carne")}/kg ÷ ${num("#c-tacos-kg")} tacos`, c.carne]);
    const tortOficial = tortHoy && num("#c-precio-tortilla") === tortHoy[1];
    filas.push(["Tortilla", tortOficial ? "of" : "tu", `${num("#c-tort-taco")} × ($${num("#c-precio-tortilla")}/kg ÷ ${num("#c-tort-kg")} pzas)`, c.tortilla]);
    c.lineasV.filter((l) => l.g > 0).forEach((l) => filas.push([porInsumo[l.clave]?.nombre || l.clave, "of", `${l.g} g × $${l.p}/kg`, l.costo]));
    filas.push(["Extras", "", `${num("#c-extras")} % de lo anterior`, c.extras]);
    const ahora = new Date();
    $("#r-ticket").innerHTML = `
      <div class="tk-cab"><b>ANTOJO COLIMA</b><span>Ticket de costo · 1 taco de ${t.nombre.toLowerCase()}</span><span>${ahora.toLocaleDateString("es-MX")} · precios de ${mesLargo(mesVerduras)}</span></div>
      <div class="tk-sep"></div>
      ${filas.map(([n, f, form, v]) => `<div class="tk-fila"><span class="tk-n">${n}${f ? ` <i class="tk-f ${f}">${f === "of" ? "SNIIM" : "TÚ"}</i>` : ""}</span><span class="tk-p"></span><span class="tk-v">${dinero(v)}</span><small>${form}</small></div>`).join("")}
      <div class="tk-sep"></div>
      <div class="tk-fila tk-total"><span class="tk-n">TOTAL POR TACO</span><span class="tk-p"></span><span class="tk-v">${dinero(c.total)}</span></div>
      <div class="tk-fila"><span class="tk-n">Precio sugerido (${num("#c-objetivo") || 35} %)</span><span class="tk-p"></span><span class="tk-v">${dinero(c.total / ((num("#c-objetivo") || 35) / 100))}</span></div>
      ${num("#c-venta") ? `<div class="tk-fila"><span class="tk-n">Lo vendes a</span><span class="tk-p"></span><span class="tk-v">${dinero(num("#c-venta"))}</span></div><div class="tk-fila tk-queda"><span class="tk-n">TE QUEDA POR TACO</span><span class="tk-p"></span><span class="tk-v">${dinero(num("#c-venta") - c.total)}</span></div>` : ""}
      <div class="tk-sep"></div>
      <p class="tk-pie">SNIIM = precio oficial · TÚ = dato tuyo<br>¡Gracias por cuidar tu negocio!</p>`;
    ultimo = c;
    historia();
  }

  // ---------- Datos de apoyo ----------
  const promedio3 = (clave) => {
    const s = porInsumo[clave]?.serie.slice(-37, -1) ?? [];
    return s.length ? s.reduce((a, r) => a + r[1], 0) / s.length : 0;
  };
  const vsNormal = (clave) => cambio(precioHoy(clave), promedio3(clave));
  const nombreDe = (clave) => porInsumo[clave]?.nombre || clave;
  const redondea = (n, paso = 0.5) => Math.ceil(n / paso) * paso;
  const mesSig = (+mesVerduras.slice(5) % 12) + 1;
  const mesesBaratos = d.calendario.map((v, i) => ({ v, i })).filter((x) => x.v < -4).map((x) => MESES[x.i]);
  const muni = Object.fromEntries(d.municipios.map((m) => [m.clave, m]));
  $("#c-municipio").innerHTML = [...d.municipios].sort((a, b) => a.nombre.localeCompare(b.nombre))
    .map((m) => `<option value="${m.clave}"${m.nombre === "Colima" ? " selected" : ""}>${m.nombre}</option>`).join("");
  let ultimo = null;
  let escenario = "nada";

  const estado = () => {
    const c = ultimo;
    const obj = num("#c-objetivo") || 35;
    const sugerido = c.total / (obj / 100);
    const ventaPuesta = num("#c-venta");
    const venta = ventaPuesta || redondea(sugerido);
    return { c, obj, sugerido, venta, ventaPuesta, m: muni[$("#c-municipio").value], t: R.tacos[tipo] };
  };

  // ---------- ¿A dónde se va lo que cobras? ----------
  function dinero_() {
    const st = estado();
    const sube = { nada: null, carne: "carne", tortilla: "tortilla", verduras: "verduras" }[escenario];
    const base = st.c;
    let nuevo = null;
    if (sube) {
      const precios = sube === "verduras" ? (k) => precioHoy(k) * 1.5 : precioHoy;
      const tk = num("#c-precio-tortilla") + (sube === "tortilla" ? 3 : 0);
      const carneExtra = sube === "carne" && st.t.carne ? 20 / num("#c-tacos-kg") : 0;
      const n = costo(precios, tk);
      const carne = n.carne + carneExtra;
      const extras = ((carne + n.tortilla + n.verduras) * num("#c-extras")) / 100;
      nuevo = { ...n, carne, extras, total: carne + n.tortilla + n.verduras + extras };
    }
    const barra = (c, etiqueta) => {
      const queda = st.venta - c.total;
      const partes = [["Carne", c.carne, C.naranja], ["Tortilla", c.tortilla, C.oro], ["Salsa y verduras", c.verduras, C.verde], ["Extras", c.extras, "#8aa39b"]].filter((x) => x[1] > 0);
      const total = Math.max(st.venta, c.total);
      return `<div class="fila-dinero"><div class="fd-tit">${etiqueta}</div><div class="fd-barra">
        ${partes.map(([n, v, col]) => `<span style="width:${(v / total) * 100}%;background:${col}" title="${n}: ${dinero(v)}"><em>${(v / total) > 0.09 ? `${n}<br>${dinero(v)}` : ""}</em></span>`).join("")}
        ${queda > 0 ? `<span class="queda" style="width:${(queda / total) * 100}%"><em>Te queda<br><b>${dinero(queda)}</b></em></span>` : `<span class="pierde"><em>Pierdes ${dinero(-queda)}</em></span>`}
      </div></div>`;
    };
    $("#r-dinero").innerHTML = barra(base, "Hoy") + (nuevo ? barra(nuevo, "Si sube") : "") +
      `<div class="fd-leyenda">${[["Carne", C.naranja], ["Tortilla", C.oro], ["Salsa y verduras", C.verde], ["Extras", "#8aa39b"]].map(([n, col]) => `<span><i style="background:${col}"></i>${n}</span>`).join("")}<span><i class="i-queda"></i>Lo que te queda</span></div>`;
    const quedaHoy = st.venta - base.total;
    let txt = `${st.ventaPuesta ? `Vendiendo a <b>${dinero(st.venta)}</b>` : `Si lo vendieras al precio sugerido, <b>${dinero(st.venta)}</b>`}, de cada taco te quedan <b>${dinero(quedaHoy)}</b> para pagar renta, gas, sueldos y tu ganancia.`;
    if (nuevo) {
      const dif = nuevo.total - base.total;
      const frase = { carne: "Si tu carnicero te sube $20 el kilo", tortilla: "Si la tortilla sube $3 el kilo", verduras: "Si las verduras suben 50 % (como pasó en noviembre)" }[escenario];
      txt = `${frase}, cada taco te cuesta <b>${dinero(dif)} más</b>: en 100 tacos son <b>${dinero(dif * 100)}</b> menos para ti.`;
    }
    $("#r-dinero-txt").innerHTML = txt;
  }

  // ---------- Promociones: simulador interactivo + ideas del mes ----------
  const promo = { tipo: "paquete", n: 5, pPaquete: null, pDia: null, par: "2x1", sellos: 6 };
  const PROMOS = { paquete: "Paquete", dia: "Día del taco", par: "2x1 y similares", sellos: "Tarjeta de sellos" };
  const svg = (d) => `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const ICONOS = {
    hoja: svg('<path d="M5 19c8 0 14-6 14-14-8 0-14 6-14 14z"/><path d="M5 19l7-7"/>'),
    calendario: svg('<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>'),
    escuela: svg('<path d="M3 9l9-5 9 5-9 5-9-5z"/><path d="M7 11.5V16c0 1.5 2.2 3 5 3s5-1.5 5-3v-4.5"/>'),
    estrella: svg('<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/>'),
    alto: svg('<path d="M8.2 3h7.6L21 8.2v7.6L15.8 21H8.2L3 15.8V8.2z"/><path d="M12 8v5M12 16.5v.01"/>'),
  };

  function calcPromo(st) {
    const { c, venta } = st;
    const piso = redondea(c.total / 0.5);
    const m0 = venta - c.total;
    let tacos, cobra, titulo, cliente;
    if (promo.tipo === "paquete") {
      const min = Math.ceil((promo.n * piso) / 5) * 5, max = promo.n * venta;
      if (promo.pPaquete === null || promo.pPaquete > max || promo.pPaquete < Math.min(min, max)) promo.pPaquete = Math.max(Math.min(min, max), Math.floor((promo.n * venta * 0.9) / 5) * 5);
      tacos = promo.n; cobra = promo.pPaquete;
      titulo = `${promo.n} tacos por ${dinero(cobra)}`;
      cliente = `Paga ${dinero(cobra)} en lugar de ${dinero(max)}`;
    } else if (promo.tipo === "dia") {
      if (promo.pDia === null || promo.pDia > venta) promo.pDia = Math.max(Math.min(piso, venta), redondea(venta * 0.8));
      tacos = 1; cobra = promo.pDia;
      titulo = `Un día a la semana, el taco a ${dinero(cobra)}`;
      cliente = `Paga ${dinero(cobra)} en lugar de ${dinero(venta)}`;
    } else if (promo.tipo === "par") {
      const op = { "2x1": [2, 1, "2x1: dos tacos por el precio de uno"], mitad: [2, 1.5, "El segundo taco a mitad de precio"], "3x2": [3, 2, "3x2: tres tacos por el precio de dos"] }[promo.par];
      tacos = op[0]; cobra = op[1] * venta; titulo = op[2];
      cliente = `Paga ${dinero(cobra)} por ${tacos} tacos en lugar de ${dinero(tacos * venta)}`;
    } else {
      tacos = promo.sellos + 1; cobra = promo.sellos * venta;
      titulo = `Junta ${promo.sellos} sellos y el siguiente taco es gratis`;
      cliente = `Cada ${tacos} tacos, uno le sale gratis`;
    }
    const descuento = 1 - cobra / (tacos * venta);
    const queda = cobra - tacos * c.total;
    const m1 = queda / tacos;
    const extra = m1 > 0 ? (m0 / m1 - 1) * 100 : null;
    const veredicto = m1 <= 0 ? ["pierde", "Pierdes dinero"] : extra > 150 ? ["pierde", "No te conviene"] : extra > 60 ? ["cuidado", "Con cuidado"] : ["conviene", "Te conviene"];
    return { piso, m0, tacos, cobra, titulo, cliente, descuento, queda, m1, extra, veredicto };
  }

  function controlesPromo(st) {
    const { venta } = st;
    const r = calcPromo(st);
    if (promo.tipo === "paquete") {
      const min = Math.min(Math.ceil((promo.n * r.piso) / 5) * 5, promo.n * venta);
      return `<label>¿Cuántos tacos en el paquete? <b>${promo.n}</b><input type="range" min="3" max="10" step="1" value="${promo.n}" data-pr="n"></label>
        <label>Precio del paquete: <b>${dinero(promo.pPaquete)}</b><input type="range" min="${min}" max="${promo.n * venta}" step="5" value="${promo.pPaquete}" data-pr="pPaquete"></label>
        <p class="ayuda">El precio no te deja bajar de tu límite (${dinero(r.piso)} por taco).</p>`;
    }
    if (promo.tipo === "dia") {
      return `<label>Precio del taco ese día: <b>${dinero(promo.pDia)}</b><input type="range" min="${Math.min(r.piso, venta)}" max="${venta}" step="0.5" value="${promo.pDia}" data-pr="pDia"></label>
        <p class="ayuda">Escoge tu día más flojo de la semana.</p>`;
    }
    if (promo.tipo === "par") {
      return `<div class="chips">${[["2x1", "2x1"], ["mitad", "2.º a mitad"], ["3x2", "3x2"]].map(([k, n]) => `<button type="button" class="chip${promo.par === k ? " activo" : ""}" data-par="${k}">${n}</button>`).join("")}</div>
      <p class="ayuda">Con el 2x1 regalas un taco completo. Casi siempre te conviene más el 2.º a mitad de precio o el 3x2: compáralos aquí.</p>`;
    }
    return `<label>¿Cada cuántos tacos uno gratis? <b>${promo.sellos}</b><input type="range" min="4" max="12" step="1" value="${promo.sellos}" data-pr="sellos"></label>
      <p class="ayuda">Premia al que regresa sin bajarle el precio a todos.</p>`;
  }

  function resultadoPromo(st) {
    const r = calcPromo(st);
    const [cls, txt] = r.veredicto;
    const extra = r.extra === null
      ? `Con esta promoción <b>cada taco te cuesta más de lo que cobras</b>: entre más vendas, más pierdes.`
      : `Sin promoción te quedan ${dinero(r.m0)} por taco; con ella, ${dinero(r.m1)}. Para ganar lo mismo necesitas vender <b>${Math.max(0, r.extra).toFixed(0)} % más tacos</b>.`;
    return `<div class="veredicto ${cls}">${txt}</div>
      <h4>${r.titulo}</h4>
      <div class="pr-datos">
        <div><small>El cliente</small><b>${Math.round(r.descuento * 100)} % menos</b><span>${r.cliente}</span></div>
        <div><small>A ti te quedan</small><b>${dinero(r.queda)}</b><span>por cada ${r.tacos === 1 ? "taco" : `${r.tacos} tacos`}, después de insumos</span></div>
      </div>
      <p class="pr-extra">${extra}</p>
      ${r.extra !== null ? `<div class="pr-barra" title="Tacos extra que necesitas vender"><span style="width:${Math.min(100, Math.max(0, r.extra))}%"></span></div><p class="ayuda">0 % · más tacos que necesitas vender · 100 %</p>` : ""}`;
  }

  function ideasPromo(st) {
    const { c } = st;
    const r = calcPromo(st);
    const ideas = [];
    const baratos = c.lineasV.filter((l) => l.g > 0 && vsNormal(l.clave) < -15).sort((a, b) => vsNormal(a.clave) - vsNormal(b.clave));
    if (baratos.length) {
      const b0 = baratos[0];
      ideas.push({ ico: "hoja", tit: `Aprovecha: ${nombreDe(b0.clave).toLowerCase()} barato`, txt: `Está ${Math.round(-vsNormal(b0.clave))} % abajo de lo normal. Ofrécelo extra sin costo esta semana: a ti te cuesta poco y el cliente lo nota.` });
    }
    const proxBarato = d.calendario[mesSig - 1] < 0;
    ideas.push({ ico: "calendario", tit: proxBarato ? `${MESES[mesSig - 1][0].toUpperCase() + MESES[mesSig - 1].slice(1)}: buen mes para promociones` : `Guarda tus promociones para ${mesesBaratos.slice(0, 3).join(", ")}`,
      txt: proxBarato ? `En ${MESES[mesSig - 1]} las verduras suelen salir ${Math.abs(d.calendario[mesSig - 1]).toFixed(0)} % más baratas que el promedio del año.` : `En ${MESES[mesSig - 1]} las verduras suelen subir; en esos meses suelen estar más baratas.` });
    const m = st.m;
    if (m) {
      const porDiez = m.afluencia_por_taqueria * 10;
      ideas.push(porDiez >= 6
        ? { ico: "escuela", tit: "Salida de clases", txt: `En ${m.nombre} hay ${porDiez.toFixed(1)} escuelas o clínicas por cada 10 taquerías. Un precio especial a la hora de salida atrae a quien pasa todos los días.` }
        : { ico: "estrella", tit: "Premia al que regresa", txt: `En ${m.nombre} hay mucha competencia para la gente que hay. Una tarjeta de sellos fideliza sin bajar el precio a todos.` });
    }
    ideas.push({ ico: "alto", tit: `Tu límite: ${dinero(r.piso)} por taco`, txt: "Abajo de eso, los insumos se comen más de la mitad del precio. Ninguna promoción debería bajar de ahí." });
    return ideas;
  }

  function pintarPromo(st) {
    $("#pr-controles").innerHTML = controlesPromo(st);
    $("#pr-resultado").innerHTML = resultadoPromo(st);
  }

  function promociones() {
    const st = estado();
    $("#pr-tipos").innerHTML = Object.entries(PROMOS).map(([k, n]) => `<button type="button" class="chip${promo.tipo === k ? " activo" : ""}" data-ptipo="${k}">${n}</button>`).join("");
    pintarPromo(st);
    const ideas = ideasPromo(st);
    $("#r-promos").innerHTML = ideas.map((x) => `<div class="promo${x.ico === "alto" ? " limite" : ""}"><div class="promo-ico">${ICONOS[x.ico] || ""}</div><div><h4>${x.tit}</h4><p>${x.txt}</p></div></div>`).join("");
    const r = calcPromo(st);
    return [{ tit: `Tu promoción: ${r.titulo}`, txt: `${r.cliente}. A ti te quedan ${dinero(r.queda)} por cada ${r.tacos === 1 ? "taco" : `${r.tacos} tacos`}${r.extra === null ? ", pero pierdes dinero: no la hagas" : `; para ganar lo mismo necesitas vender ${Math.max(0, r.extra).toFixed(0)} % más`}.` }, ...ideas];
  }

  // Eventos del simulador (delegados: los controles se vuelven a dibujar)
  $("#pr-tipos").addEventListener("click", (e) => {
    const b = e.target.closest("[data-ptipo]");
    if (!b) return;
    promo.tipo = b.dataset.ptipo;
    document.querySelectorAll("[data-ptipo]").forEach((x) => x.classList.toggle("activo", x === b));
    pintarPromo(estado());
  });
  $("#pr-controles").addEventListener("input", (e) => {
    const k = e.target.dataset.pr;
    if (!k) return;
    promo[k] = parseFloat(e.target.value);
    if (k === "n") promo.pPaquete = null;
    const st = estado();
    const lbl = e.target.closest("label")?.querySelector("b");
    if (lbl) lbl.textContent = k === "n" || k === "sellos" ? promo[k] : dinero(promo[k]);
    if (k === "n") pintarPromo(st);
    else $("#pr-resultado").innerHTML = resultadoPromo(st);
  });
  $("#pr-controles").addEventListener("click", (e) => {
    const b = e.target.closest("[data-par]");
    if (!b) return;
    promo.par = b.dataset.par;
    pintarPromo(estado());
  });

  // ---------- Tu zona ----------
  function zona() {
    const m = estado().m;
    if (!m) return null;
    const lista = [...d.municipios];
    const rangoDem = [...lista].sort((a, b) => b.afluencia_por_taqueria - a.afluencia_por_taqueria).findIndex((x) => x.clave === m.clave) + 1;
    const rangoDens = [...lista].sort((a, b) => b.taquerias_km2 - a.taquerias_km2).findIndex((x) => x.clave === m.clave) + 1;
    const grupo = d.zonas.reparto[m.nombre] ? m.nombre : "Resto del estado";
    const rep = d.zonas.reparto[grupo];
    const [tipoZona, pctZona] = Object.entries(rep).sort((a, b) => b[1] - a[1])[0];
    const que = {
      "Zona concurrida y taquera": "hay mucha gente, pero también muchos taqueros. No entres en guerra de precios: compite con rapidez, sazón y paquetes.",
      "Centro comercial de muchos giros": "hay clientes, pero el taco compite con pizza, café y comida rápida. Destaca lo que solo tú tienes y cuida el precio.",
      "Barrio de taquerías pequeñas": "la competencia es local y el cliente es fiel a su taquero. Gánate al de la cuadra con trato y premios por regresar.",
      "Periferia con poca oferta": "hay pocas taquerías. Si hay escuelas o clínicas cerca, es una oportunidad: casi nadie más está atendiendo a esa gente.",
    }[tipoZona];
    const demanda = rangoDem <= 3 ? "de las más altas del estado" : rangoDem >= 8 ? "de las más bajas del estado" : "a media tabla del estado";
    const densidad = rangoDens <= 3 ? "de los municipios con más taquerías por kilómetro" : rangoDens >= 8 ? "de los municipios con menos taquerías por kilómetro" : "con una densidad media de taquerías";
    const z = {
      nombre: m.nombre, taquerias: m.taquerias, porDiez: (m.afluencia_por_taqueria * 10).toFixed(1), demanda, densidad, tipoZona, pctZona, que, grupo,
      semifijas: m.pct_semifijas,
    };
    $("#r-zona").innerHTML = `
      <div class="tz-grid">
        <div class="tz-dato"><b>${z.taquerias.toLocaleString("es-MX")}</b><span>taquerías registradas en ${z.nombre}</span></div>
        <div class="tz-dato"><b>${z.porDiez}</b><span>escuelas o clínicas por cada 10 taquerías · ${z.demanda}</span></div>
        <div class="tz-dato"><b>${z.pctZona} %</b><span>de las zonas ${grupo === "Resto del estado" ? "del resto del estado" : `de ${z.nombre}`} son «${z.tipoZona.toLowerCase()}»</span></div>
      </div>
      <p class="tz-texto"><b>¿Qué quiere decir?</b> ${z.nombre} es ${z.densidad}, y la mayoría de sus zonas son «${z.tipoZona.toLowerCase()}»: ${z.que}</p>
      <p class="ayuda">Todavía no tenemos los precios a los que venden las otras taquerías: el INEGI registra dónde están y qué venden, pero no a cuánto. Es lo siguiente que queremos medir.</p>`;
    return z;
  }

  function historia() {
    dinero_();
    promociones();
    zona();
  }

  // ---------- Reporte del mes, con las secciones que elija el taquero ----------
  const SUSTITUTO = { tomate_saladette: "tomate verde", tomate_verde: "jitomate", chile_serrano: "chile jalapeño", chile_jalapeno: "chile serrano" };
  function reporte() {
    const st = estado();
    const { c, obj, sugerido, ventaPuesta, t } = st;
    const quiere = Object.fromEntries([...document.querySelectorAll("[data-rep]")].map((x) => [x.dataset.rep, x.checked]));
    const cal = d.calendario;
    const consejos = [];
    c.lineasV.filter((l) => l.g > 0).forEach((l) => {
      const v = vsNormal(l.clave);
      if (v > 30) consejos.push(`<b>${nombreDe(l.clave)}</b> está ${Math.round(v)} % más caro de lo normal: usa un poco menos${SUSTITUTO[l.clave] ? ` o cámbialo por ${SUSTITUTO[l.clave]}` : ""}.`);
      else if (v < -20) consejos.push(`<b>${nombreDe(l.clave)}</b> está ${Math.round(-v)} % más barato de lo normal: buen momento para comprar.`);
    });
    if (ventaPuesta) {
      const pctIns = (c.total / ventaPuesta) * 100;
      consejos.push(pctIns > obj
        ? `A ${dinero(ventaPuesta)} tus insumos son el ${pctIns.toFixed(0)} % del precio. Lo recomendable es ${obj} %: considera subir a ${dinero(sugerido)} o servir un poco menos de carne.`
        : `Tu precio de ${dinero(ventaPuesta)} está bien: tus insumos son el ${pctIns.toFixed(0)} % del precio.`);
    }
    const p = d.pronostico;
    const fut = p.meses.find((m) => m.mes > mesVerduras);
    const camb = fut ? cambio(fut.indice, p.ultimo_observado.indice) : 0;
    const partes = [["Carne", c.carne, C.naranja], ["Tortilla", c.tortilla, C.oro], ["Verduras y salsa", c.verduras, C.verde], ["Extras", c.extras, "#8aa39b"]].filter((x) => x[1] > 0);
    const hoy = new Date().toLocaleDateString("es-MX", { day: "numeric", month: "long", year: "numeric" });
    const promos = quiere.promos ? promociones() : [];
    const z = quiere.zona ? zona() : null;
    const insumosTabla = c.lineasV.filter((l) => l.g > 0).map((l) => {
      const v = vsNormal(l.clave);
      return `<tr><td>${nombreDe(l.clave)}</td><td>$${l.p}/kg</td><td>$${promedio3(l.clave).toFixed(0)}/kg</td><td class="${v > 0 ? "sube" : "baja"}">${pct(v)}</td></tr>`;
    }).join("");
    $("#reporte").innerHTML = `
      <div class="rep-cabeza"><img src="logo.svg" alt="" width="44" height="44"><div><b>Antojo Colima</b><br><span>Reporte de tu taquería · ${mesLargo(mesVerduras)}${st.m ? ` · ${st.m.nombre}` : ""}</span></div><span class="rep-fecha">${hoy}</span></div>
      <h1>Tu taco de ${t.nombre.toLowerCase()} te cuesta <span>${dinero(c.total)}</span></h1>
      <div class="rep-barra">${partes.map(([, v, col]) => `<span style="width:${(v / c.total) * 100}%;background:${col}"></span>`).join("")}</div>
      <table class="rep-tabla">${partes.map(([n, v, col]) => `<tr><td><i style="background:${col}"></i>${n}</td><td>${dinero(v)}</td><td>${Math.round((v / c.total) * 100)} %</td></tr>`).join("")}</table>
      <div class="rep-cajas">
        <div><small>Precio sugerido</small><b>${dinero(sugerido)}</b><span>para que los insumos sean el ${obj} % del precio</span></div>
        ${ventaPuesta ? `<div><small>Si lo vendes a ${dinero(ventaPuesta)}</small><b>${dinero(ventaPuesta - c.total)}</b><span>te quedan por taco después de insumos · ${dinero((ventaPuesta - c.total) * 100)} por cada 100 tacos</span></div>` : ""}
      </div>
      ${quiere.promos ? `<h2>Promociones para ti</h2><ul class="rep-lista">${promos.map((x) => `<li><b>${x.tit}.</b> ${x.txt}</li>`).join("")}</ul>` : ""}
      ${quiere.consejos ? `<h2>Qué hacer este mes</h2><ul class="rep-lista">${consejos.map((x) => `<li>${x}</li>`).join("") || "<li>Tus verduras están en su precio normal: sigue igual.</li>"}</ul>` : ""}
      ${z ? `<h2>Tu zona: ${z.nombre}</h2><p>Hay <b>${z.taquerias.toLocaleString("es-MX")} taquerías</b> registradas y <b>${z.porDiez} escuelas o clínicas por cada 10 taquerías</b> (${z.demanda}). La mayoría de las zonas son «${z.tipoZona.toLowerCase()}» (${z.pctZona} %): ${z.que}</p>` : ""}
      ${quiere.insumos ? `<h2>Precio de tus insumos</h2><table class="rep-tabla rep-ins"><tr><th>Insumo</th><th>Hoy</th><th>Normal</th><th>Diferencia</th></tr>${insumosTabla}<tr><td>Tortilla (kilo)</td><td>$${num("#c-precio-tortilla")}/kg</td><td>—</td><td>—</td></tr></table>` : ""}
      ${quiere.viene ? `<h2>Lo que viene</h2><p>${fut ? `Para <b>${mesLargo(fut.mes)}</b> esperamos que las verduras cuesten alrededor de <b>${Math.abs(camb).toFixed(0)} % ${camb < 0 ? "menos" : "más"}</b> que en ${MESES[+p.ultimo_observado.mes.slice(5) - 1]}. Es una estimación: úsala como guía, no como promesa.` : ""} Con seis años de precios oficiales, las verduras suelen salir más baratas en <b>${mesesBaratos.join(", ")}</b>.</p>` : ""}
      <div class="rep-pie">
        <p><b>Cómo se calculó:</b> carne ${t.carne ? `$${num("#c-precio-carne")}/kg ÷ ${num("#c-tacos-kg")} tacos (dato tuyo)` : "no lleva"} · tortilla ${num("#c-tort-taco")} × ($${num("#c-precio-tortilla")}/kg ÷ ${num("#c-tort-kg")} piezas) · verduras: ${c.lineasV.filter((l) => l.g > 0).map((l) => `${nombreDe(l.clave).toLowerCase()} ${l.g} g`).join(", ")} · extras ${num("#c-extras")} %.</p>
        <p>Precios de verduras y tortilla: SNIIM, Secretaría de Economía (centrales de abasto y tortillerías de Colima, ${mesLargo(mesVerduras)}); las verduras son precio de mayoreo. Taquerías, escuelas y clínicas: DENUE, INEGI. Observatorio Antojo Colima · datos abiertos con licencia CC BY 4.0.</p>
      </div>`;
    const titulo = document.title;
    document.title = `Reporte Antojo Colima - ${mesLargo(mesVerduras)}`;
    window.print();
    document.title = titulo;
  }

  document.querySelectorAll("[data-taco]").forEach((b) => b.addEventListener("click", () => cargarTipo(b.dataset.taco)));
  ["#c-precio-carne", "#c-tacos-kg", "#c-precio-tortilla", "#c-tort-taco", "#c-tort-kg", "#c-extras", "#c-venta", "#c-objetivo", "#c-municipio"].forEach((id) => $(id).addEventListener("input", calcular));
  document.querySelectorAll("[data-esc]").forEach((b) => b.addEventListener("click", () => {
    escenario = b.dataset.esc;
    document.querySelectorAll("[data-esc]").forEach((x) => x.classList.toggle("activo", x === b));
    dinero_();
  }));
  $("#btn-reporte").addEventListener("click", reporte);
  cargarTipo(tipo);
}

/* ---------- 1. Canasta en pesos ---------- */
function canasta(d) {
  const todo = d.canasta;
  let grafica;
  const dibujar = (n) => {
    const s = todo.slice(-n);
    const max = s.reduce((a, b) => (b.costo > a.costo ? b : a));
    const min = s.reduce((a, b) => (b.costo < a.costo ? b : a));
    $("#resumen-canasta").innerHTML =
      `Hoy <b>${peso(s.at(-1).costo)}</b> · más caro: ${peso(max.costo)} (${mesLargo(max.mes)}) · más barato: ${peso(min.costo)} (${mesLargo(min.mes)})`;
    const datos = {
      labels: s.map((r) => mesCorto(r.mes)),
      datasets: [{
        data: s.map((r) => r.costo),
        borderColor: C.naranja, borderWidth: 2.5, cubicInterpolationMode: "monotone",
        pointRadius: s.map((_, i) => (i === s.length - 1 ? 5 : 0)), pointHoverRadius: 6,
        pointBackgroundColor: C.naranja, pointBorderColor: "#fff", pointBorderWidth: 2,
        fill: true, backgroundColor: "rgba(201,80,31,.08)",
      }],
    };
    if (grafica) { grafica.data = datos; grafica.update(); return; }
    grafica = new Chart($("#g-canasta"), {
      type: "line", data: datos,
      options: {
        interaction: { mode: "index", intersect: false },
        scales: { x: ejeX, y: ejeY((v) => "$" + v) },
        plugins: {
          tooltip: {
            ...tooltipBase,
            callbacks: {
              title: (it) => mesLargo(grafica.$serie[it[0].dataIndex].mes),
              label: (it) => "Canasta: " + peso(it.raw),
              footer: (it) => {
                const r = grafica.$serie[it[0].dataIndex];
                const ext = [];
                if (r === todo.at(-1)) ext.push("Mes en curso");
                if (r.imputados) ext.push("Estimado sin dato del mes: " + r.imputados.replaceAll("_", " "));
                return ext.join("\n");
              },
            },
          },
        },
      },
    });
  };
  const elegir = (n) => {
    dibujar(n);
    grafica.$serie = todo.slice(-n);
  };
  document.querySelectorAll("[data-rango]").forEach((b) =>
    b.addEventListener("click", () => {
      document.querySelectorAll("[data-rango]").forEach((x) => x.classList.toggle("activo", x === b));
      elegir(+b.dataset.rango);
    }));
  dibujar(36);
  grafica.$serie = todo.slice(-36);
  const imp = todo.filter((r) => r.imputados).length;
  $("#nota-imputados").textContent = imp ? `En ${imp} meses faltó algún insumo y su precio se estimó entre los meses vecinos.` : "";
}

/* ---------- 2. Insumos ---------- */
function insumos(d) {
  const lista = d.insumos.map((i) => {
    const s = i.serie;
    const hoy = s.at(-1)[1], antes = s.at(-2)[1];
    const previos = s.slice(-37, -1);
    const prom = previos.reduce((a, r) => a + r[1], 0) / previos.length;
    return { ...i, hoy, prom, cambio: cambio(hoy, antes), vsProm: cambio(hoy, prom) };
  }).sort((a, b) => b.vsProm - a.vsProm);
  const caja = $("#tarjetas-insumos");
  let grafica;
  const mostrar = (ins) => {
    caja.querySelectorAll(".insumo").forEach((x) => x.classList.toggle("activo", x.dataset.clave === ins.clave));
    const s = ins.serie.slice(-36);
    const prom = ins.prom;
    $("#resumen-insumo").innerHTML = `<b>${ins.nombre}</b> · hoy ${peso(ins.hoy)} el kilo · su precio normal (promedio de 3 años): ${peso(prom)} · la línea punteada`;
    const datos = {
      labels: s.map((r) => mesCorto(r[0])),
      datasets: [{
        data: s.map((r) => r[1]), borderColor: C.tinta, borderWidth: 2, cubicInterpolationMode: "monotone",
        pointRadius: 0, pointHoverRadius: 5, pointBackgroundColor: C.tinta,
        fill: true, backgroundColor: "rgba(23,48,43,.06)",
      }, {
        data: s.map(() => prom), borderColor: C.tinta3, borderWidth: 1, borderDash: [4, 4], pointRadius: 0, pointHoverRadius: 0,
      }],
    };
    const tip = {
      ...tooltipBase,
      filter: (it) => it.datasetIndex === 0,
      callbacks: {
        title: (it) => mesLargo(s[it[0].dataIndex][0]),
        label: (it) => peso(it.raw) + " el kilo",
        footer: (it) => (s[it[0].dataIndex][2] ? "Sin dato ese mes: estimado" : ""),
      },
    };
    if (grafica) { grafica.data = datos; grafica.options.plugins.tooltip = tip; grafica.update(); return; }
    grafica = new Chart($("#g-insumo"), {
      type: "line", data: datos,
      options: { interaction: { mode: "index", intersect: false }, scales: { x: ejeX, y: ejeY((v) => "$" + v) }, plugins: { tooltip: tip } },
    });
  };
  lista.forEach((ins) => {
    const b = document.createElement("button");
    b.className = "insumo";
    b.dataset.clave = ins.clave;
    const s = ins.serie.slice(-12).map((r) => r[1]);
    const mx = Math.max(...s), mn = Math.min(...s);
    const pts = s.map((v, i) => `${(i / (s.length - 1)) * 100},${30 - ((v - mn) / (mx - mn || 1)) * 26 + 2}`).join(" ");
    const col = ins.vsProm > 0 ? C.naranja : C.verde;
    b.innerHTML = `<div class="nombre">${ins.nombre}</div>
      <div class="precio">${peso(ins.hoy)} <small>/kg</small></div>
      <div class="cambio ${clase(ins.vsProm)}">${ins.vsProm > 0 ? "▲" : "▼"} ${pct(ins.vsProm)} ${ins.vsProm > 0 ? "arriba" : "abajo"} de lo normal</div>
      <div class="secundario">${pct(ins.cambio)} vs. el mes pasado</div>
      <svg viewBox="0 0 100 34" preserveAspectRatio="none" aria-hidden="true"><polyline points="${pts}" fill="none" stroke="${col}" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>`;
    b.addEventListener("click", () => mostrar(ins));
    caja.appendChild(b);
  });
  mostrar(lista[0]);
}

/* ---------- 3. Calendario ---------- */
function calendario(d) {
  const v = d.calendario;
  new Chart($("#g-calendario"), {
    type: "bar",
    data: {
      labels: MES_C,
      datasets: [{ data: v, backgroundColor: v.map((x) => (x < 0 ? C.verde : C.naranja)), borderRadius: 4, borderSkipped: false, maxBarThickness: 34 }],
    },
    options: {
      scales: { x: { ...ejeX, ticks: { callback: (_, i) => MES_C[i] } }, y: ejeY((x) => (x > 0 ? "+" : "") + x + " %") },
      plugins: {
        tooltip: {
          ...tooltipBase,
          callbacks: {
            title: (it) => MESES[it[0].dataIndex][0].toUpperCase() + MESES[it[0].dataIndex].slice(1),
            label: (it) => `${pct(it.raw, 1)} contra el promedio del año`,
          },
        },
      },
    },
  });
  const orden = v.map((x, i) => ({ x, i })).sort((a, b) => a.x - b.x);
  const fila = ({ x, i }, texto) =>
    `<li><span class="num ${clase(x)}">${pct(x, 1)}</span><span><b>${MESES[i][0].toUpperCase() + MESES[i].slice(1)}</b> · ${texto}</span></li>`;
  $("#claves-calendario").innerHTML =
    fila(orden[0], "el mes más barato: buen momento para la promoción.") +
    fila(orden[1], "también por debajo del promedio.") +
    fila(orden.at(-1), "el mes más caro: cuida tus precios.");
}

/* ---------- 4. Pronóstico, en pesos ---------- */
function pronostico(d) {
  const p = d.pronostico;
  const base = d.canasta.find((r) => r.mes === p.ultimo_observado.mes);
  const aPesos = (ind) => (base.costo * ind) / p.ultimo_observado.indice;
  const meses = p.meses.map((m) => ({ ...m, costo: aPesos(m.indice), li$: aPesos(m.li), ls$: aPesos(m.ls), cambio: cambio(m.indice, p.ultimo_observado.indice) }));
  $("#tarjetas-pronostico").innerHTML = meses.map((m) => {
    const real = d.canasta.find((r) => r.mes === m.mes);
    return `<div class="pron"><div class="mes">${mesLargo(m.mes)}</div>
      <div class="valor">≈ ${peso(m.costo)}</div>
      <div class="cambio ${clase(m.cambio)}">${pct(m.cambio)} vs. ${MESES[+base.mes.slice(5) - 1]}</div>
      <div class="rango">Rango probable: ${peso(m.li$)} a ${peso(m.ls$)}${real ? `<br>Medido en lo que va del mes: ${peso(real.costo)}` : ""}</div></div>`;
  }).join("");

  const sig = meses.find((m) => !d.canasta.some((r) => r.mes === m.mes)) || meses[0];
  let frase = `Para <b>${mesLargo(sig.mes)}</b> esperamos que la canasta cueste alrededor de <b>${peso(sig.costo)}</b>, ${Math.abs(sig.cambio).toFixed(0)} % ${sig.cambio < 0 ? "menos" : "más"} que en ${MESES[+base.mes.slice(5) - 1]}. `;
  if (sig.ls < p.ultimo_observado.indice) frase += "Es muy probable que baje: <b>buen momento para planear una promoción</b>.";
  else if (sig.li > p.ultimo_observado.indice) frase += "Es muy probable que suba: <b>cuida tus precios</b> antes de que te coma el margen.";
  else frase += "El rango probable incluye subir y bajar, así que úsalo como guía, no como promesa.";
  $("#frase-pronostico").innerHTML = frase;
  $("#pie-pronostico").textContent =
    `Modelo ${p.modelo}, elegido entre ${p.modelos_comparados} modelos por acertar mejor en los últimos 12 meses (error medio de ${p.mape} %). ` +
    `Para mostrarlo en pesos aplicamos al costo de ${mesLargo(base.mes)} el cambio que el modelo espera. El rango cubre el 95 % de los casos.`;

  const hist = d.canasta.slice(-24);
  const etiquetas = [...hist.map((r) => r.mes), ...meses.filter((m) => !hist.some((r) => r.mes === m.mes)).map((m) => m.mes)];
  const en = (mes, f) => { const m = meses.find((x) => x.mes === mes); return m ? f(m) : mes === base.mes ? base.costo : null; };
  new Chart($("#g-pronostico"), {
    type: "line",
    data: {
      labels: etiquetas.map(mesCorto),
      datasets: [
        { label: "Medido", data: etiquetas.map((m) => hist.find((r) => r.mes === m)?.costo ?? null), borderColor: "#f3efe6", borderWidth: 2.5, pointRadius: 0, pointHoverRadius: 5, cubicInterpolationMode: "monotone" },
        { label: "Esperado", data: etiquetas.map((m) => en(m, (x) => x.costo)), borderColor: C.oro, borderWidth: 2.5, borderDash: [6, 5], pointRadius: 3, pointBackgroundColor: C.oro, cubicInterpolationMode: "monotone" },
        { label: "Mínimo probable", data: etiquetas.map((m) => en(m, (x) => x.li$)), borderWidth: 0, pointRadius: 0, pointHoverRadius: 0 },
        { label: "Máximo probable", data: etiquetas.map((m) => en(m, (x) => x.ls$)), borderWidth: 0, pointRadius: 0, pointHoverRadius: 0, fill: "-1", backgroundColor: "rgba(224,161,43,.18)" },
      ],
    },
    options: {
      interaction: { mode: "index", intersect: false },
      scales: {
        x: { ...ejeX, ticks: { color: "#9fb2ab", maxRotation: 0, autoSkipPadding: 18 }, border: { color: "#35554d" } },
        y: { grid: { color: "#2b4a43" }, border: { display: false }, ticks: { color: "#9fb2ab", callback: (v) => "$" + v } },
      },
      plugins: {
        legend: { display: true, position: "top", align: "end", labels: { color: "#cfd9d4", boxWidth: 14, boxHeight: 2, filter: (l) => l.datasetIndex < 2 } },
        tooltip: {
          ...tooltipBase,
          filter: (it) => it.raw !== null,
          callbacks: { title: (it) => mesLargo(etiquetas[it[0].dataIndex]), label: (it) => `${it.dataset.label}: ${peso(it.raw)}` },
        },
      },
    },
  });
}

/* ---------- 5. Mapa ---------- */
function mapa(d) {
  const m = L.map("mapa", { preferCanvas: true, scrollWheelZoom: false }).setView([19.1, -103.9], 9);
  // Fondo de OpenStreetMap (no pide llave). Se muestra en gris para que resalten los datos.
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · límites y negocios: INEGI',
    maxZoom: 18,
    className: "teselas",
  }).addTo(m);
  const porClave = Object.fromEntries(d.municipios.map((x) => [x.clave, x]));
  fetch("datos/municipios.geojson").then((r) => r.json()).then((g) => {
    const capa = L.geoJSON(g, {
      style: { color: C.tinta, weight: 1.2, fillOpacity: 0.02, fillColor: C.tinta },
      onEachFeature: (f, l) => {
        const x = porClave[f.properties.municipio_clave];
        if (x) l.bindTooltip(`<b>${x.nombre}</b><br>${x.taquerias} taquerías · ${x.escuelas} escuelas · ${x.salud} de salud<br>${(x.afluencia_por_taqueria * 10).toFixed(1)} escuelas o clínicas por cada 10 taquerías`, { sticky: true });
      },
    }).addTo(m);
    capa.bringToBack();
    m.fitBounds(capa.getBounds(), { padding: [10, 10] });
  });

  const capasPuntos = {};
  ["escuela", "salud", "taqueria_semifija", "taqueria_fija"].forEach((cat) => (capasPuntos[cat] = L.layerGroup().addTo(m)));
  [...d.puntos].sort((a, b) => a[2].startsWith("taqueria") - b[2].startsWith("taqueria")).forEach(([la, lo, cat]) => {
    if (!capasPuntos[cat]) return;
    L.circleMarker([la, lo], { radius: 3.5, stroke: true, color: "#fff", weight: 0.6, fillColor: PUNTOS[cat], fillOpacity: 0.85, interactive: false }).addTo(capasPuntos[cat]);
  });
  document.querySelectorAll("#filtros-puntos input").forEach((cb) =>
    cb.addEventListener("change", () => (cb.checked ? capasPuntos[cb.value].addTo(m) : m.removeLayer(capasPuntos[cb.value]))));

  const capasZonas = {};
  Object.keys(TIPOS).forEach((t) => (capasZonas[t] = L.layerGroup()));
  d.zonas.celdas.forEach(([la, lo, tipo, grupo, neg, af]) => {
    if (!capasZonas[tipo]) return;
    L.circleMarker([la, lo], { radius: 7, color: "#fff", weight: 1, fillColor: TIPOS[tipo].color, fillOpacity: 0.85 })
      .bindTooltip(`<b>${tipo}</b><br>${grupo}<br>${neg} negocios de comida · ${af} escuelas o clínicas`)
      .addTo(capasZonas[tipo]);
  });
  $("#filtros-zonas").innerHTML = Object.entries(TIPOS).map(([t, v]) =>
    `<label><input type="checkbox" value="${t}" checked><i style="background:${v.color}"></i>${t}</label>`).join("");
  document.querySelectorAll("#filtros-zonas input").forEach((cb) =>
    cb.addEventListener("change", () => (cb.checked ? capasZonas[cb.value].addTo(m) : m.removeLayer(capasZonas[cb.value]))));

  document.querySelectorAll("[data-capa]").forEach((b) =>
    b.addEventListener("click", () => {
      document.querySelectorAll("[data-capa]").forEach((x) => x.classList.toggle("activo", x === b));
      const zonas = b.dataset.capa === "zonas";
      $("#filtros-puntos").classList.toggle("oculto", zonas);
      $("#filtros-zonas").classList.toggle("oculto", !zonas);
      document.querySelectorAll("#filtros-puntos input").forEach((cb) => (!zonas && cb.checked ? capasPuntos[cb.value].addTo(m) : m.removeLayer(capasPuntos[cb.value])));
      document.querySelectorAll("#filtros-zonas input").forEach((cb) => (zonas && cb.checked ? capasZonas[cb.value].addTo(m) : m.removeLayer(capasZonas[cb.value])));
    }));

  const ranking = (campo) => {
    const l = [...d.municipios].sort((a, b) => b[campo] - a[campo]);
    const mx = l[0][campo];
    $("#ranking").innerHTML = l.map((x) =>
      `<li><span>${x.nombre}</span><b>${campo === "taquerias" ? x.taquerias.toLocaleString("es-MX") : (x[campo] * 10).toFixed(1)}</b>
       <div class="barra-r"><span style="width:${(x[campo] / mx) * 100}%"></span></div></li>`).join("");
  };
  document.querySelectorAll("[data-orden]").forEach((b) =>
    b.addEventListener("click", () => {
      document.querySelectorAll("[data-orden]").forEach((x) => x.classList.toggle("activo", x === b));
      ranking(b.dataset.orden);
    }));
  ranking("afluencia_por_taqueria");

  $("#tipos-zona").innerHTML = Object.entries(TIPOS).map(([t, v]) => {
    const [grupo, valor] = Object.entries(d.zonas.reparto).map(([g, r]) => [g, r[t] || 0]).sort((a, b) => b[1] - a[1])[0];
    return `<div class="zona" style="--c:${v.color}"><h3>${t}</h3><p>${v.texto}</p><p class="donde">Donde más se ve: ${grupo} (${valor} % de sus zonas)</p></div>`;
  }).join("");
}

/* ---------- 6. Confianza ---------- */
function confianza(d) {
  const c = d.confianza;
  const negocios = d.municipios.reduce((a, x) => a + x.negocios_comida, 0);
  const kpis = [
    [c.registros_sniim.toLocaleString("es-MX"), "precios oficiales revisados uno por uno"],
    [c.validez_sniim ? (c.validez_sniim * 100).toFixed(2) + " %" : "—", "de los precios pasan la revisión de calidad; los dudosos se apartan, no se borran"],
    [c.dias_esperados ? `${c.dias_exitosos} de ${c.dias_esperados}` : "—", "días con captura exitosa desde que arrancó la captura diaria"],
    [negocios.toLocaleString("es-MX"), "negocios de comida del INEGI en el análisis de competencia (sin nombres ni teléfonos)"],
  ];
  $("#kpis").innerHTML = kpis.map(([v, t]) => `<div class="kpi"><div class="v">${v}</div><div class="t">${t}</div></div>`).join("");
  if (c.sello) {
    const [ok, total] = c.sello.split("/");
    const criterios = ["Captura disponible", "Datos completos", "Pruebas automáticas", "Cero secretos expuestos", "Auditoría sin hallazgos críticos", "Reproducible por un tercero"];
    const obs = document.querySelector(".sello-obs");
    if (obs && !document.querySelector(".sello-hero")) obs.insertAdjacentHTML("afterend", `<a class="sello-obs sello-hero" href="#confianza">Sello TDL ${ok}/${total}</a> `);
    const el = $("#sello");
    el.hidden = false;
    el.innerHTML = `<div class="sello-insignia" aria-hidden="true"><span>${ok}/${total}</span><small>criterios</small></div>
      <div class="sello-texto"><p class="ceja">Sello TDL ${ok === total ? "obtenido" : "en proceso"}</p>
      <h3>Cumplimos ${ok} de ${total} criterios de calidad del Trusted Data Lab</h3>
      <ul>${criterios.map((t) => `<li>${t}</li>`).join("")}</ul>
      <a href="https://github.com/carolivettte/tdl-antojo-colima/blob/main/calidad/sello-tdl.md">Ver la evidencia de cada criterio</a></div>`;
  }
}
