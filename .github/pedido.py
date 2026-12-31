"""Lee el pedido (formulario, botón o lista diaria) y lo deja en pedido.json, ya validado."""
import json
import os
import re
from pathlib import Path

ev = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
tipo = os.environ["GITHUB_EVENT_NAME"]
p = {"tema": "", "detalles": "", "formato": "", "duracion": "", "calidad": "", "facebook": "", "origen": tipo}
config = json.loads(Path("config.json").read_text(encoding="utf-8"))

if tipo == "issues":
    partes = re.split(r"^### +(.+?)\s*$", ev["issue"].get("body") or "", flags=re.M)
    campos = {k.strip().lower(): v.strip() for k, v in zip(partes[1::2], partes[2::2])}
    campos = {k: "" if v == "_No response_" else v for k, v in campos.items()}
    p.update(tema=campos.get("tema", ""), detalles=campos.get("detalles", ""), formato=campos.get("formato", ""),
             duracion=campos.get("duración", ""), calidad=campos.get("calidad", ""),
             facebook=campos.get("facebook", ""))
    p["tema"] = p["tema"] or re.sub(r"^\[Video\]\s*", "", ev["issue"]["title"])
elif tipo == "workflow_dispatch":
    p.update({k: v or "" for k, v in (ev.get("inputs") or {}).items() if k in p and k != "origen"})
if not p["tema"].strip() and tipo in ("schedule", "workflow_dispatch"):
    lista = Path("temas.txt").read_text(encoding="utf-8").splitlines()
    p["tema"] = next((l.strip() for l in lista if l.strip() and not l.lstrip().startswith("#")), "")
    p["origen"] = "lista"
    p["facebook"] = p["facebook"] or "sí"
    if not p["tema"] and (tipo == "workflow_dispatch" or config.get("video_diario_automatico")):
        p["origen"] = "auto"  # la app inventa su propio tema
    if "|" in p["tema"]:  # tema | vertical | corto
        p["linea"] = p["tema"]
        p["tema"], *ops = [x.strip() for x in p["tema"].split("|")]
        p["formato"] = p["duracion"] = " ".join(ops)
    else:
        p["linea"] = p["tema"]
        p["formato"] = p["duracion"] = (config.get("formatos") or ["vertical reel"])[0]

t = lambda k: p[k].lower()
p["formato"], p["duracion"], p["calidad"] = (
    "vertical" if "vertical" in t("formato") else "horizontal",
    next((d for d in ("reel", "corto", "largo") if d in t("duracion")), "medio"),
    "rapida" if "rápida" in t("calidad") or "rapida" in t("calidad") else "maxima")
p["modelo"] = "gemma3:4b" if p["calidad"] == "rapida" else "gemma3:12b"
p["publicar"] = bool(config.get("publicar_en_facebook")) and t("facebook").startswith("s")
Path("pedido.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
with open(os.environ["GITHUB_OUTPUT"], "a") as f:
    f.write(f"hay={'si' if p['tema'].strip() or p['origen'] == 'auto' else 'no'}\nmodelo={p['modelo']}\norigen={p['origen']}\n")
print(p)
