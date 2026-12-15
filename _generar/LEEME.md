# Web de Joel Ferre Estudio

- `contenido.py`: textos, datos del estudio, proyectos y trámites. Es lo que se edita.
- `generar.py`: crea las páginas. `python _generar/generar.py`
- `imagenes.json`: tamaños de cada imagen de `img/` (AVIF y WebP, sin metadatos).
- `estilo.css` y `contacto.js` están en la raíz y se editan a mano.

Verla en local: `python -m http.server 8123` desde `web_nueva`, o abrir `index.html`.

Publicar en GitHub Pages: subir el contenido de `web_nueva`. No añadas `.nojekyll`: sin él, GitHub no publica
la carpeta `_generar`. El dominio se cambia en `DOMINIO` y se añade un archivo `CNAME` con él.

Área de cliente: cuando exista, pon su dirección en `AREA_CLIENTE_URL` y aparecerá en el pie.

Formulario: abre el correo o WhatsApp. Para conectarlo al programa, rellena `ENVIO` en `contacto.js`.

Nunca se escriben aquí nombres de clientes, calles con número, referencias catastrales ni importes.
