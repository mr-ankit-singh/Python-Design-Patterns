# Creational Pattern: Registry / Multiton (extra)

# Intent (maqsad):
#   REGISTRY : ek jagah (dictionary jaisi) jahan objects/classes ko NAAM (key) se register karte hain,
#              aur baad me kahin se bhi naam se wapas nikaal lete hain.
#   MULTITON : Singleton ka bada bhai. Class ke ek ki jagah KEY ke hisaab se ek-ek instance:
#              har key ke liye ek hi instance (same key -> same object).
#   Matlab: "naam batao, object lo". Naam same to object same (multiton) ya jo register kiya wahi (registry).
#
# Real life: Class ka attendance register / school ka admission register / phone ka contact list.
# Naam se dhundo, wahi entry milti hai. Ya: har sheher ka ek hi Mayor (key = city, instance = Mayor).
# Delhi ka mayor har baar wahi, Mumbai ka alag.
#
# Singleton = poori class ka EK instance.
# Multiton  = har KEY ka EK instance.
# Registry  = naam -> object/class ka phonebook (instance banana zaruri nahi, bas rakhna aur dhoondhna).

'''
  1. Intent aur Problem (objects idhar udhar bikhre, duplicate)
  2. Structure
  3. Registry (naam -> object / class)
     3.1 Simple registry (dict)
     3.2 Class registry + decorator (@register)
     3.3 __init_subclass__ se auto-registration
     3.4 Registry se object banana (Factory ke saath)
  4. Multiton (key -> ek instance)
     4.1 Manual multiton (dict + __new__ / classmethod)
     4.2 Thread-safe multiton
     4.3 Multiton ki memory (WeakValueDictionary)
  5. Singleton vs Multiton vs Registry
  6. Real-world examples
     6.1 logging.getLogger(name) (ASLI Multiton)
     6.2 Django apps registry
     6.3 Plugin registration (entry points)
     6.4 Aur jagah
  7. Pythonic tareeke (module-level, functools.cache, metaclass)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem 1: same naam ke objects baar baar bante hain (duplicate) ---
class DBConnectionBad:
    created = 0
    def __init__(self, name):
        DBConnectionBad.created += 1
        self.name = name

a = DBConnectionBad("users_db")
b = DBConnectionBad("users_db")                 # same naam, par naya object (alag connection)
print(a is b, DBConnectionBad.created)          # Output: False 2

# --- Problem 2: classes/handlers ko naam se dhundhna: if-elif ka jungle ---
def get_exporter_bad(fmt):
    if fmt == "csv":
        return "CSVExporter"
    elif fmt == "json":
        return "JSONExporter"
    elif fmt == "xml":
        return "XMLExporter"
    raise ValueError(fmt)                       # naya format = ye function badlo (OCP toota)

print(get_exporter_bad("json"))                 # Output: JSONExporter

# NUKSAN:
# 1. Same key ke liye kai instances (resource waste, inconsistent state)
# 2. Naam se object/class dhoondhne ke liye if-elif (har naye item par code badlo)
# 3. Koi ek "master list" nahi: kaun kaun available hai ye pata nahi chalta
# 4. Plugins/handlers khud ko register nahi kar sakte
#
# Chahiye: ek registry (naam -> cheez), aur kabhi kabhi "same naam = same object" ki guarantee (multiton).


# ============================================================
# 2. Structure
# ============================================================

#   Registry   : key -> value ka store (dict). register(key, value), get(key), list/all keys.
#   Registrant : jo cheez register hoti hai (instance, class, function, plugin)
#   Client     : naam se registry se value maangta hai
#   Multiton   : Registry + "agar key nahi hai to BANAO, aur store karo" (get-or-create)
#
# Flow (Registry):  register("csv", CSVExporter) ... get("csv") -> CSVExporter
# Flow (Multiton):  get_instance("users") -> pehli baar banao + store; dobara -> wahi
#
# Do alag idea:
#   Registry = lookup (kuch bhi store ho sakta hai: class, function, object)
#   Multiton = instance control (kitne instances, kis key ke liye)


# ============================================================
# 3. Registry (naam -> object / class)
# ============================================================

# ------------------------------------------------------------
# 3.1 Simple registry (dict)
# ------------------------------------------------------------
class Registry:
    def __init__(self, name="registry"):
        self.name = name
        self._items = {}

    def register(self, key, value):
        if key in self._items:
            raise KeyError(f"'{key}' pehle se register hai")      # duplicate roko
        self._items[key] = value
        return value

    def get(self, key):
        try:
            return self._items[key]
        except KeyError:
            raise KeyError(f"'{key}' register nahi hai. Available: {sorted(self._items)}") from None

    def unregister(self, key):
        del self._items[key]

    def __contains__(self, key):
        return key in self._items

    def __iter__(self):
        return iter(sorted(self._items))

    def __len__(self):
        return len(self._items)

settings_registry = Registry("settings")
settings_registry.register("theme", "dark")
settings_registry.register("lang", "hi")
print(settings_registry.get("theme"))           # Output: dark
print(list(settings_registry), len(settings_registry))   # Output: ['lang', 'theme'] 2
print("lang" in settings_registry)              # Output: True

try:
    settings_registry.register("theme", "light")
except KeyError as e:
    print(e)                                    # Output: "'theme' pehle se register hai"

try:
    settings_registry.get("font")
except KeyError as e:
    print(e)                                    # Output: "'font' register nahi hai. Available: ['lang', 'theme']"

# ------------------------------------------------------------
# 3.2 Class registry + decorator (@register)
# ------------------------------------------------------------
# Naya exporter likho aur @register lagao: baaki code ko pata bhi nahi (OCP).

EXPORTERS = Registry("exporters")

def register_exporter(key):
    def decorator(cls):
        EXPORTERS.register(key, cls)             # class ko registry me daalo
        return cls                               # class waisi ki waisi
    return decorator

@register_exporter("csv")
class CSVExporter:
    def export(self, rows):
        return "\n".join(",".join(map(str, r)) for r in rows)

@register_exporter("json")
class JSONExporter:
    def export(self, rows):
        import json
        return json.dumps(rows)

rows = [[1, "Amit"], [2, "Riya"]]
print(EXPORTERS.get("csv")().export(rows))
# Output:
# 1,Amit
# 2,Riya
print(EXPORTERS.get("json")().export(rows))     # Output: [[1, "Amit"], [2, "Riya"]]
print(list(EXPORTERS))                          # Output: ['csv', 'json']

# Nayi class (XML) = sirf ek nayi class + @register_exporter("xml"). Kisi if-elif ya purane code me badlav nahi.
@register_exporter("xml")
class XMLExporter:
    def export(self, rows):
        return "".join(f"<row>{r[1]}</row>" for r in rows)

print(EXPORTERS.get("xml")().export(rows))      # Output: <row>Amit</row><row>Riya</row>

# ------------------------------------------------------------
# 3.3 __init_subclass__ se auto-registration
# ------------------------------------------------------------
# Decorator bhi nahi lagana: subclass banate hi apne aap register (Python 3.6+).

class Plugin:
    registry = {}

    def __init_subclass__(cls, key=None, **kwargs):
        super().__init_subclass__(**kwargs)
        name = key or cls.__name__.lower()
        Plugin.registry[name] = cls              # subclass banate hi register

    def run(self):
        raise NotImplementedError

class Compressor(Plugin):                        # key nahi di to class ka naam lowercase
    def run(self):
        return "compress"

class Encrypt(Plugin, key="crypto"):             # apni key
    def run(self):
        return "encrypt"

print(sorted(Plugin.registry))                   # Output: ['compressor', 'crypto']
print(Plugin.registry["crypto"]().run())         # Output: encrypt

# Ek aur class likhte hi register ho gayi, koi register() call nahi:
class Logger(Plugin):
    def run(self):
        return "log"

print(sorted(Plugin.registry))                   # Output: ['compressor', 'crypto', 'logger']
# Dhyan: class tab register hogi jab uska module IMPORT ho (import hi nahi hua to registry me nahi).

# ------------------------------------------------------------
# 3.4 Registry se object banana (Factory ke saath)
# ------------------------------------------------------------
# Registry + Factory = "string se object": config me "csv" likha, code me object mil gaya.
# (file 24 Factory Method / Simple Factory ka registry-based roop. if-elif ki jagah dict.)

def create_exporter(fmt, **kwargs):
    cls = EXPORTERS.get(fmt)                     # KeyError agar nahi hai (message me available list)
    return cls(**kwargs)

class PDFExporter:
    def __init__(self, page_size="A4"):
        self.page_size = page_size
    def export(self, rows):
        return f"PDF({self.page_size}, {len(rows)} rows)"

EXPORTERS.register("pdf", PDFExporter)
print(create_exporter("pdf", page_size="A3").export(rows))   # Output: PDF(A3, 2 rows)

# Function bhi register kar sakte hain (command/handler registry): event name -> handler
HANDLERS = {}

def on(event):
    def deco(fn):
        HANDLERS.setdefault(event, []).append(fn)
        return fn
    return deco

@on("user_created")
def send_welcome(user): return f"welcome {user}"

@on("user_created")
def log_signup(user): return f"logged {user}"

def emit(event, payload):
    return [h(payload) for h in HANDLERS.get(event, [])]

print(emit("user_created", "Amit"))              # Output: ['welcome Amit', 'logged Amit']
print(emit("nothing_here", "Amit"))              # Output: []
# (Flask @app.route, Click @cli.command, pytest fixtures, Django signals sab isi tarah ke registries hain.)


# ============================================================
# 4. Multiton (key -> ek instance)
# ============================================================

# ------------------------------------------------------------
# 4.1 Manual multiton (dict + __new__)
# ------------------------------------------------------------
class DBConnection:
    _instances = {}                              # key -> instance
    created = 0

    def __new__(cls, name):
        if name not in cls._instances:           # pehli baar is key ke liye
            instance = super().__new__(cls)
            instance.name = name
            DBConnection.created += 1
            cls._instances[name] = instance
        return cls._instances[name]              # warna wahi purana

users1 = DBConnection("users_db")
users2 = DBConnection("users_db")
orders = DBConnection("orders_db")

print(users1 is users2)                          # Output: True     (same key, same object)
print(users1 is orders)                          # Output: False    (alag key, alag object)
print(DBConnection.created)                      # Output: 2        (3 baar maanga, par bane sirf 2)
print(sorted(DBConnection._instances))           # Output: ['orders_db', 'users_db']

# Dhyan: __new__ wala tareeka __init__ ko HAR baar chalata hai (Python ka niyam), to __init__ me
# state reset ho sakti hai. Isliye __init__ ki jagah __new__ me setup karo (upar kiya) ya classmethod.

class Counter:
    _instances = {}

    def __init__(self, key):
        self.key = key
        self.count = 0                           # BUG: har baar 0 ho jayega

    def __new__(cls, key):
        if key not in cls._instances:
            cls._instances[key] = super().__new__(cls)
        return cls._instances[key]

c = Counter("a"); c.count = 5
c2 = Counter("a")                                # __new__ ne wahi diya, par __init__ ne count=0 kar diya
print(c is c2, c.count)                          # Output: True 0     (state udd gayi!)

# Saaf tareeka: classmethod get() (get-or-create), __init__ normal
class Cache:
    _instances = {}

    def __init__(self, name):
        self.name = name
        self.data = {}

    @classmethod
    def get(cls, name):
        if name not in cls._instances:
            cls._instances[name] = cls(name)     # sirf ek baar __init__
        return cls._instances[name]

c1 = Cache.get("sessions")
c1.data["a"] = 1
c2 = Cache.get("sessions")
print(c1 is c2, c2.data)                         # Output: True {'a': 1}      (state safe)
print(Cache.get("tokens") is c1)                 # Output: False

# ------------------------------------------------------------
# 4.2 Thread-safe multiton
# ------------------------------------------------------------
# Do threads ek saath same NAYI key maangein to dono instance bana dete (race). Lock se roko.

import threading
import time

class SafeMulti:
    _instances = {}
    _lock = threading.Lock()
    created = 0

    @classmethod
    def get(cls, key):
        inst = cls._instances.get(key)           # 1st check (lock ke bina, tez)
        if inst is None:
            with cls._lock:
                inst = cls._instances.get(key)   # 2nd check (lock ke andar)
                if inst is None:
                    time.sleep(0.01)             # race window
                    inst = object()
                    SafeMulti.created += 1
                    cls._instances[key] = inst
        return inst

results = []
def grab():
    results.append(SafeMulti.get("shared"))

ts = [threading.Thread(target=grab) for _ in range(8)]
for t in ts: t.start()
for t in ts: t.join()
print(SafeMulti.created)                         # Output: 1       (8 threads, instance 1)
print(len({id(r) for r in results}))             # Output: 1       (sabko same object mila)

# ------------------------------------------------------------
# 4.3 Multiton ki memory (WeakValueDictionary)
# ------------------------------------------------------------
# Normal dict instances ko hamesha zinda rakhta hai (memory badhti jati hai, har nayi key ke saath).
# WeakValueDictionary: jab koi aur reference na bache to entry apne aap hat jati hai (garbage collect).

import weakref
import gc

class Session:
    _live = weakref.WeakValueDictionary()

    def __init__(self, sid):
        self.sid = sid

    @classmethod
    def get(cls, sid):
        s = cls._live.get(sid)
        if s is None:
            s = cls(sid)
            cls._live[sid] = s
        return s

s1 = Session.get("abc")
s2 = Session.get("abc")
print(s1 is s2, len(Session._live))              # Output: True 1

del s1, s2                                       # ab koi reference nahi bacha
gc.collect()
print(len(Session._live))                        # Output: 0      (apne aap hat gaya, leak nahi)

# Kab: keys bahut ho sakti hain (user id, file path) aur sabko hamesha zinda rakhna nahi.
# Kab nahi: instance ko tab bhi zinda rakhna hai jab koi use na kar raha ho (jaise logging.getLogger).


# ============================================================
# 5. Singleton vs Multiton vs Registry
# ============================================================

# | Point            | Singleton            | Multiton                    | Registry                    |
# |------------------|----------------------|-----------------------------|-----------------------------|
# | Instances        | EK (poori class)     | EK per key                  | Jo register karo (kuch bhi) |
# | Key              | Nahi                 | Haan (naam/id)              | Haan (naam)                 |
# | Kaun banata hai  | Class khud           | Class khud (get-or-create)  | Bahar wala register karta   |
# | Store kya karta  | Ek instance          | key -> instance             | key -> class/obj/function   |
# | Example          | App config           | getLogger(name), DB per tenant | Plugins, exporters, routes |
# | Duplicate key    | n/a                  | Wahi instance milta         | Aksar error (ya override)   |
#
# Ek line: Singleton = "ek hi", Multiton = "har naam ka ek hi", Registry = "naam se dhoondho".
#
# Registry aur Multiton milke: Multiton ke andar ek registry (dict) hoti hi hai.
# Singleton = Multiton jiski sirf ek hi key ho.

# Singleton ko Multiton ka special case dikhao:
class OneKeyMulti:
    _instance = None
    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

print(OneKeyMulti.get() is OneKeyMulti.get())    # Output: True


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 logging.getLogger(name) (ASLI Multiton)
# ------------------------------------------------------------
import logging

l1 = logging.getLogger("myapp.db")
l2 = logging.getLogger("myapp.db")
l3 = logging.getLogger("myapp.web")
print(l1 is l2)                                  # Output: True     (same naam, same Logger)
print(l1 is l3)                                  # Output: False
print(logging.getLogger("myapp.db").name)        # Output: myapp.db

# Alag alag file me getLogger(__name__) likhte hain, aur same naam wale same Logger se baat karte hain
# (config ek jagah, use kahin bhi). Python ke logging module ka Manager andar loggerDict (registry) rakhta hai.
print("myapp.db" in logging.Logger.manager.loggerDict)      # Output: True

# Hierarchy bhi hai (dot se): "myapp.db" ka parent "myapp" hai, par tabhi jab "myapp" logger bana ho
print(l1.parent.name)                            # Output: root     ("myapp" abhi banaya hi nahi, to seedha root)
parent = logging.getLogger("myapp")
l4 = logging.getLogger("myapp.cache")            # ab "myapp" maujood hai
print(l4.parent.name)                            # Output: myapp
# Parent logger ke handlers/level child par bhi lagte hain (propagate). Isliye config ek jagah (root/myapp),
# use har module me getLogger(__name__).

# Aur asli multitons Python me: logging.getLogger, threading.local (per thread), locale, codecs.lookup,
# decimal.getcontext (per thread), weakref (WeakValueDictionary), sys.modules (module name -> module).
import sys
import json
print(sys.modules["json"] is json)               # Output: True    (sys.modules ek registry/multiton hai)
import json as json2
print(json2 is json)                             # Output: True    (import dobara = wahi module object)

# ------------------------------------------------------------
# 6.2 Django apps registry
# ------------------------------------------------------------
# Django me `django.apps.apps` ek global registry hai: installed apps aur unke models ka phonebook.
#
#   from django.apps import apps
#   apps.get_app_config("auth")                  # app config naam se
#   apps.get_model("auth", "User")               # ("app_label", "ModelName") -> Model class
#   apps.get_models()                            # saare registered models
#
# Model class banate hi (metaclass) wo `apps.register_model()` se registry me chali jati hai. INSTALLED_APPS
# me likhe naam se apps load hote hain. Isi se admin, migrations, serializers "saare models" dhoondhte hain.
#
# Mini version:
class AppRegistry:
    def __init__(self):
        self._models = {}                        # (app_label, model_name) -> class

    def register_model(self, app_label, cls):
        key = (app_label, cls.__name__.lower())
        if key in self._models:
            raise RuntimeError(f"Model '{cls.__name__}' pehle se registered hai (app {app_label})")
        self._models[key] = cls

    def get_model(self, app_label, name):
        return self._models[(app_label, name.lower())]

    def get_models(self):
        return list(self._models.values())

apps = AppRegistry()

class ModelBase(type):                           # metaclass: class banate hi register
    def __new__(mcs, name, bases, ns, app_label=None):
        cls = super().__new__(mcs, name, bases, ns)
        if app_label:
            apps.register_model(app_label, cls)
        return cls

class User(metaclass=ModelBase, app_label="auth"):
    pass

class Post(metaclass=ModelBase, app_label="blog"):
    pass

print(apps.get_model("auth", "User") is User)    # Output: True
print([m.__name__ for m in apps.get_models()])   # Output: ['User', 'Post']

# ------------------------------------------------------------
# 6.3 Plugin registration (entry points)
# ------------------------------------------------------------
# Plugin systems me bahar ke packages khud ko register karte hain, core ko unka naam pata nahi hota.
#
#   1. Decorator/subclass registry (upar 3.2, 3.3): plugin ka module import hona chahiye
#   2. Entry points (setuptools / importlib.metadata): package install hote hi discoverable
#        # pyproject.toml me plugin package:
#        # [project.entry-points."myapp.plugins"]
#        # csv = "myplugin.csv:CSVPlugin"
#        from importlib.metadata import entry_points
#        for ep in entry_points(group="myapp.plugins"):     # Python 3.10+
#            PLUGINS[ep.name] = ep.load()                   # tab hi import
#      Isi se pytest plugins, flake8 plugins, Flask extensions, Sphinx extensions, Airflow providers chalte hain.
#
# Mini plugin system (module import ki jagah explicit register):

class PluginManager:
    def __init__(self):
        self._plugins = {}
        self._hooks = {}

    def register(self, name, plugin):
        self._plugins[name] = plugin
        for hook in getattr(plugin, "hooks", []):          # plugin ne kaun si hooks maangi
            self._hooks.setdefault(hook, []).append(plugin)

    def call(self, hook, *args):
        return [getattr(p, hook)(*args) for p in self._hooks.get(hook, [])]

class UppercasePlugin:
    hooks = ["transform"]
    def transform(self, text): return text.upper()

class ExclaimPlugin:
    hooks = ["transform", "greet"]
    def transform(self, text): return text + "!"
    def greet(self): return "hello from exclaim"

pm = PluginManager()
pm.register("upper", UppercasePlugin())
pm.register("exclaim", ExclaimPlugin())
print(pm.call("transform", "hi"))                # Output: ['HI', 'hi!']
print(pm.call("greet"))                          # Output: ['hello from exclaim']
print(pm.call("unknown"))                        # Output: []

# ------------------------------------------------------------
# 6.4 Aur jagah jahan Registry / Multiton dikhta hai
# ------------------------------------------------------------
#   - Python: sys.modules, logging.getLogger, codecs.lookup, abc.ABC.register (virtual subclass),
#             copyreg (pickle ke liye), mimetypes, atexit.register, signal.signal
#   - Web: Flask app.route, Django URL conf / signals / apps / admin.site.register(Model)
#   - CLI: Click / argparse subcommands (naam -> function)
#   - Testing: pytest fixtures/markers, pytest plugins (entry points)
#   - Serialization: type -> encoder/decoder (json default, marshmallow schemas, pydantic types)
#   - DI containers: type -> provider (file 33), service locator
#   - Windows Registry (OS level key-value store: naam hi registry ka perfect example)
#   - Java: JNDI, Spring ApplicationContext (bean name -> instance), ServiceLoader
#   - Multiton: per-tenant DB connections, per-user sessions/caches, per-locale formatters, per-file locks


# ============================================================
# 7. Pythonic tareeke
# ============================================================

# ------------------------------------------------------------
# 7.1 Module-level dict (sabse simple registry)
# ------------------------------------------------------------
# Module khud ek singleton hai (ek baar import). Module-level dict = global registry.
# (registry.py me `REGISTRY = {}` aur har jagah `from registry import REGISTRY`.)

STRATEGIES = {}

def strategy(name):
    def deco(fn):
        STRATEGIES[name] = fn
        return fn
    return deco

@strategy("double")
def double(x): return x * 2

@strategy("square")
def square(x): return x * x

print({k: f(5) for k, f in STRATEGIES.items()})  # Output: {'double': 10, 'square': 25}

# ------------------------------------------------------------
# 7.2 functools.cache se multiton (sabse chhota)
# ------------------------------------------------------------
# get-or-create = cache. Same arguments -> same object. Ek line ka multiton.
from functools import cache

class Connection:
    made = 0
    def __init__(self, host):
        Connection.made += 1
        self.host = host

@cache
def get_connection(host):
    return Connection(host)

print(get_connection("a") is get_connection("a"))        # Output: True
print(get_connection("a") is get_connection("b"))        # Output: False
print(Connection.made)                                   # Output: 2
# Dhyan: thread-race (do threads, nayi key) me do baar ban sakta hai, par cache me ek hi rahega
# (cache ek hi value pakadta hai); mehenga/side-effect wala ho to khud lock lagao (4.2).
# Cache hatana: get_connection.cache_clear()

# ------------------------------------------------------------
# 7.3 Metaclass se multiton (class level pe reuse)
# ------------------------------------------------------------
class MultitonMeta(type):
    _instances = {}

    def __call__(cls, key, *args, **kwargs):             # Class() call hone par chalta hai
        k = (cls, key)
        if k not in cls._instances:
            cls._instances[k] = super().__call__(key, *args, **kwargs)
        return cls._instances[k]

class Tenant(metaclass=MultitonMeta):
    def __init__(self, key):
        self.key = key
        self.data = {}

t1 = Tenant("acme")
t1.data["plan"] = "pro"
t2 = Tenant("acme")
print(t1 is t2, t2.data)                                 # Output: True {'plan': 'pro'}   (state safe, __init__ ek baar)
print(Tenant("globex") is t1)                            # Output: False
# Metaclass wala tareeka __init__ ki dikkat (4.1) nahi deta, par metaclass advanced hai.
# Aksar classmethod get() ya functools.cache kaafi hai.

# ------------------------------------------------------------
# 7.4 Registry ke liye Enum / dict of classes
# ------------------------------------------------------------
# Fixed aur chhoti list ho (naye plugin nahi aane) to dict/Enum kaafi hai, registry class ki zarurat nahi.
from enum import Enum

class Level(Enum):
    LOW = 1
    HIGH = 2

print(Level["HIGH"], Level(1))                           # Output: Level.HIGH Level.LOW
# Enum khud ek chhoti registry hai (naam <-> value). Aur har member Singleton jaisa hai (Level.LOW is Level.LOW).


# ============================================================
# 8. UML diagram
# ============================================================

#      +------------------------+        register(key, value)       +-------------+
#      |      Registry          |<----------------------------------| Registrant  |
#      +------------------------+                                   | (class/obj) |
#      | - items: dict          |                                   +-------------+
#      | + register(key, value) |
#      | + get(key)             |         get(key)                  +-------------+
#      | + keys()               |<----------------------------------|   Client    |
#      +------------------------+                                   +-------------+
#
#      Multiton:
#      +--------------------------+
#      |        Multiton          |
#      +--------------------------+
#      | - instances: dict        |   get(key):
#      | + get(key): Multiton     |     if key not in instances: instances[key] = Multiton(key)
#      | - Multiton(key)          |     return instances[key]
#      +--------------------------+
#
# Mermaid:
mermaid_registry = """
classDiagram
    class Registry {
        -items: dict
        +register(key, value)
        +get(key)
        +keys()
    }
    class Multiton {
        -instances: dict
        +get(key) Multiton
    }
    class Registrant
    class Client
    Registrant ..> Registry : register
    Client ..> Registry : get
    Multiton o--> Multiton : instances (key -> instance)
"""
print(mermaid_registry.strip().splitlines()[0])          # Output: classDiagram

# Flow Registry:  plugin import -> @register("csv") -> registry me chadha
#                 Client -> registry.get("csv") -> class -> instance banao
# Flow Multiton:  Client -> Cls.get("tenant1") -> pehli baar banao + store -> wahi har baar


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Naam se dhoondhna aasan (if-elif ka jungle khatam)
#   2. OCP: naya item = ek register, purana code safe (plugins, exporters, handlers)
#   3. Multiton: key ke hisaab se ek instance (resource bachat, consistent state)
#   4. Ek jagah saari cheezein dikh jati hain (list, introspection, error me "available")
#   5. Decoupling: client concrete class import nahi karta, naam se maangta hai
#   6. Config-driven: yaml/json me naam likho, code me object mil jaye
#
# --- Nuksan ---
#   1. Global state: registry ek tarah ka global hai (testing me ek test dusre ko bigaad sakta hai)
#   2. Import order par nirbhar: class register tabhi hoti jab uska module import ho
#   3. Hidden dependencies: "ye class kahan register hui?" dhundna mushkil (magic)
#   4. Naam (string) galat likha to runtime pe pata chalta hai (typo), compile time pe nahi
#   5. Multiton memory: instances kabhi free nahi hote (WeakValueDictionary / eviction chahiye)
#   6. Thread-safety (get-or-create race) aur duplicate registration conflicts
#   7. Multiton ka state shared hota hai (Singleton jaise global state ke nuksan)
#
# --- Kab USE karein ---
#   [ok] Plugins / handlers / exporters / commands naam se dhoondhne hain
#   [ok] Naye items bina core code badle add hone chahiye (extensible)
#   [ok] Key ke hisaab se ek hi instance chahiye (per-tenant connection, per-name logger)
#   [ok] Config / string se object banana hai
#
# --- Kab NAHI karein ---
#   [x] Items fixed aur kam hain -> Enum / simple dict / if-elif bhi theek
#   [x] Global state se bachna hai (testing ke liye) -> DI (file 33) se pass karo
#   [x] Key ka koi matlab nahi / ek hi instance chahiye -> Singleton (ya module)
#   [x] Instances ka lifecycle alag hai (har baar naya chahiye) -> Factory
#   [x] Bahut saari keys aur memory limit -> WeakValueDictionary / LRU / Object Pool


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Multiton me __new__ + __init__ dono rakhna (__init__ har baar chalke state reset kar deta hai)
#   2. Registry ko global bana ke tests me reset na karna (tests aapas me bigadte hain)
#   3. Class register karne wale module ko import hi nahi karna (registry khali dikhti hai)
#   4. Duplicate key par chupchap overwrite (bug chhup jata hai): error do ya explicit override
#   5. Multiton dict me instances kabhi na hatana (memory leak): WeakValueDictionary / cache eviction
#   6. Thread-safe nahi (get-or-create race): lock + double-check
#   7. Registry me string key typo (use Enum ya constants)
#   8. Mutable shared state multiton instance me rakhna aur use thread-safe na banana
#   9. Registry ko Service Locator ki tarah har jagah use karna (hidden dependencies): DI behtar
#   10. Singleton aur Multiton ko ek hi samajhna (ek per class vs ek per key)
#   11. Registry me sirf class rakhna aur instance caching bhool jana (ya ulta: instance rakhna jab har baar naya chahiye)
#
# Interview Q&A:
#   Q1. Registry pattern kya hai?
#       A: Naam (key) se objects/classes/functions ko register karke baad me naam se wapas nikaalne
#          ka ek central store (dictionary jaisa).
#
#   Q2. Multiton kya hai?
#       A: Singleton ka generalization: har key ke liye ek hi instance (same key = same object).
#
#   Q3. Singleton aur Multiton me farak?
#       A: Singleton me poori class ka ek instance. Multiton me har key ka ek instance.
#          Singleton = ek key wala multiton.
#
#   Q4. Python me Multiton ka asli example?
#       A: logging.getLogger(name): same naam, same Logger. sys.modules bhi (naam -> module).
#
#   Q5. Registry plugins ke liye kyun achha?
#       A: Core code ko plugins ke naam/class pata nahi hote; plugin khud register hota hai (OCP).
#
#   Q6. __init_subclass__ ka kya use hai registry me?
#       A: Subclass banate hi apne aap parent ki registry me add (decorator ki zarurat nahi).
#
#   Q7. Registry aur Factory me farak?
#       A: Registry = naam se cheez dhoondhna/store. Factory = object banana. Aksar saath:
#          registry me class, factory us class se object banata hai.
#
#   Q8. Registry aur Service Locator me farak?
#       A: Service Locator ek registry hai jisse code "mujhe X do" bolta hai (hidden dependency).
#          DI me dependencies bahar se pass hoti hain. Locator ko anti-pattern maana jata hai.
#
#   Q9. Multiton me memory leak kaise?
#       A: Dict har instance ko hamesha zinda rakhta hai. WeakValueDictionary ya LRU eviction se bachao.
#
#   Q10. Multiton thread-safe kaise banate hain?
#        A: Lock + double-checked get-or-create (ya module-level eager init).
#
#   Q11. Registry duplicate key par kya karein?
#        A: Aam taur par error (galti pakadne ke liye). Override explicit (override=True) rakho.
#
#   Q12. Real-world examples?
#        A: logging.getLogger, Django apps registry / admin.site.register / signals, Flask routes,
#           pytest plugins (entry points), Spring beans, Windows Registry.


# ============================================================
# Quick Comparison
# ============================================================

# Singleton    -> poori class ka EK instance
# Multiton     -> har KEY ka ek instance (get-or-create)
# Registry     -> naam -> kuch bhi (lookup), bahar wala register karta hai
# Factory      -> naya object banata hai (har baar)
# Object Pool  -> N instances udhaar/wapas (exclusive reuse)
# DI           -> dependencies bahar se do (global lookup nahi)
#
# Registry + Factory   -> "string se object" (plugin system)
# Singleton            -> Multiton ka special case (ek key)


# ============================================================
# Quick Revision
# ============================================================

# Registry
#     -> naam -> class/object/function ka central store; register() aur get()
#
# Multiton
#     -> key -> ek instance (get-or-create); same key = same object
#
# Python
#     -> dict + decorator (@register), __init_subclass__, functools.cache, WeakValueDictionary, metaclass
#
# Dhyan
#     -> __new__ + __init__ me state reset, thread race (lock), memory (weakref),
#        import order, duplicate keys, global state in tests
#
# Real-world
#     -> logging.getLogger, sys.modules, Django apps / admin.site.register, Flask routes, pytest plugins
#
# vs Singleton
#     -> ek per class vs ek per key
#
# Principles
#     -> OCP (naya item = register), decoupling; careful: global state


# ============================================================
# Easy Memory Trick
# ============================================================

# Registry     -> "NAAM BATAO, CHEEZ LO (PHONEBOOK)"
# Multiton     -> "HAR NAAM KA EK HI (getLogger)"
# Singleton    -> "EK KEY WALA MULTITON"
# @register    -> "NAYA ITEM, PURANA CODE SAFE"
# __init_subclass__ -> "SUBCLASS BANI, REGISTER HO GAYI"
# Memory       -> "WeakValueDictionary SE LEAK ROKO"
# Dhyan        -> "IMPORT HUA TABHI REGISTER HOGA"
