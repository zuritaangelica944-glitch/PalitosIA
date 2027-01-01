"""Pasa lo publicado y lo programado al historial más reciente, sin pisar videos nuevos que hayan entrado."""
import json
import sys
from pathlib import Path

f = Path("datos/historial.json")
mio, h = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), json.loads(f.read_text(encoding="utf-8"))
por = {v.get("version"): v for v in mio["videos"]}
CAMPOS = ("fb_id", "fb_tipo", "fb_enlace", "publicado", "programado", "fallo", "intentos", "omitido")
for v in h["videos"]:
    m = por.get(v.get("version"))
    if m and not v.get("fb_id"):
        for c in CAMPOS:
            if c in m:
                v[c] = m[c]
            else:
                v.pop(c, None)
h["facebook"] = mio.get("facebook", False)
f.write_text(json.dumps(h, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
