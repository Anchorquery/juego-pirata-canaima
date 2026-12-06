"""Hooks compartidos por Claude Code y Codex para el proyecto Pirata de Canaima.

Uso (lee el JSON del evento por stdin):
  python godot_hooks.py post-edit      -> valida con --check-only los .gd editados
  python godot_hooks.py stop           -> ejecuta GUT si cambió el código desde la última pasada en verde
  python godot_hooks.py session-start  -> copia .agents/skills a .claude/skills y avisa si el editor de Godot está cerrado

Salida: código 0 = todo bien; código 2 + stderr = error que el agente debe corregir.
Solo biblioteca estándar de Python.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import socket
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
GODOT = os.environ.get("GODOT_BIN") or (
    r"C:\Users\Pruebas\AppData\Local\Microsoft\WinGet\Packages"
    r"\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\Godot_v4.7.2-stable_win64_console.exe"
)
CARPETAS_CODIGO = ("scripts", "escenas", "shaders", "tests")
EXTENSIONES = {".gd", ".tscn", ".gdshader", ".tres"}
ESTADO = RAIZ / ".godot" / "hooks_estado.json"
PUERTO_MCP = 9500
SIN_VENTANA = 0x08000000 if os.name == "nt" else 0


def leer_evento() -> dict:
    try:
        datos = sys.stdin.read()
        return json.loads(datos) if datos.strip() else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def ejecutar(args: list[str], timeout: int) -> tuple[int, str]:
    try:
        r = subprocess.run(
            [GODOT, *args], cwd=RAIZ, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout, creationflags=SIN_VENTANA,
        )
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, f"Godot tardó más de {timeout} s"
    except FileNotFoundError:
        return 127, f"No se encontró Godot en {GODOT}"


# ---------------------------------------------------------------- post-edit

def rutas_editadas(evento: dict) -> list[Path]:
    """Rutas de archivo tocadas por la herramienta: Claude (file_path) o Codex (apply_patch)."""
    entrada = evento.get("tool_input") or {}
    candidatas: list[str] = []
    if isinstance(entrada, dict):
        for clave in ("file_path", "path", "notebook_path"):
            if isinstance(entrada.get(clave), str):
                candidatas.append(entrada[clave])
        textos = [v for v in entrada.values() if isinstance(v, str)]
    else:
        textos = [str(entrada)]
    for texto in textos:
        candidatas += re.findall(r"^\*\*\* (?:Update|Add) File: (.+?)\s*$", texto, re.M)
        candidatas += re.findall(r"^\*\*\* Move to: (.+?)\s*$", texto, re.M)
    base = Path(evento.get("cwd") or RAIZ)
    rutas = []
    for c in candidatas:
        p = Path(c)
        p = (p if p.is_absolute() else base / p).resolve()
        if p.suffix == ".gd" and p.exists() and p not in rutas:
            rutas.append(p)
    return rutas


def post_edit(evento: dict) -> int:
    errores = []
    for ruta in rutas_editadas(evento):
        try:
            rel = ruta.relative_to(RAIZ)
        except ValueError:
            continue  # fuera del proyecto
        if rel.parts and rel.parts[0] == "addons":
            continue
        res = "res://" + rel.as_posix()
        codigo, salida = ejecutar(["--headless", "--path", str(RAIZ), "--check-only", "--script", res], 60)
        if codigo != 0 or "SCRIPT ERROR" in salida:
            lineas = [l for l in salida.splitlines() if "ERROR" in l or l.strip().startswith("at:")]
            errores.append(f"{res}:\n" + "\n".join(lineas[:20] or salida.splitlines()[-10:]))
    if errores:
        print("GDScript no compila (Godot --check-only). Corrígelo antes de seguir:\n\n"
              + "\n\n".join(errores), file=sys.stderr)
        return 2
    return 0


# --------------------------------------------------------------------- stop

def huella_codigo() -> str:
    h = hashlib.sha256()
    for carpeta in CARPETAS_CODIGO:
        base = RAIZ / carpeta
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.suffix in EXTENSIONES:
                h.update(p.relative_to(RAIZ).as_posix().encode())
                h.update(p.read_bytes())
    return h.hexdigest()


def leer_estado() -> dict:
    try:
        return json.loads(ESTADO.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def guardar_estado(estado: dict) -> None:
    ESTADO.parent.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(estado), encoding="utf-8")


def stop(evento: dict) -> int:
    if evento.get("stop_hook_active"):
        return 0  # ya se continuó una vez por este hook: no entrar en bucle
    huella = huella_codigo()
    estado = leer_estado()
    if huella in (estado.get("verde"), estado.get("rojo_avisado")):
        return 0  # sin cambios desde la última pasada, o ya se avisó de este mismo fallo
    codigo, salida = ejecutar(["--headless", "--path", str(RAIZ), "-s", "addons/gut/gut_cmdln.gd"], 300)
    if codigo == 0 and "SCRIPT ERROR" not in salida:
        guardar_estado({"verde": huella})
        return 0
    estado["rojo_avisado"] = huella
    guardar_estado(estado)
    salida = re.sub(r"\x1b\[[0-9;]*m", "", salida)  # quitar colores ANSI
    utiles = [l for l in salida.splitlines()
              if re.search(r"FAIL|Failed|ERROR|Assert|Passing|Failing|Tests|Script", l)]
    print("Los tests GUT fallan tras los últimos cambios. Arréglalos antes de dar el trabajo por "
          "terminado (o explica al usuario por qué no se puede):\n\n"
          + "\n".join(utiles[-40:] or salida.splitlines()[-40:]), file=sys.stderr)
    return 2


# ------------------------------------------------------------ session-start

SKILLS_ORIGEN = RAIZ / ".agents" / "skills"   # copia original (la lee Codex)
SKILLS_ESPEJO = RAIZ / ".claude" / "skills"   # copia para Claude Code
MARCA_ESPEJO = ".copia-de-agents"


def sincronizar_skills() -> None:
    """Copia .agents/skills a .claude/skills. Solo toca carpetas marcadas como copia."""
    if not SKILLS_ORIGEN.is_dir():
        return
    import shutil
    SKILLS_ESPEJO.mkdir(parents=True, exist_ok=True)
    origen = {d.name for d in SKILLS_ORIGEN.iterdir() if (d / "SKILL.md").is_file()}
    for nombre in origen:
        destino = SKILLS_ESPEJO / nombre
        if destino.exists() and not (destino / MARCA_ESPEJO).exists():
            continue  # skill propia de Claude con el mismo nombre: no la pisamos
        shutil.copytree(SKILLS_ORIGEN / nombre, destino, dirs_exist_ok=True)
        (destino / MARCA_ESPEJO).write_text("Generado desde .agents/skills: edita el original.\n", encoding="utf-8")
    for d in SKILLS_ESPEJO.iterdir():
        if d.is_dir() and (d / MARCA_ESPEJO).exists() and d.name not in origen:
            shutil.rmtree(d)


def session_start(_evento: dict) -> int:
    try:
        sincronizar_skills()
    except OSError as e:
        print(f"No se pudieron sincronizar las skills: {e}", file=sys.stderr)
    try:
        with socket.create_connection(("127.0.0.1", PUERTO_MCP), timeout=1):
            return 0  # el editor (y su servidor godot-ai) está abierto
    except OSError:
        pass
    aviso = ("El editor de Godot no está abierto con este proyecto, así que las herramientas del MCP "
             "godot-ai no responderán. Si las necesitas, pide al usuario que abra el proyecto en Godot "
             "4.7.2 o ábrelo tú: \"" + GODOT.replace("_console", "") + "\" -e --path \"" + str(RAIZ) + "\"")
    print(json.dumps({
        "systemMessage": "Godot cerrado: el MCP godot-ai no responderá hasta abrir el editor.",
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": aviso},
    }, ensure_ascii=False))
    return 0


def main() -> int:
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    acciones = {"post-edit": post_edit, "stop": stop, "session-start": session_start}
    if modo not in acciones:
        print(f"modo desconocido: {modo!r}", file=sys.stderr)
        return 1
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    return acciones[modo](leer_evento())


if __name__ == "__main__":
    sys.exit(main())
