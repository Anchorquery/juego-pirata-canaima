"""Inventario de las hojas de texto descifradas: entradas y palabras por hoja (ES y EN)."""
import json, re, sys
from pathlib import Path
B = Path(__file__).resolve().parent
T = B / "textos"
def entradas(p):
    return dict(re.findall(r'<entry name="([^"]+)">(.*?)</entry>', p.read_text(encoding="utf-8"), re.S))
def limpiar(s):
    s = re.sub(r"&lt;.*?&gt;|<.*?>", " ", s)
    return re.sub(r"\s+", " ", s).strip()
inv = {}
for p in sorted(T.glob("ES_*.xml")):
    hoja = p.stem[3:]
    es = entradas(p); en = entradas(T / f"EN_{hoja}.xml")
    pal_es = sum(len(limpiar(v).split()) for v in es.values())
    pal_en = sum(len(limpiar(v).split()) for v in en.values())
    inv[hoja] = {"entradas": len(es), "palabras_es": pal_es, "palabras_en": pal_en,
                 "claves_ejemplo": list(es)[:12]}
(B / "historia-inventario.json").write_text(json.dumps(inv, indent=1, ensure_ascii=False), encoding="utf-8")
for h, v in sorted(inv.items(), key=lambda x: -x[1]["palabras_en"]):
    print(f"{h:18s} {v['entradas']:5d} {v['palabras_en']:7d} {v['palabras_es']:7d}  {', '.join(v['claves_ejemplo'][:6])}")
