"""Calendario de publicación en Facebook: cada video terminado toma el siguiente turno libre."""
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

CONFIG = Path(__file__).resolve().parent.parent / "config.json"


def config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def zona():
    return ZoneInfo(config().get("zona_horaria", "America/Bogota"))


def horarios():
    return sorted(config().get("horarios_facebook") or ["07:00", "12:00", "18:00"])


def turnos(desde):
    """Los turnos de publicación posteriores a `desde`, en orden."""
    dia = datetime.fromtimestamp(desde, zona()).replace(hour=0, minute=0, second=0, microsecond=0)
    while True:
        for h in horarios():
            hh, mm = map(int, h.split(":"))
            t = int(dia.replace(hour=hh, minute=mm).timestamp())
            if t > desde:
                yield t
        dia = (dia + timedelta(days=1)).replace(hour=0)


def pendientes(h):
    return sorted((v for v in h["videos"] if not v.get("fb_id") and not v.get("omitido")), key=lambda v: (v.get("programado") or 9e12, v["fecha"]))


def programar(h, ahora=None):
    """Da turno a los que no tienen y corre hacia adelante los que se pasaron de fecha."""
    ahora = ahora or time.time()
    ps = pendientes(h)
    ocupados = {v["programado"] for v in ps if v.get("programado", 0) > ahora}
    for v in ps:
        if v.get("programado", 0) <= ahora:
            v["programado"] = next(t for t in turnos(ahora) if t not in ocupados)
            ocupados.add(v["programado"])


def mover(h, version, orden, ahora=None):
    """orden: «AAAA-MM-DD HH:MM», «ya», «no publicar» o «volver a programar»."""
    ahora = ahora or time.time()
    v = next((x for x in h["videos"] if x.get("version") == version), None)
    if not v:
        return f"No encontré el video {version}."
    if v.get("fb_id"):
        return "Ese video ya está publicado en Facebook."
    orden = orden.strip().lower()
    if orden == "no publicar":
        v["omitido"] = True
        v.pop("programado", None)
        return f"Listo: «{v['titulo']}» no se publicará."
    v.pop("omitido", None)
    if orden == "ya":
        v["programado"] = int(ahora)
        return f"Listo: «{v['titulo']}» se publica en los próximos minutos."
    if orden == "volver a programar":
        v.pop("programado", None)
        programar(h, ahora)
    else:
        try:
            t = int(datetime.strptime(orden.replace("t", " "), "%Y-%m-%d %H:%M").replace(tzinfo=zona()).timestamp())
        except ValueError:
            return "No entendí la fecha. Usa el formato AAAA-MM-DD HH:MM."
        if t < ahora:
            return "Esa fecha ya pasó."
        otro = next((x for x in pendientes(h) if x is not v and x.get("programado") == t), None)
        if otro:  # intercambian turno
            otro["programado"] = v.get("programado") or 0
        v["programado"] = t
        programar(h, ahora)
    return f"Listo: «{v['titulo']}» quedó para el {datetime.fromtimestamp(v['programado'], zona()):%d/%m/%Y a las %H:%M}."
