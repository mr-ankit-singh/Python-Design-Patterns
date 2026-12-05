# Creational Pattern: Prototype

# Intent (maqsad):
#   Specify the kinds of objects to create using a prototypical instance, and create new objects
#   by COPYING (cloning) this prototype.
#   Matlab: Naya object scratch se banane ke bajaye, ek EXISTING object ko CLONE karke naya banao.
#   Client ko concrete class ka naam bhi nahi chahiye, bas "clone() kar do".
#
# Real life: Photocopy / template. Naya form bharne ke bajaye purane bhare hue form ki photocopy
# lo aur sirf 2-3 cheezein badlo. Ya Word ka template: "Resume Template" kholo aur Save As karo.
#
# Builder = scratch se step by step.
# Prototype = existing object ki COPY, phir thoda badlav.

'''
  1. Intent aur Problem (mehenga setup, dobara dobara)
  2. Structure (Prototype, ConcretePrototype, Client, Registry)
  3. copy.copy vs copy.deepcopy (SABSE ZARURI)
     3.1 Shallow copy ka jaal (shared mutable)
     3.2 Deep copy
     3.3 Kab shallow, kab deep
     3.4 Reference / assignment copy nahi hai
  4. __copy__ / __deepcopy__ customize
     4.1 __copy__
     4.2 __deepcopy__ aur memo
     4.3 Kuch fields share/skip karna (lock, connection)
  5. Classic clone() method
  6. Prototype registry
  7. Real-world examples
     7.1 Game objects (enemy templates)
     7.2 Document templates
     7.3 Config presets
     7.4 Aur jagah
  8. Pythonic tareeke (dataclasses.replace, dict copy, copy.replace)
  9. UML diagram
  10. Fayde-Nuksan, kab use karein / kab nahi
  11. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: object banana mehenga/lamba hai, aur jaisa ek hai waisa hi kai chahiye ---
# Ek Enemy banana: stats, skills list, inventory... aur setup me "load" (disk/network) hota hai.

import time

class EnemyBad:
    def __init__(self, name, hp, skills):
        time.sleep(0.05)                          # mehenga setup (assets load karna) ka naqli roop
        self.name = name
        self.hp = hp
        self.skills = list(skills)

start = time.perf_counter()
goblins = [EnemyBad("Goblin", 50, ["slash", "dodge"]) for _ in range(5)]
slow = time.perf_counter() - start
print(len(goblins), slow > 0.2)                  # Output: 5 True   (5 x 0.05s = 0.25s)

# NUKSAN:
# 1. Har baar mehenga setup phir se (time/resource barbaad)
# 2. Setup ke saare parameters har jagah likhne padte hain (name, hp, skills...)
# 3. Client ko concrete class aur uske constructor ka poora signature pata hona chahiye
# 4. Runtime pe configure kiya hua object (jaise customize hua template) dobara banana mushkil:
#    constructor ke arguments yaad nahi, sirf object hai
#
# Chahiye: ek ready object (prototype) lo, uska CLONE karo (sasta), aur sirf jo alag hai wo badlo.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Prototype          : clone() ka interface (Python me: __copy__ / __deepcopy__ ya clone() method)
#   ConcretePrototype  : khud ko copy karna jaanta hai
#   Client             : prototype se clone() karke naya object banata hai (class naam nahi chahiye)
#   Registry           : (OPTIONAL) naam -> prototype ka dictionary ("goblin", "orc", "dragon")
#
# Flow:
#   Client -> registry.get("goblin")  -> prototype.clone() -> naya object (thoda badal ke use karo)
#
# Python me bonus: `copy` module (copy.copy, copy.deepcopy) pehle se hai, to Prototype
# pattern lagbhag built-in hai. Hume bas samajhna hai KAB shallow, KAB deep.


# ============================================================
# 3. copy.copy vs copy.deepcopy
# ============================================================

import copy

# ------------------------------------------------------------
# 3.1 Shallow copy ka jaal (shared mutable)
# ------------------------------------------------------------
class Team:
    def __init__(self, name, members):
        self.name = name              # immutable (str)
        self.members = members        # mutable (list)

original = Team("Alpha", ["Amit", "Riya"])
shallow = copy.copy(original)

print(shallow is original)                        # Output: False       (naya object)
print(shallow.members is original.members)        # Output: True        (par list SHARED hai!)

shallow.name = "Beta"                             # str badla: sirf copy me (rebind)
shallow.members.append("Karan")                   # list me add: DONO me dikhega
print(original.name, shallow.name)                # Output: Alpha Beta
print(original.members)                           # Output: ['Amit', 'Riya', 'Karan']   (original bhi badal gaya!)

# Shallow copy = upar ka object naya, par andar ke objects ke REFERENCES wahi.
#   Immutable fields (int, str, tuple) me koi dikkat nahi.
#   Mutable fields (list, dict, set, object) SHARED -> ek jagah badlo to dono me badlega.

# ------------------------------------------------------------
# 3.2 Deep copy
# ------------------------------------------------------------
original = Team("Alpha", ["Amit", "Riya"])
deep = copy.deepcopy(original)

print(deep.members is original.members)           # Output: False       (list bhi alag)
deep.members.append("Karan")
print(original.members)                           # Output: ['Amit', 'Riya']   (original safe)
print(deep.members)                               # Output: ['Amit', 'Riya', 'Karan']

# Nested bhi (list ke andar dict, object ke andar object): deepcopy poora tree copy karta hai
data = {"user": {"name": "Amit", "tags": ["a", "b"]}}
d2 = copy.deepcopy(data)
d2["user"]["tags"].append("c")
print(data["user"]["tags"])                       # Output: ['a', 'b']
s2 = copy.copy(data)
s2["user"]["tags"].append("c")
print(data["user"]["tags"])                       # Output: ['a', 'b', 'c']   (shallow ne bigada)

# deepcopy circular reference bhi sambhalta hai (memo dict ki wajah se, section 4.2)
a = {"name": "a"}
a["self"] = a                                     # khud ko hi point karta hai
b = copy.deepcopy(a)
print(b["self"] is b, b is not a)                 # Output: True True

# ------------------------------------------------------------
# 3.3 Kab shallow, kab deep
# ------------------------------------------------------------
#   Shallow (copy.copy): fields sab immutable ho, ya bhale shared rakhna chahte ho (cache, shared config),
#                         ya sasta/fast clone chahiye.
#   Deep (copy.deepcopy): mutable nested data hai aur copy ko ALAG rakhna hai (prototype safe rahe).
#
#   Deep copy mehenga hai (har cheez dobara copy hoti hai), bade graph pe slow ho sakta hai.
#   Prototype pattern me aksar DEEP chahiye warna prototype aur clones aapas me bigaad dete hain.

# ------------------------------------------------------------
# 3.4 Reference / assignment copy NAHI hai
# ------------------------------------------------------------
t1 = Team("Alpha", ["Amit"])
t2 = t1                                           # sirf naam ka alias, koi naya object nahi
t2.name = "Changed"
print(t1.name, t1 is t2)                          # Output: Changed True

# Common list copy tareeke bhi shallow hain:
nested = [[1, 2], [3, 4]]
c1 = nested[:]                                    # shallow
c2 = list(nested)                                 # shallow
c3 = nested.copy()                                # shallow
nested[0].append(99)
print(c1[0], c2[0], c3[0])                        # Output: [1, 2, 99] [1, 2, 99] [1, 2, 99]
print(copy.deepcopy(nested) == nested)            # Output: True    (deep copy equal, par alag objects)


# ============================================================
# 4. __copy__ / __deepcopy__ customize
# ============================================================

# copy module khud decide karta hai kaise copy karna. Hum apni class me __copy__/__deepcopy__
# likh ke ye control apne haath me le sakte hain.
# Kab: kuch fields ko copy NAHI karna (lock, DB connection, file handle), id naya banana,
#       ya copy ke baad extra kaam (counter badhana).

# ------------------------------------------------------------
# 4.1 __copy__ (shallow customize)
# ------------------------------------------------------------
class Document:
    _counter = 0

    def __init__(self, title, pages):
        Document._counter += 1
        self.doc_id = Document._counter           # har document ka unique id
        self.title = title
        self.pages = pages

    def __copy__(self):
        new = self.__class__.__new__(self.__class__)   # __init__ ke bina khali object
        new.__dict__.update(self.__dict__)             # fields copy (shallow)
        Document._counter += 1
        new.doc_id = Document._counter                 # clone ko NAYA id
        return new

d1 = Document("Report", ["p1", "p2"])
d2 = copy.copy(d1)
print(d1.doc_id, d2.doc_id)                       # Output: 1 2
print(d1.pages is d2.pages)                       # Output: True   (shallow hai to pages shared)

# ------------------------------------------------------------
# 4.2 __deepcopy__ aur memo
# ------------------------------------------------------------
# __deepcopy__(self, memo): memo = dict jisme "kaun si cheez pehle copy ho chuki" ka record hai
# (circular references aur ek hi object kai jagah ho to ek hi baar copy hone ke liye).

class Playlist:
    def __init__(self, name, songs):
        self.name = name
        self.songs = songs

    def __deepcopy__(self, memo):
        new = self.__class__.__new__(self.__class__)
        memo[id(self)] = new                           # pehle memo me daalo (circular se bachne ke liye)
        new.name = self.name + " (copy)"               # copy ka naam alag
        new.songs = copy.deepcopy(self.songs, memo)    # andar ke objects ko bhi memo ke saath
        return new

p1 = Playlist("Road Trip", ["song1", "song2"])
p2 = copy.deepcopy(p1)
p2.songs.append("song3")
print(p1.name, "|", p2.name)                      # Output: Road Trip | Road Trip (copy)
print(p1.songs, p2.songs)                         # Output: ['song1', 'song2'] ['song1', 'song2', 'song3']

# Memo ka fayda: ek hi object do jagah ho to clone me bhi EK hi object (do alag nahi)
shared_song = ["la", "la"]
pl = {"a": shared_song, "b": shared_song}
pl_copy = copy.deepcopy(pl)
print(pl_copy["a"] is pl_copy["b"])               # Output: True    (sharing ka structure bacha raha)
print(pl_copy["a"] is shared_song)                # Output: False

# ------------------------------------------------------------
# 4.3 Kuch fields share/skip karna (lock, connection)
# ------------------------------------------------------------
# Lock, socket, DB connection ko deepcopy nahi kar sakte (error) ya karna chahiye nahi.
# __deepcopy__ me unhe SHARE karo ya naya banao.

import threading

class Worker:
    def __init__(self, name, tasks):
        self.name = name
        self.tasks = tasks
        self.lock = threading.Lock()              # copy nahi ho sakta

try:
    copy.deepcopy(Worker("w1", ["t1"]))
except TypeError as e:
    print("deepcopy fail:", str(e).split("'")[1])    # Output: deepcopy fail: _thread.lock

class SafeWorker(Worker):
    def __deepcopy__(self, memo):
        new = self.__class__.__new__(self.__class__)
        memo[id(self)] = new
        new.name = self.name
        new.tasks = copy.deepcopy(self.tasks, memo)
        new.lock = threading.Lock()                   # clone ko APNA naya lock
        return new

w1 = SafeWorker("w1", ["t1"])
w2 = copy.deepcopy(w1)
print(w2.tasks is w1.tasks, w2.lock is w1.lock)   # Output: False False


# ============================================================
# 5. Classic clone() method
# ============================================================

# GoF style: Prototype interface me clone(). Python me __copy__/__deepcopy__ se bhi ho jata hai,
# par clone() naam explicit hota hai aur Registry/Client ke liye saaf interface deta hai.

from abc import ABC, abstractmethod

class Shape(ABC):
    def __init__(self, color="black", position=(0, 0), tags=None):
        self.color = color
        self.position = position
        self.tags = tags if tags is not None else []

    @abstractmethod
    def clone(self) -> "Shape": ...

    @abstractmethod
    def area(self) -> float: ...

class Circle(Shape):
    def __init__(self, radius, **kw):
        super().__init__(**kw)
        self.radius = radius

    def clone(self):
        return copy.deepcopy(self)                # deep: tags list alag

    def area(self):
        return round(3.14159 * self.radius ** 2, 2)

class Rectangle(Shape):
    def __init__(self, w, h, **kw):
        super().__init__(**kw)
        self.w, self.h = w, h

    def clone(self):
        return copy.deepcopy(self)

    def area(self):
        return self.w * self.h

# Client: concrete class ka naam nahi, sirf Shape + clone()
def duplicate_all(shapes):
    return [s.clone() for s in shapes]

shapes = [Circle(2, color="red", tags=["a"]), Rectangle(3, 4, color="blue")]
copies = duplicate_all(shapes)
copies[0].color = "green"
copies[0].tags.append("b")
print(shapes[0].color, shapes[0].tags)            # Output: red ['a']
print(copies[0].color, copies[0].tags)            # Output: green ['a', 'b']
print([type(c).__name__ for c in copies])         # Output: ['Circle', 'Rectangle']
print([c.area() for c in copies])                 # Output: [12.57, 12]

# Dekho: duplicate_all ko pata hi nahi kaun si concrete class hai (Circle ya Rectangle), phir bhi
# sahi type ka clone mila. Yehi Prototype ka fayda: class ke naam ke bina copy.


# ============================================================
# 6. Prototype registry
# ============================================================

# Naam -> prototype ka dictionary. Client "goblin" bolta hai, registry clone deti hai.
# Prototypes pehle se tayyar rakhe jate hain (mehenga setup EK baar).

class Enemy:
    def __init__(self, name, hp, attack, skills):
        self.name = name
        self.hp = hp
        self.attack = attack
        self.skills = skills

    def __repr__(self):
        return f"Enemy({self.name}, hp={self.hp}, atk={self.attack}, skills={self.skills})"

class PrototypeRegistry:
    def __init__(self):
        self._prototypes = {}

    def register(self, key, prototype):
        self._prototypes[key] = prototype

    def create(self, key, **overrides):
        try:
            proto = self._prototypes[key]
        except KeyError:
            raise KeyError(f"No prototype '{key}'. Available: {sorted(self._prototypes)}") from None
        clone = copy.deepcopy(proto)                   # prototype safe, clone alag
        for attr, value in overrides.items():          # sirf jo alag hai wo badlo
            setattr(clone, attr, value)
        return clone

registry = PrototypeRegistry()
registry.register("goblin", Enemy("Goblin", 50, 5, ["slash", "dodge"]))
registry.register("orc", Enemy("Orc", 120, 15, ["smash", "roar"]))

g1 = registry.create("goblin")
g2 = registry.create("goblin", name="Goblin King", hp=200)
o1 = registry.create("orc")
print(g1)           # Output: Enemy(Goblin, hp=50, atk=5, skills=['slash', 'dodge'])
print(g2)           # Output: Enemy(Goblin King, hp=200, atk=5, skills=['slash', 'dodge'])
print(o1)           # Output: Enemy(Orc, hp=120, atk=15, skills=['smash', 'roar'])

g2.skills.append("summon")                             # clone ki list badli
print(g1.skills)                                       # Output: ['slash', 'dodge']   (g1 aur prototype safe)
print(registry.create("goblin").skills)                # Output: ['slash', 'dodge']

try:
    registry.create("dragon")
except KeyError as e:
    print(e)    # Output: "No prototype 'dragon'. Available: ['goblin', 'orc']"

# Nayi type (dragon) = ek line me register (class ya if-elif nahi badli). Runtime pe bhi register kar sakte ho.
registry.register("dragon", Enemy("Dragon", 1000, 80, ["fire", "fly"]))
print(registry.create("dragon").name)                  # Output: Dragon

# Mehenga setup ek baar, clones sasta:
class HeavyEnemy:
    loads = 0
    def __init__(self, name):
        HeavyEnemy.loads += 1                          # "asset load" ka counter
        self.name = name
        self.sprite = ["pixel"] * 1000                 # bada data

proto = HeavyEnemy("Troll")
clones = [copy.deepcopy(proto) for _ in range(10)]
print(HeavyEnemy.loads, len(clones))                   # Output: 1 10
# deepcopy ne __init__ call nahi kiya: setup sirf 1 baar chala, 10 clone ban gaye.
# (copy module __init__ ko bypass karta hai: kai baar fayda, kai baar dhyan rakhne wali baat.)


# ============================================================
# 7. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 7.1 Game objects (enemy templates)
# ------------------------------------------------------------
# Upar Enemy + Registry yahi hai. Real games: Unity "Prefab" / Instantiate(prefab) = Prototype.
# Bullets, particles, enemies: ek template se hazaaron clones, har ek ki position/hp alag.

class Bullet:
    def __init__(self, damage, speed, sprite):
        self.damage, self.speed, self.sprite = damage, speed, sprite
        self.x = self.y = 0

    def __copy__(self):                                 # shallow: sprite SHARE (read-only bada asset)
        new = self.__class__.__new__(self.__class__)
        new.__dict__.update(self.__dict__)
        return new

template = Bullet(damage=10, speed=5, sprite="BIG_IMAGE_DATA")
b1, b2 = copy.copy(template), copy.copy(template)
b1.x, b2.x = 100, 200
print(b1.x, b2.x, template.x)                           # Output: 100 200 0
print(b1.sprite is b2.sprite is template.sprite)        # Output: True    (bada asset memory me ek hi baar)
# Yahan shallow jaan-boojhkar: sprite immutable/read-only hai aur share karna memory bachata hai.

# ------------------------------------------------------------
# 7.2 Document templates
# ------------------------------------------------------------
class Resume:
    def __init__(self, name="", sections=None, style=None):
        self.name = name
        self.sections = sections if sections is not None else []
        self.style = style if style is not None else {}

    def __repr__(self):
        return f"Resume({self.name!r}, sections={self.sections}, style={self.style})"

template = Resume(
    sections=["Summary", "Experience", "Education", "Skills"],
    style={"font": "Calibri", "size": 11},
)

amit = copy.deepcopy(template)
amit.name = "Amit"
amit.sections.append("Projects")

riya = copy.deepcopy(template)
riya.name = "Riya"
riya.style["font"] = "Arial"

print(amit)     # Output: Resume('Amit', sections=['Summary', 'Experience', 'Education', 'Skills', 'Projects'], style={'font': 'Calibri', 'size': 11})
print(riya)     # Output: Resume('Riya', sections=['Summary', 'Experience', 'Education', 'Skills'], style={'font': 'Arial', 'size': 11})
print(template) # Output: Resume('', sections=['Summary', 'Experience', 'Education', 'Skills'], style={'font': 'Calibri', 'size': 11})
# Template safe, har resume apna. (Word "Save As", Google Docs "Make a copy", Notion template = Prototype.)

# ------------------------------------------------------------
# 7.3 Config presets
# ------------------------------------------------------------
BASE_CONFIG = {
    "debug": False,
    "db": {"host": "localhost", "port": 5432, "pool": 5},
    "features": ["login", "search"],
}

def make_config(**changes):
    cfg = copy.deepcopy(BASE_CONFIG)                    # base kabhi nahi badalta
    cfg.update(changes)
    return cfg

dev = make_config(debug=True)
prod = make_config(db={"host": "prod-db", "port": 5432, "pool": 50})
dev["features"].append("beta")                          # sirf dev ki list badli

print(dev["debug"], dev["features"])                    # Output: True ['login', 'search', 'beta']
print(prod["db"]["host"], prod["features"])             # Output: prod-db ['login', 'search']
print(BASE_CONFIG["features"], BASE_CONFIG["debug"])    # Output: ['login', 'search'] False
# Agar deepcopy ki jagah BASE_CONFIG.copy() (shallow) hota to dev ke "beta" se prod aur BASE bhi badal jate.

# ------------------------------------------------------------
# 7.4 Aur jagah jahan Prototype dikhta hai
# ------------------------------------------------------------
#   - JavaScript: prototype-based inheritance, Object.create(proto), structuredClone
#   - Unity / Unreal: Prefab / Blueprint instantiate (game object cloning)
#   - Python: copy.copy / copy.deepcopy, dict.copy, dataclasses.replace, pandas df.copy(deep=True)
#   - Java: Cloneable + clone()
#   - Documents / Forms: template se naya document (Word, Google Docs, Notion)
#   - Config / Settings: base profile se dev/staging/prod variants
#   - Undo/Redo: state ka snapshot (Memento ke saath)
#   - Test fixtures: base object clone karke thoda badalna
#   - Graphics editors: shape duplicate (Ctrl+D)


# ============================================================
# 8. Pythonic tareeke
# ============================================================

# ------------------------------------------------------------
# 8.1 dataclasses.replace: frozen dataclass ka clone + badlav
# ------------------------------------------------------------
from dataclasses import dataclass, replace, field

@dataclass(frozen=True)
class Point:
    x: int
    y: int
    label: str = ""

p = Point(1, 2, "origin")
p2 = replace(p, x=10)                                   # clone + x badla
print(p, p2)                                            # Output: Point(x=1, y=2, label='origin') Point(x=10, y=2, label='origin')

# Dhyan: replace() SHALLOW hai. Mutable field ho to share hogi:
@dataclass
class Box:
    name: str
    items: list = field(default_factory=list)

b1 = Box("A", ["x"])
b2 = replace(b1, name="B")
b2.items.append("y")
print(b1.items)                                         # Output: ['x', 'y']   (shared! jaal)
b3 = replace(b1, name="C", items=list(b1.items))        # items ki apni copy do
b3.items.append("z")
print(b1.items)                                         # Output: ['x', 'y']   (ab safe)

# ------------------------------------------------------------
# 8.2 Built-in containers ke apne copy tareeke
# ------------------------------------------------------------
d = {"a": 1}
print(d.copy() == d, d.copy() is d)                     # Output: True False
print({**d, "b": 2})                                    # Output: {'a': 1, 'b': 2}    (copy + extra)
print([*[1, 2], 3])                                     # Output: [1, 2, 3]
# Ye sab SHALLOW hain. Nested mutable ho to copy.deepcopy.

# ------------------------------------------------------------
# 8.3 Pickle trick (deep clone ka purana tareeka)
# ------------------------------------------------------------
import pickle
orig = {"a": [1, 2, 3]}
cl = pickle.loads(pickle.dumps(orig))                   # serialize + deserialize = deep clone
cl["a"].append(4)
print(orig, cl)                                         # Output: {'a': [1, 2, 3]} {'a': [1, 2, 3, 4]}
# Par copy.deepcopy behtar aur saaf hai. Pickle sirf tab (jaise processes ke beech bhejna).

# ------------------------------------------------------------
# 8.4 copy.replace() (Python 3.13+)
# ------------------------------------------------------------
# Python 3.13 me copy.replace(obj, **changes) aaya: dataclass, namedtuple, datetime sab ke liye
# ek hi tareeka (dataclasses.replace ka general roop). Purane Python me dataclasses.replace use karo.
# NamedTuple me hamesha se: p._replace(x=10)
from typing import NamedTuple

class Coord(NamedTuple):
    lat: float
    lon: float

c = Coord(28.6, 77.2)
print(c._replace(lat=19.0))                             # Output: Coord(lat=19.0, lon=77.2)


# ============================================================
# 9. UML diagram
# ============================================================

#      +------------------+                      +----------------------+
#      |     Client       |--------------------->|  <<interface>>       |
#      +------------------+   clone()            |  Prototype           |
#      | operation()      |                      +----------------------+
#      +------------------+                      | + clone(): Prototype |
#               |                                +----------------------+
#               | (optional)                              ^
#               v                                +--------+--------+
#      +------------------+                      |                 |
#      | PrototypeRegistry|            +------------------+ +------------------+
#      +------------------+            | ConcretePrototype1| | ConcretePrototype2|
#      | - items: dict    |            +------------------+ +------------------+
#      | + register(k, p) |            | + clone()        | | + clone()        |
#      | + create(k)      |            |   return copy(self)| |   return copy(self)|
#      +------------------+            +------------------+ +------------------+
#
# Mermaid:
mermaid_prototype = """
classDiagram
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    class ConcretePrototype1 {
        +clone() Prototype
    }
    class ConcretePrototype2 {
        +clone() Prototype
    }
    class PrototypeRegistry {
        -items: dict
        +register(key, prototype)
        +create(key) Prototype
    }
    class Client
    Prototype <|.. ConcretePrototype1
    Prototype <|.. ConcretePrototype2
    PrototypeRegistry o--> Prototype : stores
    Client ..> PrototypeRegistry : uses
"""
print(mermaid_prototype.strip().splitlines()[0])        # Output: classDiagram

# Flow:  setup -> registry.register("goblin", Enemy(...))        (ek baar, mehenga)
#        Client -> registry.create("goblin")                      (prototype.clone())
#        Client -> clone me sirf alag cheezein badalta hai


# ============================================================
# 10. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Mehenge setup ka kharcha ek baar; clone sasta (game objects, bade configs)
#   2. Client concrete class se bandha nahi (sirf clone() jaanta hai)
#   3. Constructor ke lambe parameters nahi: bas clone karke thoda badlo
#   4. Runtime pe naye "types" (registry me register) bina nayi class likhe
#   5. Configured/customized object ki copy (jisko constructor se dobara banana mushkil)
#   6. Subclass ki jagah template + override (class explosion kam)
#
# --- Nuksan ---
#   1. Deep copy mehenga, aur circular references / lock / connection jaise objects me dikkat
#   2. Shallow vs deep ka confusion: shared mutable state ke bugs (sabse common)
#   3. __init__ bypass hota hai (copy ke time call nahi): invariants/counters/registration chuk sakte hain
#   4. clone() har class me sahi implement karni padti hai (subclass bhoole to galat type/state)
#   5. Complex object graph clone karna mushkil (parent links, external resources)
#
# --- Kab USE karein ---
#   [ok] Object banana mehenga hai aur kai similar objects chahiye
#   [ok] Template/preset se thoda badal ke naya object
#   [ok] Runtime pe configure hue object ki copy chahiye
#   [ok] Concrete class ka naam client se chhupana hai
#   [ok] Kai similar subclasses jo sirf data me alag hain (subclass ki jagah prototype)
#   [ok] Undo/redo ya snapshot (state ki copy)
#
# --- Kab NAHI karein ---
#   [x] Object sasta aur chhota hai -> seedha Class() / constructor
#   [x] Object me sockets, files, locks, threads hain (clone karna safe nahi) bina custom __deepcopy__ ke
#   [x] Circular/complex object graph hai aur clone ki zarurat saaf nahi
#   [x] Scratch se step by step banana hai -> Builder
#   [x] Python me dataclasses.replace / dict copy kaafi hai (section 8)


# ============================================================
# 11. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Shallow copy karke socha ki poori copy ho gayi (mutable list/dict shared reh jati hai)
#   2. `b = a` ko copy samajhna (ye sirf naya naam hai)
#   3. List ke slicing / list() / .copy() ko deep samajhna (ye shallow hain)
#   4. dataclasses.replace ko deep samajhna (shallow hai; mutable fields share hoti hain)
#   5. deepcopy me lock/socket/file wale object (TypeError); custom __deepcopy__ likhna
#   6. __deepcopy__ me memo[id(self)] = new bhool jana (circular reference pe infinite loop)
#   7. Prototype ko hi modify kar dena (clone pe kaam karo, prototype ko registry me safe rakho)
#   8. Registry se sidha prototype dena (clone ke bajaye): client use bigaad deta hai
#   9. Soch lena ki clone me __init__ chalega (copy.copy / deepcopy __init__ call nahi karte)
#   10. Bahut bade object graph pe deepcopy ko har frame/loop me chalana (slow)
#
# Interview Q&A:
#   Q1. Prototype pattern kya hai?
#       A: Naya object scratch se banane ke bajaye existing object (prototype) ko clone karna.
#
#   Q2. Kab use karte hain?
#       A: Jab object banana mehenga ho, ya configured object ki copy chahiye, ya concrete class
#          se bachna ho.
#
#   Q3. Shallow copy aur deep copy me farak?
#       A: Shallow: upar ka object naya, andar ke objects ke references wahi (shared). Deep: poora
#          tree recursively copy, andar ke objects bhi naye.
#
#   Q4. Python me kaun si cheezein Prototype ke liye built-in hain?
#       A: copy.copy, copy.deepcopy, dict.copy, dataclasses.replace, NamedTuple._replace.
#
#   Q5. __copy__ aur __deepcopy__ kab likhte hain?
#       A: Jab default copy sahi nahi: lock/connection skip karna, id naya banana, kuch fields share
#          karna, ya copy ke baad extra kaam.
#
#   Q6. memo parameter __deepcopy__ me kyun?
#       A: Circular references aur ek hi object kai jagah ho to ek hi baar copy karne ke liye
#          (infinite recursion se bachata hai, sharing structure bachata hai).
#
#   Q7. Kya copy karte waqt __init__ chalta hai?
#       A: Nahi. copy module naya object bina __init__ banata hai (__reduce_ex__/__new__ se).
#
#   Q8. Prototype Registry kya hai?
#       A: Naam se prototypes store karne wala dictionary; client naam batata hai, registry clone deti hai.
#
#   Q9. Prototype aur Factory me farak?
#       A: Factory class se naya object banata hai. Prototype existing instance ko clone karta hai.
#
#   Q10. Prototype aur Builder me farak?
#        A: Builder scratch se step by step banata hai (file 28). Prototype existing ki copy banata hai.
#
#   Q11. Python me clone ke baad thoda badalna ho to?
#        A: dataclasses.replace(obj, field=new) (shallow dhyan rakho) ya deepcopy karke attribute set karo.
#
#   Q12. Real-world example?
#        A: Unity Prefab, JavaScript prototypes / structuredClone, Word templates, config presets,
#           pandas df.copy(deep=True).


# ============================================================
# Quick Comparison
# ============================================================

# Simple Factory   -> ek function, input se ek object
# Factory Method   -> subclass decide kare, EK product
# Abstract Factory -> factory object, product ki FAMILY, sab match
# Builder          -> ek complex object STEP BY STEP
# Prototype        -> existing object CLONE
# Singleton        -> ek hi instance
#
# Shallow -> upar naya, andar SHARED
# Deep    -> sab kuch naya


# ============================================================
# Quick Revision
# ============================================================

# Prototype
#     -> naya object existing object ko clone karke
#
# Python
#     -> copy.copy (shallow), copy.deepcopy (deep), __copy__/__deepcopy__ (customize)
#
# Shallow jaal
#     -> mutable fields (list/dict/object) SHARED rehti hain
#
# Registry
#     -> naam -> prototype; create() = deepcopy + override
#
# Dhyan
#     -> copy __init__ nahi chalata; lock/connection ke liye custom __deepcopy__; replace() shallow hai
#
# vs Builder
#     -> existing ki copy vs scratch se step by step
#
# Real-world
#     -> game prefabs, document templates, config presets, JS prototypes
#
# Principles
#     -> OCP (naya type = naya prototype), loose coupling


# ============================================================
# Easy Memory Trick
# ============================================================

# Prototype    -> "PHOTOCOPY + THODA BADLAV"
# Builder      -> "SCRATCH SE, STEP BY STEP"
# Shallow      -> "UPAR NAYA, ANDAR SAME (SHARED)"
# Deep         -> "SAB NAYA"
# Assignment   -> "b = a, NAYA NAAM, COPY NAHI"
# Registry     -> "NAAM BATAO, CLONE LO"
# __init__     -> "COPY ME __init__ NAHI CHALTA"
