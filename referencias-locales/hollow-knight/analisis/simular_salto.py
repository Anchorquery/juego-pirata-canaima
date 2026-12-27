"""Salto completo y mínimo del Knight y del pirata, integrados por pasos (Euler semiimplícito).

Knight: velocidad fija JUMP_SPEED mientras se mantiene (hasta JUMP_STEPS); al soltar tras
JUMP_STEPS_MIN pasos, HeroController.JumpReleased() pone la velocidad vertical a 0.
Pirata: SALTO al pulsar; si se suelta subiendo, la velocidad se limita a SALTO * 0,45.
"""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
k = json.loads((BASE / "analisis/heroe-constantes.json").read_text())

def knight(pasos, corte):
    g = -60.0 * k["DEFAULT_GRAVITY"]; dt = 0.02
    y = v = t = cima = ts = 0.0; paso = 0
    while True:
        if paso <= pasos:
            v = k["JUMP_SPEED"]
        elif paso == pasos + 1 and corte and v > 0:
            v = 0.0
        paso += 1
        v = max(v + g * dt, -k["MAX_FALL_VELOCITY"]); y += v * dt; t += dt
        if y > cima: cima, ts = y, t
        if y <= 0: return {"altura": round(cima, 3), "t_subida": round(ts, 2), "t_aire": round(t, 2)}

def pirata(mantenido=True, dt=1 / 60):
    g = 2450.0; v = -1030.0; y = t = cima = ts = 0.0
    while True:
        v = min(v + g * dt, 1450.0)
        if not mantenido and v < -1030.0 * 0.45:
            v = -1030.0 * 0.45
        y += v * dt; t += dt
        if -y > cima: cima, ts = -y, t
        if y >= 0: return {"altura": round(cima, 1), "t_subida": round(ts, 2), "t_aire": round(t, 2)}

out = {"knight_completo": knight(k["JUMP_STEPS"], False), "knight_minimo": knight(k["JUMP_STEPS_MIN"], True),
       "pirata_completo": pirata(True), "pirata_minimo": pirata(False)}
print(json.dumps(out))
(BASE / "analisis/escala-salto.json").write_text(json.dumps(out, indent=1))
