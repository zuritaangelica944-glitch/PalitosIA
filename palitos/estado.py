"""Cuenta en vivo qué video se está haciendo (archivo estado.json en la rama «estado»). Si falla, no molesta a nadie."""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

_ult = {"t": 0, "sha": None, "datos": {}}
API = os.environ.get("GITHUB_API_URL", "https://api.github.com")


def _pedir(metodo, camino, datos=None):
    req = urllib.request.Request(f"{API}/repos/{os.environ['GITHUB_REPOSITORY']}/{camino}", method=metodo, data=json.dumps(datos).encode() if datos else None,
                                 headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def avisar(fase, avance, forzar=False, **extra):
    """fase: texto corto; avance: 0 a 100."""
    if not (os.environ.get("GH_TOKEN") and os.environ.get("GITHUB_REPOSITORY")):
        return
    ahora = time.time()
    if not forzar and ahora - _ult["t"] < 45:
        return
    try:
        if _ult["sha"] is None:
            try:
                a = _pedir("GET", "contents/estado.json?ref=estado")
                _ult["sha"], viejo = a["sha"], json.loads(base64.b64decode(a["content"]))
                if viejo.get("corrida") == os.environ.get("GITHUB_RUN_ID"):
                    _ult["datos"] = viejo
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
        d = _ult["datos"]
        d.setdefault("inicio", int(ahora))
        d.update(corrida=os.environ.get("GITHUB_RUN_ID"), fase=fase, avance=int(avance), hora=int(ahora), **extra)
        cuerpo = {"message": fase, "branch": "estado", "content": base64.b64encode(json.dumps(d, ensure_ascii=False).encode()).decode()}
        if _ult["sha"]:
            cuerpo["sha"] = _ult["sha"]
        _ult["sha"] = _pedir("PUT", "contents/estado.json", cuerpo)["content"]["sha"]
    except Exception as e:
        _ult["sha"] = None
        print(f"  (no pude actualizar el panel en vivo: {type(e).__name__})", flush=True)
    _ult["t"] = ahora


if __name__ == "__main__":
    avisar(sys.argv[1], int(sys.argv[2]), True, **dict(x.split("=", 1) for x in sys.argv[3:]))
