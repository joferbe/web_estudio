/* Formulario de contacto.
   Con clave de Web3Forms (data-clave del formulario, FORMULARIO en contenido.py), «Enviar» manda la consulta al correo
   del estudio con el asunto «Solicitud web: qué · municipio · teléfono» y responde-a el correo de quien escribe:
   el programa del estudio la lee y abre una propuesta por hacer. Sin clave, o si el envío falla, se abre el correo.
   WhatsApp siempre se abre con el mensaje escrito y lo envía quien escribe. */
const WEB3FORMS = "https://api.web3forms.com/submit";

const f = document.getElementById("formulario");
const aviso = document.getElementById("aviso");
const tramite = new URLSearchParams(location.search).get("tramite");
if (tramite && [...f.asunto.options].some(o => o.value === tramite)) f.asunto.value = tramite;

function valida(campo) {
  const falta = !campo.value.trim();
  campo.toggleAttribute("aria-invalid", falta);
  if (falta) campo.setAttribute("aria-invalid", "true");
  document.getElementById("err-" + campo.name).hidden = !falta;
  return !falta;
}
for (const c of [f.nombre, f.mensaje]) c.addEventListener("input", () => { if (c.hasAttribute("aria-invalid")) valida(c); });

f.addEventListener("submit", async ev => {
  ev.preventDefault();
  const malos = [f.nombre, f.mensaje].filter(c => !valida(c));
  if (malos.length) { malos[0].focus(); return; }
  const d = {
    nombre: f.nombre.value.trim(),
    asunto: f.asunto.value ? f.asunto.selectedOptions[0].text : "Consulta",
    municipio: f.municipio.value.trim(),
    mensaje: f.mensaje.value.trim()
  };
  const porWhatsapp = ev.submitter && ev.submitter.value === "whatsapp";
  const titulo = d.municipio ? `${d.asunto} · ${d.municipio}` : d.asunto;
  const cuenta = via => {   // cuenta la consulta por vía y por trámite (sin datos de quien escribe)
    if (!window.goatcounter || !window.goatcounter.count) return;
    for (const path of ["consulta-" + via, "tramite-" + (f.asunto.value || "sin-elegir")])
      window.goatcounter.count({ path, title: path, event: true });
  };
  if (f.dataset.clave && !porWhatsapp) {
    const tel = f.telefono.value.trim(), correo = f.correo.value.trim();
    const sinContacto = !tel && !correo;
    document.getElementById("err-contacto").hidden = !sinContacto;
    if (sinContacto) { f.telefono.focus(); return; }
    const captcha = (f.querySelector("[name=h-captcha-response]") || {}).value || "";
    document.getElementById("err-captcha").hidden = !!captcha;
    if (!captcha) return;
    const boton = ev.submitter; if (boton) boton.disabled = true;
    aviso.textContent = "Enviando…";
    const datos = {
      access_key: f.dataset.clave, "h-captcha-response": captcha,
      subject: "Solicitud web: " + titulo + (tel ? " · " + tel : ""), from_name: d.nombre,
      ...(correo ? { replyto: correo, email: correo } : {}),
      Nombre: d.nombre, Telefono: tel, Correo: correo, Tipo: d.asunto, Municipio: d.municipio, Mensaje: d.mensaje
    };
    const fd = new FormData();
    for (const [k, v] of Object.entries(datos)) fd.append(k, v);
    if (f.botcheck.checked) fd.append("botcheck", "on");
    try {
      const r = await fetch(WEB3FORMS, { method: "POST", headers: { Accept: "application/json" }, body: fd });
      const res = await r.json().catch(() => ({}));
      if (!r.ok || res.success === false) throw new Error(r.status);
      cuenta("formulario");
      aviso.textContent = "Mensaje enviado. Te contestamos en cuanto podamos.";
      f.reset();
      return;
    } catch {
      aviso.textContent = "No se ha podido enviar. Se abre tu correo con el mensaje escrito.";
    } finally { if (boton) boton.disabled = false; }
  }
  cuenta(porWhatsapp ? "whatsapp" : "correo");
  const extra = f.telefono ? [f.telefono.value.trim(), f.correo.value.trim()].filter(Boolean).join(" · ") : "";
  const texto = `${d.mensaje}\n\n${d.nombre}${extra ? "\n" + extra : ""}`;
  if (porWhatsapp) {
    window.open(`https://wa.me/${f.dataset.whatsapp}?text=${encodeURIComponent(titulo + "\n\n" + texto)}`, "_blank", "noopener");
    aviso.textContent = "Se ha abierto WhatsApp. Revisa el mensaje y envíalo desde allí.";
  } else {
    location.href = `mailto:${f.dataset.correo}?subject=${encodeURIComponent("Solicitud web: " + titulo)}&body=${encodeURIComponent(texto)}`;
    aviso.textContent = `Se ha abierto tu correo con el mensaje escrito. Si no se abre, escríbenos a ${f.dataset.correo}.`;
  }
});
