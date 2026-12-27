"""Valores serializados de game feel (heroe, parpadeo, muerte de enemigos).

Solo lee metadatos: no exporta imagenes, audio ni ejecuta el juego.
Uso: herramientas/python/Scripts/python.exe -I analisis/examinar_game_feel.py
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
SALIDA = BASE / "analisis/game-feel.json"

HEROE = {"HeroController", "InvulnerablePulse", "HeroBox", "NailSlash"}
ENEMIGO = {"EnemyDeathEffects", "EnemyDeathEffectsUninfected", "InfectedEnemyEffects",
           "HealthManager"}
CAMPOS_HEROE = (
    "RUN_SPEED", "JUMP_SPEED", "DEFAULT_GRAVITY", "MAX_FALL_VELOCITY",
    "ATTACK_DURATION", "ATTACK_RECOVERY_TIME", "ATTACK_COOLDOWN_TIME", "ALT_ATTACK_RESET",
    "BOUNCE_TIME", "BOUNCE_VELOCITY",
    "RECOIL_HOR_TIME", "RECOIL_HOR_VELOCITY", "RECOIL_HOR_VELOCITY_LONG", "RECOIL_HOR_STEPS",
    "RECOIL_DOWN_VELOCITY", "RECOIL_DURATION", "RECOIL_VELOCITY",
    "DAMAGE_FREEZE_DOWN", "DAMAGE_FREEZE_WAIT", "DAMAGE_FREEZE_UP",
    "INVUL_TIME", "INVUL_TIME_PARRY", "HARD_LANDING_TIME", "BIG_FALL_TIME",
)
# Escenas con enemigos comunes de la primera zona y de Greenpath.
ESCENAS = ["level128", "level6", "level40", "level60"]


def leer(nombre, clases, registros, errores):
    env = UnityPy.load(str(DATA / nombre))
    env.typetree_generator = GEN
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        try:
            head = obj.parse_monobehaviour_head()
            cls = head.m_Script.deref_parse_as_object().m_ClassName
            if cls not in clases:
                continue
            dueno = head.m_GameObject.deref_parse_as_object().m_Name
            registros.append({"archivo": nombre, "clase": cls, "dueno": dueno,
                              "datos": obj.parse_as_dict()})
        except Exception as exc:  # noqa: BLE001 - se registra y se sigue
            errores.append({"archivo": nombre, "path_id": obj.path_id, "error": str(exc)})
    del env


GEN = TypeTreeGenerator("6000.0.61f1")
GEN.load_local_game(str(BASE / "juego"))

registros, errores = [], []
leer("resources.assets", HEROE, registros, errores)
for escena in ESCENAS:
    leer(escena, ENEMIGO, registros, errores)

heroe = {}
for r in registros:
    if r["clase"] == "HeroController":
        heroe = {k: r["datos"].get(k) for k in CAMPOS_HEROE}
pulsos = [{"dueno": r["dueno"], "invulColor": r["datos"].get("invulColor"),
           "pulseDuration": r["datos"].get("pulseDuration")}
          for r in registros if r["clase"] == "InvulnerablePulse"]

muertes = defaultdict(Counter)
for r in registros:
    if r["clase"].startswith("EnemyDeathEffects"):
        d = r["datos"]
        for k in ("enemyDeathType", "doKillFreeze", "corpseFlingSpeed", "lowCorpseArc"):
            if k in d:
                muertes[k][str(d[k])] += 1

resumen = {
    "heroe": heroe,
    "invulnerable_pulse": pulsos,
    "muerte_enemigos": {k: dict(v) for k, v in muertes.items()},
    "conteo_clases": dict(Counter(r["clase"] for r in registros)),
    "errores": len(errores),
}
SALIDA.write_text(json.dumps({"resumen": resumen, "errores": errores[:50]}, indent=2,
                             default=str), encoding="utf-8")
print(json.dumps(resumen, indent=2, default=str))
