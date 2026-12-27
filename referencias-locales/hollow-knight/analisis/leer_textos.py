"""Descifra las hojas de idioma (AES-ECB, clave de StringEncrypt) y guarda Prices y nombres de amuletos.

Solo se conservan datos numéricos (Prices) y los nombres cortos de objetos; no se guardan descripciones.
"""
import base64, json, re, sys
from pathlib import Path
import UnityPy
BASE = Path(__file__).resolve().parent.parent
CLAVE = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"
try:
    from Crypto.Cipher import AES
    def descifrar(b):
        d = AES.new(CLAVE, AES.MODE_ECB).decrypt(base64.b64decode(b)); return d[:-d[-1]].decode("utf-8")
except ImportError:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    def descifrar(b):
        c = Cipher(algorithms.AES(CLAVE), modes.ECB()).decryptor()
        d = c.update(base64.b64decode(b)) + c.finalize(); return d[:-d[-1]].decode("utf-8")
env = UnityPy.load(str(BASE / "juego/Hollow Knight_Data/resources.assets"))
hojas = {}
for o in env.objects:
    if o.type.name == "TextAsset":
        d = o.read()
        if d.m_Name in ("EN_Prices", "ES_Prices", "EN_UI", "ES_UI"):
            s = d.m_Script
            s = s.encode("utf-8", "surrogateescape") if isinstance(s, str) else s
            hojas[d.m_Name] = descifrar(s)
def entradas(xml):
    return dict(re.findall(r'<entry name="([^"]+)">(.*?)</entry>', xml, re.S))
precios = entradas(hojas["EN_Prices"])
ui = entradas(hojas.get("ES_UI", hojas["EN_UI"]))
nombres = {k: v for k, v in ui.items() if re.match(r"(CHARM_NAME_\d+|INV_NAME_\w+|MAP_NAME_\w+)$", k)}
(BASE / "analisis/rol-textos.json").write_text(json.dumps({"precios": precios, "nombres": nombres},
                                               indent=1, ensure_ascii=False), encoding="utf-8")
print(len(precios), "precios;", len(nombres), "nombres")
print(list(precios.items())[:15])
print([nombres.get(f"CHARM_NAME_{i}") for i in range(1, 41)])
