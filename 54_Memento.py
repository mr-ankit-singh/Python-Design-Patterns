# Behavioral Pattern: Memento

# Intent (maqsad):
#   Without VIOLATING ENCAPSULATION, capture and EXTERNALIZE an object's INTERNAL STATE so that the object
#   can be RESTORED to this state later.
#   Matlab: Object ki state ka ek snapshot (tasveer) le lo, aur baad me us object ko wapas usi state me la sako (undo/
#   rollback), bina object ke andar ke raaz bahar dikhaye. Snapshot rakhne wala (Caretaker) us snapshot ke andar
#   ghus nahi sakta (opaque); sirf object (Originator) khud use padh sakta.
#
# Real life: Video game ka "Save Point". Save karo (snapshot), aage khelo, mar gaye to wahi se reload. Ya:
# phone ka backup/restore, Word ka Ctrl+Z, photo editor ke "history" panel, VM/laptop ka snapshot, Git commit
# (poori project ki state ka snapshot, wapas checkout kar sakte).
#
# Memento = state SNAPSHOT (restore karne ke liye). Command = har operation ka undo() (kya kiya, wapas karo). Prototype
# = object ki COPY (naya object banane ke liye). Dono (Memento + Command) undo ke tareeke hain, aksar saath.

'''
  1. Intent aur Problem (undo ke liye internals bahar dikhana)
  2. Structure (Originator, Memento, Caretaker)
  3. Originator, Memento, Caretaker
     3.1 Text editor (save / restore)
     3.2 Memento opaque (encapsulation)
     3.3 Caretaker: undo / redo history, limit
     3.4 Shallow-reference jaal (mutable state)
  4. Python tools: copy, pickle, dataclasses.replace
     4.1 copy.deepcopy se generic snapshot
     4.2 pickle aur __getstate__ / __setstate__ (Python ka built-in Memento)
     4.3 Immutable state / dataclasses.replace
     4.4 JSON snapshot (file par save), versioning
     4.5 Transaction rollback (context manager)
     4.6 Diff-based snapshots (memory bachana)
  5. Memento vs Command (undo ke do tareeke)
  6. Real-world examples
     6.1 Game save points
     6.2 sqlite SAVEPOINT (asli)
     6.3 Mini version control (Git jaisa commits)
     6.4 contextvars token, decimal.localcontext, contextlib.chdir (asli)
     6.5 Aur jagah
  7. Pitfalls (memory, encapsulation, side effects, compatibility, security)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: undo ke liye client ko object ke internals jaanne padte ---
class EditorBad:
    def __init__(self):
        self.text, self.cursor, self.selection = "", 0, None      # internal fields

    def type(self, s):
        self.text = self.text[:self.cursor] + s + self.text[self.cursor:]
        self.cursor += len(s)

ed = EditorBad()
ed.type("Hello")
saved = (ed.text, ed.cursor)                         # client ne internals (text, cursor) khud nikaale
ed.type(" World")
ed.text, ed.cursor = saved                           # client ne khud wapas set kiya
print(ed.text, ed.cursor)                            # Output: Hello 5

# NUKSAN:
# 1. Client ko Editor ke saare internal fields jaanne padte (text, cursor, selection ...). Naya field (fontsize) aaya to
#    saare undo code me jodna padega, bhoolne par adhura restore (bug)
# 2. Encapsulation tuta: object ke raaz (internal structure) bahar bikhre
# 3. Undo logic har client me copy (duplicate)
# 4. Objects ke private/derived state (cache, internal ids) bahar se restore nahi ho sakte
#
# Chahiye: object khud apna snapshot banaye (save) aur khud restore kare. Bahar wala sirf snapshot ko rakhe, khole nahi.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Originator : jis object ki state save/restore karni hai (Editor). Khud snapshot banata (save) aur khud restore karta.
#   Memento    : snapshot (state ka dabba). Originator ke liye "wide" (andar ki state padh sakta), Caretaker ke liye
#                "narrow/opaque" (sirf rakh sakta, andar nahi dekh sakta).
#   Caretaker  : mementos ko sambhal ke rakhta (history stack), kab save/restore ye decide karta, par unka andar nahi chhuta.
#
# Flow:  caretaker -> memento = originator.save()  ...  originator badla  ...  originator.restore(memento)
#
# Kuncha: snapshot ka andar sirf Originator padhta. Caretaker ko bas "dabba" milta: encapsulation safe.


# ============================================================
# 3. Originator, Memento, Caretaker
# ============================================================

from dataclasses import dataclass, field
import itertools

# ------------------------------------------------------------
# 3.1 Text editor (save / restore)
# ------------------------------------------------------------
_stamp = itertools.count(1)

class EditorMemento:                                 # Memento: state + chhota public metadata
    __slots__ = ("_state", "label")
    def __init__(self, state, label):
        self._state = state                          # PRIVATE: sirf Originator padhega (convention)
        self.label = label                           # public: caretaker dikha sakta ("snapshot 3")

class Editor:                                        # Originator
    def __init__(self):
        self.text, self.cursor, self.font_size = "", 0, 12

    def type(self, s):
        self.text = self.text[:self.cursor] + s + self.text[self.cursor:]
        self.cursor += len(s)

    def set_font(self, size):
        self.font_size = size

    def save(self) -> EditorMemento:                 # state ka snapshot
        return EditorMemento((self.text, self.cursor, self.font_size), f"snapshot {next(_stamp)}")

    def restore(self, memento: EditorMemento):       # snapshot se state wapas (sirf Editor jaanta format)
        self.text, self.cursor, self.font_size = memento._state

    def __repr__(self):
        return f"Editor(text={self.text!r}, cursor={self.cursor}, font={self.font_size})"

ed = Editor()
ed.type("Hello")
snap1 = ed.save()                                    # save point
ed.type(" World")
ed.set_font(20)
print(ed)                                            # Output: Editor(text='Hello World', cursor=11, font=20)
ed.restore(snap1)
print(ed)                                            # Output: Editor(text='Hello', cursor=5, font=12)
print(snap1.label)                                   # Output: snapshot 1
# Client ne text/cursor/font ka naam nahi liya. Editor me naya field (italic) = save/restore me ek jagah badlo.

# ------------------------------------------------------------
# 3.2 Memento opaque (encapsulation)
# ------------------------------------------------------------
# Caretaker ko sirf memento ka label/metadata dikhna chahiye, state nahi. Python me asli private nahi, par:
#   1. Naam _state (convention), __slots__ (naya attribute nahi)
#   2. Memento ko Originator ke andar nested class banao (GoF "narrow/wide interface")
#   3. Closure me state chhupao (neeche): bahar se state tak pahunchne ka seedha rasta hi nahi
class Counter:                                       # Originator
    def __init__(self): self.n = 0
    def inc(self): self.n += 1

    def save(self):
        state = self.n                               # closure me bandh
        def restore():
            self.n = state
        restore.label = f"n={state}"                 # sirf label bahar
        return restore                               # memento = ek callable (opaque)

c = Counter()
c.inc(); c.inc()
memo = c.save()
c.inc()
print(c.n, memo.label)                               # Output: 3 n=2
memo()                                               # restore
print(c.n)                                           # Output: 2
# Caretaker ko ek callable mila: use sirf call kar sakta, andar nahi dekh sakta. Chhoti state ke liye aasan memento.

# ------------------------------------------------------------
# 3.3 Caretaker: undo / redo history, limit
# ------------------------------------------------------------
from collections import deque

class History:                                       # Caretaker
    def __init__(self, originator, limit=10):
        self.obj = originator
        self._undo = deque(maxlen=limit)             # purane snapshots apne aap gir jate (memory limit)
        self._redo = []

    def checkpoint(self):                            # kaam karne se PEHLE snapshot lo
        self._undo.append(self.obj.save())
        self._redo.clear()                           # naya kaam: redo ka rasta band

    def undo(self):
        if not self._undo:
            return False
        self._redo.append(self.obj.save())           # abhi ki state redo ke liye
        self.obj.restore(self._undo.pop())
        return True

    def redo(self):
        if not self._redo:
            return False
        self._undo.append(self.obj.save())
        self.obj.restore(self._redo.pop())
        return True

    @property
    def sizes(self):
        return len(self._undo), len(self._redo)

doc = Editor()
hist = History(doc, limit=3)
for word in ("Hello", " big", " wide", " world"):
    hist.checkpoint()                                # har change se pehle save
    doc.type(word)
print(doc.text, hist.sizes)                          # Output: Hello big wide world (3, 0)     (limit 3: sabse purana gir gaya)

hist.undo()
print(repr(doc.text))                                # Output: 'Hello big wide'
hist.undo()
print(repr(doc.text))                                # Output: 'Hello big'
hist.redo()
print(repr(doc.text), hist.sizes)                    # Output: 'Hello big wide' (2, 1)
hist.undo(); hist.undo()
print(repr(doc.text), hist.undo())                   # Output: 'Hello' False
# limit=3 tha: sabse pehle ka snapshot ("" khali) gir gaya, isliye 'Hello' se pehle undo nahi. Memory limit ka tareeka.
hist.redo()
hist.checkpoint(); doc.type("!!")                    # naya kaam: redo clear
print(hist.redo(), hist.sizes)                       # Output: False (2, 0)

# ------------------------------------------------------------
# 3.4 Shallow-reference jaal (mutable state)
# ------------------------------------------------------------
# Memento me mutable cheez (list/dict) ka REFERENCE rakha to baad ki badalne se snapshot bhi badal jata.
class GalleryBad:
    def __init__(self): self.photos = ["a.jpg"]
    def save(self): return self.photos                # same list ka reference!
    def restore(self, m): self.photos = m

g = GalleryBad()
m = g.save()
g.photos.append("b.jpg")                              # list badli: snapshot (m) bhi badal gaya
g.restore(m)
print(g.photos)                                       # Output: ['a.jpg', 'b.jpg']        (undo hua hi nahi!)

class Gallery:
    def __init__(self): self.photos = ["a.jpg"]
    def save(self): return tuple(self.photos)         # immutable COPY
    def restore(self, m): self.photos = list(m)

g = Gallery()
m = g.save()
g.photos.append("b.jpg")
g.restore(m)
print(g.photos)                                       # Output: ['a.jpg']                 (sahi restore)
# Rule: memento me immutable value (tuple, str, int, frozenset) ya deep copy rakho; mutable reference nahi.


# ============================================================
# 4. Python tools: copy, pickle, dataclasses.replace
# ============================================================

import copy
import pickle

# ------------------------------------------------------------
# 4.1 copy.deepcopy se generic snapshot
# ------------------------------------------------------------
# Har class ke liye save/restore likhne ki jagah: mixin jo poora __dict__ deep-copy kare.
class SnapshotMixin:
    def snapshot(self):
        return copy.deepcopy(self.__dict__)

    def restore_snapshot(self, snap):
        self.__dict__.clear()
        self.__dict__.update(copy.deepcopy(snap))      # copy: snap dobara restore ke liye safe

class Player(SnapshotMixin):
    def __init__(self):
        self.name, self.hp = "hero", 100
        self.inventory = ["sword"]
        self.stats = {"str": 5, "agi": 3}

p = Player()
s1 = p.snapshot()
p.hp = 40
p.inventory.append("potion")
p.stats["str"] = 9
print(p.hp, p.inventory, p.stats)                      # Output: 40 ['sword', 'potion'] {'str': 9, 'agi': 3}
p.restore_snapshot(s1)
print(p.hp, p.inventory, p.stats)                      # Output: 100 ['sword'] {'str': 5, 'agi': 3}
# Naya field (mana) add karo: snapshot/restore code nahi badla. Par: encapsulation tutta (poora __dict__) aur
# non-copyable cheezein (lock, socket, file) deepcopy me fail (4.2).

# ------------------------------------------------------------
# 4.2 pickle aur __getstate__ / __setstate__ (Python ka built-in Memento)
# ------------------------------------------------------------
# pickle.dumps(obj) -> bytes (snapshot, disk/network par bhej sakte), pickle.loads -> naya object.
# __getstate__: kya save ho (aur kya nahi); __setstate__: restore pe kya karna. Yehi Memento ka Python protocol.
import threading

class Session:
    def __init__(self, user):
        self.user = user
        self.cart = ["book"]
        self.lock = threading.Lock()                    # picklable nahi
        self.cache = {"tmp": "big derived data"}        # snapshot me nahi chahiye
        self.version = 1

    def __getstate__(self):
        state = self.__dict__.copy()
        del state["lock"]                               # lock save nahi
        state["cache"] = {}                             # derived data chhod do
        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        self.lock = threading.Lock()                    # restore pe naya lock

sess = Session("amit")
blob = pickle.dumps(sess)                               # snapshot bytes
sess.cart.append("pen")
restored = pickle.loads(blob)                           # purani state ka NAYA object
print(restored.user, restored.cart, restored.cache)     # Output: amit ['book'] {}
print(sess.cart, restored.lock is not sess.lock)        # Output: ['book', 'pen'] True
print(type(blob).__name__, len(blob) > 20)              # Output: bytes True
# copy.copy/deepcopy bhi isi protocol (__getstate__/__setstate__ ya __deepcopy__) se (file 29).
# SECURITY: pickle untrusted data se kabhi load mat karo (arbitrary code chal sakta). Apne hi data ke liye.

# ------------------------------------------------------------
# 4.3 Immutable state / dataclasses.replace
# ------------------------------------------------------------
# State immutable ho (frozen dataclass) to har state khud ek memento: undo = purani state wapas.
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Canvas:
    shapes: tuple = ()
    zoom: int = 100

    def add(self, shape):
        return replace(self, shapes=self.shapes + (shape,))      # naya object, purana safe

    def zoom_to(self, z):
        return replace(self, zoom=z)

states = [Canvas()]                                     # history = states ki list (koi alag memento nahi)
states.append(states[-1].add("circle"))
states.append(states[-1].add("square"))
states.append(states[-1].zoom_to(200))
print(states[-1])                                       # Output: Canvas(shapes=('circle', 'square'), zoom=200)
states.pop()                                            # undo
print(states[-1])                                       # Output: Canvas(shapes=('circle', 'square'), zoom=100)
print(states[1])                                        # Output: Canvas(shapes=('circle',), zoom=100)       (time travel)
# Functional/Redux/Elm style: state immutable + history list = undo/redo free. Structural sharing se memory kam.

# ------------------------------------------------------------
# 4.4 JSON snapshot (file par save), versioning
# ------------------------------------------------------------
import json, os, tempfile

class Game:
    VERSION = 2
    def __init__(self): self.level, self.hp, self.items = 1, 100, []

    def to_memento(self):
        return json.dumps({"version": Game.VERSION, "level": self.level, "hp": self.hp, "items": self.items})

    @classmethod
    def from_memento(cls, text):
        data = json.loads(text)
        data = cls._migrate(data)                       # purane format ka snapshot bhi padh sako
        g = cls()
        g.level, g.hp, g.items = data["level"], data["hp"], data["items"]
        return g

    @staticmethod
    def _migrate(data):
        if data.get("version", 1) == 1:                 # v1 me items nahi the
            data = {**data, "items": [], "version": 2}
        return data

g = Game(); g.level, g.hp, g.items = 3, 70, ["key", "map"]
path = os.path.join(tempfile.mkdtemp(), "save1.json")
with open(path, "w") as f:
    f.write(g.to_memento())                             # disk par memento
with open(path) as f:
    loaded = Game.from_memento(f.read())
print(loaded.level, loaded.hp, loaded.items)            # Output: 3 70 ['key', 'map']

old_save = '{"version": 1, "level": 2, "hp": 55}'        # purana format
legacy = Game.from_memento(old_save)
print(legacy.level, legacy.hp, legacy.items)            # Output: 2 55 []
# Snapshot disk par jaata to FORMAT VERSION zaruri (aaj ka save kal ke code se padhna ho). JSON pickle se safe/portable.

# ------------------------------------------------------------
# 4.5 Transaction rollback (context manager)
# ------------------------------------------------------------
# Block ke andar kuch fail ho to state snapshot par wapas: "with" se atomic update.
from contextlib import contextmanager

@contextmanager
def rollback_on_error(obj):
    snapshot = copy.deepcopy(obj.__dict__)              # memento
    try:
        yield obj
    except Exception:
        obj.__dict__.clear()
        obj.__dict__.update(snapshot)                   # rollback
        raise

class Account:
    def __init__(self): self.balance, self.log = 100, []

acct = Account()
try:
    with rollback_on_error(acct):
        acct.balance -= 30
        acct.log.append("withdraw 30")
        raise RuntimeError("network error beech me")    # kuch fail hua
        acct.log.append("never reached")
except RuntimeError:
    pass
print(acct.balance, acct.log)                           # Output: 100 []          (poora rollback)

with rollback_on_error(acct):                           # safal block: commit (rollback nahi)
    acct.balance -= 30
print(acct.balance)                                     # Output: 70

# ------------------------------------------------------------
# 4.6 Diff-based snapshots (memory bachana)
# ------------------------------------------------------------
# Poora snapshot bade object ke liye mehenga. Sirf BADLE hue fields ke purane values (diff) rakho:
# Memento + Command ka mel.
class Settings:
    def __init__(self, **kw): self.data = dict(kw); self._changes = []

    def set(self, key, value):
        self._changes.append((key, self.data.get(key, "<missing>")))      # sirf badla hua field ka purana value
        self.data[key] = value

    def undo(self):
        key, old = self._changes.pop()
        if old == "<missing>":
            del self.data[key]
        else:
            self.data[key] = old

st = Settings(theme="light", font=12, lang="en")
st.set("theme", "dark"); st.set("font", 16); st.set("beta", True)
print(st.data)                                          # Output: {'theme': 'dark', 'font': 16, 'lang': 'en', 'beta': True}
st.undo(); st.undo()
print(st.data)                                          # Output: {'theme': 'dark', 'font': 12, 'lang': 'en'}
print(len(st._changes))                                 # Output: 1       (poora dict ki copy nahi, sirf (key, old) jode)


# ============================================================
# 5. Memento vs Command (undo ke do tareeke)
# ============================================================

# | Point            | Memento                                   | Command                                    |
# |------------------|-------------------------------------------|--------------------------------------------|
# | Undo kaise       | State SNAPSHOT wapas set                  | Operation ka INVERSE (undo()) chalana      |
# | Kya store karta  | Poori (ya hissa) state ki copy            | Operation + arguments (+ purani value)     |
# | Memory           | Zyada (state bada ho to)                  | Kam (sirf operation + chhota data)         |
# | Undo likhna      | Aasan (restore), generic ho sakta         | Har command ka inverse alag likhna padta   |
# | Jaha kaam aata   | State complex, operations anginat/irreversible | Operations chhote aur reversible      |
# | Irreversible ops | Haan (snapshot se wapas, e.g., delete)    | Mushkil (inverse nahi bante)               |
# | History type     | State timeline (time travel aasan)        | Operation log (replay, audit)              |
# | Example          | Game save, VM snapshot, transaction       | Text editor undo, job queue                |
#
# Ek line: Memento = "tasveer wapas laga do". Command = "ulta kaam karo". Aksar dono: Command undo ke liye Memento
# (purani state) store kare (file 48 me FanSpeedCommand ne prev speed yaad rakhi thi: chhota memento).
#
# Memento vs Prototype: Prototype object ki COPY banata hai (naya object). Memento state ko save karke usi object ko
# restore karta (object wahi, state wapas). Memento me Caretaker/narrow-wide interface ki baat.

# Command + Memento ka mel:
class TextBox:
    def __init__(self): self.text = ""
    def save(self): return self.text
    def restore(self, m): self.text = m

class UpperCommand:                                     # Command: execute se pehle Memento le leta
    def __init__(self, box): self.box, self.memento = box, None
    def execute(self):
        self.memento = self.box.save()                  # purani state (memento)
        self.box.text = self.box.text.upper()
    def undo(self):
        self.box.restore(self.memento)

box = TextBox(); box.text = "hello"
cmd = UpperCommand(box)
cmd.execute(); print(box.text)                          # Output: HELLO
cmd.undo();    print(box.text)                          # Output: hello
# "upper" ka inverse (lower) nahi chalta ("Hello" -> UPPER -> lower = "hello", galat): isliye snapshot (Memento) behtar.


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 Game save points
# ------------------------------------------------------------
class GameWorld:
    def __init__(self):
        self.hero = {"hp": 100, "pos": (0, 0)}
        self.inventory = ["torch"]
        self.enemies = [{"id": 1, "hp": 30}, {"id": 2, "hp": 50}]

class SaveManager:                                      # Caretaker: slots
    def __init__(self): self.slots = {}
    def save(self, name, world):
        self.slots[name] = pickle.dumps(world)          # bytes snapshot
    def load(self, name):
        return pickle.loads(self.slots[name])           # naya world object

world = GameWorld()
saves = SaveManager()
saves.save("before_boss", world)
world.hero["hp"] = 0                                    # boss ne maar diya
world.enemies[0]["hp"] = 0
world.inventory.clear()
print(world.hero["hp"], world.inventory)                # Output: 0 []

world = saves.load("before_boss")                       # reload save
print(world.hero["hp"], world.inventory, world.enemies[0]["hp"])     # Output: 100 ['torch'] 30
print(sorted(saves.slots))                              # Output: ['before_boss']

# ------------------------------------------------------------
# 6.2 sqlite SAVEPOINT (ASLI)
# ------------------------------------------------------------
# SQL me SAVEPOINT = database state ka memento; ROLLBACK TO = restore.
import sqlite3
conn = sqlite3.connect(":memory:", isolation_level=None)       # manual transaction control
conn.execute("CREATE TABLE items (name TEXT)")
conn.execute("BEGIN")
conn.execute("INSERT INTO items VALUES ('a')")
conn.execute("SAVEPOINT sp1")                           # memento
conn.execute("INSERT INTO items VALUES ('b')")
conn.execute("INSERT INTO items VALUES ('c')")
print([r[0] for r in conn.execute("SELECT name FROM items ORDER BY name")])      # Output: ['a', 'b', 'c']
conn.execute("ROLLBACK TO sp1")                         # restore: b, c gaye
print([r[0] for r in conn.execute("SELECT name FROM items ORDER BY name")])      # Output: ['a']
conn.execute("COMMIT")

# ------------------------------------------------------------
# 6.3 Mini version control (Git jaisa commits)
# ------------------------------------------------------------
# Git commit = poori project state ka immutable snapshot (content-addressed: hash). Checkout = restore.
import hashlib

class MiniRepo:
    def __init__(self):
        self.commits = {}                               # hash -> (snapshot, parent, message)
        self.head = None
    def commit(self, files: dict, message):
        snapshot = json.dumps(files, sort_keys=True)    # deterministic memento
        h = hashlib.sha1((snapshot + str(self.head)).encode()).hexdigest()[:7]
        self.commits[h] = (snapshot, self.head, message)
        self.head = h
        return h
    def checkout(self, h):
        self.head = h
        return json.loads(self.commits[h][0])           # snapshot se working files wapas
    def log(self):
        out, cur = [], self.head
        while cur:
            _, parent, msg = self.commits[cur]
            out.append(msg); cur = parent
        return out

repo = MiniRepo()
c1 = repo.commit({"a.py": "print(1)"}, "first")
c2 = repo.commit({"a.py": "print(1)", "b.py": "print(2)"}, "add b")
c3 = repo.commit({"a.py": "print(99)", "b.py": "print(2)"}, "break a")
print(repo.log())                                       # Output: ['break a', 'add b', 'first']
print(repo.checkout(c2))                                # Output: {'a.py': 'print(1)', 'b.py': 'print(2)'}      (c3 ka bug chhod ke wapas)
print(len(c1), c1 != c2 != c3)                          # Output: 7 True

# ------------------------------------------------------------
# 6.4 contextvars token, decimal.localcontext, contextlib.chdir (ASLI)
# ------------------------------------------------------------
# (a) contextvars: set() Token deta (purani value ka memento); reset(token) wapas
import contextvars
request_id = contextvars.ContextVar("request_id", default="none")
token = request_id.set("req-42")                        # naya value, purana (none) token me
print(request_id.get())                                 # Output: req-42
request_id.reset(token)                                 # memento se restore
print(request_id.get())                                 # Output: none

# (b) decimal.localcontext: block ke andar precision badlo, bahar aate hi purana context wapas
import decimal
before = decimal.getcontext().prec
with decimal.localcontext() as ctx:
    ctx.prec = 5
    inner = str(decimal.Decimal(1) / decimal.Decimal(7))
print(inner, decimal.getcontext().prec == before)       # Output: 0.14286 True

# (c) contextlib.chdir (3.11+): cwd badlo, block ke baad wapas
import contextlib
here = os.getcwd()
tmp = tempfile.mkdtemp()
with contextlib.chdir(tmp):
    inside = os.path.realpath(os.getcwd()) == os.path.realpath(tmp)
print(inside, os.getcwd() == here)                      # Output: True True
# (d) unittest.mock.patch: with block ke baad original wapas (memento: original object ka reference).
from unittest import mock
import math
with mock.patch.object(math, "pi", 3):
    inside_pi = math.pi
print(inside_pi, round(math.pi, 5))                     # Output: 3 3.14159

# ------------------------------------------------------------
# 6.5 Aur jagah jahan Memento dikhta hai
# ------------------------------------------------------------
#   - Editors/Apps: undo/redo, autosave/drafts, version history (Google Docs), browser back/forward (page state)
#   - Games: save points/checkpoints, replay systems, "rewind" mechanic
#   - Databases: transactions, SAVEPOINT, snapshots, backups/point-in-time recovery, MVCC
#   - Version control: Git commits (immutable snapshots), Docker image layers, VM/EBS snapshots
#   - Python: pickle (__getstate__/__setstate__), copy, contextvars Token, decimal.localcontext, contextlib.chdir,
#             mock.patch, dataclasses.replace (immutable state), shelve
#   - Frameworks: Redux time-travel debugging, Django migrations (state), Terraform state, ORM identity-map snapshots
#             (SQLAlchemy "dirty" tracking snapshots), Excel version history
#   - Cloud/DevOps: ML model checkpoints (torch.save / state_dict), Kubernetes etcd snapshots, Ansible rollback
#   - Real life: save game, backup, bookmarks
#
# ML model checkpoint (asli concept): state ka memento (weights) disk par; training bigde to wapas load.
weights = {"w": [0.5, -0.2], "b": 0.1}
checkpoint = copy.deepcopy(weights)                     # state_dict ka snapshot
weights["w"][0] += 100                                  # training diverge ho gayi
weights["b"] = float("nan")
weights = copy.deepcopy(checkpoint)                     # best checkpoint wapas
print(weights)                                          # Output: {'w': [0.5, -0.2], 'b': 0.1}


# ============================================================
# 7. Pitfalls (memory, encapsulation, side effects, compatibility, security)
# ============================================================

# --- 7.1 Memory: bade snapshots x bahut saare = memory khatam ---
# Fix: history limit (deque maxlen, 3.3), diff/incremental snapshots (4.6), compression, immutable structural sharing,
#      periodic snapshots + operation log (keyframe + deltas, jaise video/git packfiles).
big = {"data": list(range(1000))}
snap_pickle = pickle.dumps(big)
import zlib
print(len(zlib.compress(snap_pickle)) < len(snap_pickle))      # Output: True      (compress se snapshot chhota)

# --- 7.2 Encapsulation tutta: Caretaker ne memento ka andar khol diya ---
# Memento ka state Caretaker ko mat dikhao (private/closure/nested class). Nahi to caretaker state badal sakta
# (cheating, invariants toot-te).
cheat = Editor(); cheat.type("secret")
m = cheat.save()
m._state = ("hacked", 0, 99)                            # Python me convention hi hai: rok nahi sakta (bas mat karo)
cheat.restore(m)
print(cheat)                                            # Output: Editor(text='hacked', cursor=0, font=99)
# Isliye memento immutable banao (frozen dataclass/tuple) aur state ko caretaker se door rakho (closure/nested).

# --- 7.3 Side effects restore nahi hote ---
# Snapshot sirf object ki state ka hai. Bahar ki duniya (email bheja, file likhi, network call, DB insert) wapas
# nahi aati. Un par Command/compensating action (Saga, file 48) ya transaction me hi rakho.
sent = []
class Order:
    def __init__(self): self.status = "new"
    def save(self): return self.status
    def restore(self, m): self.status = m

o = Order(); m = o.save()
o.status = "paid"; sent.append("receipt email")          # bahar ka side effect
o.restore(m)
print(o.status, sent)                                    # Output: new ['receipt email']       (status wapas, par email gaya!)

# --- 7.4 Format/version compatibility ---
# Disk par rakhe snapshot ko naye code se padhna: version field + migration (4.4). Class rename/field change se pickle tootta.

# --- 7.5 Security: pickle untrusted se load mat karo ---
# pickle.loads arbitrary code chala sakta. External/user data ke liye JSON/msgpack/schema-validated format.

# --- 7.6 Shared mutable references: shallow copy ka jaal (3.4) ---
# Memento me deepcopy/immutable. copy.copy me nested list share hoti (file 29).

# --- 7.7 Restore karne par derived/cached state ---
# Cache/index/derived fields restore ke baad stale ho sakti: __setstate__/restore me dobara banao (4.2: lock, cache).


# ============================================================
# 8. UML diagram
# ============================================================

#      +----------------+  creates   +----------------------+   holds     +------------------+
#      |  Originator    |----------->|       Memento        |<------------|    Caretaker     |
#      +----------------+            +----------------------+  (opaque)   +------------------+
#      | - state        |            | - state  (private)   |             | - history: list  |
#      | + save():Memento            | + getState()  (only  |             | + backup()       |
#      | + restore(m)   |<-----------|   Originator reads)  |             | + undo()         |
#      +----------------+  reads     +----------------------+             +------------------+
#
#      Caretaker: m = originator.save(); history.push(m) ... originator.restore(history.pop())
#      Caretaker memento ka andar nahi dekhta (narrow interface); Originator dekhta (wide interface).
#
# Mermaid:
mermaid_memento = """
classDiagram
    class Originator {
        -state
        +save() Memento
        +restore(m)
    }
    class Memento {
        -state
        +getState()
    }
    class Caretaker {
        -history: Memento[]
        +backup()
        +undo()
    }
    Originator ..> Memento : creates / reads
    Caretaker o--> Memento : stores (opaque)
    Caretaker --> Originator : save / restore
"""
print(mermaid_memento.strip().splitlines()[0])           # Output: classDiagram

# Flow:  caretaker.backup() -> m = originator.save() -> history.push(m)
#        caretaker.undo()   -> m = history.pop() -> originator.restore(m)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Encapsulation safe: object ke internals bahar nahi dikhte, phir bhi state save/restore
#   2. Undo/redo/rollback/checkpoint aasan (snapshot wapas set)
#   3. Originator ka code saaf: history/undo ki zimmedari Caretaker ki (SRP)
#   4. Irreversible operations ka bhi undo (snapshot se)
#   5. Time travel/history/audit (state timeline)
#   6. Python me built-in support: copy, pickle (__getstate__/__setstate__), immutable dataclasses
#   7. Generic (deepcopy/pickle) se har class ke liye alag undo likhna nahi
#
# --- Nuksan ---
#   1. Memory/CPU: bade object ke baar-baar snapshots mehenge
#   2. Caretaker ko lifecycle sambhalna (kab delete, limit), purane mementos ka kachra
#   3. Python me asli private nahi: caretaker memento ke andar jhaank/badal sakta
#   4. Shallow-reference bug (mutable state share)
#   5. Side effects (bahar ki duniya) restore nahi hote
#   6. Snapshot format/versioning aur compatibility (disk par)
#   7. pickle ka security risk; non-picklable/non-copyable cheezein (lock, socket)
#   8. Poori state save karna zaruri na ho to wasteful (diff behtar)
#
# --- Kab USE karein ---
#   [ok] Undo/redo/rollback chahiye aur operations ka inverse mushkil/anginat
#   [ok] State ka snapshot chahiye par object ke internals bahar nahi dikhane
#   [ok] Checkpoints (game save, ML checkpoint, transaction savepoint)
#   [ok] State timeline/time travel/audit (history)
#
# --- Kab NAHI karein ---
#   [x] State bahut bada aur change chhota -> Command (inverse) / diff-based
#   [x] Operations reversible aur chhote -> Command undo kaafi
#   [x] Object ki naya COPY chahiye -> Prototype
#   [x] State immutable hai -> history list (4.3), alag Memento class ki zarurat nahi
#   [x] Bahar ki duniya (side effects) wapas karni -> Saga/compensating Command
#   [x] Untrusted source se restore -> JSON/schema (pickle nahi)


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Memento me mutable reference rakhna (snapshot badal jata): tuple/deepcopy
#   2. Bahar se internals khol ke undo likhna (encapsulation tutta): Originator.save()/restore()
#   3. History ko unbounded chhodna (memory): deque(maxlen), diff snapshots
#   4. Naya kaam karne par redo stack clear na karna
#   5. Side effects (email, DB, file) ko snapshot se wapas samajhna
#   6. pickle ko untrusted data par load karna (security)
#   7. Snapshot ka version na rakhna (disk par) aur class badalne par tootna
#   8. Non-picklable/non-copyable fields (lock/socket) ko handle na karna (__getstate__)
#   9. Restore ke baad derived/cache state dobara na banana (stale)
#  10. Memento aur Command/Prototype ko ek samajhna
#  11. Memento ko public mutable banana (caretaker cheat kar sakta): frozen/closure
#  12. Snapshot kab lena (change se pehle) bhool jana (checkpoint ulta: kaam ke baad lena)
#
# Interview Q&A:
#   Q1. Memento pattern kya hai?
#       A: Object ki internal state ka snapshot (memento) lena bina encapsulation toode, taaki baad me us state par
#          restore kar sakein (undo/rollback).
#
#   Q2. Participants?
#       A: Originator (state wala; save/restore), Memento (snapshot, opaque), Caretaker (mementos rakhta, kab
#          save/restore decide, andar nahi dekhta).
#
#   Q3. Memento aur Command (undo) me farak?
#       A: Memento state snapshot wapas set karta (generic, memory zyada). Command operation ka inverse chalata
#          (memory kam, har ka inverse likhna). Aksar saath: Command purani state Memento me rakhe.
#
#   Q4. Memento aur Prototype me farak?
#       A: Prototype object ki naya COPY banata. Memento usi object ki state save/restore karta.
#
#   Q5. Python me Memento ke tareeke?
#       A: Originator.save()/restore() + memento class, copy.deepcopy, pickle (__getstate__/__setstate__),
#          immutable frozen dataclass/dataclasses.replace, JSON snapshot, closure/callable memento.
#
#   Q6. Memory kaise manage karein?
#       A: History limit (deque maxlen), diff/incremental snapshots, compression, immutable structural sharing,
#          keyframe + deltas.
#
#   Q7. Memento me encapsulation kaise bachate hain?
#       A: Memento ke state ko sirf Originator padhe (wide interface), Caretaker ko opaque (narrow): nested class,
#          closure, private/_naam convention, immutable memento.
#
#   Q8. Memento kya restore nahi karta?
#       A: Side effects (bahar ki duniya: email, network, DB writes). Unke liye compensating Command/Saga.
#
#   Q9. Real-world examples?
#       A: Undo/redo, game save points, DB transactions/SAVEPOINT, Git commits, VM snapshots, ML checkpoints,
#          contextvars Token, decimal.localcontext, mock.patch.
#
#   Q10. pickle ke risk?
#        A: Arbitrary code execution (untrusted data), version/class change se load fail. JSON/schema safer.
#
#   Q11. Immutable state me Memento ki zarurat?
#        A: Nahi: har state khud immutable memento; history = states ki list (Redux/Elm).
#
#   Q12. Memento SOLID ka kaun sa principle follow karta hai?
#        A: SRP (undo/history Caretaker ki, state logic Originator ki), encapsulation/information hiding;
#           OCP: Originator ki state badli to sirf save/restore.


# ============================================================
# Quick Comparison
# ============================================================

# Memento    -> state SNAPSHOT (restore karne ke liye)
# Command    -> operation + inverse undo()
# Prototype  -> object ki COPY (naya object)
# Observer   -> badlav par notify (state save nahi)
# Immutable state + history list -> built-in memento (functional style)
# Transaction/SAVEPOINT -> DB ka memento
#
# Memento = "video game ka save point"


# ============================================================
# Quick Revision
# ============================================================

# Memento
#     -> state snapshot, encapsulation tode bina; baad me restore
#
# Participants
#     -> Originator (save/restore), Memento (opaque snapshot), Caretaker (history)
#
# Python
#     -> save()/restore(), copy.deepcopy, pickle + __getstate__/__setstate__, frozen dataclass/replace,
#        JSON snapshot (+version), closure memento, deque(maxlen)
#
# Undo/Redo
#     -> checkpoint() change se PEHLE; undo: current redo me, pop se restore; naya kaam: redo clear
#
# Dhyan
#     -> mutable reference share, memory (limit/diff), side effects wapas nahi, pickle security, version compat
#
# Real-world
#     -> editor undo, game save, SAVEPOINT, Git commit, VM snapshot, ML checkpoint, contextvars/decimal/chdir
#
# vs Command
#     -> snapshot wapas vs inverse operation
#
# Principles
#     -> SRP, encapsulation


# ============================================================
# Easy Memory Trick
# ============================================================

# Memento        -> "VIDEO GAME KA SAVE POINT"
# Originator     -> "SAVE KARTA, RESTORE KARTA"
# Caretaker      -> "SAVE FILES RAKHTA, KHOLTA NAHI"
# Memento        -> "SNAPSHOT: ANDAR SIRF ORIGINATOR DEKHE"
# Mutable ref    -> "COPY RAKHO, REFERENCE NAHI"
# Memory         -> "LIMIT / DIFF / COMPRESS"
# Side effects   -> "EMAIL WAPAS NAHI AATA"
# vs Command     -> "SNAPSHOT vs ULTA KAAM"
