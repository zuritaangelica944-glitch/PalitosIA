"""Botón de la página: para el generador de videos o lo vuelve a arrancar."""
import os
import subprocess
import sys
import time

sys.path.insert(0, ".")
from palitos import estado

FLUJO = "actions/workflows/crear-video.yml"


def en_marcha():
    return [r for r in estado._pedir("GET", FLUJO + "/runs?per_page=30")["workflow_runs"] if r["status"] != "completed"]


def parar():
    viejo = estado.leer()
    estado.pausar(True)  # primero la pausa: así nada nuevo arranca mientras se cancela
    guardando = viejo.get("avance", 0) in range(97, 100) and time.time() - viejo.get("hora", 0) < 600
    for _ in range(12):
        vivos = [r for r in en_marcha() if not (guardando and str(r["id"]) == str(viejo.get("corrida")))]
        if not vivos:
            break
        for r in vivos:
            subprocess.run(["gh", "api", "-X", "POST", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{r['id']}/cancel"], capture_output=True)
        time.sleep(10)
    else:
        sys.exit("✘ La pausa quedó puesta, pero un video en curso no se dejó cancelar.")
    estado.pausar(True)
    print("⏸️ **Generador parado.** No se hacen más videos hasta que pulses «Seguir creando videos» en tu página."
          + (" El último ya se estaba guardando y lo dejé terminar." if guardando else ""))


def seguir():
    estado.pausar(False)
    if not en_marcha():
        subprocess.run(["gh", "workflow", "run", "crear-video.yml", "--ref", os.environ["RAMA"], "-f", "formato=vertical",
                        "-f", "duracion=reel", "-f", "calidad=maxima", "-f", "facebook=sí"], check=True, stdout=sys.stderr)
    print("▶️ **Generador en marcha.** El siguiente video ya está empezando.")


p = os.environ["PEDIDO"].lower()
if "parar" in p:
    parar()
elif "seguir" in p:
    seguir()
else:
    sys.exit("✘ No entendí: escribe «[Control] Parar» o «[Control] Seguir».")
