#!/usr/bin/env python3
"""Aplica a data.json las mismas operaciones que se mandan a db_write del artefacto.

Uso: python3 tools/apply.py ops1.json [ops2.json ...]
Cada archivo es una lista de ops: {"op": "set|merge|update|delete", "path": "<coleccion>/<id>", "data": {...}}
(ifVersion se ignora). data.json = {"<coleccion>": {"<id>": {...}}}, igual que la base de datos.
Las imagenes van en _blob/<opaque_id> (misma ruta que en la app). Al final borra eventos de hace
mas de 7 dias, noticias de mas de 14 y opinion de mas de 30, y las imagenes que ya nadie usa.
"""
import json, os, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data.json")
BLOB = os.path.join(ROOT, "_blob")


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


def strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


def main(files):
    try:
        with open(DATA, encoding="utf-8") as f:
            db = json.load(f)
    except FileNotFoundError:
        db = {}
    n = 0
    for fn in files:
        with open(fn, encoding="utf-8") as f:
            ops = json.load(f)
        if isinstance(ops, dict):
            ops = ops.get("ops", [ops])
        for op in ops:
            coll, _, doc = op["path"].strip("/").partition("/")
            if not coll or not doc:
                continue
            c = db.setdefault(coll, {})
            kind = op.get("op", "merge")
            if kind == "delete":
                c.pop(doc, None)
            elif kind == "set":
                c[doc] = {}
                merge(c[doc], op.get("data") or {})
            else:
                merge(c.setdefault(doc, {}), op.get("data") or {})
            n += 1
    now = datetime.now(timezone.utc)
    for k, e in list(db.get("events", {}).items()):
        t = parse(e.get("ko"))
        if t and t < now - timedelta(days=7):
            del db["events"][k]
    for k, x in list(db.get("news", {}).items()):
        t = parse(x.get("date"))
        if t and t < now - timedelta(days=30 if x.get("kind") == "opinion" else 14):
            del db["news"][k]
    if os.path.isdir(BLOB):
        used = set(strings(db))
        for fn in os.listdir(BLOB):
            if fn not in used and not fn.startswith("."):
                os.remove(os.path.join(BLOB, fn))
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{n} ops aplicadas; " + ", ".join(f"{len(v)} {k}" for k, v in db.items()))


if __name__ == "__main__":
    main(sys.argv[1:])
