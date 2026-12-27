"""Censo de enemigos de Hollow Knight (lectura estatica, sin ejecutar el juego ni exportar arte).

Uso:
  python -I censo_enemigos.py                 # driver: procesa todo en lotes, reanudable
  python -I censo_enemigos.py --worker f1 f2  # procesa esos archivos y guarda escenas/<f>.json

Para cada GameObject con HealthManager guarda: vida, componentes, Walker, DamageHero,
PlayMakerFSM (estados, transiciones, acciones con parametros) y la biblioteca tk2d
(nombres de clips, cuadros, fps, sprites distintos). No guarda texturas ni sprites.
"""
import argparse
import gc
import hashlib
import json
import re
import struct
import subprocess
import sys
import time
import traceback
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]
DATA = BASE / "juego" / "Hollow Knight_Data"
SALIDA = AQUI / "escenas"
LOG = AQUI / "censo.log"
VERSION = "6000.0.61f1"
PREFIJO = "HutongGames.PlayMaker.Actions."

PT = ["Integer", "Boolean", "Float", "String", "Color", "ObjectReference", "LayerMask", "Enum",
      "Vector2", "Vector3", "Vector4", "Rect", "Array", "Character", "AnimationCurve", "FsmFloat",
      "FsmInt", "FsmBool", "FsmString", "FsmGameObject", "FsmOwnerDefault", "FunctionCall",
      "FsmAnimationCurve", "FsmEvent", "FsmObject", "FsmColor", "Unsupported", "GameObject",
      "FsmVector3", "LayoutOption", "FsmRect", "FsmEventTarget", "FsmMaterial", "FsmTexture",
      "Quaternion", "FsmQuaternion", "FsmProperty", "FsmVector2", "FsmTemplateControl", "FsmVar",
      "CustomClass", "FsmArray", "FsmEnum"]


def lista_archivos():
    escenas = [f"level{i}" for i in range(501)]
    otros = ["resources.assets"] + [f"sharedassets{i}.assets" for i in range(501)]
    return escenas + otros


def nombre_salida(f):
    return SALIDA / (f.replace(".assets", "") + ".json")


# ---------------------------------------------------------------- driver

def driver(lote, timeout):
    SALIDA.mkdir(exist_ok=True)
    pend = [f for f in lista_archivos() if (DATA / f).exists() and not nombre_salida(f).exists()]
    log(f"DRIVER pendientes={len(pend)}")
    py = sys.executable
    while pend:
        grupo, pend = pend[:lote], pend[lote:]
        t0 = time.time()
        try:
            r = subprocess.run([py, "-I", str(Path(__file__)), "--worker", *grupo],
                               timeout=timeout, capture_output=True, text=True)
            if r.returncode != 0:
                log(f"WORKER rc={r.returncode} {grupo[0]}..{grupo[-1]}: {r.stderr[-800:]}")
        except subprocess.TimeoutExpired:
            log(f"TIMEOUT {grupo}")
        # los que no produjeron salida se reintentan de uno en uno
        fallidos = [f for f in grupo if not nombre_salida(f).exists()]
        for f in fallidos:
            if len(grupo) == 1:
                nombre_salida(f).write_text(json.dumps({"file": f, "error": "worker fallo"}), encoding="utf-8")
            else:
                pend.insert(0, f) if False else None
                try:
                    subprocess.run([py, "-I", str(Path(__file__)), "--worker", f], timeout=timeout,
                                   capture_output=True, text=True)
                except subprocess.TimeoutExpired:
                    pass
                if not nombre_salida(f).exists():
                    nombre_salida(f).write_text(json.dumps({"file": f, "error": "worker fallo"}),
                                                encoding="utf-8")
        log(f"LOTE {grupo[0]}..{grupo[-1]} {time.time() - t0:.1f}s quedan={len(pend)}")
    log("DRIVER fin")


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


# ---------------------------------------------------------------- worker

class Censo:
    def __init__(self):
        import UnityPy  # noqa
        from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
        sys.path.insert(0, str(AQUI))
        from lector_tt import build, Reader
        self.UnityPy = UnityPy
        self.Reader = Reader
        self.gen = TypeTreeGenerator(VERSION)
        self.gen.load_local_game(str(BASE / "juego"))
        self.nodo_fsm = build(self.gen.get_nodes("PlayMaker.dll", "PlayMakerFSM"))
        try:
            self.nodo_tpl = build(self.gen.get_nodes("PlayMaker.dll", "FsmTemplate"))
        except Exception:
            self.nodo_tpl = None
        self.build = build
        self.nodos = {}
        self.cache_script = {}
        self.cache_lib = {}
        self.cache_nombre = {}

    # -- utilidades
    def ext_path(self, obj, file_id):
        if file_id == 0:
            return obj.assets_file.name
        try:
            return Path(obj.assets_file.externals[file_id - 1].path).name
        except Exception:
            return f"?{file_id}"

    def clase_mb(self, obj):
        """Nombre de clase de un MonoBehaviour leyendo solo el puntero m_Script."""
        raw = obj.get_raw_data()[:28]
        if len(raw) < 28:
            return None, None
        fid, pid = struct.unpack_from("<iq", raw, 16)
        key = (obj.assets_file.name, fid, pid)
        if key not in self.cache_script:
            try:
                sc = obj.parse_monobehaviour_head().m_Script.deref_parse_as_object()
                self.cache_script[key] = (sc.m_ClassName, sc.m_AssemblyName)
            except Exception:
                self.cache_script[key] = (None, None)
        return self.cache_script[key]

    def leer_mb(self, obj, cls, asm):
        try:
            return obj.parse_as_dict()
        except Exception:
            k = (asm, cls)
            if k not in self.nodos:
                try:
                    self.nodos[k] = self.build(self.gen.get_nodes(asm, cls))
                except Exception:
                    self.nodos[k] = None
            if self.nodos[k] is None:
                raise
            return self.Reader(obj.get_raw_data()).read(self.nodos[k])

    def nombre_ptr(self, obj, ptr):
        """Nombre del objeto referenciado (prefab, clip de audio...), sin leerlo entero."""
        if not isinstance(ptr, dict) or not ptr.get("m_PathID"):
            return None
        key = (self.ext_path(obj, ptr["m_FileID"]), ptr["m_PathID"])
        if key in self.cache_nombre:
            return self.cache_nombre[key]
        nombre = None
        try:
            from UnityPy.classes import PPtr
            pp = PPtr(m_FileID=ptr["m_FileID"], m_PathID=ptr["m_PathID"])
            pp.assetsfile = obj.assets_file
            o = pp.deref()
            try:
                nombre = f"{o.type.name}:{o.peek_name()}"
            except Exception:
                nombre = f"{o.type.name}:?"
        except Exception:
            nombre = f"?:{key[0]}#{key[1]}"
        self.cache_nombre[key] = nombre
        return nombre

    # -- tk2d
    def biblioteca(self, obj, ptr):
        if not ptr or not ptr.get("m_PathID"):
            return None
        key = (self.ext_path(obj, ptr["m_FileID"]), ptr["m_PathID"])
        if key in self.cache_lib:
            return self.cache_lib[key]
        res = {"file": key[0], "path_id": key[1]}
        try:
            from UnityPy.classes import PPtr
            pp = PPtr(m_FileID=ptr["m_FileID"], m_PathID=ptr["m_PathID"])
            pp.assetsfile = obj.assets_file
            lo = pp.deref()
            d = lo.parse_as_dict()
            res["name"] = d.get("m_Name")
            clips = []
            for c in d.get("clips", []):
                frames = c.get("frames", []) or []
                if not c.get("name") and not frames:
                    continue
                fps = c.get("fps", 0) or 0
                uniq = {(f.get("spriteCollection", {}).get("m_PathID"), f.get("spriteId")) for f in frames}
                ev = [{"frame": i, "info": f.get("eventInfo")} for i, f in enumerate(frames)
                      if f.get("triggerEvent")]
                clips.append({"name": c.get("name"), "frames": len(frames), "unique": len(uniq),
                              "fps": round(fps, 3), "dur": round(len(frames) / fps, 4) if fps else None,
                              "wrap": c.get("wrapMode"), "loopStart": c.get("loopStart"),
                              "events": ev})
            res["clips"] = clips
        except Exception as exc:
            res["error"] = repr(exc)[:300]
        self.cache_lib[key] = res
        return res

    # -- PlayMaker
    def decodificar_fsm(self, obj, raw_obj=None, nodo=None):
        v = self.Reader((raw_obj or obj).get_raw_data()).read(nodo or self.nodo_fsm)
        fsm = v["fsm"]
        tpl = v.get("fsmTemplate") or {}
        plantilla = None
        if tpl.get("m_PathID") and not fsm.get("states"):
            try:
                from UnityPy.classes import PPtr
                pp = PPtr(m_FileID=tpl["m_FileID"], m_PathID=tpl["m_PathID"])
                pp.assetsfile = obj.assets_file
                to = pp.deref()
                tv = self.Reader(to.get_raw_data()).read(self.nodo_tpl)
                fsm = tv["fsm"]
                plantilla = tv.get("m_Name")
            except Exception as exc:
                plantilla = f"error:{exc!r}"[:200]
        variables = {}
        for kind, lst in (fsm.get("variables") or {}).items():
            if isinstance(lst, list):
                for var in lst:
                    if isinstance(var, dict) and "name" in var:
                        val = var.get("value")
                        if isinstance(val, dict) and "m_PathID" in val:
                            val = self.nombre_ptr(obj, val)
                        variables[var["name"]] = val
        states = []
        for st in fsm.get("states", []):
            ad = st.get("actionData") or {}
            states.append({
                "name": st.get("name"),
                "tr": [[t["fsmEvent"]["name"], t["toState"]] for t in st.get("transitions", [])],
                "actions": self.acciones(obj, ad, variables, fsm.get("dataVersion", 2)),
            })
        res = {
            "name": fsm.get("name"), "start": fsm.get("startState"),
            "states": states,
            "global": [[t["fsmEvent"]["name"], t["toState"]] for t in fsm.get("globalTransitions", [])],
            "events": [e["name"] for e in fsm.get("events", [])],
            "vars": {k: (round(x, 4) if isinstance(x, float) else x) for k, x in variables.items()
                     if not isinstance(x, (list, dict))},
        }
        if plantilla:
            res["template"] = plantilla
        return res

    def acciones(self, obj, ad, variables, dv=2):
        names = ad.get("actionNames") or []
        starts = ad.get("actionStartIndex") or []
        enabled = ad.get("actionEnabled") or []
        ptype = ad.get("paramDataType") or []
        pname = ad.get("paramName") or []
        ppos = ad.get("paramDataPos") or []
        psize = ad.get("paramByteDataSize") or []
        bd = bytes(ad.get("byteData") or [])
        sp = ad.get("stringParams") or []
        out = []
        for i, full in enumerate(names):
            a0 = starts[i] if i < len(starts) else 0
            a1 = starts[i + 1] if i + 1 < len(starts) else len(ptype)
            params = {}
            for j in range(a0, min(a1, len(ptype))):
                try:
                    val = self.valor(obj, ad, ptype[j], ppos[j], psize[j] if j < len(psize) else 0,
                                     bd, sp, variables, dv)
                except Exception as exc:
                    val = f"<err {exc!r}>"[:80]
                nm = pname[j] if j < len(pname) else f"p{j}"
                if nm in params:  # elementos de array
                    if not isinstance(params[nm], list) or not params.get("_arr_" + nm):
                        params[nm] = [params[nm]]
                        params["_arr_" + nm] = True
                    params[nm].append(val)
                else:
                    params[nm] = val
            params = {k: v for k, v in params.items() if not k.startswith("_arr_")}
            a = {"t": full.replace(PREFIJO, "").split(",")[0], "p": params}
            if i < len(enabled) and not enabled[i]:
                a["off"] = True
            out.append(a)
        return out

    def valor(self, obj, ad, t, pos, size, bd, sp, variables, dv=2):
        tn = PT[t] if t < len(PT) else str(t)

        def bytes_fsm(fmt, n, extra):
            # PlayMaker dataVersion 1: valor + useVariable + nombre de variable en byteData
            nombre = bd[pos + extra:pos + size].decode("utf-8", "replace") if size > extra else ""
            if nombre:
                return {"var": nombre, "v": variables.get(nombre)}
            vals = struct.unpack_from("<" + fmt * n, bd, pos)
            vals = [round(x, 4) if isinstance(x, float) else x for x in vals]
            return vals[0] if n == 1 else vals
        if dv <= 1 or (tn in ("FsmFloat", "FsmInt", "FsmBool", "FsmVector2", "FsmVector3")
                       and not ad.get({"FsmFloat": "fsmFloatParams", "FsmInt": "fsmIntParams",
                                       "FsmBool": "fsmBoolParams", "FsmVector2": "fsmVector2Params",
                                       "FsmVector3": "fsmVector3Params"}[tn])
                       and size > 0):
            if tn == "FsmFloat":
                return bytes_fsm("f", 1, 5)
            if tn == "FsmInt":
                return bytes_fsm("i", 1, 5)
            if tn == "FsmBool":
                v = bytes_fsm("?", 1, 2)
                return v
            if tn == "FsmVector2":
                return bytes_fsm("f", 2, 9)
            if tn == "FsmVector3":
                return bytes_fsm("f", 3, 13)

        def fsmv(lst_name, simple=True):
            lst = ad.get(lst_name) or []
            if pos >= len(lst):
                return None
            x = lst[pos]
            if isinstance(x, dict) and x.get("useVariable") and x.get("name"):
                return {"var": x["name"], "v": variables.get(x["name"])}
            if isinstance(x, dict) and "value" in x:
                val = x["value"]
                if isinstance(val, float):
                    return round(val, 4)
                if isinstance(val, dict) and "m_PathID" in val:
                    return self.nombre_ptr(obj, val)
                return val
            return x
        if tn == "Integer" or tn == "Enum" or tn == "LayerMask":
            return struct.unpack_from("<i", bd, pos)[0] if pos + 4 <= len(bd) else None
        if tn == "Boolean":
            return bool(bd[pos]) if pos < len(bd) else None
        if tn == "Float":
            return round(struct.unpack_from("<f", bd, pos)[0], 4) if pos + 4 <= len(bd) else None
        if tn in ("String", "FsmEvent"):
            if dv > 1 and sp and pos < len(sp):
                return sp[pos]
            return bd[pos:pos + size].decode("utf-8", "replace")
        if tn in ("Vector2", "Vector3"):
            n = 2 if tn == "Vector2" else 3
            return [round(x, 3) for x in struct.unpack_from("<" + "f" * n, bd, pos)]
        if tn == "FsmFloat":
            return fsmv("fsmFloatParams")
        if tn == "FsmInt":
            return fsmv("fsmIntParams")
        if tn == "FsmBool":
            v = fsmv("fsmBoolParams")
            return bool(v) if isinstance(v, int) else v
        if tn == "FsmString":
            return fsmv("fsmStringParams")
        if tn == "FsmVector2":
            v = fsmv("fsmVector2Params")
            return [round(v["x"], 3), round(v["y"], 3)] if isinstance(v, dict) and "x" in v else v
        if tn == "FsmVector3":
            v = fsmv("fsmVector3Params")
            return [round(v["x"], 3), round(v["y"], 3), round(v["z"], 3)] if isinstance(v, dict) and "x" in v else v
        if tn == "FsmColor":
            return None
        if tn == "FsmGameObject":
            return fsmv("fsmGameObjectParams")
        if tn == "FsmObject" or tn == "FsmMaterial" or tn == "FsmTexture":
            return fsmv("fsmObjectParams")
        if tn == "FsmOwnerDefault":
            lst = ad.get("fsmOwnerDefaultParams") or []
            if pos < len(lst):
                x = lst[pos]
                if x.get("ownerOption") == 0:
                    return "OWNER"
                g = x.get("gameObject", {})
                if g.get("useVariable") and g.get("name"):
                    return {"var": g["name"]}
                return self.nombre_ptr(obj, g.get("value"))
            return None
        if tn == "ObjectReference" or tn == "GameObject":
            lst = ad.get("unityObjectParams") or []
            return self.nombre_ptr(obj, lst[pos]) if pos < len(lst) else None
        if tn == "FsmEnum":
            lst = ad.get("fsmEnumParams") or []
            if pos < len(lst):
                x = lst[pos]
                return {"enum": x.get("enumName", "").split(".")[-1], "i": x.get("intValue")}
            return None
        if tn == "FsmVar":
            lst = ad.get("fsmVarParams") or []
            if pos < len(lst):
                x = lst[pos]
                return {"var": x.get("variableName")} if x.get("variableName") else x.get("floatValue")
            return None
        if tn == "Array":
            sizes = ad.get("arrayParamSizes") or []
            return {"array": sizes[pos] if pos < len(sizes) else None}
        if tn == "FsmArray":
            return "FsmArray"
        if tn == "FsmEventTarget":
            lst = ad.get("fsmEventTargetParams") or []
            if pos < len(lst):
                x = lst[pos]
                return {"target": x.get("target"), "fsm": (x.get("fsmName") or {}).get("value")}
            return None
        if tn == "FsmAnimationCurve":
            return "curve"
        return tn

    # -- escena
    def procesar(self, filename):
        t0 = time.time()
        env = self.UnityPy.load(str(DATA / filename))
        env.typetree_generator = self.gen
        af_name = None
        objetos = list(env.objects)
        if objetos:
            af_name = objetos[0].assets_file.name
        locales = [o for o in objetos if o.assets_file.name == af_name]
        mb_por_go = {}
        clases = {}
        for o in locales:
            if o.type.name != "MonoBehaviour":
                continue
            raw = o.get_raw_data()
            if len(raw) < 28:
                continue
            go_pid = struct.unpack_from("<q", raw, 4)[0]
            cls, asm = self.clase_mb(o)
            if cls is None:
                continue
            clases[cls] = clases.get(cls, 0) + 1
            mb_por_go.setdefault(go_pid, []).append((cls, asm, o))
        por_id = {o.path_id: o for o in locales}
        raices = [gid for gid, lst in mb_por_go.items() if any(c == "HealthManager" for c, _, _ in lst)]
        instancias = []
        firmas = {}
        for gid in raices:
            try:
                instancias.append(self.instancia(por_id, mb_por_go, gid, firmas))
            except Exception as exc:
                instancias.append({"go_path_id": gid, "error": repr(exc)[:400],
                                   "tb": traceback.format_exc()[-800:]})
        res = {"file": filename, "objects": len(locales), "seconds": round(time.time() - t0, 2),
               "hm_count": len(raices), "instances": instancias, "fsm_detail": firmas}
        del env, objetos, locales, por_id, mb_por_go
        gc.collect()
        return res

    def ruta(self, por_id, go):
        partes = [go.m_Name]
        try:
            tr = go.m_Component[0].component.deref_parse_as_object()
            n = 0
            while tr.m_Father and tr.m_Father.m_PathID and n < 30:
                tr = tr.m_Father.deref_parse_as_object()
                partes.append(tr.m_GameObject.deref_parse_as_object().m_Name)
                n += 1
        except Exception:
            pass
        return "/".join(reversed(partes))

    def hijos(self, go, prof=0, maxn=300, acc=None):
        acc = [] if acc is None else acc
        if prof > 4 or len(acc) > maxn:
            return acc
        try:
            tr = go.m_Component[0].component.deref_parse_as_object()
            for ch in tr.m_Children:
                cgo = ch.deref_parse_as_object().m_GameObject.deref()
                acc.append((prof + 1, cgo))
                self.hijos(cgo.parse_as_object(), prof + 1, maxn, acc)
        except Exception:
            pass
        return acc

    def instancia(self, por_id, mb_por_go, gid, firmas):
        go_obj = por_id[gid]
        go = go_obj.parse_as_object()
        inst = {"go_path_id": gid, "name": go.m_Name, "active": bool(go.m_IsActive),
                "path": self.ruta(por_id, go)}
        comps = []
        for c in go.m_Component:
            try:
                co = c.component.deref()
                comps.append(co.type.name if co.type.name != "MonoBehaviour" else None)
            except Exception:
                comps.append("?")
        mbs = mb_por_go.get(gid, [])
        inst["components"] = [x for x in comps if x] + [c for c, _, _ in mbs]
        fsms = []
        for cls, asm, o in mbs:
            try:
                if cls == "HealthManager":
                    d = self.leer_mb(o, cls, asm)
                    inst["hp"] = d.get("hp")
                    inst["hm"] = {k: v for k, v in d.items()
                                  if not isinstance(v, (dict, list)) and k not in ("m_Name", "m_Enabled")}
                elif cls == "EnemyDeathEffects" or cls.startswith("EnemyDeathEffects"):
                    d = self.leer_mb(o, cls, asm)
                    inst["journal"] = d.get("playerDataName")
                    inst["deathType"] = d.get("enemyDeathType")
                elif cls in ("Walker", "Climber", "DamageHero", "Recoil", "Crawler", "BigBouncer",
                             "ZombieSwipe", "FlingObjectsFromGlobalPool"):
                    d = self.leer_mb(o, cls, asm)
                    inst.setdefault("mb", {})[cls] = {k: (round(v, 4) if isinstance(v, float) else v)
                                                       for k, v in d.items()
                                                       if not isinstance(v, (dict, list))
                                                       and k not in ("m_Name", "m_Enabled")}
                elif cls == "tk2dSpriteAnimator":
                    d = self.leer_mb(o, cls, asm)
                    lib = self.biblioteca(o, d.get("library"))
                    if lib:
                        inst["anim_lib"] = f"{lib['file']}#{lib['path_id']}"
                        firmas.setdefault("_libs", {})[inst["anim_lib"]] = lib
                elif cls == "PlayMakerFSM":
                    f = self.decodificar_fsm(o)
                    sig = hashlib.sha1(json.dumps(f, sort_keys=True, default=str).encode()).hexdigest()[:12]
                    firmas[sig] = f
                    fsms.append({"name": f["name"], "sig": sig, "n_states": len(f["states"])})
            except Exception as exc:
                inst.setdefault("errors", []).append(f"{cls}: {exc!r}"[:300])
        inst["fsms"] = fsms
        # hijos: hitboxes con DamageHero, FSM hijas, escudos
        hijos = []
        for prof, cgo in self.hijos(go):
            if cgo.assets_file.name != go_obj.assets_file.name:
                continue
            clist = [c for c, _, _ in mb_por_go.get(cgo.path_id, [])]
            if not clist:
                continue
            h = {"name": cgo.peek_name(), "depth": prof, "mb": clist}
            for cls, asm, o in mb_por_go.get(cgo.path_id, []):
                try:
                    if cls == "DamageHero":
                        h["damage"] = self.leer_mb(o, cls, asm).get("damageDealt")
                    elif cls == "PlayMakerFSM":
                        f = self.decodificar_fsm(o)
                        sig = hashlib.sha1(json.dumps(f, sort_keys=True, default=str).encode()).hexdigest()[:12]
                        firmas[sig] = f
                        h.setdefault("fsms", []).append({"name": f["name"], "sig": sig,
                                                         "n_states": len(f["states"])})
                    elif cls == "tk2dSpriteAnimator":
                        d = self.leer_mb(o, cls, asm)
                        lib = self.biblioteca(o, d.get("library"))
                        if lib:
                            h["anim_lib"] = f"{lib['file']}#{lib['path_id']}"
                            firmas.setdefault("_libs", {})[h["anim_lib"]] = lib
                except Exception as exc:
                    h.setdefault("errors", []).append(f"{cls}: {exc!r}"[:200])
            hijos.append(h)
        inst["children"] = hijos
        return inst


def worker(files):
    SALIDA.mkdir(exist_ok=True)
    c = Censo()
    for f in files:
        if nombre_salida(f).exists():
            continue
        try:
            res = c.procesar(f)
        except Exception as exc:
            res = {"file": f, "error": repr(exc)[:500], "tb": traceback.format_exc()[-1500:]}
        tmp = nombre_salida(f).with_suffix(".tmp")
        tmp.write_text(json.dumps(res, default=str, separators=(",", ":")), encoding="utf-8")
        tmp.replace(nombre_salida(f))
        print("OK", f, res.get("hm_count"), res.get("seconds"), flush=True)
        c.cache_lib.clear()
        c.cache_nombre.clear()
        gc.collect()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", nargs="*")
    ap.add_argument("--lote", type=int, default=15)
    ap.add_argument("--timeout", type=int, default=1800)
    a = ap.parse_args()
    if a.worker:
        worker(a.worker)
    else:
        driver(a.lote, a.timeout)
