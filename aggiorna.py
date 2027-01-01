"""Aggiunge le notizie di nuove.json all'archivio (bozza.json) e, solo se è tutto a posto, riscrive notizie.json.

Uso:  python aggiorna.py --elenco             mostra le notizie presenti e quante ne mancano per categoria
      python aggiorna.py --aggiungi           applica nuove.json
      python aggiorna.py --aggiungi --prova   controlla soltanto
      python aggiorna.py [--prova]            ricontrolla l'archivio così com'è
In sito.js la pagina iniziale mostra le prime 14 notizie della lista: sono il primo piano.
Se c'è un errore bozza.json e notizie.json restano com'erano. Le versioni precedenti sono nella storia di git.
"""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

QUI = Path(__file__).resolve().parent
CATEGORIE = ["Albania", "Kosovo", "Mondo", "Economia", "Salute",
             "Tecnologia", "Scienza", "Sport", "Cultura"]
OBBLIGATORI = ["categoria", "data", "titolo", "testo", "titoloSq", "testoSq", "fonte", "link"]
MIN_NOTIZIE = 8
PER_CATEGORIA, MAX_CATEGORIA = 8, 12  # obiettivo e massimo per ogni categoria
PRIMO_PIANO = 14
MIN_PAROLE, MAX_PAROLE = 60, 150
MAX_GIORNI = 30

def foto_disponibili():
    testo = (QUI / "foto.js").read_text(encoding="utf-8-sig")
    catalogo = json.loads(re.search(r"const FOTO = (\{.*\});", testo, re.S).group(1))
    return set(catalogo)  # le immagini stanno sul sito, qui c'è solo l'elenco


def controlla(notizie, oggi, foto, parziale=False):
    if not isinstance(notizie, list):
        return ["bozza.json deve contenere una lista di notizie"]
    errori = []
    if not parziale and len(notizie) < MIN_NOTIZIE:
        errori.append(f"le notizie sono {len(notizie)}, devono essere almeno {MIN_NOTIZIE}")
    titoli, link = set(), set()
    for i, n in enumerate(notizie, 1):
        if not isinstance(n, dict):
            errori.append(f"notizia {i}: formato sbagliato")
            continue
        mancanti = [c for c in OBBLIGATORI if not isinstance(n.get(c), str) or not n[c].strip()]
        if mancanti:
            errori.append(f"notizia {i}: mancano {', '.join(mancanti)}")
            continue
        extra = set(n) - set(OBBLIGATORI) - {"linguaFonte", "foto"}
        if extra:
            errori.append(f"notizia {i}: campi non previsti {sorted(extra)}")
        if n["categoria"] not in CATEGORIE:
            errori.append(f"notizia {i}: categoria sconosciuta {n['categoria']!r}")
        if n.get("linguaFonte") not in (None, "it", "en"):
            errori.append(f"notizia {i}: linguaFonte può essere solo it o en")
        if "foto" in n and n["foto"] not in foto:
            errori.append(f"notizia {i}: foto sconosciuta {n['foto']!r}, usa un nome di foto.js o togli il campo")
        try:
            giorno = date.fromisoformat(n["data"])
            if giorno > oggi:
                errori.append(f"notizia {i}: data nel futuro {n['data']}")
            elif oggi - giorno > timedelta(days=MAX_GIORNI):
                errori.append(f"notizia {i}: più vecchia di {MAX_GIORNI} giorni")
        except ValueError:
            errori.append(f"notizia {i}: data non valida {n['data']!r}")
        for campo in ("testo", "testoSq"):
            parole = len(n[campo].split())
            if not MIN_PAROLE <= parole <= MAX_PAROLE:
                errori.append(f"notizia {i}: {campo} ha {parole} parole, devono essere da {MIN_PAROLE} a {MAX_PAROLE}")
        url = urlparse(n["link"])
        if url.scheme not in ("http", "https") or not url.netloc:
            errori.append(f"notizia {i}: link non valido")
        elif url.path in ("", "/"):
            errori.append(f"notizia {i}: il link porta alla home, non all'articolo")
        chiave = n["titolo"].strip().lower()
        if chiave in titoli:
            errori.append(f"notizia {i}: titolo ripetuto")
        titoli.add(chiave)
        if n["link"] in link:
            errori.append(f"notizia {i}: link ripetuto")
        link.add(n["link"])
    presenti = {n.get("categoria") for n in notizie if isinstance(n, dict)}
    for c in ("Albania", "Kosovo"):
        if not parziale and c not in presenti:
            errori.append(f"manca almeno una notizia per {c}")
    return errori


def conta(notizie):
    return {c: sum(n["categoria"] == c for n in notizie) for c in CATEGORIE}


def stampa_mancanti(notizie):
    mancanti = {c: PER_CATEGORIA - q for c, q in conta(notizie).items() if q < PER_CATEGORIA}
    print("MANCANO per arrivare a 8: " + (", ".join(f"{c} {q}" for c, q in mancanti.items()) or "nessuna"))


def aggiungi(archivio, oggi):
    """Restituisce (lista nuova, errori) applicando nuove.json all'archivio."""
    dati = json.loads((QUI / "nuove.json").read_text(encoding="utf-8-sig"))
    if not isinstance(dati, dict) or set(dati) - {"notizie", "togli", "primo_piano"}:
        return archivio, ["nuove.json deve avere solo notizie, togli e primo_piano"]
    nuove, togli, primo = (dati.get(k, []) for k in ("notizie", "togli", "primo_piano"))
    if not all(isinstance(x, list) for x in (nuove, togli, primo)) or not all(isinstance(n, dict) for n in nuove):
        return archivio, ["notizie, togli e primo_piano devono essere liste"]
    errori = controlla(nuove, oggi, foto_disponibili(), parziale=True)
    if errori:
        return archivio, errori
    presenti = {n["link"] for n in archivio}
    errori = [f"togli: link non presente {x}" for x in togli if x not in presenti]
    nuovi_link = {n["link"] for n in nuove}
    limite = (oggi - timedelta(days=MAX_GIORNI)).isoformat()
    lista = nuove + [n for n in archivio if n["link"] not in nuovi_link and n["link"] not in togli
                     and n["data"] >= limite]
    per_link = {n["link"]: n for n in lista}
    errori += [f"primo_piano: link non presente {x}" for x in primo if x not in per_link]
    if len(set(primo)) != len(primo) or len(primo) > PRIMO_PIANO:
        errori.append(f"primo_piano: al massimo {PRIMO_PIANO} link, senza ripetizioni")
    if not primo:
        errori.append("primo_piano è vuoto")
    if errori:
        return archivio, errori
    in_primo = [per_link[x] for x in primo]
    resto = sorted((n for n in lista if n["link"] not in primo), key=lambda n: n["data"], reverse=True)
    # Oltre il massimo per categoria escono le più vecchie, mai quelle in primo piano.
    quante, tenute = conta(in_primo), []
    for n in resto:
        if quante[n["categoria"]] < MAX_CATEGORIA:
            quante[n["categoria"]] += 1
            tenute.append(n)
    return in_primo + tenute, []


def scrivi(percorso, contenuto):
    nuovo = percorso.with_name(percorso.name + ".nuovo")
    nuovo.write_text(contenuto, encoding="utf-8", newline="\n")
    os.replace(nuovo, percorso)


def main():
    adesso = datetime.now(ZoneInfo("Europe/Tirane"))  # il cloud usa un altro fuso
    oggi = adesso.date()
    try:
        notizie = json.loads((QUI / "bozza.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        print(f"ERRORE: bozza.json non leggibile: {e}")
        return 1
    if "--elenco" in sys.argv[1:]:
        for i, n in enumerate(notizie, 1):
            print(" | ".join([str(i), n["categoria"], n["data"], n["titolo"], n["fonte"], n.get("foto", "-"), n["link"]]))
        print("Per categoria: " + ", ".join(f"{c} {q}" for c, q in conta(notizie).items()))
        stampa_mancanti(notizie)
        return 0
    errori = []
    if "--aggiungi" in sys.argv[1:]:
        try:
            notizie, errori = aggiungi(notizie, oggi)
        except (OSError, ValueError) as e:
            errori = [f"nuove.json non leggibile: {e}"]
    errori = errori or controlla(notizie, oggi, foto_disponibili())
    if errori:
        print("ERRORE: notizie.json non è stato modificato.")
        print("\n".join("- " + e for e in errori))
        return 1
    if "--prova" in sys.argv[1:]:
        print(f"OK: {len(notizie)} notizie valide (prova, nulla di modificato).")
        return 0
    contenuto = {"aggiornato": oggi.isoformat(), "ora": f"{adesso:%H:%M}", "notizie": notizie}
    scrivi(QUI / "bozza.json", json.dumps(notizie, ensure_ascii=False, indent=2) + "\n")
    scrivi(QUI / "notizie.json", json.dumps(contenuto, ensure_ascii=False, indent=2) + "\n")
    print(f"OK: notizie.json aggiornato con {len(notizie)} notizie.")
    stampa_mancanti(notizie)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
