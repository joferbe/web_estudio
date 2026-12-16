/* Formulario de contacto.
   Hoy compone el mensaje y abre el correo o WhatsApp: la página no envía ni guarda nada.
   Para conectarlo al programa del estudio, pon en ENVIO la dirección que reciba un POST en JSON
   y actualiza el texto del formulario y la página de privacidad.
   El asunto del correo empieza por «Solicitud web:»: con eso el programa del estudio abre una propuesta por hacer. */
const ENVIO = "";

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
  if (ENVIO) {
    try {
      const r = await fetch(ENVIO, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(d) });
      if (!r.ok) throw new Error(r.status);
      aviso.textContent = "Mensaje enviado. Te contestaremos por el medio que nos hayas indicado.";
      f.reset();
      return;
    } catch { /* si falla el envío, se abre el correo */ }
  }
  if (window.goatcounter && window.goatcounter.count)      // cuenta la consulta (sin datos de quien escribe)
    window.goatcounter.count({ path: "consulta-" + (ev.submitter && ev.submitter.value === "whatsapp" ? "whatsapp" : "correo"), event: true });
  const titulo = d.municipio ? `${d.asunto} · ${d.municipio}` : d.asunto;
  const texto = `${d.mensaje}\n\n${d.nombre}`;
  if (ev.submitter && ev.submitter.value === "whatsapp") {
    window.open(`https://wa.me/${f.dataset.whatsapp}?text=${encodeURIComponent(titulo + "\n\n" + texto)}`, "_blank", "noopener");
    aviso.textContent = "Se ha abierto WhatsApp. Revisa el mensaje y envíalo desde allí.";
  } else {
    location.href = `mailto:${f.dataset.correo}?subject=${encodeURIComponent("Solicitud web: " + titulo)}&body=${encodeURIComponent(texto)}`;
    aviso.textContent = `Se ha abierto tu correo con el mensaje escrito. Si no se abre, escríbenos a ${f.dataset.correo}.`;
  }
});
