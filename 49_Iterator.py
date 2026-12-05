# Behavioral Pattern: Iterator (🐍 Python ka built-in pattern)

# Intent (maqsad):
#   Provide a way to ACCESS the elements of an aggregate object SEQUENTIALLY without exposing its
#   UNDERLYING REPRESENTATION.
#   Matlab: Kisi bhi collection (list, tree, file, DB result, API pages) ke elements ek-ek karke do, bina ye bataye
#   ki andar wo kaise rakhe hain (array, linked list, tree, network). Client sirf "agla do" bole.
#
# Real life: Kitab ke pages palatna. Kitab andar se kaise bindi hai (glue/stitching) tumhe farak nahi padta;
# bas "agla page". Ya: Spotify "next song", TV channel ka remote "next channel", bank ka token system (agla number).
#
# Python me Iterator pattern language me hi built-in hai: for loop, comprehensions, unpacking, sum(), list(),
# sorted() sab iterator protocol par chalte hain. Generators (yield) isko likhna bahut aasan bana dete hain.
#
# Iterator = elements ek-ek karke (traversal alag). Composite = tree structure. Visitor = elements par operation.

'''
  1. Intent aur Problem (client collection ka andar jaane)
  2. Structure (Iterable/Aggregate, Iterator, Client)
  3. Iterator protocol (__iter__, __next__)
     3.1 Class-based iterator
     3.2 for loop andar se kaise chalta hai
     3.3 Ek collection, kai tarah ke traversal
  4. Iterable vs Iterator
     4.1 Farak aur gotcha (iterator ek baar ka)
     4.2 Reusable iterable (har baar naya iterator)
     4.3 iter(callable, sentinel), __getitem__ wala purana protocol
  5. Generators (Python ka built-in iterator pattern)
     5.1 yield, generator expression
     5.2 yield from, tree traversal
     5.3 State preserve, send/close
  6. itertools, lazy evaluation, infinite iterators
     6.1 Infinite iterators (count, cycle, repeat) + islice
     6.2 Slicing / filtering / combining
     6.3 Generator pipeline (memory-efficient)
  7. Real-world examples
     7.1 for loop, file reading
     7.2 DB cursors (sqlite3)
     7.3 Pagination (API pages)
     7.4 Tree traversal, os.walk / pathlib
     7.5 Async iterators (async for)
     7.6 Aur jagah
  8. Internal vs External iterators, reversed, robustness
  9. UML diagram
  10. Fayde-Nuksan, kab use karein / kab nahi
  11. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: client ko collection ka internal structure pata hona chahiye ---
class PlaylistBad:
    def __init__(self):
        self.songs = ["Song A", "Song B", "Song C"]           # internal: list

pl = PlaylistBad()
i = 0
while i < len(pl.songs):                                      # client ne internal list aur index use kiya
    print(pl.songs[i]); i += 1
# Output:
# Song A
# Song B
# Song C

# Kal Playlist ka internal linked list/tree/DB ban gaya to client ka har loop tut jayega.
class Node:
    def __init__(self, v): self.v, self.next = v, None
class LinkedPlaylistBad:
    def __init__(self):
        self.head = Node("Song A"); self.head.next = Node("Song B"); self.head.next.next = Node("Song C")

lp = LinkedPlaylistBad()
n = lp.head
while n:                                                      # ab loop alag (.next), upar wala bekaar
    print(n.v); n = n.next
# Output:
# Song A
# Song B
# Song C

# NUKSAN:
# 1. Client internal representation (list/index/.next) par depend: representation badla to har client tuta
# 2. Har collection ka traversal code alag (list: index, linked list: next, tree: recursion, DB: cursor)
# 3. Traversal ka logic client me bikhra (duplicate), alag-alag traversal order (aage/peeche/filter) mushkil
# 4. Ek saath do alag traversal (do independent positions) mushkil
#
# Chahiye: collection khud bataye "ye lo iterator", aur sab "next()" se chale: representation ki parwah kiye bina.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Iterable (Aggregate) : collection jo iterator dene ka wada karti hai (__iter__() ya create_iterator())
#   Iterator             : traversal ki state (kahan tak pahunche) rakhta hai; next() deta hai; khatam par signal
#   ConcreteIterable     : asli collection (list, tree, file)
#   ConcreteIterator     : ek tarah ke traversal ka implementation (forward, reverse, filtered)
#   Client               : sirf Iterable aur Iterator ke interface se kaam karta hai
#
# Flow:  it = collection.__iter__() -> next(it) -> next(it) -> ... -> StopIteration (khatam)
#
# Python protocol:
#   iterable  : __iter__() method jo ek iterator deta
#   iterator  : __next__() method (agla element ya StopIteration) + __iter__() jo khud ko deta
#   for x in obj:  ==  it = iter(obj); while True: try: x = next(it) except StopIteration: break


# ============================================================
# 3. Iterator protocol (__iter__, __next__)
# ============================================================

# ------------------------------------------------------------
# 3.1 Class-based iterator
# ------------------------------------------------------------
class Countdown:                                    # Iterator
    def __init__(self, start):
        self.current = start

    def __iter__(self):
        return self                                 # iterator khud ko return karta

    def __next__(self):
        if self.current <= 0:
            raise StopIteration                     # khatam ka signal
        value = self.current
        self.current -= 1
        return value

print(list(Countdown(5)))                           # Output: [5, 4, 3, 2, 1]
for n in Countdown(3):
    print(n, end=" ")                               # Output: 3 2 1
print()
print(sum(Countdown(4)), max(Countdown(4)), sorted(Countdown(3)))     # Output: 10 4 [1, 2, 3]
a, b, c = Countdown(3)                              # unpacking bhi iterator protocol
print(a, b, c)                                      # Output: 3 2 1
print(3 in Countdown(5))                            # Output: True        (in operator bhi iterate karta)

# ------------------------------------------------------------
# 3.2 for loop andar se kaise chalta hai
# ------------------------------------------------------------
it = iter(Countdown(2))                             # for loop pehle iter() bulata
print(next(it))                                     # Output: 2
print(next(it))                                     # Output: 1
try:
    next(it)
except StopIteration:
    print("StopIteration: khatam")                  # Output: StopIteration: khatam
print(next(it, "default"))                          # Output: default      (next ka default: exception ki jagah)

# for loop ka manual roop:
result = []
_it = iter([10, 20, 30])
while True:
    try:
        x = next(_it)
    except StopIteration:
        break
    result.append(x * 2)
print(result)                                       # Output: [20, 40, 60]

# ------------------------------------------------------------
# 3.3 Ek collection, kai tarah ke traversal
# ------------------------------------------------------------
class Playlist:                                     # Iterable (collection)
    def __init__(self, *songs): self._songs = list(songs)

    def __iter__(self):                             # default: aage se
        return iter(self._songs)

    def __reversed__(self):                         # reversed(p) ke liye
        return iter(reversed(self._songs))

    def shuffled(self, seed=0):                     # alag traversal: alag iterator
        import random
        songs = self._songs[:]
        random.Random(seed).shuffle(songs)
        return iter(songs)

    def every_other(self):
        return iter(self._songs[::2])

    def matching(self, word):                       # filtered traversal (generator expression)
        return (s for s in self._songs if word in s)

p = Playlist("Rock A", "Pop B", "Rock C", "Jazz D", "Pop E")
print(list(p))                                      # Output: ['Rock A', 'Pop B', 'Rock C', 'Jazz D', 'Pop E']
print(list(reversed(p)))                            # Output: ['Pop E', 'Jazz D', 'Rock C', 'Pop B', 'Rock A']
print(list(p.every_other()))                        # Output: ['Rock A', 'Rock C', 'Pop E']
print(list(p.matching("Pop")))                      # Output: ['Pop B', 'Pop E']
print(sorted(p.shuffled(1)) == sorted(p))           # Output: True        (shuffle me wahi gaane, alag order)

# Do independent iterator ek saath (har ek ki apni position):
it1, it2 = iter(p), iter(p)
print(next(it1), next(it1), next(it2))              # Output: Rock A Pop B Rock A
# Playlist andar list rakhe ya DB, client ko farak nahi: `for song in p`.


# ============================================================
# 4. Iterable vs Iterator
# ============================================================

# ------------------------------------------------------------
# 4.1 Farak aur gotcha (iterator ek baar ka)
# ------------------------------------------------------------
#   Iterable : jis par for chal sake: iter(x) kaam kare (list, str, dict, set, file, range, generator...).
#              Baar-baar iterate ho sakta (aam taur par).
#   Iterator : traversal ki STATE rakhta: next() chalta. EK BAAR khatam to khatam (exhausted).
#              Har iterator iterable bhi hai (__iter__ khud ko deta), par har iterable iterator nahi.
nums = [1, 2, 3]                                    # iterable (list)
print(iter(nums) is iter(nums))                     # Output: False       (har iter() naya iterator)
nit = iter(nums)                                    # iterator
print(iter(nit) is nit)                             # Output: True        (iterator ka iter() khud)
print(hasattr(nums, "__next__"), hasattr(nit, "__next__"))       # Output: False True

# Gotcha: iterator ek baar ke baad khali
gen = (x * x for x in range(4))
print(list(gen))                                    # Output: [0, 1, 4, 9]
print(list(gen))                                    # Output: []       (khatam: dobara khali!)
mapped = map(str, [1, 2])
print(list(mapped), list(mapped))                   # Output: ['1', '2'] []
# map/filter/zip/enumerate/generator sab iterators: ek baar. List (iterable) baar-baar.

# File bhi iterator: ek baar padh liya to seek(0) karna padta
import io
f = io.StringIO("a\nb\nc\n")
print(list(f), list(f))                             # Output: ['a\n', 'b\n', 'c\n'] []
f.seek(0)
print(next(f), end="")                              # Output: a

# ------------------------------------------------------------
# 4.2 Reusable iterable (har baar naya iterator)
# ------------------------------------------------------------
# Galat: class khud iterator (__iter__ self return) = ek baar. Sahi (agar baar-baar chahiye): __iter__ har baar
# NAYA iterator banaye (ya generator method).
class OnceOnly:                                     # khud iterator
    def __init__(self, n): self.i, self.n = 0, n
    def __iter__(self): return self
    def __next__(self):
        if self.i >= self.n: raise StopIteration
        self.i += 1
        return self.i

class Reusable:                                     # iterable: har for ko naya iterator
    def __init__(self, n): self.n = n
    def __iter__(self):
        for i in range(1, self.n + 1):              # generator method: har call par naya generator
            yield i

o, r = OnceOnly(3), Reusable(3)
print(list(o), list(o))                             # Output: [1, 2, 3] []
print(list(r), list(r))                             # Output: [1, 2, 3] [1, 2, 3]
print(sum(r) + sum(r))                              # Output: 12          (dono baar poora)
# Rule of thumb: collection = Iterable (Reusable jaisa). Single-use stream = Iterator.

# ------------------------------------------------------------
# 4.3 iter(callable, sentinel), __getitem__ wala purana protocol
# ------------------------------------------------------------
# iter(fn, sentinel): fn ko baar-baar bulao jab tak sentinel na mile (e.g., file chunks).
chunks = []
stream = io.BytesIO(b"abcdefgh")
for chunk in iter(lambda: stream.read(3), b""):     # b"" mile to ruk
    chunks.append(chunk)
print(chunks)                                       # Output: [b'abc', b'def', b'gh']

# Purana protocol: __getitem__ (0, 1, 2... IndexError tak) bhi iteration chalata
class OldStyle:
    def __getitem__(self, i):
        if i >= 3: raise IndexError
        return i * 10
print(list(OldStyle()))                             # Output: [0, 10, 20]
# (Naya code me __iter__ do; __getitem__ sirf legacy/sequence ke liye.)


# ============================================================
# 5. Generators (Python ka built-in iterator pattern)
# ============================================================

# ------------------------------------------------------------
# 5.1 yield, generator expression
# ------------------------------------------------------------
# Generator function: `yield` wala function: iterator banata hai, bina __iter__/__next__ likhe.
# Countdown class (15 lines) vs generator (4 lines):
def countdown(n):
    while n > 0:
        yield n                                     # value do aur yahin RUK jao (state yaad)
        n -= 1

print(list(countdown(5)))                           # Output: [5, 4, 3, 2, 1]

# Laziness: values tab banti jab maange jayein
def noisy():
    print("   1 banane laga"); yield 1
    print("   2 banane laga"); yield 2
    print("   3 banane laga"); yield 3

g = noisy()
print("generator bana, kuch chala nahi")            # Output: generator bana, kuch chala nahi
print(next(g))
# Output:    1 banane laga
# 1
print(next(g))
# Output:    2 banane laga
# 2

# Generator expression: (expr for x in it): list comprehension ka lazy roop
squares_list = [x * x for x in range(5)]            # sab abhi memory me
squares_gen = (x * x for x in range(5))             # lazy
print(squares_list, type(squares_gen).__name__)     # Output: [0, 1, 4, 9, 16] generator
print(sum(x * x for x in range(1000)))              # Output: 332833500    (list banaye bina)

import sys
big_list = [i for i in range(100_000)]
big_gen = (i for i in range(100_000))
print(sys.getsizeof(big_gen) < sys.getsizeof(big_list) // 100)    # Output: True    (generator chhota: values nahi rakhta)

# ------------------------------------------------------------
# 5.2 yield from, tree traversal
# ------------------------------------------------------------
# yield from sub-iterator ko delegate: recursion wale traversal ke liye bahut aasan.
class TreeNode:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

    def __iter__(self):                             # in-order: left, node, right
        if self.left:
            yield from self.left
        yield self.value
        if self.right:
            yield from self.right

    def preorder(self):                             # alag traversal: node, left, right
        yield self.value
        if self.left:  yield from self.left.preorder()
        if self.right: yield from self.right.preorder()

    def bfs(self):                                  # level by level (queue)
        from collections import deque
        q = deque([self])
        while q:
            node = q.popleft()
            yield node.value
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)

#        4
#       / \
#      2   6
#     / \ / \
#    1  3 5  7
tree = TreeNode(4, TreeNode(2, TreeNode(1), TreeNode(3)), TreeNode(6, TreeNode(5), TreeNode(7)))
print(list(tree))                                   # Output: [1, 2, 3, 4, 5, 6, 7]       (in-order: sorted)
print(list(tree.preorder()))                        # Output: [4, 2, 1, 3, 6, 5, 7]
print(list(tree.bfs()))                             # Output: [4, 2, 6, 1, 3, 5, 7]
print(next(iter(tree)), min(tree), max(tree))       # Output: 1 1 7
# Client ko pata nahi tree hai ya list: `for v in tree`. Teen traversal, teen generator, koi iterator class nahi.

# Nested lists flatten (arbitrary depth): yield from + recursion
def flatten(items):
    for x in items:
        if isinstance(x, (list, tuple)):
            yield from flatten(x)
        else:
            yield x

print(list(flatten([1, [2, [3, [4, 5]], 6], (7, 8)])))      # Output: [1, 2, 3, 4, 5, 6, 7, 8]

# ------------------------------------------------------------
# 5.3 State preserve, send/close
# ------------------------------------------------------------
# Generator ke locals har yield ke beech yaad rehte: iterator ki state class me rakhne ki zarurat nahi.
def fibonacci():
    a, b = 0, 1
    while True:                                     # infinite generator
        yield a
        a, b = b, a + b

fib = fibonacci()
print([next(fib) for _ in range(10)])               # Output: [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
print(next(fib), next(fib))                         # Output: 55 89         (wahin se aage)

# send(): generator ko value bhejna (coroutine jaisa)
def running_average():
    total, count, avg = 0, 0, None
    while True:
        x = yield avg                               # value lo, average do
        total += x; count += 1
        avg = total / count

ra = running_average()
next(ra)                                            # prime (pehle yield tak)
print(ra.send(10), ra.send(20), ra.send(30))        # Output: 10.0 15.0 20.0

# close(): generator band + finally chale
def with_cleanup():
    try:
        yield 1
        yield 2
    finally:
        print("   cleanup chala")

gc_ = with_cleanup()
print(next(gc_))                                    # Output: 1
gc_.close()
# Output:    cleanup chala


# ============================================================
# 6. itertools, lazy evaluation, infinite iterators
# ============================================================

import itertools as it_

# ------------------------------------------------------------
# 6.1 Infinite iterators (count, cycle, repeat) + islice
# ------------------------------------------------------------
print(list(it_.islice(it_.count(10, 5), 4)))                 # Output: [10, 15, 20, 25]          (10 se, 5 ke step)
print(list(it_.islice(it_.cycle("ABC"), 7)))                 # Output: ['A', 'B', 'C', 'A', 'B', 'C', 'A']
print(list(it_.repeat("x", 3)))                              # Output: ['x', 'x', 'x']
# Infinite ko list() karoge to hang: islice/takewhile se hamesha roko.
print(list(it_.islice(fibonacci(), 8)))                      # Output: [0, 1, 1, 2, 3, 5, 8, 13]
print(next(x for x in it_.count(1) if x * x > 200))          # Output: 15           (pehla jiska square 200 se bada)

# ------------------------------------------------------------
# 6.2 Slicing / filtering / combining
# ------------------------------------------------------------
print(list(it_.takewhile(lambda x: x < 5, [1, 3, 4, 6, 2])))     # Output: [1, 3, 4]
print(list(it_.dropwhile(lambda x: x < 5, [1, 3, 4, 6, 2])))     # Output: [6, 2]
print(list(it_.chain([1, 2], "ab", (9,))))                       # Output: [1, 2, 'a', 'b', 9]     (kai iterables ek)
print(list(it_.accumulate([1, 2, 3, 4])))                        # Output: [1, 3, 6, 10]           (running sum)
print(list(it_.zip_longest("ab", [1, 2, 3], fillvalue="-")))     # Output: [('a', 1), ('b', 2), ('-', 3)]
print(list(it_.product("AB", [1, 2])))                           # Output: [('A', 1), ('A', 2), ('B', 1), ('B', 2)]
print(list(it_.permutations("abc", 2))[:3], len(list(it_.combinations(range(5), 2))))
# Output: [('a', 'b'), ('a', 'c'), ('b', 'a')] 10
print([list(g) for g in it_.batched(range(7), 3)])               # Output: [[0, 1, 2], [3, 4, 5], [6]]     (Python 3.12+)

data = sorted(["apple", "avocado", "banana", "blueberry", "cherry"])
print({k: list(v) for k, v in it_.groupby(data, key=lambda w: w[0])})
# Output: {'a': ['apple', 'avocado'], 'b': ['banana', 'blueberry'], 'c': ['cherry']}
# (groupby sorted data par hi sahi: lagataar same key chahiye.)

# tee: ek iterator ke do independent iterator
t1, t2 = it_.tee(iter([1, 2, 3]))
print(list(t1), list(t2))                                         # Output: [1, 2, 3] [1, 2, 3]

# ------------------------------------------------------------
# 6.3 Generator pipeline (memory-efficient)
# ------------------------------------------------------------
# Har stage ek generator: data ek-ek item ke liye poori pipeline me guzarta, bahut badi file bhi O(1) memory.
def read_lines(text):
    for line in text.splitlines():
        yield line

def parse(lines):
    for line in lines:
        name, score = line.split(",")
        yield name.strip(), int(score)

def only_passed(records, cutoff=40):
    for name, score in records:
        if score >= cutoff:
            yield name, score

raw = "amit, 85\nriya, 32\nkaran, 40\nsana, 91\nvikas, 12"
pipeline = only_passed(parse(read_lines(raw)))
print(list(pipeline))                                # Output: [('amit', 85), ('karan', 40), ('sana', 91)]
# Teeno stage lazy: koi intermediate list nahi. 1 crore lines par bhi memory same.

# Lazy ka kamaal: pehla match milte hi ruk jao (baaki process hi nahi hua)
processed = []
def noisy_square(x):
    processed.append(x)
    return x * x

first_big = next(y for y in map(noisy_square, it_.count(1)) if y > 50)
print(first_big, processed)                          # Output: 64 [1, 2, 3, 4, 5, 6, 7, 8]    (8 par ruk gaya, infinite tha)


# ============================================================
# 7. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 7.1 for loop, file reading
# ------------------------------------------------------------
# File = line iterator: poori file memory me load nahi hoti.
import os, tempfile

tmpdir = tempfile.mkdtemp()
path = os.path.join(tmpdir, "log.txt")
with open(path, "w") as fh:
    fh.write("INFO start\nERROR disk\nINFO ok\nERROR net\n")

with open(path) as fh:                                # fh ek iterator
    errors = [line.strip() for line in fh if line.startswith("ERROR")]
print(errors)                                         # Output: ['ERROR disk', 'ERROR net']

def tail_count(path, word):                           # badi file: ek-ek line, O(1) memory
    with open(path) as fh:
        return sum(1 for line in fh if word in line)
print(tail_count(path, "INFO"))                       # Output: 2

# ------------------------------------------------------------
# 7.2 DB cursors (sqlite3)
# ------------------------------------------------------------
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER, name TEXT)")
conn.executemany("INSERT INTO users VALUES (?, ?)", [(i, f"user{i}") for i in range(1, 8)])

cur = conn.execute("SELECT id, name FROM users ORDER BY id")     # cursor = iterator
print(next(cur))                                      # Output: (1, 'user1')
print(next(cur))                                      # Output: (2, 'user2')
print(cur.fetchmany(3))                               # Output: [(3, 'user3'), (4, 'user4'), (5, 'user5')]
print([row[0] for row in cur])                        # Output: [6, 7]        (baaki, ek-ek)
# Bade result set ko `fetchall()` (sab memory me) ki jagah cursor iterate/fetchmany se batch me.

def chunked_rows(conn, sql, size=3):                  # batch generator
    cur = conn.execute(sql)
    while True:
        rows = cur.fetchmany(size)
        if not rows:
            return
        yield rows

print([[r[0] for r in batch] for batch in chunked_rows(conn, "SELECT id FROM users ORDER BY id")])
# Output: [[1, 2, 3], [4, 5, 6], [7]]

# ------------------------------------------------------------
# 7.3 Pagination (API pages)
# ------------------------------------------------------------
# API pages me data deti: page 1, page 2... Client ko "sab items" ka ek simple iterator chahiye; pages ka jhamela
# generator ke andar chhup jaye.
DATABASE = list(range(1, 12))                         # 11 records
fetch_log = []

def api_get_page(page, size=4):                       # "network call"
    fetch_log.append(page)
    start = (page - 1) * size
    items = DATABASE[start:start + size]
    return {"items": items, "has_more": start + size < len(DATABASE)}

def all_items():                                      # generator: pagination chhupa liya
    page = 1
    while True:
        resp = api_get_page(page)
        yield from resp["items"]
        if not resp["has_more"]:
            return
        page += 1

first_five = list(it_.islice(all_items(), 5))
print(first_five, fetch_log)                          # Output: [1, 2, 3, 4, 5] [1, 2]    (sirf 2 pages fetch hue)
fetch_log.clear()
print(sum(1 for _ in all_items()), fetch_log)         # Output: 11 [1, 2, 3]
# Client ne bas `for item in all_items()` likha. Lazy: jitna chahiye utna hi network call.

# ------------------------------------------------------------
# 7.4 Tree traversal, os.walk / pathlib
# ------------------------------------------------------------
# File system tree par iterator: os.walk, Path.rglob (generators).
from pathlib import Path
import shutil

root = Path(tmpdir) / "proj"
(root / "src").mkdir(parents=True)
(root / "docs").mkdir()
(root / "src" / "a.py").write_text("print(1)")
(root / "src" / "b.py").write_text("print(2)")
(root / "docs" / "readme.md").write_text("hi")

print(sorted(p.name for p in root.rglob("*.py")))     # Output: ['a.py', 'b.py']
print(sorted(str(Path(d).relative_to(root)) + "/" + f for d, _, files in os.walk(root) for f in files))
# Output: ['docs/readme.md', 'src/a.py', 'src/b.py']
print(next(iter(root.glob("docs/*"))).name)           # Output: readme.md        (pehla item, baaki scan nahi)
shutil.rmtree(tmpdir)

# ------------------------------------------------------------
# 7.5 Async iterators (async for)
# ------------------------------------------------------------
# Elements network/IO se aate hon to async iterator: __aiter__/__anext__ ya async generator (async def + yield).
import asyncio

async def async_countdown(n):
    while n > 0:
        await asyncio.sleep(0)                        # IO ka naqli intezaar
        yield n
        n -= 1

async def collect():
    return [x async for x in async_countdown(3)]      # async comprehension

print(asyncio.run(collect()))                         # Output: [3, 2, 1]

class AsyncPages:                                     # class-based async iterator
    def __init__(self, pages): self.pages, self.i = pages, 0
    def __aiter__(self): return self
    async def __anext__(self):
        if self.i >= len(self.pages):
            raise StopAsyncIteration
        await asyncio.sleep(0)
        self.i += 1
        return self.pages[self.i - 1]

async def read_pages():
    return [p async for p in AsyncPages(["p1", "p2", "p3"])]

print(asyncio.run(read_pages()))                      # Output: ['p1', 'p2', 'p3']

# ------------------------------------------------------------
# 7.6 Aur jagah jahan Iterator dikhta hai
# ------------------------------------------------------------
#   - Python built-ins: for, comprehensions, unpacking, in, sum/min/max/sorted/list/tuple/set/dict(),
#                       zip, enumerate, map, filter, reversed, range, open() (lines), dict.items()/keys()/values()
#   - Std lib: itertools, os.walk, pathlib.glob/rglob/iterdir, csv.reader, json.JSONDecoder (iterdecode), re.finditer,
#              sqlite3 cursor, os.scandir, zipfile.ZipFile.namelist, collections.abc.Iterator/Iterable
#   - Libraries: pandas chunksize / iterrows, requests iter_content / iter_lines, SQLAlchemy yield_per,
#                Django QuerySet.iterator(), PyTorch DataLoader (iterable), Kafka consumers, boto3 paginators
#   - Concepts: lazy evaluation, streaming, infinite sequences, coroutines
#   - Java: java.util.Iterator, Iterable (for-each), ListIterator; C++ STL iterators; JS: Symbol.iterator, for...of
#
# csv.reader, re.finditer (asli): row/match ek-ek (lazy)
import csv, re
rows = csv.reader(io.StringIO("a,b\n1,2\n3,4\n"))
print(next(rows), [r for r in rows])                  # Output: ['a', 'b'] [['1', '2'], ['3', '4']]
print([m.group() for m in re.finditer(r"\d+", "a12 b345 c6")])    # Output: ['12', '345', '6']

# dict views (iterable, dobara iterate ho sakte) aur live:
d = {"a": 1, "b": 2}
keys = d.keys()
d["c"] = 3
print(list(keys))                                      # Output: ['a', 'b', 'c']      (view live hai)


# ============================================================
# 8. Internal vs External iterators, reversed, robustness
# ============================================================

# EXTERNAL iterator: client khud control karta (next() bulata): Python ka `for`/next().
# INTERNAL iterator: collection khud loop chalati aur client function deta (callback): list.forEach, map(fn, xs).
class Bag:
    def __init__(self, *items): self.items = list(items)
    def for_each(self, fn):                           # internal iterator: loop collection ke andar
        for x in self.items:
            fn(x)

seen = []
Bag(1, 2, 3).for_each(seen.append)
print(seen)                                           # Output: [1, 2, 3]
# External: flexible (beech me ruk sakte, do iterators ek saath, break/early exit). Internal: chhota code, par kam control.
# Python me external (`for`) hi aam; internal jaisa: map/filter/comprehension.

# --- Iteration ke dauran collection badalna ---
lst = [1, 2, 3, 4]
for x in lst:
    if x == 2:
        lst.remove(x)                                  # beech me badla: element skip ho jata
print(lst)                                             # Output: [1, 3, 4]        (3 ko dekha hi nahi gaya)
dd = {"a": 1, "b": 2}
try:
    for k in dd:
        dd["c"] = 3                                    # dict iterate karte waqt size badla
except RuntimeError as e:
    print(e)                                           # Output: dictionary changed size during iteration
for x in list(lst):                                    # fix: copy par iterate
    if x == 3:
        lst.remove(x)
print(lst)                                             # Output: [1, 4]

# --- Generator me exception aur return value ---
def gen_with_return():
    yield 1
    yield 2
    return "done"                                      # StopIteration.value me jata

g = gen_with_return()
print(next(g), next(g))                                # Output: 1 2
try:
    next(g)
except StopIteration as e:
    print(e.value)                                     # Output: done

def delegator():
    result = yield from gen_with_return()              # yield from sub-generator ki return value pakadta
    yield f"sub returned {result}"

print(list(delegator()))                               # Output: [1, 2, 'sub returned done']


# ============================================================
# 9. UML diagram
# ============================================================

#      +--------------------+         +----------------------+
#      |  <<interface>>     |         |   <<interface>>      |
#      |  Iterable          |-------->|   Iterator           |
#      +--------------------+ creates +----------------------+
#      | + __iter__()       |         | + __next__()         |
#      +--------------------+         | + __iter__() (self)  |
#               ^                     +----------------------+
#               |                               ^
#      +--------------------+          +----------------------+
#      | ConcreteIterable   |--------->|  ConcreteIterator    |
#      +--------------------+ creates  +----------------------+
#      | - elements         |          | - collection, index  |
#      | + __iter__()       |          | + __next__()         |
#      +--------------------+          +----------------------+
#
#      Client: it = iter(collection); while True: x = next(it) ... except StopIteration
#
# Mermaid:
mermaid_iterator = """
classDiagram
    class Iterable {
        <<interface>>
        +__iter__() Iterator
    }
    class Iterator {
        <<interface>>
        +__next__()
        +__iter__()
    }
    class ConcreteIterable {
        -elements
        +__iter__() Iterator
    }
    class ConcreteIterator {
        -collection
        -position
        +__next__()
    }
    Iterable <|.. ConcreteIterable
    Iterator <|.. ConcreteIterator
    ConcreteIterable ..> ConcreteIterator : creates
    Client ..> Iterable : iter()
    Client ..> Iterator : next()
"""
print(mermaid_iterator.strip().splitlines()[0])        # Output: classDiagram

# Flow:  iter(collection) -> iterator; next(iterator) -> element ... -> StopIteration; (for loop ye sab chhupata)


# ============================================================
# 10. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Collection ka internal structure chhupa (list/tree/DB badle, client same)
#   2. Ek uniform interface (for, next): har collection ek tarah se traverse
#   3. Kai traversals ek collection par (forward, reverse, filtered, BFS/DFS), alag-alag iterators
#   4. Do independent iterators ek saath (har ki apni position)
#   5. Lazy evaluation: bade/infinite data bina memory bhare; pehla match milte hi ruk jao
#   6. Single Responsibility: traversal logic collection se alag
#   7. Python me: generators se bahut aasan, itertools se composition
#
# --- Nuksan ---
#   1. Simple list par seedha index loop kai baar zyada seedha/tez lagta (overhead)
#   2. Iterator ek baar ka (exhausted): dobara use karne par khali (silent bug)
#   3. Iteration ke dauran collection badalne par undefined/skip/RuntimeError
#   4. Lazy: errors/side effects late (consume karte waqt), debug mushkil
#   5. Random access nahi (index se seedha element): sequence chahiye to list
#   6. Resource leak (file/cursor/generator band na karna): with / close()
#   7. Generator me state hone se pickle/copy mushkil
#
# --- Kab USE karein ---
#   [ok] Collection ka internal structure chhupana hai aur sequentially access dena hai
#   [ok] Kai alag traversal (order/filter) dene hain
#   [ok] Bada/infinite/streaming data (file, DB rows, API pages) lazily chahiye
#   [ok] Tree/graph traversal (generator + yield from)
#   [ok] Pipeline (read -> parse -> filter) memory-efficiently
#
# --- Kab NAHI karein ---
#   [x] Chhoti list par sab elements baar-baar aur random access chahiye -> list (iterator bekaar)
#   [x] Poora data ek saath chahiye (sort, len, index) -> list/tuple me materialize
#   [x] Iterator ko kai jagah share karna (exhausted) -> iterable (reusable) do
#   [x] Elements par operation tree ke har node type ke hisaab se alag -> Visitor (file 55)
#   [x] Python me khud class-based iterator likhna jab generator se 4 line me ban jata


# ============================================================
# 11. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Iterator ko dobara iterate karna (khali): list() me convert ya reusable iterable do
#   2. Class ko hi iterator banana (__iter__ return self) jab baar-baar iterate chahiye (har baar naya iterator do)
#   3. Iterate karte waqt list/dict badalna (skip/RuntimeError): copy par iterate
#   4. Infinite iterator par list()/sorted()/sum() (hang): islice/takewhile
#   5. StopIteration ko generator ke andar se phenkna (Python 3.7+ me RuntimeError): return use karo
#   6. next(it) bina default ke empty iterator par (StopIteration): next(it, default)
#   7. groupby ko unsorted data par (alag-alag group): pehle sort
#   8. tee ke baad original iterator use karna (data kho jata)
#   9. Generator expression me late binding / side effect samajhna (lazy: baad me chalta)
#  10. File/cursor ko band na karna (with use karo)
#  11. Lazy generator ka exception consume karte waqt aana (try/except wahi jahan consume ho)
#  12. Iterator ko len()/index()/slicing se treat karna (iterator me nahi hote: list() ya islice)
#
# Interview Q&A:
#   Q1. Iterator pattern kya hai?
#       A: Collection ke elements ko sequentially access karna bina uska internal structure dikhaye.
#
#   Q2. Python me iterator protocol?
#       A: Iterable me __iter__() jo iterator deta; iterator me __next__() (agla element ya StopIteration) aur
#          __iter__() jo khud ko deta.
#
#   Q3. Iterable aur Iterator me farak?
#       A: Iterable jis par iter() chale (list, str, file); baar-baar iterate ho sakta. Iterator traversal ki state
#          rakhta aur ek baar khatam; har iterator iterable hai, har iterable iterator nahi.
#
#   Q4. for loop andar se kaise kaam karta hai?
#       A: iter(obj) se iterator, phir baar-baar next(), StopIteration par ruk jata.
#
#   Q5. Generator kya hai? Iterator se kaise alag?
#       A: yield wala function jo iterator banata (state auto-save). Class-based iterator ka chhota, aasan roop;
#          lazy aur memory-efficient.
#
#   Q6. yield from kya karta hai?
#       A: Sub-iterator/generator ko delegate (uske saare values yield), aur uski return value deta.
#
#   Q7. Lazy evaluation ka fayda?
#       A: Values tab bante jab chahiye: kam memory, infinite sequences, early exit, pipelines.
#
#   Q8. Internal vs External iterator?
#       A: External: client next() bulata (Python for). Internal: collection loop chalati, client function deta
#          (map/forEach). External zyada flexible.
#
#   Q9. Iterator exhausted ka matlab aur bachav?
#       A: Ek baar poora consume hone par khali; dobara chahiye to naya iterator (iter(collection)) ya list me store.
#
#   Q10. itertools kya hai?
#        A: Iterator-building blocks ka module: count/cycle/repeat, islice/takewhile, chain, groupby, tee, product...
#           Lazy aur composable.
#
#   Q11. Real-world examples?
#        A: for loop, file lines, DB cursor, os.walk/rglob, csv.reader, API pagination generators, Django
#           QuerySet.iterator(), async for.
#
#   Q12. Iterator aur Composite/Visitor me rishta?
#        A: Composite tree banata, Iterator us par traversal deta (generator + yield from), Visitor uske
#           elements par operations lagata.


# ============================================================
# Quick Comparison
# ============================================================

# Iterator   -> elements ek-ek, representation chhupa (traversal)
# Composite  -> tree structure (iterator se traverse hota)
# Visitor    -> elements par naye operations
# Generator  -> Python ka iterator banane ka aasan tareeka (yield)
# list       -> sab elements memory me, random access, baar-baar iterate
# Observer   -> push (events), Iterator -> pull (agla maango)
#
# Iterator = "agla page"


# ============================================================
# Quick Revision
# ============================================================

# Iterator
#     -> elements sequentially, internal structure chhupa
#
# Protocol
#     -> iterable: __iter__ (naya iterator); iterator: __next__ + __iter__(self); StopIteration
#
# Iterable vs Iterator
#     -> reusable collection vs ek-baar state; map/filter/zip/generator iterators hain
#
# Generators
#     -> yield, generator expression, yield from, send/close; lazy aur O(1) memory
#
# itertools
#     -> count/cycle/repeat, islice/takewhile/dropwhile, chain, groupby, tee, product, batched
#
# Dhyan
#     -> exhausted iterator, iterate karte waqt badlav, infinite par list(), groupby sort, StopIteration in generator
#
# Real-world
#     -> file lines, DB cursor, pagination generator, os.walk/rglob, csv.reader, async for
#
# vs Observer
#     -> pull (next) vs push (notify)
#
# Principles
#     -> SRP, encapsulation, lazy evaluation


# ============================================================
# Easy Memory Trick
# ============================================================

# Iterator       -> "AGLA PAGE (ANDAR KI BINDING NAHI DIKHTI)"
# Iterable       -> "KITAB (BAAR-BAAR PADH SAKTE)"
# Iterator       -> "BOOKMARK (EK BAAR KHATAM TO KHATAM)"
# StopIteration  -> "KITAB KHATAM"
# Generator      -> "yield = RUKO AUR YAAD RAKHO"
# yield from     -> "SUB-GENERATOR KO DELEGATE"
# Lazy           -> "JAB MAANGO TAB BANAO"
# Infinite       -> "islice SE ROKO"
