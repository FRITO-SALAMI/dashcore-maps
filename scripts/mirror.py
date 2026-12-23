#!/usr/bin/env python3
"""Copia los paquetes de mapas a los Releases de este repositorio y arma su catálogo.

  mirror.py refresh          descarga y verifica el catálogo de origen
  mirror.py copy DO MX ...   copia los países indicados (o LATAM / ALL)
  mirror.py catalog          genera countries2.json y countries2/*.json
  mirror.py check            comprueba que el catálogo es coherente

`copy` usa la herramienta `gh` y necesita GH_TOKEN y GITHUB_REPOSITORY (los da GitHub Actions).
Un país apunta a este repositorio solo cuando todos sus archivos ya están copiados y verificados.
"""
import hashlib, json, os, pathlib, subprocess, sys, tempfile, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = "https://raw.githubusercontent.com/IrvingGuerra/litedash-maps/main/"
REPO = os.environ.get("GITHUB_REPOSITORY", "FRITO-SALAMI/dashcore-maps")
BASE = f"https://github.com/{REPO}/releases/download/"
LATAM = "AR BO BR CL CO CR CU DO EC GT HN HT MX NI PA PE PR PY SV UY VE".split()


def sha(data): return hashlib.sha256(data).hexdigest()
def load(path): return json.loads((ROOT / path).read_text(encoding="utf-8"))
def dump(value): return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def get(url, tries=4):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=90) as answer: return answer.read()
        except OSError:
            if attempt == tries - 1: raise
            time.sleep(5 * (attempt + 1))


def files_of(country):
    for region in country["regions"]:
        yield from (f for f in region["files"].values() if f)


def pin(country):
    """Identifica el contenido exacto que se copió de un país."""
    return sha("".join(sorted(f["name"] + f["sha256"] for f in files_of(country))).encode())


def refresh():
    raw = get(SOURCE + "countries2.json")
    fresh = {}
    for row in json.loads(raw)["countries"]:
        data = get(SOURCE + row["file"])
        if sha(data) != row["sha256"]: sys.exit(f"{row['code']}: la suma SHA-256 no coincide")
        fresh[row["file"]] = data
    (ROOT / "upstream/countries2").mkdir(parents=True, exist_ok=True)
    for name, data in fresh.items(): (ROOT / "upstream" / name).write_bytes(data)
    (ROOT / "upstream/countries2.json").write_bytes(raw)


def gh(*args): return subprocess.run(["gh", *args, "--repo", REPO], check=True, capture_output=True, text=True).stdout


def assets(tag):
    try: return {a["name"]: a["size"] for a in json.loads(gh("release", "view", tag, "--json", "assets"))["assets"]}
    except subprocess.CalledProcessError:
        gh("release", "create", tag, "--title", tag, "--notes",
           "Paquetes de mapas. Datos © OpenStreetMap contributors (ODbL 1.0); esquema de teselas © OpenMapTiles.")
        return {}


def copy(codes):
    done = load("mirrored.json")
    index = load("upstream/countries2.json")["countries"]
    wanted = {c["code"] for c in index} if "ALL" in codes else set(codes)
    if "LATAM" in codes: wanted |= set(LATAM)
    for row in index:
        if row["code"] not in wanted: continue
        country = load("upstream/" + row["file"])
        if done.get(row["code"]) == pin(country):
            print(row["code"], "ya está copiado"); continue
        present = {}
        for item in files_of(country):
            tag, name = item["name"].split("/", 1)
            if tag not in present: present[tag] = assets(tag)
            if present[tag].get(name) == item["size"]: continue
            data = get(country["base"] + item["name"])
            if len(data) != item["size"] or sha(data) != item["sha256"]: sys.exit(f"{name}: archivo dañado")
            with tempfile.TemporaryDirectory() as folder:
                path = pathlib.Path(folder) / name
                path.write_bytes(data)
                gh("release", "upload", tag, str(path), "--clobber")
            print(row["code"], name, flush=True)
        done[row["code"]] = pin(country)
        (ROOT / "mirrored.json").write_bytes(dump(done))


def catalog():
    done = load("mirrored.json")
    index = load("upstream/countries2.json")
    (ROOT / "countries2").mkdir(exist_ok=True)
    for row in index["countries"]:
        raw = (ROOT / "upstream" / row["file"]).read_bytes()
        country = json.loads(raw)
        if done.get(row["code"]) == pin(country):
            country["base"] = BASE
            raw = dump(country)
        (ROOT / row["file"]).write_bytes(raw)
        row["sha256"], row["size"] = sha(raw), len(raw)
    (ROOT / "countries2.json").write_bytes(dump(index))


def check():
    index = load("countries2.json")
    own = 0
    for row in index["countries"]:
        raw = (ROOT / row["file"]).read_bytes()
        assert sha(raw) == row["sha256"] and len(raw) == row["size"], row["code"]
        country = json.loads(raw)
        assert set(row["regions"]) == {r["id"] for r in country["regions"]}, row["code"]
        assert all(len(f["sha256"]) == 64 and f["size"] > 0 for f in files_of(country)), row["code"]
        own += country["base"] == BASE
    print(f"Catálogo correcto: {len(index['countries'])} países, {own} servidos desde {REPO}")


if __name__ == "__main__":
    task, *rest = sys.argv[1:] or ["check"]
    if task in ("copy", "catalog") and not (ROOT / "upstream/countries2.json").exists(): refresh()
    if not (ROOT / "mirrored.json").exists(): (ROOT / "mirrored.json").write_text("{}\n")
    {"refresh": refresh, "copy": lambda: copy([c.upper() for c in rest]), "catalog": catalog, "check": check}[task]()
