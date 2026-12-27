"""Cómo cuenta Hollow Knight su historia: canales, personajes, tamaño de los fragmentos y temas.

Se cuentan palabras en inglés (texto original). No se guarda texto del juego en la salida.
"""
import json, re, statistics as st
from collections import Counter, defaultdict
from pathlib import Path
B = Path(__file__).resolve().parent
T = B / "textos"
def ent(h): return dict(re.findall(r'<entry name="([^"]+)">(.*?)</entry>', (T / f"EN_{h}.xml").read_text(encoding="utf-8"), re.S))
def limpiar(s):
    s = re.sub(r"&lt;.*?&gt;|<.*?>", " ", s); s = re.sub(r"&#\d+;|&amp;", "'", s); return re.sub(r"\s+", " ", s).strip()
def palabras(s): return len(limpiar(s).split())
NPC = ["Minor NPC", "Elderbug", "Nailmasters", "Dream Witch", "Relic Dealer", "Quirrel", "Cornifer", "Stag", "Sly",
       "Jiji", "Shaman", "Nailsmith", "Charm Slug", "Hornet", "Banker", "Iselda", "Hunter", "Zote", "Ghosts", "Dreamers"]
PACKS = ["CP2", "CP3"]  # contenido añadido (Compañía de Grimm, Dioses y Glorias)
filas = []  # (canal, hoja, clave, palabras, personaje)
def personaje_minor(k):
    p = k.split("_")[0]
    return {"LITTLE": "LITTLE FOOL", "MR": "MR MUSHROOM", "BIGCAT": "BIGCAT"}.get(p, p)
for h in NPC + PACKS:
    for k, v in ent(h).items():
        n = palabras(v)
        if n == 0 or limpiar(v).lower() in ("unused", "-"): continue
        es_sueno = "DREAM" in k
        canal = "Aguijón onírico (pensamientos)" if es_sueno else ("Diálogo (contenido añadido)" if h in PACKS else "Diálogo")
        quien = personaje_minor(k) if h in ("Minor NPC", "Ghosts", "Nailmasters", "Dreamers") else h
        filas.append((canal, h, k, n, quien))
for k, v in ent("Lore Tablets").items():
    t = limpiar(v); n = palabras(v)
    if n == 0 or t.lower() == "unused": continue
    if t.startswith("...") or "DREAM" in k or "CORPSE" in k:
        filas.append(("Aguijón onírico (pensamientos)", "Lore Tablets", k, n, "cadáveres y plantas"))
    elif k.startswith("JOURNAL_") or t.startswith(("A ", "The corpse", "Remains", "An imprint", "A corpse")):
        filas.append(("Inspección", "Lore Tablets", k, n, "-"))
    else:
        filas.append(("Tablillas y textos escritos", "Lore Tablets", k, n, "-"))
for k, v in ent("Enemy Dreams").items():
    if palabras(v): filas.append(("Aguijón onírico (pensamientos)", "Enemy Dreams", k, palabras(v), "enemigos"))
for k, v in ent("Journal").items():
    if palabras(v):
        canal = "Diario del cazador (notas)" if k.startswith("NOTE_") else ("Diario del cazador (descripción)" if k.startswith("DESC_") else "Diario del cazador (nombres)")
        filas.append((canal, "Journal", k, palabras(v), "Cazador"))
for k, v in ent("UI").items():
    if k.startswith(("CHARM_DESC", "INV_DESC", "CHARM_NAME", "INV_NAME")) and palabras(v):
        filas.append(("Objetos y amuletos", "UI", k, palabras(v), "-"))
canales = defaultdict(list)
for c, h, k, n, q in filas: canales[c].append(n)
total = sum(n for *_, n, _ in [(f[0], f[1], f[2], f[3], f[4]) for f in filas])
res_canales = {c: {"entradas": len(v), "palabras": sum(v), "porcentaje": round(100 * sum(v) / total, 1),
                   "mediana_palabras": st.median(v)} for c, v in sorted(canales.items(), key=lambda x: -sum(x[1]))}
quienes = Counter(); veces = Counter()
for c, h, k, n, q in filas:
    if c.startswith("Diálogo"): quienes[q] += n; veces[q] += 1
# Temas: raíces en inglés por familia
TEMAS = {"luz / resplandor": r"\b(light|lights|bright|brightness|radiance|radiant|blind\w*|glow\w*)\b",
         "vacío / abismo / sombra": r"\b(void|abyss|shade|shades|dark|darkness|hollow)\b",
         "sueño / dormir": r"\b(dream\w*|sleep\w*|slumber\w*|wak\w*)\b",
         "rey / reino / monarca": r"\b(king|kings|kingdom|monarch|queen|throne|crown|royal)\b",
         "plaga / infección / locura": r"\b(infect\w*|plague\w*|sick\w*|madness|blight|disease|fever)\b",
         "sello / atadura / contención": r"\b(seal\w*|bound|bind\w*|chain\w*|contain\w*)\b",
         "memoria / olvido": r"\b(remember\w*|forget\w*|forgot\w*|memor\w*)\b",
         "sacrificio / coste / deber": r"\b(sacrific\w*|cost|price|duty|serve\w*|servant\w*)\b",
         "eterno / cambio": r"\b(etern\w*|forever|endless|ages|change\w*|stasis|unchang\w*)\b",
         "mente": r"\b(mind|minds|mindless)\b",
         "muerte": r"\b(death|dead|die|dying|died|corpse\w*)\b",
         "hogar / regreso / soledad": r"\b(home|return\w*|alone|lonely|lost)\b"}
textos_canal = defaultdict(str)
fuentes = {"Diálogo": NPC, "Diálogo (contenido añadido)": PACKS}
todas = {}
for h in NPC + PACKS + ["Lore Tablets", "Enemy Dreams", "Journal", "UI"]:
    for k, v in ent(h).items(): todas[(h, k)] = limpiar(v).lower()
for c, h, k, n, q in filas: textos_canal[c] += " " + todas[(h, k)]
temas = {t: {c: len(re.findall(p, txt)) for c, txt in textos_canal.items()} for t, p in TEMAS.items()}
temas_total = {t: sum(v.values()) for t, v in temas.items()}
largo = sorted(((n, h, k) for c, h, k, n, q in filas if c.startswith("Diálogo")), reverse=True)[:10]
out = {"palabras_totales_narrativas": total, "canales": res_canales,
       "personajes_por_palabras": quienes.most_common(25), "personajes_por_entradas": veces.most_common(25),
       "temas_total": dict(sorted(temas_total.items(), key=lambda x: -x[1])), "temas_por_canal": temas,
       "dialogos_mas_largos": [{"palabras": n, "hoja": h, "clave": k} for n, h, k in largo],
       "pensamientos_mediana": st.median(canales["Aguijón onírico (pensamientos)"]),
       "fragmentos_hasta_30_palabras": round(100 * sum(1 for f in filas if f[3] <= 30) / len(filas), 1),
       "sueno_por_personaje": Counter(q for c, h, k, n, q in filas if c.startswith("Aguijón") and h not in ("Lore Tablets", "Enemy Dreams")).most_common(30)}
(B / "historia-analisis.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=1, ensure_ascii=False)[:7000])
