"""Publica en tu Página de Facebook y lee sus resultados (Graph API oficial)."""
import json
import mimetypes
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

VERSION = "v26.0"
GRAPH = os.environ.get("GRAPH_URL", "https://graph.facebook.com")
SUBIDA = os.environ.get("RUPLOAD_URL", "https://rupload.facebook.com")
VIDEO = os.environ.get("GRAPH_VIDEO_URL", "https://graph-video.facebook.com")
MAX_REEL = 89.5


class ErrorFacebook(RuntimeError):
    pass


def _llamar(url, datos=None, cabeceras=None, token="", espera=120):
    cab = {"Authorization": f"Bearer {token}", **(cabeceras or {})}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=datos, headers=cab), timeout=espera) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        crudo = e.read().decode(errors="replace")
        try:
            m = json.loads(crudo)["error"]
            msj = f"{m.get('message')} (código {m.get('code')})"
        except (ValueError, KeyError, TypeError):
            msj = crudo[:300]
        raise ErrorFacebook((f"Facebook respondió {e.code}: {msj}").replace(token or "\0", "***")) from None
    except OSError as e:
        raise ErrorFacebook(f"No hubo conexión con Facebook: {type(e).__name__}") from None


def _get(camino, token, **p):
    return _llamar(f"{GRAPH}/{VERSION}/{camino}?{urllib.parse.urlencode(p)}", token=token)


def _post(camino, token, **p):
    return _llamar(f"{GRAPH}/{VERSION}/{camino}", urllib.parse.urlencode(p).encode(), token=token)


def pagina():
    """(id, nombre, token de la Página). Acepta el token de la Página o el de tu usuario."""
    token = os.environ.get("FACEBOOK_TOKEN", "").strip()
    if not token:
        return None
    quiero = os.environ.get("FACEBOOK_PAGINA", "").strip().lower()
    try:
        cuentas = _get("me/accounts", token, fields="id,name,access_token", limit=100).get("data", [])
    except ErrorFacebook:
        cuentas = []
    if cuentas:
        if quiero:
            cuentas = [c for c in cuentas if quiero in (c["id"], c["name"].lower())]
        if len(cuentas) != 1:
            raise ErrorFacebook("Tu token sirve para varias Páginas (o ninguna coincide): pon el nombre exacto en la variable FACEBOOK_PAGINA.")
        print("! Ese es un token de usuario y vence en unos 60 días. Mejor usa el de la Página (ver README).", flush=True)
        c = cuentas[0]
        return c["id"], c["name"], c["access_token"]
    yo = _get("me", token, fields="id,name")
    return yo["id"], yo["name"], token


def _reel(pid, token, archivo, titulo, texto):
    ini = _post(f"{pid}/video_reels", token, upload_phase="start")
    vid = ini["video_id"]
    datos = Path(archivo).read_bytes()
    r = _llamar(f"{SUBIDA}/video-upload/{VERSION}/{vid}", datos, {"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(datos)),
                                                                 "Content-Type": "application/octet-stream"}, token, 900)
    if not r.get("success"):
        raise ErrorFacebook("Facebook no recibió el video completo")
    _post(f"{pid}/video_reels", token, upload_phase="finish", video_id=vid, video_state="PUBLISHED", title=titulo[:250], description=texto)
    return vid


def _normal(pid, token, archivo, titulo, texto, miniatura):
    lim = uuid.uuid4().hex
    cuerpo = b""
    for k, v in (("title", titulo[:250]), ("description", texto)):
        cuerpo += f'--{lim}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, f in (("source", archivo), ("thumb", miniatura)):
        if f and Path(f).exists():
            cuerpo += f'--{lim}\r\nContent-Disposition: form-data; name="{k}"; filename="{Path(f).name}"\r\nContent-Type: {mimetypes.guess_type(str(f))[0]}\r\n\r\n'.encode()
            cuerpo += Path(f).read_bytes() + b"\r\n"
    cuerpo += f"--{lim}--\r\n".encode()
    return _llamar(f"{VIDEO}/{VERSION}/{pid}/videos", cuerpo, {"Content-Type": f"multipart/form-data; boundary={lim}"}, token, 1800)["id"]


def publicar(archivo, titulo, texto, vertical, duracion, miniatura=None):
    """Sube el video. Vertical de hasta 90 segundos sale como Reel; el resto, como video normal."""
    pid, nombre, token = pagina()
    reel = vertical and duracion <= MAX_REEL
    vid = _reel(pid, token, archivo, titulo, texto) if reel else _normal(pid, token, archivo, titulo, texto, miniatura)
    for _ in range(40):  # esperar a que Facebook lo procese
        time.sleep(float(os.environ.get("FB_PAUSA", 15)))
        try:
            e = _get(vid, token, fields="status,permalink_url")
        except ErrorFacebook:
            continue
        st = e.get("status") or {}
        if st.get("video_status") == "error" or (st.get("processing_phase") or {}).get("status") == "error":
            raise ErrorFacebook(f"Facebook rechazó el video: {json.dumps(st)[:300]}")
        if st.get("video_status") == "ready":
            break
    else:
        e = {}
    enlace = e.get("permalink_url") or f"/{vid}"
    return {"id": vid, "tipo": "reel" if reel else "video", "pagina": nombre, "enlace": enlace if enlace.startswith("http") else "https://www.facebook.com" + enlace}


def _total(v):
    return sum(_total(x) for x in v.values()) if isinstance(v, dict) else v if isinstance(v, (int, float)) else 0


def medir(vid, tipo, token):
    """Vistas, tiempo visto e interacciones. Cada dato se pide aparte: si Meta retira uno, los demás siguen."""
    nombres = {"vistas": ("blue_reels_play_count", "fb_reels_total_plays") if tipo == "reel" else ("total_video_views",),
               "ms_vistos": ("post_video_avg_time_watched",) if tipo == "reel" else ("total_video_avg_time_watched",),
               "me_gusta": ("post_video_likes_by_reaction_type",) if tipo == "reel" else ("total_video_reactions_by_type_total",),
               "charla": ("post_video_social_actions",) if tipo == "reel" else ("total_video_stories_by_action_type",)}
    out, error = {}, None
    for clave, opciones in nombres.items():
        for m in opciones:
            try:
                d = _get(f"{vid}/video_insights", token, metric=m, period="lifetime").get("data", [])
            except ErrorFacebook as e:
                error = e
                continue
            if d and d[0].get("values"):
                out[clave] = _total(d[0]["values"][-1].get("value"))
                break
    if "vistas" not in out:
        try:
            v = _get(vid, token, fields="views").get("views")
            if v is not None:
                out["vistas"] = v
        except ErrorFacebook as e:
            error = error or e
    if not out and error:
        raise error
    return out
