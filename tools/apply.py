#!/usr/bin/env python3
"""Aplica a data.json las mismas operaciones que se mandan a db_write del artefacto.

Uso: python3 tools/apply.py ops1.json [ops2.json ...]
Cada archivo es una lista de ops: {"op": "set|merge|update|delete", "path": "news/<id>", "data": {...}}
(ifVersion se ignora). Tambien enlaza las fotos: img/<newsid>.jpg (noticias), img/crest-<slug>.png (escudos),
img/ev-<eventid>-h.jpg / -a.jpg (deportistas), y pone imgSrc / himgSrc / aimgSrc.
Al final borra eventos de hace mas de 7 dias, noticias de mas de 14 y opinion de mas de 30.
"""
import json, os, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data.json")


def merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and v.get("__delete__") is True and len(v) == 1:
            dst.pop(k, None)
        elif isinstance(v, dict) and isinstance(dst.get(k), dict):
            merge(dst[k], v)
        elif isinstance(v, dict):
            dst[k] = {}
            merge(dst[k], v)
        else:
            dst[k] = v


def parse(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def main(files):
    try:
        with open(DATA, encoding="utf-8") as f:
            db = json.load(f)
    except FileNotFoundError:
        db = {}
    for c in ("events", "news", "meta", "crests"):
        db.setdefault(c, {})
    n = 0
    for fn in files:
        with open(fn, encoding="utf-8") as f:
            ops = json.load(f)
        if isinstance(ops, dict):
            ops = ops.get("ops", [ops])
        for op in ops:
            coll, _, doc = op["path"].strip("/").partition("/")
            if coll not in db or not doc:
                continue
            kind = op.get("op", "merge")
            if kind == "delete":
                db[coll].pop(doc, None)
            elif kind == "set":
                db[coll][doc] = {}
                merge(db[coll][doc], op.get("data") or {})
            else:
                merge(db[coll].setdefault(doc, {}), op.get("data") or {})
            n += 1
    now = datetime.now(timezone.utc)
    for k, e in list(db["events"].items()):
        t = parse(e.get("ko"))
        if t and t < now - timedelta(days=7):
            del db["events"][k]
            continue
        for side in ("h", "a"):
            f = "img/ev-%s-%s.jpg" % (k, side)
            if os.path.exists(os.path.join(ROOT, f)):
                e[side + "imgSrc"] = f
    for k, c in db["crests"].items():
        f = "img/crest-%s.png" % k
        if os.path.exists(os.path.join(ROOT, f)):
            c["imgSrc"] = f
    for k, x in list(db["news"].items()):
        t = parse(x.get("date"))
        days = 30 if x.get("kind") == "opinion" else 14
        if t and t < now - timedelta(days=days):
            del db["news"][k]
            continue
        if os.path.exists(os.path.join(ROOT, "img", k + ".jpg")):
            x["imgSrc"] = "img/" + k + ".jpg"
    keep = set(db["news"]) | {"ev-%s-%s" % (k, s) for k in db["events"] for s in "ha"}
    for fn in os.listdir(os.path.join(ROOT, "img")):
        if fn.endswith(".jpg") and fn[:-4] not in keep:
            os.remove(os.path.join(ROOT, "img", fn))
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{n} ops aplicadas; {len(db['events'])} eventos, {len(db['news'])} noticias")


if __name__ == "__main__":
    main(sys.argv[1:])
