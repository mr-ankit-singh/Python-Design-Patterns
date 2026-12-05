# Structural Pattern: Flyweight

# Intent (maqsad):
#   Use SHARING to support a very large number of fine-grained objects efficiently.
#   Matlab: Jab lakhon similar objects hon, to unka jo hissa SAME hai (shared, badalta nahi) use ek hi baar
#   rakho aur sab objects me share karo. Jo hissa har object ka alag hai, use bahar se pass karo.
#
# Real life: Printing press ke letter blocks. "A" ka ek hi block, kitabon me hazaaron baar use. Har baar
# naya "A" nahi banate; sirf position (kahan chhapna) alag. Ya: tree forest game me 1 million trees, par
# tree ka model/texture ek hi, har tree ki sirf (x, y, size) alag.
#
# Flyweight = memory bachane ke liye SHARED immutable data. Singleton = poore app ka ek instance.
# Object Pool = exclusive udhaar (ek time par ek client). Flyweight = ek saath kai jagah SHARED (read-only).

'''
  1. Intent aur Problem (lakhon objects, memory fat)
  2. Structure (Flyweight, FlyweightFactory, Context, Client)
  3. Intrinsic vs Extrinsic state
     3.1 Text editor characters example
     3.2 Memory ka asli farak naapna (tracemalloc)
  4. Flyweight factory / cache
     4.1 Factory ka get-or-create
     4.2 Flyweight immutable hona chahiye
     4.3 WeakValueDictionary se factory (unused flyweights apne aap hatein)
  5. Python tools
     5.1 __slots__
     5.2 sys.intern (string interning)
     5.3 functools.lru_cache / cache
     5.4 Small int / string interning (CPython ka built-in flyweight)
     5.5 tuple / frozen dataclass, enum
  6. Real-world examples
     6.1 Text editor characters (upar 3.1)
     6.2 Game particles / tiles
     6.3 Map markers
     6.4 Aur jagah
  7. Flyweight vs Singleton vs Object Pool vs Prototype
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: lakhon objects, har ek me wahi bhari data ---
# Game me 100,000 trees. Har tree ka mesh/texture data (bhari, same) + position/size (chhota, alag).

class TreeBad:
    def __init__(self, x, y, size, species, texture):
        self.x, self.y, self.size = x, y, size              # extrinsic (har tree ka alag)
        self.species = species                              # intrinsic (same species ke sab trees ka same)
        self.texture = texture                              # bhari bytes (har tree ne apni copy rakhi)

TEXTURE = "T" * 10_000                                      # 10 KB ka texture (naqli)
forest_bad = [TreeBad(i, i, 5, "oak", TEXTURE) for i in range(3)]
# Yahan TEXTURE ek hi string object hai (Python reference share karta), par agar har tree texture "load" kare:
forest_bad2 = [TreeBad(i, i, 5, "oak", "T" * 10_000) for i in range(3)]    # har baar nayi string
print(forest_bad2[0].texture is forest_bad2[1].texture)     # Output: False   (3 alag 10KB strings, 30KB)
# 100,000 trees x 10 KB = 1 GB! Jabki texture sirf ek baar (10 KB) kaafi tha.

# NUKSAN:
# 1. Memory phat jati hai: wahi data lakhon baar duplicate
# 2. Object banane aur GC me time (lakhon objects)
# 3. Cache locality kharab, performance girti hai
# 4. Wahi data badalna ho (texture change) to lakhon objects me badlo
#
# Chahiye: same data (intrinsic) ek baar rakho, objects usi ko refer karein. Alag data (extrinsic) bahar se.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Flyweight          : shared object jo INTRINSIC state rakhta hai (immutable, context-independent)
#                        (TreeType: species, texture)
#   FlyweightFactory   : flyweights banata/cache karta hai; same key par wahi object deta hai
#   Context            : object jo EXTRINSIC state (har ka alag: x, y, size) rakhta hai aur flyweight ka
#                        reference (Tree: x, y, size + tree_type)
#   Client             : factory se flyweight leta hai aur context banata hai
#
# Flow:  client -> factory.get("oak") -> (cache me mila ya naya bana) -> TreeType shared
#        client -> Tree(x, y, size, tree_type)  # chhota object, bhari data shared
#
# Do tarah ka state:
#   Intrinsic  : shareable, immutable, object ki "type" jaisa  -> Flyweight ke andar
#   Extrinsic  : har instance ka alag, context par nirbhar     -> Flyweight ke bahar (client/context ke paas),
#                                                                  method call me argument ki tarah pass


# ============================================================
# 3. Intrinsic vs Extrinsic state
# ============================================================

import sys
import tracemalloc

# ------------------------------------------------------------
# 3.1 Text editor characters example
# ------------------------------------------------------------
# Document me 1 million characters. Har character ka: glyph (shape data, bhari), font, size (intrinsic)
# aur row/col position (extrinsic).

class CharStyle:                                    # Flyweight: intrinsic state (immutable)
    __slots__ = ("char", "font", "size", "glyph")

    def __init__(self, char, font, size):
        self.char, self.font, self.size = char, font, size
        self.glyph = f"<glyph {char} {font}-{size}>" * 20       # bhari shape data (naqli)

    def render(self, row, col):                     # extrinsic state ARGUMENT me aati hai
        return f"'{self.char}' at ({row},{col}) in {self.font}-{self.size}"

class StyleFactory:                                 # FlyweightFactory
    def __init__(self):
        self._styles = {}

    def get(self, char, font="Arial", size=12):
        key = (char, font, size)
        if key not in self._styles:                 # pehli baar hi banao
            self._styles[key] = CharStyle(char, font, size)
        return self._styles[key]

    @property
    def count(self):
        return len(self._styles)

factory = StyleFactory()

class Document:                                     # Client / Context: sirf (row, col, flyweight ka reference)
    def __init__(self):
        self.chars = []                             # har entry: (row, col, CharStyle shared)

    def add_text(self, text, row, font="Arial", size=12):
        for col, ch in enumerate(text):
            self.chars.append((row, col, factory.get(ch, font, size)))

    def render_first(self, n):
        return [style.render(r, c) for r, c, style in self.chars[:n]]

doc = Document()
doc.add_text("hello hello hello", row=0)
doc.add_text("hello world", row=1)
print(len(doc.chars), factory.count)                # Output: 28 8
# 28 characters likhe, par unique styles sirf 8 (h, e, l, o, ' ', w, r, d). Baaki sab share hue.
print(doc.render_first(3))                          # Output: ["'h' at (0,0) in Arial-12", "'e' at (0,1) in Arial-12", "'l' at (0,2) in Arial-12"]

# Same character ka flyweight ek hi object hai:
h_positions = [style for _, _, style in doc.chars if style.char == "h"]
print(len(h_positions), all(s is h_positions[0] for s in h_positions))      # Output: 4 True    (4 'h', ek hi object)

# Font alag to alag flyweight (key me font bhi hai):
doc.add_text("hi", row=2, font="Courier", size=10)
print(factory.count)                                # Output: 10         ('h' aur 'i' Courier-10 ke naye)

# Per-character position alag (extrinsic): har 'l' ka (row, col) alag, par glyph data ek hi.
l_rendered = [style.render(r, c) for r, c, style in doc.chars if style.char == "l"][:3]
print(l_rendered)
# Output: ["'l' at (0,2) in Arial-12", "'l' at (0,3) in Arial-12", "'l' at (0,8) in Arial-12"]

# ------------------------------------------------------------
# 3.2 Memory ka asli farak naapna (tracemalloc)
# ------------------------------------------------------------
# Bina flyweight: har character apna CharStyle. Flyweight ke saath: shared.
def build_without(n):
    return [CharStyle("a", "Arial", 12) for _ in range(n)]       # n alag objects (har ek ka glyph bhari)

def build_with(n):
    f = StyleFactory()
    return [f.get("a", "Arial", 12) for _ in range(n)]           # sab ek hi object

N = 2000
tracemalloc.start()
without = build_without(N)
mem_without = tracemalloc.get_traced_memory()[0]
del without
tracemalloc.stop()

tracemalloc.start()
with_fw = build_with(N)
mem_with = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()

print(len({id(x) for x in with_fw}), "object shared")       # Output: 1 object shared
print(mem_without > 50 * mem_with)                          # Output: True     (flyweight me bahut kam memory)
print(f"~{mem_without // mem_with}x se zyada bachat" if mem_without > 50 * mem_with else "bachat kam")
# Output: ~56x se zyada bachat   (exact number machine par alag; 50x+ bachat dikhegi)
# (Dhyan: tracemalloc ke numbers machine/Python version par badalte hain, isliye exact value par bharosa mat karo,
#  sirf ratio / comparison dekho.)


# ============================================================
# 4. Flyweight factory / cache
# ============================================================

# ------------------------------------------------------------
# 4.1 Factory ka get-or-create
# ------------------------------------------------------------
# Forest example: TreeType flyweight, Tree context, factory se shared types.

class TreeType:                                     # Flyweight
    created = 0
    def __init__(self, species, color, texture):
        TreeType.created += 1
        self.species, self.color, self.texture = species, color, texture

    def draw(self, x, y, size):                     # extrinsic state argument me
        return f"{self.species}({self.color}) tree at ({x},{y}) size={size}"

class TreeFactory:
    _types = {}

    @classmethod
    def get_type(cls, species, color, texture):
        key = (species, color, texture)
        if key not in cls._types:
            cls._types[key] = TreeType(species, color, texture)
        return cls._types[key]

class Tree:                                         # Context (chhota: sirf extrinsic + reference)
    __slots__ = ("x", "y", "size", "type")
    def __init__(self, x, y, size, tree_type):
        self.x, self.y, self.size, self.type = x, y, size, tree_type
    def draw(self):
        return self.type.draw(self.x, self.y, self.size)

class Forest:
    def __init__(self): self.trees = []
    def plant(self, x, y, size, species, color, texture):
        self.trees.append(Tree(x, y, size, TreeFactory.get_type(species, color, texture)))
    def draw(self):
        return [t.draw() for t in self.trees]

forest = Forest()
for i in range(1000):                               # 1000 trees: 600 oak + 400 pine
    if i % 5 < 3:
        forest.plant(i, i * 2, 5 + i % 3, "oak", "green", "OAK_TEXTURE" * 100)
    else:
        forest.plant(i, i * 2, 8, "pine", "dark-green", "PINE_TEXTURE" * 100)

print(len(forest.trees), TreeType.created)          # Output: 1000 2
print(forest.draw()[0])                             # Output: oak(green) tree at (0,0) size=5
print(forest.draw()[3])                             # Output: pine(dark-green) tree at (3,6) size=8
print(forest.trees[0].type is forest.trees[1].type, forest.trees[0].type is forest.trees[3].type)
# Output: True False    (oak sab share, pine alag type)
# 1000 trees, par bhari data sirf 2 jagah (TreeType). Har Tree me sirf x, y, size + ek reference.

# ------------------------------------------------------------
# 4.2 Flyweight immutable hona chahiye
# ------------------------------------------------------------
# Flyweight shared hai: agar koi ek context uska state badal de, to SAB ko dikhega (bug).
class MutableStyle:
    def __init__(self, color): self.color = color

shared = MutableStyle("red")
shape_a, shape_b = shared, shared                   # dono ne share kiya
shape_a.color = "blue"                              # ek ne badla
print(shape_b.color)                                # Output: blue      (BUG: doosre ka bhi badal gaya!)

# Fix: flyweight immutable banao (frozen dataclass / __slots__ + read-only / namedtuple)
from dataclasses import dataclass, FrozenInstanceError

@dataclass(frozen=True)
class FrozenStyle:
    color: str
    font: str = "Arial"

fs = FrozenStyle("red")
try:
    fs.color = "blue"
except FrozenInstanceError:
    print("flyweight frozen: badal nahi sakte")     # Output: flyweight frozen: badal nahi sakte
# Badalna ho to naya flyweight lo (factory se): FrozenStyle("blue") -> naya key, naya (ya cache wala) object.
# Frozen dataclass hashable bhi hai (dict key ban sakta hai):
print(hash(FrozenStyle("red")) == hash(FrozenStyle("red")))     # Output: True

# ------------------------------------------------------------
# 4.3 WeakValueDictionary se factory (unused flyweights apne aap hatein)
# ------------------------------------------------------------
# Normal dict factory flyweights ko hamesha zinda rakhta hai (kabhi use na ho tab bhi). Agar flyweights
# bahut ho sakte hain (alag alag keys), to WeakValueDictionary: koi use na kare to cache se apne aap hat jaye.
import weakref
import gc

class Glyph:
    def __init__(self, ch): self.ch = ch

class WeakGlyphFactory:
    def __init__(self):
        self._cache = weakref.WeakValueDictionary()

    def get(self, ch):
        g = self._cache.get(ch)
        if g is None:
            g = Glyph(ch)
            self._cache[ch] = g
        return g

    def __len__(self): return len(self._cache)

wf = WeakGlyphFactory()
g1, g2 = wf.get("a"), wf.get("a")
print(g1 is g2, len(wf))                            # Output: True 1
del g1, g2
gc.collect()
print(len(wf))                                      # Output: 0       (kisi ke paas nahi bacha, cache se hat gaya)


# ============================================================
# 5. Python tools
# ============================================================

# ------------------------------------------------------------
# 5.1 __slots__
# ------------------------------------------------------------
# Normal object me har instance ka __dict__ (bada). __slots__ se fixed fields, __dict__ nahi: memory kam.
# Jab lakhon CONTEXT objects hon (Tree jaisa chhota), __slots__ lagao. (Flyweight ka partner.)

class PlainPoint:
    def __init__(self, x, y): self.x, self.y = x, y

class SlotPoint:
    __slots__ = ("x", "y")
    def __init__(self, x, y): self.x, self.y = x, y

pp, sp = PlainPoint(1, 2), SlotPoint(1, 2)
print(hasattr(pp, "__dict__"), hasattr(sp, "__dict__"))     # Output: True False
print(sys.getsizeof(pp) + sys.getsizeof(pp.__dict__) > sys.getsizeof(sp))      # Output: True   (slots chhota)

try:
    sp.z = 3                                        # fixed fields ke bahar attribute nahi
except AttributeError:
    print("slots me naya attribute nahi jod sakte") # Output: slots me naya attribute nahi jod sakte

# 1 lakh points ka comparison
tracemalloc.start()
plain = [PlainPoint(i, i) for i in range(100_000)]
m_plain = tracemalloc.get_traced_memory()[0]
del plain
tracemalloc.stop()
tracemalloc.start()
slotted = [SlotPoint(i, i) for i in range(100_000)]
m_slot = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()
print(m_slot < m_plain)                             # Output: True     (slots me kam memory)
# Dhyan: __slots__ se inheritance/dynamic attributes/pickling me limits; sirf zarurat me lagao.
# (Python 3.10+: @dataclass(slots=True) se bhi.)

# ------------------------------------------------------------
# 5.2 sys.intern (string interning)
# ------------------------------------------------------------
# Same value ki strings ek hi memory object ban jati hain (flyweight). Comparison `is` se O(1) ho sakta hai.
a = "".join(["hel", "lo wor", "ld"])                # runtime pe banayi (alag objects)
b = "".join(["hello ", "world"])
print(a == b, a is b)                               # Output: True False    (value same, object alag)

ia, ib = sys.intern(a), sys.intern(b)
print(ia is ib)                                     # Output: True          (ab ek hi object)
# Kab: bahut saari repeated strings (dict keys, tokens, column names, log levels). Memory bachti + `is` compare.
# Python khud: identifiers (variable/attribute naam), kai constants intern karta hai.

# ------------------------------------------------------------
# 5.3 functools.lru_cache / cache
# ------------------------------------------------------------
# Factory ka chhota roop: same arguments par wahi object (flyweight factory = cache).
from functools import cache

@cache
def get_color(r, g, b):                             # Flyweight factory ek decorator me
    return FrozenStyle(f"#{r:02x}{g:02x}{b:02x}")

c1, c2, c3 = get_color(255, 0, 0), get_color(255, 0, 0), get_color(0, 255, 0)
print(c1 is c2, c1 is c3)                           # Output: True False
print(c1.color, get_color.cache_info().hits)        # Output: #ff0000 1
# Dhyan: @cache unbounded (memory badhti); lru_cache(maxsize=...) se limit; arguments hashable hone chahiye.

# ------------------------------------------------------------
# 5.4 Small int / string interning (CPython ka built-in flyweight)
# ------------------------------------------------------------
# CPython -5 se 256 tak ke ints ke objects pehle se banake share karta hai (flyweight!).
x, y = int("100"), int("100")
print(x is y)                                       # Output: True     (small int cached: same object)
big1, big2 = int("1000"), int("1000")
print(big1 is big2, big1 == big2)                   # Output: False True  (bade ints har baar naye, CPython detail)
# Dhyan: ye CPython ka implementation detail hai. Kabhi bhi `is` se numbers/strings compare mat karo (== use karo).
# Yehi cheez: True/False/None singletons, empty tuple (), single-character strings, kai short strings.
print(tuple() is tuple(), None is None)             # Output: True True

# ------------------------------------------------------------
# 5.5 tuple / frozen dataclass / enum
# ------------------------------------------------------------
# Immutable value objects flyweight ke liye ideal (shareable, hashable):
#   tuple, frozenset, str, int, frozen dataclass, namedtuple, enum members.
from enum import Enum

class Suit(Enum):                                   # Enum members = singletons/flyweights
    HEARTS = "H"
    SPADES = "S"

class Card:
    __slots__ = ("rank", "suit")
    def __init__(self, rank, suit):
        self.rank, self.suit = rank, suit           # suit shared enum member (flyweight)

deck = [Card(r, s) for s in Suit for r in range(1, 14)]
print(len(deck), deck[0].suit is deck[12].suit)     # Output: 26 True     (13 cards ne ek hi Suit.HEARTS share kiya)


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 Text editor characters (upar 3.1)
# ------------------------------------------------------------
# Word/Google Docs/VS Code: har character ka glyph/style flyweight, position document me.
# (GoF ka classic example.)

# ------------------------------------------------------------
# 6.2 Game particles / tiles
# ------------------------------------------------------------
# Tilemap: 100x100 = 10,000 tiles, par tile types sirf 4 (grass, water, rock, sand). Har tile = type ka reference.
class TileType:
    def __init__(self, name, walkable, sprite):
        self.name, self.walkable, self.sprite = name, walkable, sprite   # intrinsic: shared

TILE_TYPES = {
    "G": TileType("grass", True, "GRASS_SPRITE" * 50),
    "W": TileType("water", False, "WATER_SPRITE" * 50),
    "R": TileType("rock", False, "ROCK_SPRITE" * 50),
    "S": TileType("sand", True, "SAND_SPRITE" * 50),
}

layout = ["GGGWW",
          "GRGWW",
          "SSGGG"]
grid = [[TILE_TYPES[ch] for ch in row] for row in layout]    # 15 tiles, 4 flyweights
print(sum(len(r) for r in grid), len({id(t) for r in grid for t in r}))       # Output: 15 4
print([[t.name[0] for t in row] for row in grid])
# Output: [['g', 'g', 'g', 'w', 'w'], ['g', 'r', 'g', 'w', 'w'], ['s', 's', 'g', 'g', 'g']]
print(grid[1][1].walkable, grid[0][0].walkable)                               # Output: False True

# Particles: ek bullet/spark ka shared type (sprite, color, damage); har particle ka (x, y, velocity).
class ParticleType:
    __slots__ = ("sprite", "color")
    def __init__(self, sprite, color): self.sprite, self.color = sprite, color

SPARK = ParticleType("spark.png", "yellow")

class Particle:
    __slots__ = ("x", "y", "vx", "vy", "type")
    def __init__(self, x, y, vx, vy): self.x, self.y, self.vx, self.vy, self.type = x, y, vx, vy, SPARK
    def update(self): self.x += self.vx; self.y += self.vy

ps = [Particle(0, 0, i, 1) for i in range(1000)]
for p in ps: p.update()
print(ps[10].x, ps[10].y, ps[10].type.color)        # Output: 10 1 yellow
print(len({id(p.type) for p in ps}))                # Output: 1       (1000 particles, ek hi ParticleType)

# ------------------------------------------------------------
# 6.3 Map markers
# ------------------------------------------------------------
# Map par 50,000 restaurant markers, par icon types kuch hi (restaurant, atm, hospital). Icon (bhari image)
# flyweight, marker ka sirf (lat, lng, name).
class MarkerIcon:
    cache = {}
    def __init__(self, kind): self.kind, self.image = kind, f"<{kind}.png bytes>" * 100
    @classmethod
    def get(cls, kind):
        if kind not in cls.cache:
            cls.cache[kind] = cls(kind)
        return cls.cache[kind]

class Marker:
    __slots__ = ("lat", "lng", "name", "icon")
    def __init__(self, lat, lng, name, kind):
        self.lat, self.lng, self.name = lat, lng, name
        self.icon = MarkerIcon.get(kind)

markers = [Marker(28.0 + i / 1000, 77.0, f"place{i}", "restaurant" if i % 3 else "atm") for i in range(9)]
print(len(markers), sorted(MarkerIcon.cache))       # Output: 9 ['atm', 'restaurant']

# ------------------------------------------------------------
# 6.4 Aur jagah jahan Flyweight dikhta hai
# ------------------------------------------------------------
#   - Python: small int / string interning, sys.intern, True/False/None, enum members, __slots__,
#             functools.cache for flyweight factories, tuple/frozenset, re module compiled pattern cache
#   - Strings: Java String pool, .NET string interning
#   - Graphics/UI: glyph caching (fonts), icon/sprite caches, CSS styles, browser image cache
#   - Games: tiles, particles, tree/grass models (instancing: ek mesh, hazaaron transforms), bullets
#   - Data: pandas Categorical (repeated strings ko integer codes + ek category table me), string dtype
#   - Databases: normalization (repeated values ek table me, foreign key reference)
#   - Java: Integer.valueOf (-128..127 cache), Boolean.valueOf
#   - GIS/maps: marker icons, tile caches
#
# re module: compiled regex ka internal cache = Flyweight factory
import re
p1 = re.compile(r"\d+")
p2 = re.compile(r"\d+")
print(p1 is p2)                                     # Output: True      (re ne same pattern ka compiled object share kiya)

# pandas Categorical idea (pandas bina) manual:
colors = ["red", "green", "red", "red", "green", "blue"] * 1000
categories = sorted(set(colors))                    # unique values EK baar
codes = [categories.index(c) for c in colors[:6]]   # har entry sirf ek chhota integer code
print(categories, codes)                            # Output: ['blue', 'green', 'red'] [2, 1, 2, 2, 1, 0]
# 6000 strings ki jagah 3 strings + 6000 chhote ints. Yehi flyweight idea (intrinsic = category table).


# ============================================================
# 7. Flyweight vs Singleton vs Object Pool vs Prototype
# ============================================================

# | Point          | Flyweight                         | Singleton                | Object Pool                     | Prototype                     |
# |----------------|-----------------------------------|--------------------------|----------------------------------|--------------------------------|
# | Maqsad         | Memory bachana (share)            | EK instance (control)    | Mehenga object REUSE             | Existing ko CLONE              |
# | Kitne objects  | Kai flyweights (har key ka ek)    | Sirf ek                  | N objects                        | Naye clones (kai)              |
# | Sharing        | Kai clients ek SAATH share        | Sab ek hi share          | Ek time par EK client (exclusive)| Share nahi, copy               |
# | Mutable?       | NAHI (immutable intrinsic)        | Aksar mutable            | Mutable (reset karte hain)       | Mutable (copy ka apna)         |
# | State          | Intrinsic shared + extrinsic bahar| Poora state ek jagah     | Pura state, reset hota           | Poora state copy hota          |
# | Factory        | Haan (get-or-create by key)       | Haan (getInstance)       | Haan (acquire/release)           | Registry (optional)            |
# | Example        | Text glyphs, tiles, interned str  | Config, logger           | DB connections, threads          | Game enemy template            |
#
# Ek line: Flyweight = "ek hi cheez sab share karein (read-only)". Pool = "udhaar lo, wapas karo".
#          Singleton = "poore program me ek hi". Prototype = "photocopy".
# Flyweight factory ko Multiton (key -> ek instance, file 32) bhi kaha ja sakta hai.

# Code me farak:
class Fly:                                          # flyweight: kai clients ek saath share (read-only)
    def __init__(self, v): self.v = v

fly = Fly("x")
users = [fly, fly, fly]                             # sab ek saath same object use kar rahe
print(all(u is fly for u in users))                 # Output: True

import queue
pool = queue.LifoQueue()
for _ in range(2): pool.put(Fly("conn"))
c_a = pool.get()                                    # pool: ek time par ek client ke paas (exclusive)
c_b = pool.get()
print(c_a is c_b, pool.qsize())                     # Output: False 0    (do clients, alag objects; pool khali)
pool.put(c_a); pool.put(c_b)                        # wapas (release)


# ============================================================
# 8. UML diagram
# ============================================================

#      +----------+        +---------------------+
#      |  Client  |------->|  FlyweightFactory   |
#      +----------+        +---------------------+
#            |             | - cache: dict       |
#            |             | + getFlyweight(key) |
#            |             +---------------------+
#            |                       | creates / returns shared
#            v                       v
#      +----------------+   +----------------------+
#      |   Context      |-->|     Flyweight        |
#      +----------------+   +----------------------+
#      | - extrinsic    |   | - intrinsic (shared) |
#      | - flyweight    |   | + operation(extrinsic)|
#      +----------------+   +----------------------+
#                                    ^
#                         +----------+-----------+
#                         | ConcreteFlyweight    |
#                         +----------------------+
#
# Mermaid:
mermaid_flyweight = """
classDiagram
    class FlyweightFactory {
        -cache: dict
        +getFlyweight(key) Flyweight
    }
    class Flyweight {
        -intrinsicState
        +operation(extrinsicState)
    }
    class Context {
        -extrinsicState
        -flyweight: Flyweight
        +operation()
    }
    class Client
    FlyweightFactory o--> Flyweight : cache
    Context --> Flyweight : shares
    Client ..> FlyweightFactory : getFlyweight
    Client ..> Context : creates
"""
print(mermaid_flyweight.strip().splitlines()[0])    # Output: classDiagram

# Flow:  client -> factory.get(key) -> shared flyweight (cache hit ya naya)
#        client -> context(extrinsic, flyweight) -> context.operation() -> flyweight.operation(extrinsic)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Memory me bahut bachat (lakhon objects me bhari shared data ek baar)
#   2. Kam objects = kam GC pressure, behtar cache locality
#   3. Shared data ek jagah: badalna (texture update) ek jagah
#   4. Object creation tez (flyweight pehle se bana, sirf chhota context banta)
#   5. `is` se tez comparison (interned flyweights)
#
# --- Nuksan ---
#   1. Complexity: intrinsic/extrinsic ka alag karna, factory, context
#   2. Extrinsic state ko har method call me pass karna ya store karna padta (CPU vs memory trade-off)
#   3. Flyweight immutable hona zaruri; mutable hua to shared-state bug
#   4. Code padhna mushkil (data do jagah bikhra)
#   5. Factory/cache khud memory leak ho sakta (kabhi na hatne wale flyweights): WeakValueDictionary / LRU
#   6. Thread-safety (factory ka get-or-create race, mutable shared state)
#   7. Chhote number of objects par faida nahi (sirf complexity)
#
# --- Kab USE karein ---
#   [ok] Bahut saare (lakhs) similar objects, aur memory problem hai (measure karke!)
#   [ok] Object ka bada hissa shareable aur immutable hai (intrinsic)
#   [ok] Extrinsic state chhota ya bahar se derive ho sakta hai
#   [ok] Objects identity par nirbhar nahi (== kaafi, `is` ki zarurat nahi)
#
# --- Kab NAHI karein ---
#   [x] Objects kam hain (hazaar se kam): premature optimization
#   [x] Har object ka state mostly UNIQUE (share karne ko kuch nahi)
#   [x] Objects mutable hain aur har ek ko apna state badalna hai
#   [x] Memory problem hai hi nahi (pehle profile: tracemalloc / memory_profiler)
#   [x] Exclusive use chahiye (ek time par ek client) -> Object Pool
#   [x] Sirf ek instance chahiye -> Singleton / module
#   [x] Python me __slots__ / interning / lru_cache se hi kaam chal jaye


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Flyweight ko mutable rakhna (ek client ka badlav sab ko dikhta hai)
#   2. Intrinsic/extrinsic galat baantna (extrinsic ko flyweight me daal diya = share hi nahi hota)
#   3. Factory bhool jana: `Flyweight(...)` seedha banana (sharing nahi hoti)
#   4. Factory cache ko hamesha growing chhodna (memory leak): LRU / WeakValueDictionary
#   5. Memory naape bina optimize karna (premature)
#   6. `is` se numbers/strings compare karna (CPython interning par bharosa): == use karo
#   7. Flyweight aur Singleton/Pool/Prototype ko ek samajhna
#   8. __slots__ lagake inheritance/weakref/pickle ki dikkat bhool jana
#   9. Thread-safe factory na banana (do thread ek hi key ke do flyweights bana dein)
#   10. Extrinsic state ko flyweight ke andar cache kar dena (phir shared state bug)
#   11. Flyweight ko equality ke liye __eq__/__hash__ define na karna jab dict key banana ho
#   12. Bahut chhote immutable objects (int, str) ke liye khud ka flyweight (Python already intern karta hai)
#
# Interview Q&A:
#   Q1. Flyweight pattern kya hai?
#       A: Bahut saare similar objects ki memory bachane ke liye unka common (intrinsic, immutable) state share
#          karna, aur alag (extrinsic) state bahar se pass karna.
#
#   Q2. Intrinsic aur extrinsic state?
#       A: Intrinsic: shareable, immutable, context-independent (flyweight ke andar). Extrinsic: har use ka alag,
#          context-dependent (client/context ke paas, method argument).
#
#   Q3. Flyweight Factory ka kaam?
#       A: Key ke hisaab se get-or-create: pehle se hai to wahi shared flyweight, warna naya bana ke cache.
#
#   Q4. Flyweight aur Singleton me farak?
#       A: Singleton: poori class ka EK instance. Flyweight: kai flyweights (har key ka ek), memory ke liye share.
#
#   Q5. Flyweight aur Object Pool me farak?
#       A: Flyweight: kai clients ek saath SHARE (read-only/immutable). Pool: ek time par ek client ke paas
#          (exclusive), phir wapas.
#
#   Q6. Flyweight aur Prototype me farak?
#       A: Prototype copy banata hai (alag objects). Flyweight copy nahi, share karta hai.
#
#   Q7. Python me built-in flyweights?
#       A: Small ints (-5..256), string interning, True/False/None, enum members, empty tuple, re compile cache.
#
#   Q8. __slots__ ka Flyweight se rishta?
#       A: Alag cheez par saath kaam karta: Flyweight shared data bachata; __slots__ har chhote context object
#          ki per-instance overhead (__dict__) bachata.
#
#   Q9. Kab Flyweight lagayein?
#       A: Lakhon similar objects, bhari shared immutable data, aur memory ek asli problem (profiling se confirm).
#
#   Q10. Flyweight ka trade-off?
#        A: Memory bachti hai par CPU/complexity badhti hai (extrinsic state pass/compute, factory lookup).
#
#   Q11. Real-world examples?
#        A: Text editor glyphs, game tiles/particles/trees, Java Integer cache, string interning,
#           pandas Categorical, map marker icons.
#
#   Q12. Flyweight SOLID ka kaun sa principle?
#        A: Mukhya roop se resource efficiency; SRP (state ko intrinsic/extrinsic me baantna) aur
#           factory ke zariye creation control.


# ============================================================
# Quick Comparison
# ============================================================

# Flyweight  -> lakhon similar objects ka SHARED immutable data (memory bachao)
# Singleton  -> poori class ka EK instance
# Object Pool-> exclusive udhaar/wapas (mehenga object reuse)
# Prototype  -> existing ka CLONE (alag copies)
# Multiton   -> key ke hisaab se ek instance (flyweight factory ka roop)
# Composite  -> tree; Flyweight aksar iske leaves ko share karta hai
#
# Flyweight = "ek hi block, hazaaron jagah"


# ============================================================
# Quick Revision
# ============================================================

# Flyweight
#     -> similar objects ka common (intrinsic, immutable) state share, extrinsic bahar se
#
# Participants
#     -> Flyweight, FlyweightFactory, Context, Client
#
# Python
#     -> __slots__, sys.intern, functools.cache, frozen dataclass/tuple/enum, WeakValueDictionary,
#        small int / str interning (CPython)
#
# Dhyan
#     -> flyweight immutable, factory se hi lo, cache growth (weakref/LRU), `is` se compare mat karo,
#        pehle profile karo (tracemalloc)
#
# Real-world
#     -> text glyphs, game tiles/particles/trees, Java Integer cache, pandas Categorical, map icons
#
# vs Singleton/Pool
#     -> kai share (read-only) vs ek instance vs exclusive udhaar
#
# Trade-off
#     -> memory bachat vs complexity/CPU


# ============================================================
# Easy Memory Trick
# ============================================================

# Flyweight     -> "EK HI BLOCK, HAZAAR JAGAH (SHARE)"
# Intrinsic     -> "SHARED, IMMUTABLE, ANDAR"
# Extrinsic     -> "ALAG-ALAG, BAHAR SE, ARGUMENT ME"
# Factory       -> "GET-OR-CREATE (KEY SE)"
# Immutable     -> "SHARE KARO TO BADLO MAT"
# Pool vs Fly   -> "POOL = UDHAAR (EXCLUSIVE), FLY = SAB SAATH (SHARE)"
# Python        -> "__slots__ + intern + cache + frozen"
# Pehle         -> "PROFILE KARO, PHIR OPTIMIZE"
