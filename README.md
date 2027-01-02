# PalitosIA

Una fábrica de videos educativos con muñequitos de palitos que corre sola en GitHub: inventa el tema, escribe el guion, lo narra con voz de locutor de documental, lo dibuja, lo programa en un calendario, lo publica en tu Página de Facebook y aprende de las vistas. Tu computador no hace nada.

## 1. Ponerla en GitHub

1. Crea un repositorio **público** llamado `PalitosIA` (público = máquinas gratis y con memoria suficiente).
2. **Add file → Upload files** y arrastra **todo lo que hay dentro** de esta carpeta, incluida `.github`. Pulsa **Commit changes**.
3. **Settings → Pages → Branch: `main`, carpeta `/docs` → Save**. Tu página queda en `https://TU-USUARIO.github.io/PalitosIA/`.
4. Haz la primera prueba: **Actions → Crear video → Run workflow**, con *Publicar en Facebook: no*.

Desde ese momento crea un video detrás de otro, sin parar, sobre riesgos de la vida diaria, riesgos laborales, salud, empresa y educación, con un banco propio de 50 temas (`palitos/banco.py`); 30 ya traen guion completo en `guiones/listos.txt`, que puedes ampliar. Para detenerlo, pulsa **Parar el generador** en tu página; con el mismo botón lo vuelves a arrancar. La primera vez te pide una llave de GitHub (solo para este repositorio, con permiso Actions: Read and write), que queda guardada únicamente en tu navegador.

## 2. La voz

**La que viene puesta** es una voz original de hombre maduro, grave y cálida, de locutor de documentales argentino. La diseña Qwen3-TTS (abierta, licencia Apache 2.0) la primera vez y queda guardada en `recursos/voces/` para que siempre suene igual. No cuesta nada.

**¿Quieres escoger?** **Actions → Elegir voz → crear 4 muestras**. Las escuchas en Releases y luego ejecutas *usar una muestra* con el número. También puedes describir la voz que quieres.

**La voz «Carlos Pro» de ElevenLabs** es de un locutor real y se usa con su servicio oficial, que pide un plan de pago. Si lo tienes:

1. En ElevenLabs crea una clave (API key) con permiso de texto a voz y de lectura de voces.
2. En GitHub: **Settings → Secrets and variables → Actions → New repository secret**, nombre `ELEVENLABS_API_KEY`.
3. Listo: la app busca «Carlos Pro» sola. Si no la encuentra, pega el ID de la voz en la pestaña **Variables** con el nombre `ELEVENLABS_VOZ`.

## 3. Conectar Facebook (una sola vez, unos 15 minutos)

Facebook solo deja publicar automáticamente en **Páginas**, no en perfiles personales. Tienes que ser administrador de la Página.

1. Entra a [developers.facebook.com/apps](https://developers.facebook.com/apps) y crea una app de tipo negocio para administrar Páginas.
2. En la configuración básica de la app pon como política de privacidad `https://TU-USUARIO.github.io/PalitosIA/privacidad.html`.
3. Abre el [Explorador de la API Graph](https://developers.facebook.com/tools/explorer), elige tu app, **Token de usuario**, y agrega estos permisos: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `pages_manage_engagement` y `read_insights`. Pulsa **Generate Access Token** y acepta con tu Página.
4. Pega ese token en el [Depurador de tokens](https://developers.facebook.com/tools/debug/accesstoken), pulsa **Extend Access Token** y copia el token largo.
5. Vuelve al Explorador, pega el token largo, escribe `me/accounts` y pulsa **Submit**. Copia el `access_token` que sale junto al nombre de tu Página. Ese no tiene fecha de vencimiento.
6. En GitHub: **Settings → Secrets and variables → Actions → New repository secret**, nombre `FACEBOOK_TOKEN`, y pégalo. **No lo compartas ni lo pongas en ningún archivo.**
7. **Actions → Probar conexión con Facebook → Run workflow**. Debe decir el nombre de tu Página.
8. En el panel de tu app de Meta pásala a modo **Live / Publicada**. Mientras esté en modo desarrollo, los videos solo los ves tú.

Los verticales de hasta 90 segundos salen como **Reels**; los demás, como videos normales. Si cambias tu contraseña de Facebook, repite los pasos 3 a 6.

## Calendario de Facebook

Cada video terminado toma el siguiente turno libre. Los turnos están en `config.json` (`horarios_facebook`, hora de Colombia). En tu página ves el mes completo y puedes cambiar la fecha de un video o sacarlo del calendario. Un robot revisa cada media hora si a alguno ya le toca salir.

## 4. Cómo aprende

- Cada día lee las vistas, el tiempo visto, las reacciones y los comentarios de cada video.
- Compara todos a la misma edad (unos 3 días), para no favorecer a los viejos.
- Lleva la cuenta por **tema**, **forma de empezar** y **formato**. Lo que rinde más sale más seguido, y siempre deja turnos para probar algo distinto.
- Le muestra a la IA los videos que más y menos gustaron para que proponga temas nuevos en esa línea, sin repetir.

No reentrena la IA: mejora sus decisiones. Las primeras semanas son de exploración; empieza a notarse con unos 15 a 20 videos medidos. Lo aprendido se ve en tu página y en `datos/historial.json`.

## Pedir videos a mano

- Desde tu página web, o en **Issues → New issue → Crear un video**.
- Escribiendo temas en `temas.txt`: tienen prioridad sobre los que inventa la app.

## Ajustes (`config.json`)

| Opción | Para qué |
|---|---|
| `nicho`, `publico` | De qué trata tu Página y para quién |
| `categorias` | Quita las que no quieras |
| `formatos` | `vertical` u `horizontal` + `reel`, `corto`, `medio` o `largo` |
| `video_diario_automatico`, `publicar_en_facebook` | Encender o apagar |

## Cuidados

- La IA revisa su propio guion, pero igual puede equivocarse. Si quieres ver cada video antes de que salga, pon `"publicar_en_facebook": false`.
- Si la voz principal falla, el video sale con una de respaldo y **no** se publica.
- Créditos: dibujos de [OpenMoji](https://openmoji.org) (CC BY-SA 4.0), datos de Wikipedia (CC BY-SA 4.0); la descripción de cada video ya los incluye. Gemma se usa bajo los [términos de Gemma](https://ai.google.dev/gemma/terms). Letras Patrick Hand y Gochi Hand (OFL).
