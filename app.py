import json, os, random, secrets, threading, time
from contextlib import contextmanager
from flask import Flask, jsonify, request, send_from_directory
from questions import CATS, pick

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
MAX_PLAYERS, TTL = 8, 12 * 3600
REDIS_URL = os.environ.get("REDIS_URL") or os.environ.get("KV_URL")

class MemoryStore:
    """Local / Render : salons gardés en mémoire."""
    def __init__(self):
        self.d, self.l = {}, threading.RLock()
    def get(self, code): return self.d.get(code)
    def exists(self, code): return code in self.d
    def put(self, room):
        now = time.time(); room["touched"] = now; self.d[room["code"]] = room
        for c in [c for c, r in self.d.items() if now - r["touched"] > TTL]: del self.d[c]
    @contextmanager
    def lock(self, code):
        with self.l: yield

class RedisStore:
    """Vercel : salons gardés dans Redis (Upstash)."""
    def __init__(self, url):
        import redis
        self.r = redis.from_url(url, decode_responses=True)
    def get(self, code):
        v = self.r.get("aff:room:" + code)
        return json.loads(v) if v else None
    def exists(self, code): return bool(self.r.exists("aff:room:" + code))
    def put(self, room): self.r.set("aff:room:" + room["code"], json.dumps(room), ex=TTL)
    @contextmanager
    def lock(self, code):
        with self.r.lock("aff:lock:" + code, timeout=10, blocking_timeout=10): yield

store = RedisStore(REDIS_URL) if REDIS_URL else MemoryStore()

def err(msg, code=400):
    return jsonify(error=msg), code

def new_code():
    while True:
        c = "".join(random.choices("ABCDEFGHJKMNPQRSTUVWXYZ23456789", k=5))
        if not store.exists(c):
            return c

def add_player(room, name):
    name = (name or "").strip()[:20]
    if not name:
        return None, "Entre ton prénom."
    if len(room["players"]) >= MAX_PLAYERS:
        return None, "Le salon est plein."
    if any(p["name"].lower() == name.lower() for p in room["players"].values()):
        return None, "Ce prénom est déjà pris dans ce salon."
    tok = secrets.token_urlsafe(16)
    room["players"][tok] = {"name": name, "answers": {}}
    return tok, None

def finished(room, p):
    return room["questions"] and all(q["id"] in p["answers"] for q in room["questions"])

def refresh(room):
    if room["status"] == "playing" and all(finished(room, p) for p in room["players"].values()):
        room["status"] = "results"

def sim(q, a, b):
    if q["kind"] == "pick":
        return 1.0 if a == b else 0.0
    return 1 - abs(a - b) / (len(q["options"]) - 1)

def compute(room):
    qs = room["questions"]
    ps = [p for p in room["players"].values() if finished(room, p)]
    pairs = []
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            A, B = ps[i], ps[j]
            tot, cats, same, diff = 0, {}, [], []
            for q in qs:
                a, b = A["answers"][q["id"]], B["answers"][q["id"]]
                s = sim(q, a, b)
                tot += s
                c = cats.setdefault(CATS[q["cat"]], [0, 0])
                c[0] += s; c[1] += 1
                row = {"q": q["text"], "a": q["options"][a], "b": q["options"][b]}
                if s >= 0.99: same.append(row)
                elif s < 0.5: diff.append(row)
            pairs.append({"a": A["name"], "b": B["name"], "score": round(100 * tot / len(qs)),
                          "cats": [{"cat": k, "score": round(100 * v[0] / v[1])} for k, v in cats.items()],
                          "same": same, "diff": diff})
    pairs.sort(key=lambda x: -x["score"])
    group = round(sum(p["score"] for p in pairs) / len(pairs)) if pairs else 0
    missing = [p["name"] for p in room["players"].values() if not finished(room, p)]
    return {"pairs": pairs, "group": group, "missing": missing}

@app.get("/")
@app.get("/r/<code>")
def index(code=None):
    return send_from_directory(os.path.join(BASE, "static"), "index.html")

@app.post("/api/rooms")
def create():
    d = request.get_json(silent=True) or {}
    if d.get("mode") not in ("couple", "amis"):
        return err("Choisis un mode de jeu.")
    room = {"mode": d["mode"], "players": {}, "host": None, "status": "lobby", "questions": []}
    tok, e = add_player(room, d.get("name"))
    if e: return err(e)
    room["host"], room["code"] = tok, new_code()
    store.put(room)
    return jsonify(code=room["code"], token=tok)

@app.post("/api/rooms/<code>/join")
def join(code):
    code = code.upper()
    d = request.get_json(silent=True) or {}
    with store.lock(code):
        room = store.get(code)
        if not room: return err("Salon introuvable.", 404)
        if room["status"] != "lobby": return err("La partie a déjà commencé.")
        tok, e = add_player(room, d.get("name"))
        if e: return err(e)
        store.put(room)
    return jsonify(token=tok)

@app.get("/api/rooms/<code>")
def state(code):
    code, tok = code.upper(), request.args.get("token", "")
    room = store.get(code)
    if not room: return err("Salon introuvable ou expiré.", 404)
    if room["status"] == "playing" and all(finished(room, p) for p in room["players"].values()):
        with store.lock(code):
            room = store.get(code) or room
            refresh(room); store.put(room)
    me = room["players"].get(tok)
    out = {"code": room["code"], "mode": room["mode"], "status": room["status"], "joined": bool(me),
           "players": [{"name": p["name"], "count": len(p["answers"]), "done": bool(finished(room, p)),
                        "host": t == room["host"]} for t, p in room["players"].items()]}
    if me:
        out["me"] = {"name": me["name"], "host": tok == room["host"], "answered": me["answers"]}
        if room["status"] != "lobby":
            out["questions"] = [{"id": q["id"], "cat": CATS[q["cat"]], "text": q["text"],
                                 "options": q["options"]} for q in room["questions"]]
        if room["status"] == "results":
            out["results"] = compute(room)
    return jsonify(out)

def host_room(code, tok):
    room = store.get(code)
    if not room: return None, err("Salon introuvable.", 404)
    if tok != room["host"]: return None, err("Seul l'organisateur peut faire ça.", 403)
    return room, None

@app.post("/api/rooms/<code>/start")
def start(code):
    code = code.upper()
    d = request.get_json(silent=True) or {}
    with store.lock(code):
        room, e = host_room(code, d.get("token"))
        if e: return e
        if room["status"] != "lobby": return err("Déjà lancée.")
        if len(room["players"]) < 2: return err("Il faut au moins 2 joueurs.")
        room["questions"] = pick(room["mode"], random.Random())
        room["status"] = "playing"
        store.put(room)
    return jsonify(ok=True)

@app.post("/api/rooms/<code>/answer")
def answer(code):
    code = code.upper()
    d = request.get_json(silent=True) or {}
    with store.lock(code):
        room = store.get(code)
        me = room and room["players"].get(d.get("token"))
        if not me or room["status"] != "playing": return err("Réponse impossible.")
        q = next((x for x in room["questions"] if x["id"] == d.get("qid")), None)
        ch = d.get("choice")
        if not q or not isinstance(ch, int) or not 0 <= ch < len(q["options"]): return err("Réponse invalide.")
        me["answers"].setdefault(q["id"], ch)
        refresh(room); store.put(room)
    return jsonify(ok=True)

@app.post("/api/rooms/<code>/force")
def force(code):
    code = code.upper()
    d = request.get_json(silent=True) or {}
    with store.lock(code):
        room, e = host_room(code, d.get("token"))
        if e: return e
        if sum(1 for p in room["players"].values() if finished(room, p)) < 2:
            return err("Il faut au moins 2 joueurs ayant terminé.")
        room["status"] = "results"; store.put(room)
    return jsonify(ok=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
