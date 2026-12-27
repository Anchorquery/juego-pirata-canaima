"""Constantes de HeroController del Knight (path 20549) leidas sin la comprobacion de longitud final."""
import json, inspect
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
BASE = Path(__file__).resolve().parent.parent
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
env = UnityPy.load(str(BASE / "juego/Hollow Knight_Data/resources.assets")); env.typetree_generator = gen
obj = next(o for o in env.objects if o.path_id == 20549)
print(inspect.signature(obj.parse_as_dict))
d = obj.parse_as_dict(check_read=False)
campos = {k: v for k, v in d.items() if k.isupper() or k[:1].isupper() and "_" in k}
(BASE / "analisis/heroe-constantes.json").write_text(json.dumps(campos, indent=2, default=str), encoding="utf-8")
print(json.dumps(campos, indent=1, default=str))
