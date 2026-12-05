# Creational Pattern: Singleton

# Intent (maqsad):
#   Ensure a class has ONLY ONE instance, and provide a GLOBAL access point to it.
#   Matlab: Class ka poore program me sirf ek hi object bane, aur sab jagah se wahi object mile.
#
# Real life: Desh ka President / Prime Minister. Ek waqt me ek hi hota hai.
#            Koi bhi "India ka PM" maange to hamesha wahi ek insaan milta hai.
#
# Kab zaruri? Jab kuch cheez ek hi honi chahiye aur sab ko share karni ho:
#   - Logging system, configuration/settings, database connection pool, cache,
#     thread pool, device driver (printer spooler), app-wide state.
#
# Singleton GoF ke sabse famous AUR sabse zyada GALAT use hone wale patterns me se hai.
# Isliye is file me use karne ke saath-saath uske nuksan aur alternatives bhi poore dekhenge.

'''
  1. Singleton kya hai, kyun (Problem)
  2. Python tareeke
     2.1 Module-level object (sabse Pythonic)
     2.2 __new__ override (+ __init__ dobara chalne ka gotcha)
     2.3 Decorator based
     2.4 Metaclass based
     2.5 Borg / Monostate (state share, instance alag)
  3. Thread-safety (race condition, Lock, double-checked locking)
  4. Singleton ke Problems (global state, testing, hidden dependency, subclassing)
  5. Alternatives (Dependency Injection, module, lru_cache factory)
  6. Real-world examples (logging, settings, DB connection pool, cache)
  7. Kaunsa tareeka kab chunein (comparison)
  8. UML diagram
  9. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Singleton kya hai, kyun (Problem)
# ============================================================

# --- Problem: bina Singleton ke ---
# Maan lo ek AppConfig class hai jo file se settings padhti hai (mehngi operation).
# Agar har jagah AppConfig() likhein to har baar naya object + file dobara padhi jayegi,
# aur alag alag jagah alag alag config ho sakti hai (inconsistency).

class AppConfigNormal:
    def __init__(self):
        self.debug = False
        self.db_url = "sqlite:///app.db"

c1 = AppConfigNormal()
c2 = AppConfigNormal()
c1.debug = True                              # ek jagah badla
print(c2.debug)                              # Output: False   (doosre ko pata hi nahi)
print(c1 is c2)                              # Output: False   (2 alag objects)

# Chahiye: c1 aur c2 ek hi object ho, taaki badlav sab jagah dikhe.

# --- Singleton ke 2 zaruri hisse ---
#   1. Sirf EK instance (class khud ensure kare ki dobara object na bane)
#   2. GLOBAL access point (kahin se bhi us ek instance tak pahunch sako)

# Python me built-in Singletons pehle se hain:
print(type(None)() is None)                  # Output: True   (None ka sirf ek hi object)
print(None is None)                          # Output: True
a = True
print((1 == 1) is a)                         # Output: True   (True ka bhi ek hi object)
print(... is Ellipsis)                       # Output: True   (Ellipsis bhi singleton)


# ============================================================
# 2. Python tareeke
# ============================================================

# ------------------------------------------------------------
# 2.1 Module-level object (sabse Pythonic)
# ------------------------------------------------------------
# Python me module pehli baar import hone par SIRF EK baar chalta hai aur sys.modules me
# cache ho jata hai (file 10). Isliye module ka koi bhi object natural Singleton hai.
#
# Asli project me:
#   # settings.py
#   class Settings:
#       def __init__(self):
#           self.debug = False
#           self.db_url = "sqlite:///app.db"
#
#   settings = Settings()          # module import hote hi ek hi baar bana
#
#   # kisi bhi doosri file me
#   from settings import settings  # sab ko wahi ek object milega
#
# Neeche same cheez live simulate karte hain (file banaye bina):

import sys
import types

settings_mod = types.ModuleType("settings_demo")
exec(
    """
class Settings:
    def __init__(self):
        self.debug = False
        self.db_url = "sqlite:///app.db"

settings = Settings()
""",
    settings_mod.__dict__,
)
sys.modules["settings_demo"] = settings_mod

from settings_demo import settings as s1
from settings_demo import settings as s2

print(s1 is s2)                              # Output: True
s1.debug = True
print(s2.debug)                              # Output: True   (sab jagah wahi badlav)

# Fayde:
#   - Sabse simple (class me koi special code nahi)
#   - Thread-safe (import lock Python deta hai, module ek baar hi execute hota hai)
#   - Test me aasani se badal sakte ho (settings.debug = ... ya mock.patch)
# Nuksan:
#   - Import hote hi object ban jata hai (eager). Lazy chahiye to alag tareeka (get_settings() function).
#   - Class se doosra object phir bhi ban sakta hai (Settings() likh do). Ye sirf "convention" hai.
#
# Rule: Python me 90% jagah yehi kaafi hai. Class wala Singleton tabhi jab sach me
#       "doosra object bana hi na paye" ki guarantee chahiye.


# ------------------------------------------------------------
# 2.2 __new__ override
# ------------------------------------------------------------
# __new__ object BANATA hai (file 03). Isko override karke har baar wahi purana object de do.

class Logger:
    _instance = None                         # ek jagah store (class attribute)

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            print("Naya Logger object ban raha hai")
            cls._instance = super().__new__(cls)
        return cls._instance

    def log(self, msg):
        return f"[LOG] {msg}"

l1 = Logger()                                # Output: Naya Logger object ban raha hai
l2 = Logger()                                # (kuch print nahi, purana wahi object)
print(l1 is l2)                              # Output: True
print(l1.log("hello"))                       # Output: [LOG] hello
print(id(l1) == id(l2))                      # Output: True

# --- GOTCHA: __init__ har baar dobara chalta hai! ---
# Class() likhne par __new__ ke baad Python HAMESHA __init__ bhi chalata hai,
# chahe __new__ ne purana object diya ho. Isse purana data RESET ho sakta hai.

class BadConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        print("__init__ chala")
        self.value = 0                       # har baar 0 ho jayega!

a = BadConfig()                              # Output: __init__ chala
a.value = 99
b = BadConfig()                              # Output: __init__ chala   (dobara!)
print(b.value)                               # Output: 0    (99 gayab! galat)
print(a is b)                                # Output: True

# --- FIX: init guard ---
class GoodConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:                # dobara init mat karo
            return
        print("sirf pehli baar init")
        self.value = 0
        self._initialized = True

a = GoodConfig()                             # Output: sirf pehli baar init
a.value = 99
b = GoodConfig()                             # (kuch print nahi)
print(b.value)                               # Output: 99
print(a is b)                                # Output: True

# Doosra fix: __init__ me kuch mat karo, setup ek alag method (setup/configure) me rakho.
# Ya Metaclass tareeka (2.4) use karo, jahan __init__ sirf ek baar chalta hai.


# ------------------------------------------------------------
# 2.3 Decorator based
# ------------------------------------------------------------
# Class pe @singleton lagao, wo us class ko Singleton bana de. Class me khud kuch likhna nahi.

# --- Version A: Simple (function return karta hai) ---
def singleton_simple(cls):
    instances = {}

    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]

    return get_instance

@singleton_simple
class Database:
    def __init__(self, url="sqlite://"):
        print(f"DB connect: {url}")
        self.url = url

d1 = Database("postgres://a")                # Output: DB connect: postgres://a
d2 = Database("postgres://b")                # (kuch print nahi, purana wahi, naya URL ignore)
print(d1 is d2)                              # Output: True
print(d2.url)                                # Output: postgres://a

# PROBLEM: Database ab class nahi, ek FUNCTION ban gayi.
print(type(Database).__name__)               # Output: function
try:
    isinstance(d1, Database)                 # isinstance ko class chahiye
except TypeError:
    print("isinstance fail (Database ab function hai)")
    # Output: isinstance fail (Database ab function hai)
# Inheritance bhi nahi ho sakti (class Child(Database) -> error).

# --- Version B: Class preserve karne wala decorator ---
import functools

def singleton(cls):
    original_new = cls.__new__
    instances = {}

    @functools.wraps(original_new)
    def __new__(klass, *args, **kwargs):
        if klass not in instances:
            instances[klass] = object.__new__(klass)
        return instances[klass]

    cls.__new__ = __new__
    return cls

@singleton
class Cache:
    def __init__(self):
        self.data = {}

c1 = Cache()
c2 = Cache()
print(c1 is c2)                              # Output: True
print(isinstance(c1, Cache))                 # Output: True   (class preserve hui)
print(type(Cache).__name__)                  # Output: type
# Dhyan: Is version me bhi __init__ har baar chalega (2.2 ka gotcha). self.data dobara {} ho jayega.
c1.data["a"] = 1
c3 = Cache()
print(c3.data)                               # Output: {}   (reset ho gaya)

# Fayda: Reusable (kisi bhi class pe @singleton), class code saaf.
# Nuksan: Version A me class ka type badal jata hai. Version B me __init__ gotcha.


# ------------------------------------------------------------
# 2.4 Metaclass based (sabse robust class-based tareeka)
# ------------------------------------------------------------
# Metaclass class ke "banne aur call hone" ko control karta hai (file 08).
# __call__ override karke Class() ko hi intercept kar lete hain.
# Fayda: __new__ aur __init__ dono sirf EK baar chalte hain (init gotcha nahi).

class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Settings(metaclass=SingletonMeta):
    def __init__(self, env="dev"):
        print(f"Settings load ho rahi hai ({env})")
        self.env = env
        self.debug = False

s1 = Settings("prod")                        # Output: Settings load ho rahi hai (prod)
s2 = Settings("test")                        # (kuch print nahi, __init__ dobara nahi chala)
print(s1 is s2)                              # Output: True
print(s2.env)                                # Output: prod
print(isinstance(s1, Settings))              # Output: True

# Subclass ka apna alag singleton (kyunki dict me cls key hai):
class ChildSettings(Settings):
    pass

cs1 = ChildSettings()                        # Output: Settings load ho rahi hai (dev)
cs2 = ChildSettings()
print(cs1 is cs2)                            # Output: True
print(cs1 is s1)                             # Output: False   (parent ka alag, child ka alag)

# Test ke liye reset (zaruri!):
SingletonMeta._instances.clear()
s3 = Settings("fresh")                       # Output: Settings load ho rahi hai (fresh)
print(s3 is s1)                              # Output: False   (naya object, purana hat gaya)

# Fayda: __init__ ek baar, subclass sahi, class preserve, decorator se zyada saaf.
# Nuksan: Metaclass concept thoda advanced. Metaclass conflict (doosre metaclass wale parent ke saath).


# ------------------------------------------------------------
# 2.5 Borg / Monostate (state share, instance alag)
# ------------------------------------------------------------
# Alex Martelli ka idea: "Instance ek ho ya na ho, kya farak padta hai? STATE ek honi chahiye."
# Singleton: ek hi object.   Borg: kai objects, par sabka data (__dict__) SHARED.
# Naam: Star Trek ke Borg (sab ek hive-mind).

class Borg:
    _shared_state = {}

    def __init__(self):
        self.__dict__ = self._shared_state   # sabka __dict__ ek hi dictionary

class Preferences(Borg):
    pass

p1 = Preferences()
p2 = Preferences()
p1.theme = "dark"                            # p1 pe set kiya
print(p2.theme)                              # Output: dark   (p2 ko mil gaya)
print(p1 is p2)                              # Output: False  (alag objects)
print(p1.__dict__ is p2.__dict__)            # Output: True   (par state ek)

# Borg ka fayda:
#   - Class normal jaisi dikhti hai, __new__/metaclass ka jaadu nahi
#   - Subclassing aasan (har subclass ka alag shared state: apni _shared_state de do)
#   - __init__ gotcha nahi
# Borg ka nuksan:
#   - "Singleton" nahi hai (isinstance/identity check kaam nahi karega: p1 is p2 False)
#   - Sab instances ek hi state share karte hain, to kabhi surprise ho sakta hai

# Har subclass ka alag state:
class NetworkPrefs(Borg):
    _shared_state = {}                       # apni alag dict

n1 = NetworkPrefs()
n1.proxy = "none"
print(hasattr(p1, "proxy"))                  # Output: False   (alag group)
print(NetworkPrefs().proxy)                  # Output: none


# ============================================================
# 3. Thread-safety (Lock, double-checked locking)
# ============================================================

# Multi-threaded program me 2 threads EK SAATH check kar sakte hain:
#   Thread A: "instance None hai?" -> haan
#   Thread B: "instance None hai?" -> haan   (A ne abhi banaya nahi)
#   A banata hai object 1, B banata hai object 2  -> 2 instances! Singleton tut gaya.
# Isse "race condition" kehte hain.

import threading
import time

def count_unique_instances(factory, n_threads=5):
    """n threads ek saath factory() chalaate hain, kitne alag objects bane wo batao."""
    results = []
    barrier = threading.Barrier(n_threads)   # sab threads ek saath start ho

    def worker():
        barrier.wait()
        results.append(factory())

    threads = [threading.Thread(target=worker) for _ in range(n_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return len({id(r) for r in results})

# --- Unsafe (bina lock) ---
class UnsafeSingleton:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            time.sleep(0.05)                 # object banane me thoda waqt lagta hai (race window)
            cls._instance = super().__new__(cls)
        return cls._instance

n = count_unique_instances(UnsafeSingleton)
print(n > 1)                                 # Output: True   (kai instances ban gaye, Singleton toota)

# --- Safe 1: Lock har baar (simple par thoda slow) ---
class LockedSingleton:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:                      # har call pe lock (get hone par bhi)
            if cls._instance is None:
                time.sleep(0.05)
                cls._instance = super().__new__(cls)
        return cls._instance

print(count_unique_instances(LockedSingleton))   # Output: 1

# --- Safe 2: Double-Checked Locking (DCL) ---
# Pehle bina lock ke check (fast path), ek baar object ban jaye to lock lagta hi nahi.
# Sirf shuru ke kuch threads lock tak pahunchte hain, unme se ek banata hai, doosre andar dobara check karte hain.

class SafeSingleton:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:            # 1st check (bina lock, tez)
            with cls._lock:
                if cls._instance is None:    # 2nd check (lock ke andar, safe)
                    time.sleep(0.05)
                    cls._instance = super().__new__(cls)
        return cls._instance

print(count_unique_instances(SafeSingleton))     # Output: 1

# Kyun 2 baar check? Agar sirf pehla check ho (lock ke andar dobara nahi) to:
#   A aur B dono pehla check pass karke lock ke bahar khade hain.
#   A lock leke object banata hai. B lock milte hi (A ke baad) DOBARA bana dega.
# Isliye lock ke ANDAR bhi check zaruri.

# --- Safe 3: Metaclass + Lock ---
class ThreadSafeMeta(type):
    _instances = {}
    _lock = threading.Lock()

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    time.sleep(0.05)
                    cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Pool(metaclass=ThreadSafeMeta):
    pass

print(count_unique_instances(Pool))          # Output: 1

# --- Safe 4: Module-level (sabse aasan, Python import lock deta hai) ---
# Module ek baar hi execute hota hai, aur import ke time Python khud lock use karta hai.
# Isliye tension hi nahi.

# --- Safe 5: functools.lru_cache factory (thread-safe cache, simple) ---
from functools import lru_cache

@lru_cache(maxsize=None)
def get_settings():
    print("Settings ban rahi hai")
    return {"debug": False}

x = get_settings()                           # Output: Settings ban rahi hai
y = get_settings()                           # (cache se)
print(x is y)                                # Output: True
# Dhyan: lru_cache me function ke andar ka code kai threads ek saath chala sakte hain
# (cache bharne se pehle), par ek hi dhang ka result store hota hai. Strict "sirf ek baar" ke
# liye Lock zaruri.

# Python me GIL ka matlab ye NAHI ki race nahi hoti: "check" aur "assign" ke beech thread
# switch ho sakta hai (jaise upar sleep se dikhaya). Isliye Lock zaruri.
# Multiprocessing me har process ka apna alag Singleton hota hai (memory share nahi hoti).


# ============================================================
# 4. Singleton ke Problems
# ============================================================

# Singleton ko aksar "anti-pattern" bhi kaha jata hai, kyunki ye dikhne me simple hai par
# bade project me dard deta hai.

# --- Problem 1: Global state ---
# Singleton asal me ek "global variable" hai, bas OOP ka jama pehna hua.
# Koi bhi code kahin se bhi usko badal sakta hai, aur dusre code ko pata nahi chalta.

class CounterSingleton(metaclass=SingletonMeta):
    def __init__(self):
        self.count = 0

SingletonMeta._instances.clear()

def feature_a():
    CounterSingleton().count += 10           # kahin chupke se badla

def feature_b():
    return CounterSingleton().count          # ye khud kuch nahi badalta

feature_a()
print(feature_b())                           # Output: 10
# feature_b ka result feature_a ke karan alag aaya. "Spooky action at a distance".
# Debug karna mushkil: count kisne badla? Kahin bhi se ho sakta hai.

# --- Problem 2: Testing mushkil ---
# Ek test ka state doosre test me chala jata hai (tests independent nahi rehte).

def test_one():
    CounterSingleton().count = 5

def test_two():
    return CounterSingleton().count          # expected: 0 (fresh), mila: test_one ka 5

test_one()
print(test_two())                            # Output: 5   (test_one ne test_two ko bigaad diya)
# Test order badal do to result badal jata hai (flaky tests).
# Fix: har test se pehle reset (SingletonMeta._instances.clear()), ya DI use karo (section 5).

# --- Problem 3: Hidden dependencies ---
# Function/class ke signature me dikhta hi nahi ki wo Singleton use kar raha hai.

class OrderService:
    def place(self, order):
        db = DatabaseSingleton()             # chhupi hui dependency (constructor me nahi dikhi)
        return db.save(order)

class DatabaseSingleton(metaclass=SingletonMeta):
    def save(self, order):
        return f"saved {order}"

SingletonMeta._instances.clear()
print(OrderService().place("O1"))            # Output: saved O1
# OrderService() ko dekh ke pata nahi chalta ki use DB chahiye. Mock karna bhi mushkil.
# (DIP, file 18, ka ulta: concrete class par seedha depend.)

# --- Problem 4: SRP todta hai ---
# Singleton class 2 kaam karti hai: (1) apna business logic, (2) apni instance ginti control karna.

# --- Problem 5: Subclassing aur extension mushkil ---
# __new__ wale tareeke me parent ka _instance child ke saath share ho sakta hai (confusing).

class ParentS:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

class ChildS(ParentS):
    pass

p = ParentS()
c = ChildS()
print(p is c)                                # Output: True   (child ko bhi parent ka hi object mil gaya!)
print(type(c).__name__)                      # Output: ParentS   (ChildS ka object chahiye tha)
# Fix: metaclass tareeka (dict me cls key) ya har class ka apna _instance.

# --- Problem 6: Concurrency/Scaling ---
# Multi-process / multi-server deployment me "ek hi instance" sirf ek process tak seemit hai.
# Poore system me ek hi hona chahiye to external store (Redis, DB) chahiye.

# --- Problem 7: Lifecycle (kab bane, kab khatam) ---
# Singleton program ke end tak zinda rehta hai. Resources (connections, memory) free karna mushkil.


# ============================================================
# 5. Alternatives
# ============================================================

# ------------------------------------------------------------
# 5.1 Dependency Injection (sabse achha alternative)
# ------------------------------------------------------------
# Ek hi object banao (main/composition root me), aur use BAHAR se jaha chahiye wahan pass karo.
# Object ek hi hai (Singleton jaisa fayda), par global nahi (Singleton ka nuksan nahi).
# (File 18: Dependency Inversion / Injection.)

class Database:                              # normal class, koi Singleton jaadu nahi
    def __init__(self, url):
        self.url = url

    def save(self, item):
        return f"{self.url}: saved {item}"

class OrderServiceDI:
    def __init__(self, db):                  # dependency saaf dikh rahi hai
        self.db = db

    def place(self, order):
        return self.db.save(order)

class UserServiceDI:
    def __init__(self, db):
        self.db = db

    def register(self, name):
        return self.db.save(name)

# Composition root: ek jagah ek hi object banao aur sab ko do
db = Database("postgres://prod")
orders = OrderServiceDI(db)
users = UserServiceDI(db)
print(orders.place("O1"))                    # Output: postgres://prod: saved O1
print(users.register("Amit"))                # Output: postgres://prod: saved Amit
print(orders.db is users.db)                 # Output: True   (ek hi DB object, par global nahi)

# Test me fake DB aasani se:
class FakeDB:
    def save(self, item):
        return f"fake saved {item}"

print(OrderServiceDI(FakeDB()).place("T1"))  # Output: fake saved T1

# ------------------------------------------------------------
# 5.2 Module-level object (2.1 dekho)
# ------------------------------------------------------------
# Class me koi special code nahi. Simple. Pythonic.

# ------------------------------------------------------------
# 5.3 Factory function + lru_cache (lazy "singleton")
# ------------------------------------------------------------
@lru_cache(maxsize=None)
def get_db():
    return Database("postgres://lazy")

print(get_db() is get_db())                  # Output: True
get_db.cache_clear()                         # test me reset ka aasan tareeka
print(get_db() is get_db())                  # Output: True   (naya object, par phir ek hi)

# ------------------------------------------------------------
# 5.4 Class ko hi "singleton" jaisa use karna (static/class methods)
# ------------------------------------------------------------
class Registry:
    _items = {}

    @classmethod
    def register(cls, key, value):
        cls._items[key] = value

    @classmethod
    def get(cls, key):
        return cls._items.get(key)

Registry.register("a", 1)
print(Registry.get("a"))                     # Output: 1
# Object banane ki zarurat hi nahi, class khud ek hi hai. (Par ye bhi global state hai.)

# ------------------------------------------------------------
# 5.5 Context-local state (contextvars) / per-request object
# ------------------------------------------------------------
# Web apps me "current user", "request id" jaisi cheez global nahi, har request ki apni honi chahiye.
from contextvars import ContextVar

current_user = ContextVar("current_user", default="guest")
current_user.set("Amit")
print(current_user.get())                    # Output: Amit

# Kab kya chunein:
#   Ek hi shared cheez, testable chahiye         -> Dependency Injection
#   Simple config / helper                       -> Module-level object
#   Lazy + simple                                -> lru_cache factory
#   Har request/thread ka apna                   -> contextvars / threading.local
#   Sach me "ek hi instance" ki guarantee chahiye-> Metaclass Singleton (thread-safe)


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 Logging config / Logger registry
# ------------------------------------------------------------
# Python ka logging module ek registry hai: same naam pe hamesha same Logger milta hai.
# (Technically Multiton: "naam ke hisaab se ek ek instance". Root logger Singleton jaisa hai.)

import logging

log_a = logging.getLogger("app")
log_b = logging.getLogger("app")
log_c = logging.getLogger("app.db")
print(log_a is log_b)                        # Output: True   (same naam = same object)
print(log_a is log_c)                        # Output: False  (naya naam = naya logger)
print(logging.getLogger() is logging.getLogger())   # Output: True   (root logger)

# Isse ek file me configure karo, poore project me wahi config milta hai:
#   logging.basicConfig(level=logging.INFO)    # ek baar, main.py me
#   logger = logging.getLogger(__name__)       # har module me

# Apna Multiton (naam ke hisaab se ek instance):
class NamedLogger:
    _loggers = {}

    def __new__(cls, name):
        if name not in cls._loggers:
            inst = super().__new__(cls)
            inst.name = name
            cls._loggers[name] = inst
        return cls._loggers[name]

print(NamedLogger("x") is NamedLogger("x"))  # Output: True
print(NamedLogger("x") is NamedLogger("y"))  # Output: False

# ------------------------------------------------------------
# 6.2 Settings / Configuration
# ------------------------------------------------------------
# Django ka `from django.conf import settings` ek lazy singleton object hai.
# Poore app me wahi ek settings. Humara chhota version:

class AppSettings(metaclass=SingletonMeta):
    def __init__(self):
        self._data = {"debug": False, "db_url": "sqlite:///app.db", "max_users": 100}

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value

SingletonMeta._instances.clear()
AppSettings().set("debug", True)
print(AppSettings().get("debug"))            # Output: True   (kahin se bhi same settings)
print(AppSettings().get("timeout", 30))      # Output: 30

# ------------------------------------------------------------
# 6.3 DB Connection Pool
# ------------------------------------------------------------
# Har request pe naya connection banana mehnga hai. Ek Pool (Singleton) kuch connections bana ke
# rakhta hai, jo chahiye le lo, kaam ke baad wapas rakh do.

import queue

class ConnectionPool(metaclass=SingletonMeta):
    def __init__(self, size=2):
        print(f"Pool ban raha hai, size={size}")
        self._pool = queue.Queue()
        for i in range(size):
            self._pool.put(f"conn-{i + 1}")

    def acquire(self):
        return self._pool.get_nowait()

    def release(self, conn):
        self._pool.put(conn)

SingletonMeta._instances.clear()
pool1 = ConnectionPool(2)                    # Output: Pool ban raha hai, size=2
pool2 = ConnectionPool(10)                   # (size=10 ignore, purana pool wahi)
print(pool1 is pool2)                        # Output: True

c1 = pool1.acquire()
c2 = pool2.acquire()                         # doosre variable se bhi wahi pool
print(c1, c2)                                # Output: conn-1 conn-2
try:
    pool1.acquire()                          # sab connections ghire hue
except queue.Empty:
    print("Pool khaali, wait karo")          # Output: Pool khaali, wait karo
pool1.release(c1)
print(pool2.acquire())                       # Output: conn-1   (release hua connection phir mila)

# Asli libraries (SQLAlchemy engine, psycopg2 pool, requests.Session) isi idea par chalti hain.
# Dhyan: Singleton pool + Dependency Injection me pass karna (global access nahi) behtar hai.

# ------------------------------------------------------------
# 6.4 Cache
# ------------------------------------------------------------
# App-wide shared cache. Ek hi cache sab ko, taaki ek jagah ka result dusri jagah kaam aaye.

class Cache(metaclass=SingletonMeta):
    def __init__(self):
        self._store = {}
        self.hits = 0
        self.misses = 0

    def get_or_compute(self, key, compute):
        if key in self._store:
            self.hits += 1
            return self._store[key]
        self.misses += 1
        self._store[key] = compute()
        return self._store[key]

SingletonMeta._instances.clear()

def slow_square(n):
    return n * n

cache = Cache()
print(cache.get_or_compute(4, lambda: slow_square(4)))      # Output: 16   (miss, calculate)
print(Cache().get_or_compute(4, lambda: slow_square(4)))    # Output: 16   (hit, doosre "object" se)
print(Cache().hits, Cache().misses)                         # Output: 1 1

# ------------------------------------------------------------
# 6.5 Aur jagah jahan Singleton dikhta hai
# ------------------------------------------------------------
#   - Python: None, True, False, Ellipsis, NotImplemented
#   - Python: logging root logger, sys.modules, `random` module ka default Random object
#   - Django: settings, apps registry, default cache
#   - Hardware: Printer spooler, GPU context, Device manager
#   - Game: GameManager, AudioManager, ScoreBoard
#   - Application: Thread pool, Event bus, Feature flags, App state store (Redux jaisa)

# random module ka example:
import random
print(isinstance(random._inst, random.Random))              # Output: True
# random.random() asal me ek hi hidden Random object (_inst) ka method hai.


# ============================================================
# 7. Kaunsa tareeka kab chunein (Comparison)
# ============================================================

# | Tareeka            | Simple | Thread-safe | __init__ ek baar | Subclass sahi | Notes                      |
# |--------------------|--------|-------------|------------------|---------------|----------------------------|
# | Module-level       | Haan   | Haan        | Haan             | n/a           | Sabse Pythonic, pehla choice|
# | __new__ override   | Haan   | Lock chahiye| NAHI (gotcha)    | Gadbad        | init guard lagao           |
# | Decorator (A)      | Haan   | Lock chahiye| Haan             | NAHI          | class function ban jaati   |
# | Decorator (B)      | Medium | Lock chahiye| NAHI (gotcha)    | Theek         | class preserve             |
# | Metaclass          | Medium | Lock chahiye| Haan             | Haan          | Sabse robust class tareeka |
# | Borg               | Haan   | n/a         | Har baar         | Haan          | Identity nahi, state shared|
# | DI (alternative)   | Haan   | n/a         | Haan             | Haan          | Testing ke liye best       |
#
# Decision:
#   1. Pehle socho: sach me Singleton chahiye? DI se kaam chal sakta hai? (aksar haan)
#   2. Simple shared object -> module-level
#   3. Class-level guarantee + subclass + init once -> Metaclass
#   4. Threads hain -> Lock + double-checked locking
#   5. Sirf state share karni -> Borg


# ============================================================
# 8. UML diagram
# ============================================================

#   +--------------------------------------+
#   |              Singleton               |
#   +--------------------------------------+
#   | - _instance: Singleton  {static}     |
#   +--------------------------------------+
#   | - __init__()  / __new__()            |   <- constructor controlled
#   | + get_instance(): Singleton {static} |   <- global access point
#   | + business_method()                  |
#   +--------------------------------------+
#              ^
#              |  uses (client hamesha get_instance / Class() se wahi object leta hai)
#   +----------------------+
#   |        Client        |
#   +----------------------+
#
# Mermaid:
mermaid_singleton = """
classDiagram
    class Singleton {
        -Singleton _instance$
        -Singleton()
        +getInstance() Singleton$
        +businessMethod()
    }
    Client ..> Singleton : uses
"""
print(mermaid_singleton.strip().splitlines()[0])            # Output: classDiagram

# Participants:
#   Singleton : ek instance rakhta hai, creation control karta hai, get_instance() deta hai
#   Client    : Singleton ka instance use karta hai
#
# Flow:  Client -> Singleton.get_instance()
#          instance None? -> banao, store karo      (pehli baar)
#          instance hai?  -> wahi return karo       (baad me)


# ============================================================
# 9. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Har cheez ko Singleton bana dena ("sirf ek hi to chahiye") -> global state ka jungle
#   2. __new__ approach me __init__ ka gotcha bhool jana (data reset)
#   3. Thread-safety ignore karna (multi-threaded app me 2 instances)
#   4. Test me reset na karna -> tests ek doosre pe asar daalte hain
#   5. Singleton ke andar business logic + instance control dono (SRP)
#   6. Singleton me mutable global state rakhna aur kahin se bhi badalna
#   7. Subclass ke saath _instance share ho jana
#   8. Multiprocess me sochna ki "ek hi instance" hai (har process me alag hota hai)
#   9. Decorator (Version A) se class ko function bana dena (isinstance, inheritance toot'te hain)
#
# Interview Q&A:
#   Q1. Singleton kya hai?
#       A: Pattern jo ensure kare ki class ka sirf ek instance ho aur uska global access point mile.
#
#   Q2. Python me Singleton ke kitne tareeke?
#       A: Module-level, __new__, decorator, metaclass, Borg. (Pythonic: module-level.)
#
#   Q3. Python me module Singleton kyun hota hai?
#       A: Module sys.modules me cache hota hai aur ek hi baar execute hota hai.
#
#   Q4. Singleton vs Borg?
#       A: Singleton: ek object. Borg: kai objects par shared state (__dict__ share).
#
#   Q5. Thread-safe Singleton kaise?
#       A: Lock; behtar: double-checked locking; ya module-level (import lock).
#
#   Q6. Double-checked locking me do baar check kyun?
#       A: Pehla (bina lock) speed ke liye, doosra (lock ke andar) ensure karne ke liye ki
#          lock ke intezaar me khade doosre thread dobara object na banayein.
#
#   Q7. Singleton ko anti-pattern kyun kehte hain?
#       A: Global state, hidden dependencies, testing mushkil, SRP todta hai, tight coupling.
#
#   Q8. Alternative?
#       A: Dependency Injection (ek object banao, pass karo), module-level object, lru_cache factory.
#
#   Q9. __new__ wale Singleton me __init__ do baar kyun chalta hai?
#       A: Python Class() ke baad __new__ ke saath __init__ bhi hamesha call karta hai.
#          Init guard lagao ya metaclass use karo.
#
#   Q10. Singleton ko test kaise karein?
#       A: Har test se pehle instance reset karo, ya DI se fake inject karo.
#
#   Q11. Kya Singleton multiprocessing me kaam karta hai?
#       A: Har process me alag instance banta hai (memory share nahi). Poore system ke liye
#          Redis/DB jaisa external store.
#
#   Q12. Singleton kab sahi hai?
#       A: Jab cheez sach me ek hi honi chahiye (hardware access, logging, config pool),
#          aur DI se manage karna zyada mushkil ho. Phir bhi DI ke saath use karo.


# ============================================================
# Quick Comparison
# ============================================================

# Singleton vs Global variable : Singleton lazy ban sakta hai, creation control, class ke saath behaviour.
#                                Par dono "global state" hain (dard same).
# Singleton vs Borg            : ek object  vs  kai object + shared state
# Singleton vs Multiton        : ek instance  vs  key ke hisaab se ek-ek instance (logging.getLogger)
# Singleton vs DI              : global access  vs  explicitly pass (testable)
# Singleton vs Static class    : static class me object hi nahi, inheritance/interface nahi chalta
# Singleton vs Module          : Module simple aur Pythonic; Singleton class me creation control


# ============================================================
# Quick Revision
# ============================================================

# Singleton
#     -> class ka ek instance + global access point
#
# Python tareeke
#     -> module-level (best), __new__ (init gotcha), decorator, metaclass (robust), Borg (state share)
#
# Thread-safety
#     -> race condition hoti hai; Lock + double-checked locking; module-level natural safe
#
# Problems
#     -> global state, testing mushkil, hidden dependency, SRP, subclass confusion
#
# Alternatives
#     -> Dependency Injection, module-level, lru_cache factory
#
# Real-world
#     -> logging, settings, connection pool, cache
#
# Test ke liye
#     -> reset karne ka tareeka rakho (SingletonMeta._instances.clear())


# ============================================================
# Easy Memory Trick
# ============================================================

# Singleton     -> "EK HI OBJECT, SAB KA SAANJHA"
# Module-level  -> "FILE HI SINGLETON HAI"
# __new__       -> "BANANE SE PEHLE ROKO (par INIT YAAD RAKHO)"
# Metaclass     -> "CLASS CALL PE PEHRA"
# Borg          -> "SHAKAL ALAG, DIMAAG EK"
# Double-check  -> "BAHAR DEKHO, ANDAR PHIR DEKHO"
# Problem       -> "GLOBAL STATE = CHUPA HUA DARD"
# Alternative   -> "BANAO EK, PASS KARO"
