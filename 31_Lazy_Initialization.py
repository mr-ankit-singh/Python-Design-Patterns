# Creational Pattern: Lazy Initialization (extra)

# Intent (maqsad):
#   Delay the creation of an object (or the calculation of a value) until the moment it is
#   FIRST NEEDED. Ek baar ban gaya to result yaad rakho (cache), dobara mat banao.
#   Matlab: "Jab zarurat padegi tab banayenge", shuru me nahi. Mehenga kaam sirf tab jab sach me chahiye.
#
# Real life: Fridge ka gola/ice. Roz roz ice nahi banate. Jis din chahiye tab ek baar banate ho,
# aur freezer me rakh dete ho (cache). Ya: jab user pehli baar "Settings" tab kholta hai tabhi
# wo page load hota hai, app start pe nahi.
#
# Object Pool = pehle se bana ke rakho (eager) aur reuse karo.
# Lazy Init   = zarurat padne par banao (late), aur ek baar bana to yaad rakho.

'''
  1. Intent aur Problem (eager loading ka bojh)
  2. Structure (Lazy holder: check -> create -> cache)
  3. Manual lazy (None check) aur uski dikkatein
  4. @cached_property, functools.cache  (SABSE ZARURI)
     4.1 @property vs @cached_property
     4.2 cached_property ka cache hataana / refresh
     4.3 functools.cache / lru_cache (function ke liye)
     4.4 Limits aur galat use
  5. Lazy proxy
     5.1 Simple lazy proxy
     5.2 Lazy loading ke saath thread-safety (double-checked locking)
     5.3 Lazy import
  6. Real-world examples
     6.1 Heavy config
     6.2 ML model loading
     6.3 Django SimpleLazyObject / lazy()
     6.4 Aur jagah (generators, ORM lazy loading, __getattr__)
  7. Eager vs Lazy
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

import time

# --- Problem: sab kuch shuru me hi load kar dena (eager) ---
class ReportAppBad:
    def __init__(self):
        time.sleep(0.05)                       # bada config load (disk/network) ka naqli roop
        self.config = {"theme": "dark", "limit": 100}
        time.sleep(0.05)                       # ML model load
        self.model = "BIG_MODEL"

    def hello(self):
        return "app chal raha hai"             # is method ko config/model chahiye hi nahi!

start = time.perf_counter()
app = ReportAppBad()
print(app.hello())                             # Output: app chal raha hai
print(time.perf_counter() - start > 0.09)      # Output: True     (0.1s sirf startup pe, bina kuch kaam kiye)

# NUKSAN:
# 1. Startup dheema: jo cheez shayad kabhi chahiye hi nahi, uska bhi kharcha pehle se
# 2. Memory barbaad: bada model/data load, par use hi nahi hua
# 3. Jo kaam config/model nahi chahta (--help, health check, unit test) wo bhi dheema
# 4. Ek cheez fail hui (model file nahi mili) to POORA app start nahi hota
#
# Chahiye: jis cheez ki pehli baar zarurat pade, tab banao. Phir cache kar lo.


# ============================================================
# 2. Structure
# ============================================================

#   Lazy holder : value ya object ka malik; "pehle se bana hai?" check karta hai
#   Factory/loader : actual mehenga kaam (load, compute, connect)
#   Client : seedha attribute/method use karta hai, pata bhi nahi chalta ki lazy hai
#
# Flow (har access par):
#   access -> already created? -> haan: cached value do
#                               -> nahi: loader chalao -> cache me rakho -> value do
#
# Python me ye pattern built-in hai: @cached_property, functools.cache, __getattr__, generators.


# ============================================================
# 3. Manual lazy (None check) aur uski dikkatein
# ============================================================

class AppManual:
    def __init__(self):
        self._config = None                      # abhi load nahi

    @property
    def config(self):
        if self._config is None:                 # pehli baar
            print("   [config load ho raha hai]")
            self._config = {"theme": "dark", "limit": 100}
        return self._config                      # baad me cache

a = AppManual()
print("app bana, config abhi load nahi hua")     # Output: app bana, config abhi load nahi hua
print(a.config["theme"])
# Output:
#    [config load ho raha hai]
# dark
print(a.config["limit"])                         # Output: 100     (dobara load nahi hua)

# Dikkat 1: boilerplate (har lazy field ke liye _x = None + if + property)
# Dikkat 2: agar value khud None ho sakti hai to har baar dobara load hota hai
class NoneProblem:
    loads = 0
    def __init__(self):
        self._v = None
    @property
    def value(self):
        if self._v is None:                      # sach me None aaya to "load nahi hua" samajh liya
            NoneProblem.loads += 1
            self._v = None                       # loader ne None diya
        return self._v

n = NoneProblem()
n.value; n.value; n.value
print(NoneProblem.loads)                         # Output: 3    (3 baar load, cache kaam nahi kiya!)
# Fix: alag sentinel (_UNSET = object()) use karo, None nahi:
_UNSET = object()

class SentinelOK:
    loads = 0
    def __init__(self):
        self._v = _UNSET
    @property
    def value(self):
        if self._v is _UNSET:
            SentinelOK.loads += 1
            self._v = None
        return self._v

s = SentinelOK()
s.value; s.value; s.value
print(SentinelOK.loads)                          # Output: 1
# Dikkat 3: thread-safe nahi (section 5.2). Dikkat 4: boilerplate. => @cached_property use karo.


# ============================================================
# 4. @cached_property, functools.cache
# ============================================================

from functools import cached_property, cache, lru_cache

# ------------------------------------------------------------
# 4.1 @property vs @cached_property
# ------------------------------------------------------------
class Report:
    calls = 0

    def __init__(self, data):
        self.data = data

    @property
    def total_property(self):
        Report.calls += 1                        # har baar phir se compute
        return sum(self.data)

    @cached_property
    def total_cached(self):
        Report.calls += 1                        # sirf PEHLI baar compute
        return sum(self.data)

r = Report([1, 2, 3])

r.total_property; r.total_property; r.total_property
print(Report.calls)                              # Output: 3    (property: har baar)

Report.calls = 0
r.total_cached; r.total_cached; r.total_cached
print(Report.calls)                              # Output: 1    (cached: ek baar)
print(r.total_cached)                            # Output: 6

# cached_property ka raaz: pehli baar value instance ke __dict__ me daal deta hai.
# Uske baad normal attribute lookup __dict__ se mil jata hai (property ka function chalta hi nahi).
print("total_cached" in r.__dict__)              # Output: True
print(r.__dict__["total_cached"])                # Output: 6

# Lazy hone ka saboot: banate waqt compute nahi hota
class Lazy:
    def __init__(self):
        print("   __init__ chala")
    @cached_property
    def heavy(self):
        print("   heavy compute")
        return 42

o = Lazy()
# Output:    __init__ chala
print("object ban gaya")                         # Output: object ban gaya
print(o.heavy)
# Output:    heavy compute
# 42
print(o.heavy)                                   # Output: 42       (is baar compute nahi)

# ------------------------------------------------------------
# 4.2 cached_property ka cache hataana / refresh
# ------------------------------------------------------------
# Data badal gaya to cache purana ho jata hai (stale). Cache hatane ke liye __dict__ se delete karo.

r = Report([1, 2, 3])
print(r.total_cached)                            # Output: 6
r.data.append(10)
print(r.total_cached)                            # Output: 6    (STALE: purana jawab!)
del r.total_cached                               # cache invalidate
print(r.total_cached)                            # Output: 16   (ab naya compute)

# Ya seedha value set bhi kar sakte ho:
r.total_cached = 100
print(r.total_cached)                            # Output: 100

# ------------------------------------------------------------
# 4.3 functools.cache / lru_cache (function ke liye)
# ------------------------------------------------------------
# cached_property = method ka result, ek INSTANCE ke liye (self-wise).
# cache / lru_cache = function ka result, ARGUMENTS ke hisaab se.

calls = {"n": 0}

@cache                                           # Python 3.9+ : unlimited cache
def slow_square(x):
    calls["n"] += 1
    return x * x

print(slow_square(4), slow_square(4), slow_square(5))   # Output: 16 16 25
print(calls["n"])                                # Output: 2    (4 ek baar, 5 ek baar)
print(slow_square.cache_info())                  # Output: CacheInfo(hits=1, misses=2, maxsize=None, currsize=2)

@lru_cache(maxsize=2)                            # sirf 2 results yaad, purane nikal do (LRU)
def square2(x):
    calls["n"] += 1
    return x * x

calls["n"] = 0
square2(1); square2(2); square2(3)               # 1 nikal gaya (size 2)
square2(1)                                       # dobara compute
print(calls["n"])                                # Output: 4
print(square2.cache_info().currsize)             # Output: 2

square2.cache_clear()                            # saara cache saaf
print(square2.cache_info())                      # Output: CacheInfo(hits=0, misses=0, maxsize=2, currsize=0)

# Lazy singleton ka sabse chhota tareeka: bina argument ka @cache function
@cache
def get_settings():
    print("   [settings load]")
    return {"debug": True}

print(get_settings()["debug"])
# Output:    [settings load]
# True
print(get_settings() is get_settings())          # Output: True    (ek hi object, load ek baar)

# ------------------------------------------------------------
# 4.4 Limits aur galat use
# ------------------------------------------------------------
# 1. Arguments hashable hone chahiye (list/dict nahi chalega):
try:
    slow_square([1, 2])
except TypeError as e:
    print("unhashable:", str(e))                 # Output: unhashable: unhashable type: 'list'

# 2. Methods pe @lru_cache/@cache lagao to `self` key ban jata hai aur instance memory me atka rehta hai
#    (memory leak jaisa). Instance ka lazy value chahiye to @cached_property use karo.
class Leaky:
    @lru_cache(maxsize=None)                     # self cache me bandh gaya (object kabhi free nahi hoga)
    def compute(self, x):
        return x * 2
# 3. cached_property __slots__ wali class me kaam nahi karta (instance me __dict__ nahi hota)
class Slotted:
    __slots__ = ("x",)
    def __init__(self): self.x = 1
    @cached_property
    def y(self): return 2

try:
    Slotted().y
except TypeError:
    print("__slots__ me cached_property nahi chalta")    # Output: __slots__ me cached_property nahi chalta
# 4. cache side-effects wale function ke liye galat hai (print/DB write, time.now): result purana milega.
# 5. Cached value mutable ho (list) aur koi badal de to sabko badla hua dikhega (shared).


# ============================================================
# 5. Lazy proxy
# ============================================================

# ------------------------------------------------------------
# 5.1 Simple lazy proxy
# ------------------------------------------------------------
# Proxy = ek stand-in object jo asli object jaisa dikhta hai, par asli object tab banata hai
# jab uska koi attribute/method pehli baar use ho.

class LazyProxy:
    def __init__(self, factory):
        object.__setattr__(self, "_factory", factory)
        object.__setattr__(self, "_obj", _UNSET)

    def _load(self):
        if object.__getattribute__(self, "_obj") is _UNSET:
            obj = object.__getattribute__(self, "_factory")()
            object.__setattr__(self, "_obj", obj)
        return object.__getattribute__(self, "_obj")

    def __getattr__(self, name):                 # sirf tab chalta jab attribute proxy me na mile
        return getattr(self._load(), name)

    def __setattr__(self, name, value):
        setattr(self._load(), name, value)

    def __repr__(self):
        if object.__getattribute__(self, "_obj") is _UNSET:
            return "<LazyProxy: abhi load nahi hua>"
        return f"<LazyProxy: {object.__getattribute__(self, '_obj')!r}>"

class HeavyClient:
    def __init__(self):
        print("   HeavyClient ban raha hai (mehenga)")
        self.name = "client-1"
    def ping(self):
        return "pong"

proxy = LazyProxy(HeavyClient)
print(proxy)                                     # Output: <LazyProxy: abhi load nahi hua>
print(proxy.ping())
# Output:    HeavyClient ban raha hai (mehenga)
# pong
print(proxy.name)                                # Output: client-1     (dobara nahi bana)
proxy.name = "client-2"
print(proxy.name)                                # Output: client-2
print("HeavyClient" in repr(proxy))              # Output: True

# Dekho: proxy kahin bhi pass kar do (jaise real client ho). Pehla use hi load karta hai.
# Module level pe `client = LazyProxy(HeavyClient)` likho: import tez, load tab jab chahiye.

# ------------------------------------------------------------
# 5.2 Lazy loading ke saath thread-safety (double-checked locking)
# ------------------------------------------------------------
# Do threads ek saath pehli baar access karein to dono loader chala dete hain (do baar load!).

import threading

class LazyUnsafe:
    loads = 0
    def __init__(self):
        self._v = _UNSET
    def get(self):
        if self._v is _UNSET:
            time.sleep(0.01)                     # race window badhane ke liye
            LazyUnsafe.loads += 1
            self._v = object()
        return self._v

lu = LazyUnsafe()
ts = [threading.Thread(target=lu.get) for _ in range(5)]
for t in ts: t.start()
for t in ts: t.join()
print(LazyUnsafe.loads > 1)                      # Output: True     (kai thread ne load kar diya: BUG)

class LazySafe:
    loads = 0
    def __init__(self):
        self._v = _UNSET
        self._lock = threading.Lock()
    def get(self):
        if self._v is _UNSET:                    # 1st check (lock ke bina, tez)
            with self._lock:
                if self._v is _UNSET:            # 2nd check (lock ke andar, sahi)
                    time.sleep(0.01)
                    LazySafe.loads += 1
                    self._v = object()
        return self._v

ls = LazySafe()
ts = [threading.Thread(target=ls.get) for _ in range(5)]
for t in ts: t.start()
for t in ts: t.join()
print(LazySafe.loads)                            # Output: 1      (double-checked locking: sirf ek load)

# Note: @cached_property ke andar Python 3.12+ me per-property lock nahi hota (3.8-3.11 me tha).
# @cache wale function ka cache dict thread-safe hai, par function KAI BAAR chal sakta hai agar
# do thread ek saath pehli baar call karein. Mehenga + side-effect wala kaam ho to khud lock lagao.

# ------------------------------------------------------------
# 5.3 Lazy import
# ------------------------------------------------------------
# Bhari library (pandas, torch) top par import karne se startup dheema. Function ke andar import:
def make_dataframe(rows):
    import json                                  # (demo ke liye halka module; asli me: import pandas as pd)
    return json.dumps(rows)

print(make_dataframe([1, 2]))                    # Output: [1, 2]
# Import sirf function pehli baar chalne par hota hai (sys.modules me cache ho jata hai).
# Module-level __getattr__ (PEP 562) se bhi lazy import: `def __getattr__(name): import x; return x`.
# importlib.util.LazyLoader bhi hai (module attribute pe pehli access par load).


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 Heavy config
# ------------------------------------------------------------
import json, os, tempfile

cfg_path = os.path.join(tempfile.mkdtemp(), "config.json")
with open(cfg_path, "w") as f:
    json.dump({"db_url": "sqlite:///app.db", "workers": 4}, f)

class App:
    reads = 0

    def __init__(self, path):
        self.path = path                         # sirf path yaad, file ABHI nahi padhi

    @cached_property
    def config(self):
        App.reads += 1
        with open(self.path) as f:
            return json.load(f)

    @cached_property
    def db_url(self):
        return self.config["db_url"]             # config ko lazy tarah se use (chain)

    def version(self):
        return "1.0"                             # config chahiye hi nahi

app = App(cfg_path)
print(app.version(), App.reads)                  # Output: 1.0 0      (file padhi hi nahi)
print(app.db_url, App.reads)                     # Output: sqlite:///app.db 1
print(app.config["workers"], App.reads)          # Output: 4 1       (file ek hi baar padhi)

# Fayda: file missing ho to bhi `app.version()` chalta hai. Sirf config use karne par error aayega.
broken = App("/no/such/file.json")
print(broken.version())                          # Output: 1.0
try:
    broken.config
except FileNotFoundError:
    print("config chaha tab error aaya (startup nahi tuta)")   # Output: config chaha tab error aaya (startup nahi tuta)

# ------------------------------------------------------------
# 6.2 ML model loading
# ------------------------------------------------------------
# Model load = GBs ki file + seconds. API server start tab model load na ho, pehli prediction par ho.
# (Simulation: asli torch/transformers nahi, load ka kharcha time.sleep se.)

class Predictor:
    loads = 0

    def __init__(self, model_name):
        self.model_name = model_name

    @cached_property
    def model(self):
        Predictor.loads += 1
        time.sleep(0.05)                         # model weights load
        return {"name": self.model_name, "weights": [0.1, 0.2, 0.3]}

    def predict(self, x):
        w = self.model["weights"]
        return round(sum(wi * x for wi in w), 2)

start = time.perf_counter()
predictor = Predictor("sentiment-v1")
startup = time.perf_counter() - start
print(startup < 0.01, Predictor.loads)           # Output: True 0     (startup tez, model load nahi)

start = time.perf_counter()
print(predictor.predict(10))                     # Output: 6.0
first = time.perf_counter() - start
start = time.perf_counter()
print(predictor.predict(20))                     # Output: 12.0
second = time.perf_counter() - start
print(first > 0.04, second < 0.01, Predictor.loads)   # Output: True True 1
# Pehli prediction dheemi (load), baaki tez. (Trade-off: pehle user ko latency; warm-up se fix:
# startup ke baad background me `predictor.model` touch kar do.)

# ------------------------------------------------------------
# 6.3 Django SimpleLazyObject / lazy()
# ------------------------------------------------------------
# Django me request.user lazy hota hai: har request par DB se user nahi lete, jab view `request.user`
# ko pehli baar use kare (ya request.user.is_authenticated), tab hi session/DB check hota hai.
#
#   # django/utils/functional.py
#   request.user = SimpleLazyObject(lambda: get_user(request))
#   # `request.user` ko chhune se pehle koi DB query nahi.
#
# Django me aur lazy cheezein:
#   - QuerySet: Book.objects.filter(...) turant SQL nahi chalata, iterate/len/list karne par chalta hai
#   - gettext_lazy("Welcome"): translation tab jab string render ho (request ki language pata ho tab)
#   - reverse_lazy("home"): URL conf load hone se pehle define kar sakte ho
#   - settings (LazySettings): `from django.conf import settings` import par load nahi, pehle access par
#
# Hamare LazyProxy jaisa hi idea, bas Django me poora dunder methods ka set hai. Mini QuerySet:

class MiniQuerySet:
    sql_runs = 0

    def __init__(self, rows):
        self._rows = rows
        self._filters = []
        self._cache = None

    def filter(self, fn):
        qs = MiniQuerySet(self._rows)
        qs._filters = self._filters + [fn]       # naya QuerySet, abhi koi kaam nahi (lazy)
        return qs

    def _evaluate(self):
        if self._cache is None:
            MiniQuerySet.sql_runs += 1           # "SQL" yahan chalti hai
            self._cache = [r for r in self._rows if all(f(r) for f in self._filters)]
        return self._cache

    def __iter__(self):
        return iter(self._evaluate())

    def __len__(self):
        return len(self._evaluate())

users = [{"name": "Amit", "age": 25}, {"name": "Riya", "age": 17}, {"name": "Karan", "age": 31}]
qs = MiniQuerySet(users).filter(lambda u: u["age"] >= 18).filter(lambda u: u["name"] != "Karan")
print(MiniQuerySet.sql_runs)                     # Output: 0       (filter lagaye, par kuch chala nahi)
print([u["name"] for u in qs])                   # Output: ['Amit']
print(len(qs), MiniQuerySet.sql_runs)            # Output: 1 1     (dobara evaluate nahi, cache)

# ------------------------------------------------------------
# 6.4 Aur jagah (generators, ORM lazy loading, __getattr__)
# ------------------------------------------------------------
# Generators = lazy sequence: values tab nikalti hain jab maange jayen
def numbers():
    print("   1 ban raha hai"); yield 1
    print("   2 ban raha hai"); yield 2
    print("   3 ban raha hai"); yield 3

g = numbers()
print("generator bana, kuch chala nahi")         # Output: generator bana, kuch chala nahi
print(next(g))
# Output:    1 ban raha hai
# 1
# Baaki 2, 3 ab tak bane hi nahi. (range(10**12) bhi isi liye memory nahi khata)

# Lazy attribute via __getattr__ (pehli access par bana ke cache karo)
class Config:
    def __getattr__(self, name):                 # tab chalta jab attribute mile hi nahi
        print(f"   [{name} load]")
        value = name.upper()
        setattr(self, name, value)               # ab instance me hai, dobara __getattr__ nahi
        return value

cfg = Config()
print(cfg.host)
# Output:    [host load]
# HOST
print(cfg.host)                                  # Output: HOST      (cache se, load nahi)

# ORM lazy loading (SQLAlchemy / Django): author.books pehli baar chhune par query chalti hai.
#   N+1 problem: 100 authors ke liye loop me author.books => 1 + 100 queries.
#   Fix: eager loading (select_related / prefetch_related, joinedload, selectinload).
#   => Lazy hamesha achha nahi; kab eager, kab lazy samajhna zaruri hai (section 7).
#
# Aur jagah:
#   - Python: @cached_property, functools.cache, generators, lazy imports (PEP 562), `__getattr__`
#   - Frameworks: Django QuerySet / SimpleLazyObject, SQLAlchemy relationship(lazy="select")
#   - Frontend: React.lazy / dynamic import, image lazy loading (loading="lazy"), infinite scroll
#   - Spark / Dask / Polars lazy frames: transformations jodte jao, .collect()/.compute() par chalta hai
#   - Java: Supplier, Guava Suppliers.memoize, Hibernate lazy fetch
#   - OS: demand paging, copy-on-write (sirf zarurat par memory page milta hai)
#   - Singleton: pehli baar getInstance() par instance banana (lazy singleton)


# ============================================================
# 7. Eager vs Lazy
# ============================================================

# | Point              | Eager (pehle se)                   | Lazy (zarurat par)                      |
# |--------------------|------------------------------------|-----------------------------------------|
# | Kab banta hai      | Startup / construction pe          | Pehli access par                        |
# | Startup speed      | Dheema                             | Tez                                     |
# | Pehla use          | Tez (pehle se ready)               | Dheema (load ka kharcha yahin)          |
# | Memory             | Hamesha use hoti hai               | Sirf agar zarurat padi                  |
# | Errors             | Startup pe pata (fail fast)        | Late pata (production me pehle user pe) |
# | Predictability     | Zyada (latency same)               | Kam (pehla user dheema)                 |
# | Thread-safety      | Aasan                              | Locking chahiye                         |
# | Debugging          | Aasan                              | Mushkil (kab load hua?)                 |
#
# Kab Eager:  fail fast chahiye (config galat to start hi na ho), latency predictable honi chahiye,
#             cheez hamesha chahiye, ya sasta hai.
# Kab Lazy:   cheez shayad kabhi na chahiye, startup tez chahiye, mehenga load, optional feature.
#
# Beech ka raasta: lazy + warm-up (startup ke baad background me touch kar do) ya
#                  lazy load, par validation (config sahi hai ya nahi) startup pe eager.


# ============================================================
# 8. UML diagram
# ============================================================

#      +---------------+          +---------------------+          +-----------------+
#      |    Client     |--------->|     LazyHolder      |--------->|  RealObject     |
#      +---------------+  access  +---------------------+  creates +-----------------+
#      | use()         |          | - _value: Unset     |  (first  | + operation()   |
#      +---------------+          | - _factory          |   time)  +-----------------+
#                                 | + get()             |
#                                 +---------------------+
#                                 get():
#                                   if _value is Unset: _value = _factory()
#                                   return _value
#
# Mermaid:
mermaid_lazy = """
classDiagram
    class LazyHolder {
        -value
        -factory
        +get()
    }
    class RealObject {
        +operation()
    }
    class Client
    Client ..> LazyHolder : access
    LazyHolder ..> RealObject : creates on first use
"""
print(mermaid_lazy.strip().splitlines()[0])      # Output: classDiagram

# Flow:  access #1 -> holder.get() -> value Unset -> factory() -> cache -> return
#        access #2 -> holder.get() -> value hai -> return (factory nahi)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Startup tez: mehenga kaam shuru me nahi
#   2. Memory bachat: jo kabhi use nahi hua wo bana hi nahi
#   3. Optional features ka kharcha sirf unko jo use karein
#   4. Unit test tez (jo test heavy cheez nahi chhoota uska load nahi)
#   5. Circular import/dependency todne me madad (import/construct late)
#   6. Python me bahut aasan: @cached_property / @cache (ek line)
#
# --- Nuksan ---
#   1. Pehli access dheemi (user ko latency spike)
#   2. Errors late pata chalte hain (bad config production me pehle user par fail)
#   3. Thread-safety: do threads ek saath pehli baar -> double load (lock chahiye)
#   4. Stale cache: data badla par cached value purani (invalidate karna padta hai)
#   5. Debugging mushkil: "ye kab load hua?" side effects chhupe hote hain
#   6. Hidden cost: attribute access dikhne me sasta, andar bhari load (surprise)
#   7. ORM me N+1 queries (lazy loading ka classic jaal)
#
# --- Kab USE karein ---
#   [ok] Object/value banana mehenga aur shayad kabhi use na ho
#   [ok] Startup time/memory kam rakhni hai
#   [ok] Optional/rarely used cheezein (model, report, plugin)
#   [ok] Computed value jo ek baar nikalni hai aur baar baar chahiye (cached_property)
#   [ok] Module import ka bojh kam karna (lazy import)
#
# --- Kab NAHI karein ---
#   [x] Fail fast chahiye (config validation) -> startup pe eager
#   [x] Latency predictable chahiye (pehla user dheema nahi chalega) -> eager / warm-up
#   [x] Cheez sasta hai ya hamesha use hoti hai -> seedha banao
#   [x] Value badalti rehti hai aur cache stale hoga -> cache mat karo (property)
#   [x] Side-effect wala kaam (DB write, time.now) -> @cache mat lagao
#   [x] ORM me loop ke andar related objects (N+1): eager load karo


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Value None ho sakti hai aur `if self._x is None` se check karna (baar baar load); sentinel use karo
#   2. cached_property ke baad data badla par cache invalidate nahi kiya (stale)
#   3. Methods pe @lru_cache lagana: self cache me atak ke memory leak
#   4. Mutable result cache karna aur koi use badal de (sabke liye badal jata hai)
#   5. Unhashable arguments (list/dict) par @cache/@lru_cache
#   6. Multi-thread me lazy init bina lock (double creation)
#   7. @cache ko side-effect wale / time-dependent function pe lagana
#   8. __slots__ wali class me cached_property
#   9. Lazy bana ke validation bhi lazy kar dena (galat config production pe pehle user par fail)
#   10. ORM loop me lazy loading (N+1 queries)
#   11. Lazy proxy me __getattr__ ke andar khud ke attribute (_obj) access karna (infinite recursion)
#
# Interview Q&A:
#   Q1. Lazy Initialization kya hai?
#       A: Object ya value ko tab banana jab pehli baar zarurat pade, aur phir cache karna.
#
#   Q2. Kab use karte hain?
#       A: Jab banana mehenga ho aur shayad kabhi chahiye hi na ho; startup/memory kam karni ho.
#
#   Q3. @property aur @cached_property me farak?
#       A: property har access par function chalati hai. cached_property pehli baar chalake
#          instance ke __dict__ me result rakh deti hai; baad me function nahi chalta.
#
#   Q4. functools.cache aur lru_cache me farak?
#       A: cache unlimited (3.9+), lru_cache(maxsize=N) me sirf N latest results, purane nikalte hain.
#
#   Q5. cached_property ka cache kaise hatate hain?
#       A: `del obj.attr` (instance __dict__ se delete), phir agli access par dobara compute.
#
#   Q6. Lazy init thread-safe kaise banate hain?
#       A: Double-checked locking (lock ke bahar check, andar dobara check) ya module-level eager init.
#
#   Q7. Lazy aur Singleton ka rishta?
#       A: Lazy singleton: instance pehli get_instance() par banta hai. Python me @cache wala function
#          ya module-level lazy proxy.
#
#   Q8. Lazy aur Proxy pattern?
#       A: Virtual Proxy asli object ki jagah khada hota hai aur pehle use par asli object banata hai.
#
#   Q9. Lazy loading ke nuksan?
#       A: Pehle user ko latency, late errors, thread-safety, stale cache, debugging, ORM N+1.
#
#   Q10. Django me lazy kya hai?
#        A: QuerySet, request.user (SimpleLazyObject), gettext_lazy, reverse_lazy, LazySettings.
#
#   Q11. Generator lazy kyun maane jaate hain?
#        A: Values tab banti hain jab next() maanga jaaye, poori list memory me nahi banti.
#
#   Q12. N+1 problem kya hai?
#        A: Lazy loading me loop ke andar har object ke related data ke liye alag query (1 + N queries).
#           Fix: eager loading (select_related, prefetch_related, joinedload).


# ============================================================
# Quick Comparison
# ============================================================

# Eager Init   -> startup pe sab bana lo (fail fast, predictable)
# Lazy Init    -> pehli zarurat par banao + cache
# Object Pool  -> pehle se N bana ke rakho, udhaar do, wapas lo
# Singleton    -> ek hi instance (aksar lazy)
# Prototype    -> existing clone
# Memoization  -> function ka result arguments ke hisaab se yaad rakho (@cache)
#
# cached_property -> ek instance ka lazy attribute
# @cache          -> function result (arguments ke hisaab se)


# ============================================================
# Quick Revision
# ============================================================

# Lazy Init
#     -> pehli zarurat par banao, cache karo, dobara mat banao
#
# Python
#     -> @cached_property (instance), @cache / lru_cache (function), generators, __getattr__
#
# Raaz
#     -> cached_property result ko instance __dict__ me rakhti hai
#
# Dhyan
#     -> stale cache (del obj.attr), thread-safety (double-checked lock), None sentinel,
#        methods pe lru_cache = leak, __slots__ me nahi chalta
#
# Trade-off
#     -> startup tez + memory bachat  vs  pehli access dheemi + late errors
#
# Real-world
#     -> Django QuerySet/request.user, ML model load, heavy config, lazy imports, ORM relationships
#
# Principles
#     -> YAGNI (jo chahiye nahi wo mat banao), resource efficiency


# ============================================================
# Easy Memory Trick
# ============================================================

# Lazy Init        -> "JAB ZARURAT, TAB BANAO; EK BAAR; YAAD RAKHO"
# Eager            -> "PEHLE SE TAYYAR, STARTUP DHEEMA"
# cached_property  -> "INSTANCE KA LAZY ATTRIBUTE"
# @cache           -> "ARGUMENT KE HISAAB SE YAAD"
# Stale            -> "del obj.attr SE CACHE HATAO"
# Thread           -> "LOCK + DOBARA CHECK"
# ORM              -> "LAZY = N+1 KA JAAL"
