"""Voz en español, música suave y efectos.

Motores: qwen (voz original de locutor, por defecto), elevenlabs (con tu cuenta) y piper (respaldo).
"""
import gc
import json
import os
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import numpy as np

FS = 44100
VOCES = {"A": "es_MX-ald-medium", "B": "es_MX-claude-high"}  # Piper, solo de respaldo
_cargadas = {}


def _leer(ruta):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "1", "-ar", str(FS), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def _piper(texto, quien, ruta, carpeta):
    from piper_tts import PiperVoice, SynthesisConfig
    nombre = VOCES[quien]
    if nombre not in _cargadas:
        modelo = Path(carpeta) / f"{nombre}.onnx"
        if not modelo.exists():
            from piper_tts.download_voices import download_voice
            Path(carpeta).mkdir(parents=True, exist_ok=True)
            download_voice(nombre, Path(carpeta))
        _cargadas[nombre] = PiperVoice.load(modelo)
    with wave.open(str(ruta), "wb") as w:
        _cargadas[nombre].synthesize_wav(texto, w, syn_config=SynthesisConfig(length_scale=1.06))


def _espeak(texto, quien, ruta):
    subprocess.run(["espeak-ng", "-v", "es-419+m3" if quien == "A" else "es-419", "-s", "150", "-p", "30" if quien == "A" else "55", "-w", str(ruta), "--", texto], check=True)


# ------------------------------------------------------------------ voz principal: Qwen3-TTS (abierta, corre en GitHub)
# La voz se DISEÑA una vez a partir de esta descripción y se guarda en recursos/voces,
# para que el narrador suene siempre igual en todos los videos.
DESCRIPCION = {
    "A": "Adult male voice, about 50 years old, very deep low-pitched baritone, warm, resonant and calm, like a professional documentary narrator and radio host "
         "from Buenos Aires. Native Rioplatense Argentine Spanish accent, very clear diction, natural pauses, engaging storytelling "
         "tone, serene and intriguing, never shouting, low steady pitch, medium pace, studio quality recording, no background noise.",
    "B": "Female voice, about 28 years old, bright, friendly and expressive, native Latin American Spanish speaker, "
         "natural conversational tone, clear diction, studio quality recording, no background noise.",
}
TEXTO_REF = "Hay cosas que vemos todos los días y casi nunca nos preguntamos por qué pasan. Hoy vamos a descubrirlo juntos, paso a paso."
CARPETA_REF = Path(__file__).resolve().parent.parent / "recursos" / "voces"
_qwen = {}


def _cargar_qwen(tipo):
    import torch
    from qwen_tts import Qwen3TTSModel
    if _qwen.get("tipo") != tipo:
        liberar()
        torch.set_num_threads(os.cpu_count() or 4)
        print(f"  cargando el modelo de voz ({tipo})…", flush=True)
        _qwen["modelo"] = Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{tipo}", device_map="cpu", dtype=torch.float32)
        _qwen["tipo"] = tipo
        _qwen["refs"] = {}
    return _qwen["modelo"]


def liberar():
    """Suelta la memoria del modelo de voz."""
    _qwen.clear()
    gc.collect()


def _guardar(ruta, a, sr):
    a = np.asarray(a, dtype=np.float64).squeeze()
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(int(sr))
        w.writeframes((np.clip(a, -1, 1) * 32000).astype("<i2").tobytes())


def _razonable(a, sr, texto):
    """Detecta audios cortados o alargados (a veces estos modelos se traban)."""
    esperado = len(texto) / 14.5
    dur = np.asarray(a).size / sr
    return .45 * esperado < dur < 2.1 * esperado + 1.6


def _generar(funcion, texto, semilla):
    import torch
    for i in range(4):
        torch.manual_seed(semilla + 101 * i)
        audios, sr = funcion(max_new_tokens=int(len(texto) / 14.5 * 12.5 * 2.4) + 40)
        if _razonable(audios[0], sr, texto):
            return audios[0], sr
        print("  la voz salió rara; repito la frase", flush=True)
    raise RuntimeError(f"la voz no logró decir bien: {texto[:60]}")


TONO = {"A": 112, "B": 205}  # altura buscada en Hz: grave para el narrador


def tono(a, sr):
    """Altura media de la voz en Hz."""
    a = np.asarray(a, dtype=np.float64).squeeze()
    n, fs = int(sr * .05), []
    for i in range(0, len(a) - n, n // 2):
        x = a[i:i + n] - a[i:i + n].mean()
        if np.sqrt((x * x).mean()) < .03:
            continue
        c = np.correlate(x, x, "full")[n - 1:]
        bajo, alto = int(sr / 320), int(sr / 65)
        k = bajo + int(np.argmax(c[bajo:alto]))
        if c[k] > .5 * c[0]:
            fs.append(sr / k)
    return float(np.median(fs)) if fs else 0.0


def disenar(quien, ruta, descripcion="", semilla=11, intentos=1):
    """Crea una voz original desde una descripción y guarda su muestra. Con varios intentos, se queda con la de mejor tono."""
    m = _cargar_qwen("VoiceDesign")
    mejor = None
    for i in range(intentos):
        a, sr = _generar(lambda **k: m.generate_voice_design(text=TEXTO_REF, language="Spanish", instruct=descripcion or DESCRIPCION[quien], **k), TEXTO_REF, semilla + 1000 * i)
        hz = tono(a, sr)
        print(f"  voz {quien}, intento {i + 1}: {hz:.0f} Hz", flush=True)
        dif = abs(hz - TONO[quien]) / TONO[quien]
        if mejor is None or dif < mejor[0]:
            mejor = dif, a, sr
        if dif < .1:
            break
    _, a, sr = mejor
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    _guardar(ruta, a, sr)


def _qwen_hablar(texto, quien, ruta):
    faltan = [q for q in "AB" if not (CARPETA_REF / f"{q}.wav").exists()]
    if faltan:
        print("· Diseñando las voces (solo la primera vez)…", flush=True)
        for q in faltan:
            disenar(q, CARPETA_REF / f"{q}.wav", intentos=5 if q == "A" else 1)
    m = _cargar_qwen("Base")
    if quien not in _qwen["refs"]:
        _qwen["refs"][quien] = m.create_voice_clone_prompt(ref_audio=str(CARPETA_REF / f"{quien}.wav"), ref_text=TEXTO_REF)
    ref = _qwen["refs"][quien]
    a, sr = _generar(lambda **k: m.generate_voice_clone(text=texto, language="Spanish", voice_clone_prompt=ref, **k), texto, 7)
    _guardar(ruta, a, sr)


# ------------------------------------------------------------------ opcional: ElevenLabs con la cuenta del dueño de la app
ELEVEN = os.environ.get("ELEVENLABS_URL", "https://api.elevenlabs.io")
_once = {}


def _eleven(camino, datos=None, crudo=False):
    req = urllib.request.Request(ELEVEN + camino, data=json.dumps(datos).encode() if datos else None,
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.read() if crudo else json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs respondió {e.code}: {e.read()[:300].decode(errors='replace')}") from None


def _voz_eleven(quien):
    """Busca la voz por nombre (o usa el ID) en tu cuenta y en la biblioteca oficial."""
    if quien not in _once:
        pedida = (os.environ.get("ELEVENLABS_VOZ") or "Carlos Pro") if quien == "A" else os.environ.get("ELEVENLABS_VOZ_B", "")
        if re.fullmatch(r"[A-Za-z0-9]{20}", pedida):
            _once[quien] = pedida
        elif pedida:
            q = urllib.parse.urlencode({"search": pedida, "page_size": 30})
            hay = _eleven(f"/v2/voices?{q}").get("voices", []) + _eleven(f"/v1/shared-voices?{q}&language=es").get("voices", [])
            clave = lambda v: (pedida.lower() in v["name"].lower(), "argentin" in json.dumps(v, ensure_ascii=False).lower())
            hay = sorted((v for v in hay if clave(v)[0]), key=clave, reverse=True)
            if not hay:
                raise RuntimeError(f"No encontré la voz «{pedida}» en ElevenLabs. Pon su ID en la variable ELEVENLABS_VOZ.")
            print(f"  voz de ElevenLabs: {hay[0]['name']}", flush=True)
            _once[quien] = hay[0]["voice_id"]
        else:
            otras = [v for v in _eleven("/v2/voices?page_size=100").get("voices", []) if (v.get("labels") or {}).get("gender") == "female"]
            _once[quien] = otras[0]["voice_id"] if otras else _voz_eleven("A")
    return _once[quien]


def _eleven_hablar(texto, quien, ruta):
    mp3 = _eleven(f"/v1/text-to-speech/{_voz_eleven(quien)}?output_format=mp3_44100_128",
                  {"text": texto, "model_id": os.environ.get("ELEVENLABS_MODELO") or "eleven_multilingual_v2"}, True)
    Path(ruta).write_bytes(mp3)


MOTOR = {"nombre": None, "respaldo": False}


def elegir_motor(prueba=False):
    MOTOR["nombre"] = "prueba" if prueba else os.environ.get("MOTOR_VOZ") or ("elevenlabs" if os.environ.get("ELEVENLABS_API_KEY") else "qwen")
    MOTOR["respaldo"] = False
    return MOTOR["nombre"]


def hablar(texto, quien, ruta, carpeta="voces"):
    """Genera el audio de una frase y le quita el silencio de los extremos."""
    {"prueba": _espeak, "qwen": _qwen_hablar, "elevenlabs": _eleven_hablar,
     "piper": lambda t, q, r: _piper(t, q, r, carpeta)}[MOTOR["nombre"]](texto, quien, ruta)
    a = _leer(ruta)
    vivo = np.flatnonzero(np.abs(a) > .012)
    if len(vivo):
        a = a[max(0, vivo[0] - FS // 50): vivo[-1] + FS // 12]
    # volumen parejo entre frases, medido por energía y no por el pico
    fuerte = np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)) if np.any(np.abs(a) > .02) else 0
    if fuerte <= 0:
        raise RuntimeError(f"audio vacío en: {texto[:60]}")
    a = a * (.17 / fuerte)
    pico = np.abs(a).max()
    return (np.tanh(a / .9) * .9 if pico > .9 else a).astype(np.float32)


def pausar(a, ritmo, tmp):
    """Habla un poco más despacio sin cambiar el tono."""
    if ritmo > .985:
        return a
    f = Path(tmp) / "ritmo.f32"
    f.write_bytes(a.astype(np.float32).tobytes())
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(FS), "-ac", "1", "-i", str(f), "-af", f"atempo={ritmo:.4f}", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def envolvente(a, fps):
    """Volumen por cuadro, para mover la boca."""
    n = FS // fps
    k = max(1, len(a) // n)
    v = np.array([np.sqrt(np.mean(a[i * n:(i + 1) * n] ** 2)) if len(a[i * n:(i + 1) * n]) else 0 for i in range(k)])
    if v.max() > 0:
        v = np.clip(v / np.percentile(v, 92), 0, 1)
        m = max(3, fps // 11) | 1  # la boca abre y cierra suave, no a saltos
        v = np.convolve(np.pad(v, m // 2, "edge"), np.hanning(m + 2)[1:-1] / np.hanning(m + 2)[1:-1].sum(), "valid")
    return v


def _cuerda(f, dur, fuerza, rng):
    """Cuerda pulsada (Karplus-Strong)."""
    n = int(FS / f)
    b = np.convolve(rng.uniform(-1, 1, n), np.ones(6) / 6, "same")
    tot = int(FS * dur)
    out = np.empty(tot + n)
    out[:n] = b
    i = n
    while i < tot:
        prev = out[i - n:i]
        out[i:i + n] = .4975 * (prev + np.roll(prev, 1))
        i += n
    out = out[:tot]
    return out * np.minimum(1, np.linspace(1, 0, tot) * 4) * fuerza


def musica(segundos):
    rng = np.random.default_rng(7)
    negra = 60 / 88
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    acordes = [(48, 60, 64, 67), (55, 59, 62, 67), (57, 60, 64, 69), (53, 60, 65, 69),
               (48, 60, 64, 67), (52, 59, 64, 67), (53, 57, 60, 65), (55, 59, 62, 67)]
    patron = [0, 2, 3, 1, 2, 3, 1, 2]
    largo = int(len(acordes) * 4 * negra * FS)
    pista = np.zeros(largo + 3 * FS)
    for i, ac in enumerate(acordes):
        for j, nota in enumerate(patron):
            t = int((i * 4 + j * .5) * negra * FS)
            x = _cuerda(hz(ac[nota]), 1.8, .55 if j == 0 else .3 + .08 * rng.random(), rng)
            pista[t:t + len(x)] += x
    pista[:3 * FS] += pista[largo:largo + 3 * FS]
    pista = pista[:largo]
    total = np.tile(pista, int(np.ceil(segundos * FS / largo)) + 1)[:int(segundos * FS)]
    f = min(len(total) // 3, 2 * FS)
    total[:f] *= np.linspace(0, 1, f)
    total[-f:] *= np.linspace(1, 0, f)
    return total / (np.abs(total).max() + 1e-9)


def efecto(tipo, dur=.8):
    if tipo == "pop":
        t = np.arange(int(.11 * FS)) / FS
        return np.sin(2 * np.pi * (420 * t + 2600 * t ** 2)) * np.exp(-t * 38) * .22
    rng = np.random.default_rng(3)  # lápiz sobre papel
    n = int(dur * FS)
    r = rng.normal(0, 1, n)
    r = np.convolve(r, np.ones(5) / 5, "same") - np.convolve(r, np.ones(24) / 24, "same")
    t = np.arange(n) / FS
    ras = .35 + .65 * np.abs(np.sin(2 * np.pi * 4.2 * t + np.sin(3 * t)))
    borde = np.minimum(1, np.minimum(t, t[::-1]) * 25)
    return r * ras * borde * .035


def mezclar(duracion, voces, efectos, ruta, con_musica=True):
    n = int(duracion * FS)
    voz = np.zeros(n + FS)
    for t, a in voces:
        i = int(t * FS)
        a = a[:max(0, len(voz) - i)]
        voz[i:i + len(a)] += a
    voz = voz[:n]
    total = voz.copy()
    if con_musica:
        # la música baja cuando alguien habla
        k = FS // 10
        nivel = np.abs(voz[:n // k * k]).reshape(-1, k).max(1) if n >= k else np.zeros(1)
        habla = np.convolve((nivel > .03).astype(float), np.ones(9) / 9, "same")
        baja = np.interp(np.arange(n), np.arange(len(habla)) * k, habla)
        total += musica(duracion)[:n] * (.13 - .075 * baja)
    for t, tipo, d in efectos:
        e = efecto(tipo, d)
        i = int(t * FS)
        e = e[:max(0, n - i)]
        total[i:i + len(e)] += e
    total = np.clip(total, -1, 1)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(FS)
        w.writeframes((total * 32000).astype("<i2").tobytes())
