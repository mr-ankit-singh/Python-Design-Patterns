# Structural Pattern (Python extra): Module Pattern

# Intent (maqsad):
#   Module = NAMESPACE + SINGLETON + FACADE, sab ek me.
#   Matlab: Python ka har .py file ek module object hai. Wo naam (variables/functions/classes) ko group karta
#   hai (namespace), poore program me ek hi baar load hota hai (singleton), aur __init__.py/__all__ se chhoti
#   public API dikha kar andar ka jhamela chhupa sakta hai (facade). Python me ye pattern language me hi built-in hai.
#
# Real life: Ek kitab ka chapter / ek department ka office. Chapter me apne topics ka group (namespace),
# kitab me ek hi copy (singleton), aur chapter ke shuru me "contents/summary" (facade) jo andar ki detail chhupa de.
#
# Class-based Singleton/Facade ki jagah Python me aksar module hi kaafi hai.
# (JavaScript me bhi "Module Pattern" naam ka pattern hai (closure/IIFE se private state), Python me ye built-in hai.)

'''
  1. Intent aur Problem (global namespace pollution, class-based singleton ka dard)
  2. Module = Namespace
     2.1 Module object kya hai (types.ModuleType)
     2.2 Naam-takrav se bachav
     2.3 Private naam (_underscore) aur __all__
  3. Module = Singleton
     3.1 Import ek baar chalta hai (sys.modules)
     3.2 Module-level state share hota hai (asli files bana ke)
     3.3 Reload aur gotcha
  4. Module = Facade (package ka __init__.py)
     4.1 Asli package bana ke dikhana
     4.2 Lazy import: module-level __getattr__ (PEP 562)
  5. Module ko Singleton / Registry / Config ki tarah
  6. Module vs Class-based Singleton
  7. Real-world examples
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem 1: sab kuch global, naam takrate hain ---
# Ek hi file me/ek hi namespace me sab functions: naam clash.
def parse(data): return "csv-parse"                 # csv ka parse
def parse(data): return "json-parse"                # json ka parse (pehla chupchap overwrite!)
print(parse("x"))                                   # Output: json-parse     (csv wala gaya)

# --- Problem 2: class-based Singleton ka bhaari code ---
class ConfigSingletonBad:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.debug = False
        return cls._instance

print(ConfigSingletonBad() is ConfigSingletonBad())     # Output: True
# Ye kaam karta hai, par lamba, __new__ jaisa magic, thread-safety ki chinta, test me reset mushkil.
# Python me wahi kaam ek module-level variable se ho jata hai (neeche).

# NUKSAN (bina module ke socha hua design):
# 1. Naam-takrav: sab kuch ek namespace me
# 2. Singleton/Facade/Config ke liye bhaari class boilerplate
# 3. Andar ke helper functions bhi bahar dikhte hain (kya public hai, kya internal, pata nahi)
#
# Chahiye: naam group karne ke liye namespace, "ek hi baar" ki guarantee, aur chhoti public API.
#          Python me ye teeno module deta hai.


# ============================================================
# 2. Module = Namespace
# ============================================================

# ------------------------------------------------------------
# 2.1 Module object kya hai (types.ModuleType)
# ------------------------------------------------------------
# Har .py file import hone par ek module OBJECT banti hai: uske variables/functions/classes us object ke attributes.
import types
import sys

demo = types.ModuleType("demo")                     # khali module object (file ke bina bhi bana sakte)
demo.VERSION = "1.0"
demo.greet = lambda name: f"hello {name}"
print(type(demo).__name__, demo.__name__)           # Output: module demo
print(demo.VERSION, demo.greet("amit"))             # Output: 1.0 hello amit
print(sorted(k for k in vars(demo) if not k.startswith("__")))     # Output: ['VERSION', 'greet']
# `vars(demo)` = module ka namespace (dict). Module ek tarah ka "attributes ka dabba" hai.

# Ye wahi hai jo `import math` karne par milta hai:
import math
print(type(math).__name__, math.__name__, math.pi)  # Output: module math 3.141592653589793

# ------------------------------------------------------------
# 2.2 Naam-takrav se bachav
# ------------------------------------------------------------
# Do modules me same naam ke functions, par alag namespace: takrate nahi.
csv_mod = types.ModuleType("csv_parser");  csv_mod.parse = lambda d: "csv-parse"
json_mod = types.ModuleType("json_parser"); json_mod.parse = lambda d: "json-parse"
print(csv_mod.parse("x"), json_mod.parse("x"))      # Output: csv-parse json-parse
# `csv_parser.parse` aur `json_parser.parse`: dono saath. Python ka "Namespaces are one honking great idea" (Zen).

# Import ke tareeke = namespace ka control:
#   import mylib                    -> mylib.parse()          (namespace saaf, safe)
#   from mylib import parse         -> parse()                (naam seedha, takrav ka khatra)
#   import mylib as m               -> m.parse()
#   from mylib import *             -> sab (public) naam utha laata, takrav ka bada khatra (avoid)

# ------------------------------------------------------------
# 2.3 Private naam (_underscore) aur __all__
# ------------------------------------------------------------
# Convention: _naam = internal ("mat chhuo"). `from m import *` _naam ko nahi uthata.
# __all__ = ["a", "b"] = "public API ye hai" (import * sirf yahi uthata, docs/linters bhi yahi dikhate).
# (Python me asli "private" nahi hota, ye convention hai; chaaho to bahar se _naam chhu sakte ho.)
#
# Asli module file bana ke dekhte hain (neeche 3.2 aur 4.1 me temp files banate hain).


# ============================================================
# 3. Module = Singleton
# ============================================================

# ------------------------------------------------------------
# 3.1 Import ek baar chalta hai (sys.modules)
# ------------------------------------------------------------
# `import x` pehli baar: file dhoondho, chalao (top-level code execute), module object banao, `sys.modules["x"]` me rakho.
# Dobara `import x` (kahin se bhi): sys.modules se wahi object, file dobara nahi chalti.

import json
import json as json_again
print(json is json_again, sys.modules["json"] is json)       # Output: True True
print("json" in sys.modules, "this_module_never_imported_xyz" in sys.modules)     # Output: True False

# ------------------------------------------------------------
# 3.2 Module-level state share hota hai (asli files bana ke)
# ------------------------------------------------------------
# Temp directory me asli .py files banate hain, sys.path me jodte hain, aur import karke dekhte hain.
import os
import tempfile
import importlib

work = tempfile.mkdtemp()
sys.path.insert(0, work)                            # import ke liye dhoondhne ki jagah

with open(os.path.join(work, "app_config.py"), "w") as f:
    f.write(
        "print('   [app_config load hua]')\n"      # top-level code: sirf ek baar chalega
        "DEBUG = False\n"
        "settings = {'db': 'sqlite', 'retries': 3}\n"
        "def enable_debug():\n"
        "    global DEBUG\n"
        "    DEBUG = True\n"
    )

import app_config                                   # pehli baar: file chali
# Output:    [app_config load hua]
import app_config as cfg_b                          # dobara: file nahi chali (print nahi aaya)
print(app_config is cfg_b)                          # Output: True       (ek hi module object = Singleton)

app_config.settings["db"] = "postgres"              # ek jagah badla
print(cfg_b.settings["db"])                         # Output: postgres   (doosre naam se bhi badla dikha)

# Do alag "modules" (code ke do hisse) wahi state dekhte hain:
with open(os.path.join(work, "service_a.py"), "w") as f:
    f.write("import app_config\ndef debug_status():\n    return app_config.DEBUG\n")
with open(os.path.join(work, "service_b.py"), "w") as f:
    f.write("import app_config\ndef turn_on():\n    app_config.enable_debug()\n")

import service_a, service_b
print(service_a.debug_status())                     # Output: False
service_b.turn_on()                                 # service_b ne config badla
print(service_a.debug_status())                     # Output: True       (service_a ko turant dikha: shared singleton state)

# Dhyan (classic galti): `from app_config import DEBUG` value ki COPY (us waqt ki) le leta hai.
with open(os.path.join(work, "service_c.py"), "w") as f:
    f.write("from app_config import DEBUG\ndef status():\n    return DEBUG\n")
import service_c                                    # import ke waqt DEBUG True hai: service_c ne True ki copy li
app_config.DEBUG = False                            # ab config me badal diya
print(app_config.DEBUG)                             # Output: False      (module ka asli attribute badla)
print(service_c.status())                           # Output: True       (service_c purani copy dikha raha: STALE!)
print(service_a.debug_status())                     # Output: False      (service_a `import app_config` karta hai: fresh)
# Fix: `import app_config` karo aur `app_config.DEBUG` padho (har baar fresh), ya function (get_debug()) se.

# ------------------------------------------------------------
# 3.3 Reload aur gotcha
# ------------------------------------------------------------
# importlib.reload(module): file dobara chalati hai (same module object ko update karke).
importlib.reload(app_config)
# Output:    [app_config load hua]
print(app_config.DEBUG, app_config.settings)        # Output: False {'db': 'sqlite', 'retries': 3}    (state reset)
# Gotcha: jo `from m import X` se naam utha liye wo purane objects ko hi point karte rahenge.
# Isliye reload sirf debugging/dev (hot-reload) me, production me nahi.

# Test me module-level singleton ko "reset" karne ke tareeke:
#   1. mock.patch.object(app_config, "DEBUG", True)   (with block ke baad wapas)
#   2. del sys.modules["app_config"]; import dobara    (fresh load)
#   3. state ko function/class ke andar rakho aur reset() function do
from unittest.mock import patch
with patch.object(app_config, "DEBUG", True):
    print(app_config.DEBUG)                         # Output: True
print(app_config.DEBUG)                             # Output: False     (patch hat gaya)


# ============================================================
# 4. Module = Facade (package ka __init__.py)
# ============================================================

# ------------------------------------------------------------
# 4.1 Asli package bana ke dikhana
# ------------------------------------------------------------
# Package = folder + __init__.py. __init__.py me chhoti public API expose karte hain, andar ke sub-modules
# (_parser, _validator, _exporter) chhupe rehte hain. User sirf `from mylib import parse, export` jaanta hai.
pkg = os.path.join(work, "mylib")
os.makedirs(pkg)

files = {
    "_parser.py":    "def parse(text):\n    return [line.strip() for line in text.splitlines() if line.strip()]\n",
    "_validator.py": "def validate(rows):\n    if not rows:\n        raise ValueError('empty data')\n    return rows\n",
    "_exporter.py":  "def export(rows, sep=','):\n    return sep.join(rows)\n",
    "__init__.py": (
        "from ._parser import parse\n"
        "from ._validator import validate\n"
        "from ._exporter import export\n"
        "\n"
        "def process(text, sep=','):\n"                # Facade function: teeno ko jod ke
        "    return export(validate(parse(text)), sep)\n"
        "\n"
        "__all__ = ['parse', 'validate', 'export', 'process']\n"
        "__version__ = '1.0'\n"
    ),
}
for name, body in files.items():
    with open(os.path.join(pkg, name), "w") as f:
        f.write(body)

import mylib
print(mylib.process("a\n\nb\nc"))                   # Output: a,b,c
print(mylib.process("x\ny", sep="|"))               # Output: x|y
print(mylib.__all__)                                # Output: ['parse', 'validate', 'export', 'process']
print(mylib.__version__)                            # Output: 1.0

from mylib import *                                 # __all__ ke hisaab se sirf public naam
print(sorted(n for n in ("parse", "validate", "export", "process", "_parser") if n in globals()))
# Output: ['export', 'parse', 'process', 'validate']     (_parser nahi aaya)

# Andar ke helper functions facade se chhupe hain (convention se): mylib._parser.parse seedha bhi mil sakta hai
# (Python private ko force nahi karta), par public API sirf __init__ ki.
print(hasattr(mylib, "_parser"))                    # Output: True      (sub-module attribute ban jata)
try:
    mylib.process("")
except ValueError as e:
    print(e)                                        # Output: empty data

# Facade ki tarah: user ko pata nahi ki andar teen modules hain. Kal andar ka design badlo (merge/split),
# `from mylib import process` waisa hi chalega (public API stable).

# ------------------------------------------------------------
# 4.2 Lazy import: module-level __getattr__ (PEP 562)
# ------------------------------------------------------------
# Module me `def __getattr__(name)` likho: koi attribute na mile to ye chalega. Isse lazy loading (bhari sub-module
# tab hi import jab chahiye) aur deprecated naam ke warnings ban jate hain.
lazy_pkg = os.path.join(work, "lazylib")
os.makedirs(lazy_pkg)

with open(os.path.join(lazy_pkg, "_heavy.py"), "w") as f:
    f.write("print('   [_heavy load hua: bhari module]')\nVALUE = 42\n")

with open(os.path.join(lazy_pkg, "__init__.py"), "w") as f:
    f.write(
        "import importlib\n"
        "print('   [lazylib __init__ load hua]')\n"
        "def __getattr__(name):\n"
        "    if name == 'heavy':\n"
        "        return importlib.import_module('._heavy', __name__)    # tab hi import\n"
        "    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')\n"
    )

import lazylib
# Output:    [lazylib __init__ load hua]
print("heavy abhi nahi load hua")                   # Output: heavy abhi nahi load hua
print(lazylib.heavy.VALUE)
# Output:    [_heavy load hua: bhari module]
# 42
print(lazylib.heavy.VALUE)                          # Output: 42       (_heavy dobara load nahi hua: sys.modules me)
try:
    lazylib.nothing
except AttributeError as e:
    print(e)                                        # Output: module 'lazylib' has no attribute 'nothing'
# Real: numpy, scipy, Django, kai libraries import time kam karne ke liye isi tarah lazy import karti hain.
# (importlib.util.LazyLoader bhi hai.)


# ============================================================
# 5. Module ko Singleton / Registry / Config ki tarah
# ============================================================

# Python me ye teeno patterns ke liye module sabse saaf tareeka hai:
#
#   Singleton : `settings = Settings()` ek module me, har jagah `from config import settings`
#   Registry  : module-level dict (`HANDLERS = {}`) + decorator (file 32)
#   Config    : module-level constants (`DB_URL = "..."`), ya os.environ se padhke
#   Logger    : `log = logging.getLogger(__name__)` har module ke upar (naam-wise Multiton)
#   Cache     : module-level dict / functools.cache
#
# Mini demo: ek module (types.ModuleType) ko registry bana ke
registry_mod = types.ModuleType("plugin_registry")
registry_mod.HANDLERS = {}

def register(name):
    def deco(fn):
        registry_mod.HANDLERS[name] = fn
        return fn
    return deco

@register("double")
def double(x): return x * 2

@register("square")
def square(x): return x * x

print({k: f(4) for k, f in registry_mod.HANDLERS.items()})      # Output: {'double': 8, 'square': 16}

# Module-level logger (har module ka apna naam): getLogger(__name__)
import logging
log = logging.getLogger(__name__)
print(log.name == __name__)                         # Output: True      (script ki tarah chalane par __name__ == "__main__")


# ============================================================
# 6. Module vs Class-based Singleton
# ============================================================

# | Point            | Module                                   | Class-based Singleton                      |
# |------------------|------------------------------------------|--------------------------------------------|
# | Code             | Bahut chhota (ek variable)               | __new__/metaclass boilerplate              |
# | Guarantee        | Import system (sys.modules)              | Khud ka logic                              |
# | Thread-safety    | Import lock se ek baar init              | Khud lock lagana (double-checked)          |
# | Inheritance/interface | Nahi (module ek object, subclass nahi)| Haan (subclass, ABC, Protocol)             |
# | Lazy creation    | Import time par (module-level __getattr__ se lazy) | getInstance par lazy ho sakta    |
# | Test me reset    | Mushkil (patch / sys.modules delete)     | Mushkil (reset method), DI behtar          |
# | Parameters       | Constructor args nahi (import time)      | Pehli call me args de sakte ho             |
# | Kab chuno        | Simple shared config/registry/service    | Interface chahiye, lazy args, polymorphism |
#
# Ek line: Module = "Python ka built-in Singleton + Namespace + Facade". Zyadatar jagah class-based singleton ki
#          zarurat nahi padti. (DI se aur behtar: file 33.)

# Side by side:
# (1) Module-style (chhota)
cfg_module = types.SimpleNamespace(debug=False, retries=3)          # (module jaisa shared object)
cfg_module.debug = True
print(cfg_module)                                   # Output: namespace(debug=True, retries=3)

# (2) Class-based
class Settings:
    _inst = None
    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
            cls._inst.debug, cls._inst.retries = False, 3
        return cls._inst

s1, s2 = Settings(), Settings()
s1.debug = True
print(s2.debug, s1 is s2)                           # Output: True True
# Dono ek hi kaam. Module wala: ek hi line. Zyadatar ke liye wahi kaafi.


# ============================================================
# 7. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 7.1 Python std lib
# ------------------------------------------------------------
#   - math, random, os, sys, json, re, datetime, itertools: har ek namespace; `import random` ka global
#     `random.random()` module-level shared Random instance (Singleton).
#   - logging: module-level functions (logging.info) root logger (Singleton) ko use karte hain
#   - sys.modules: module registry (naam -> module), import system ka dil
#   - os.path, pathlib, shutil, subprocess: Facade modules (file 37)
#   - sqlite3.connect, json.loads: module-level convenience functions (facade)
import random
random.seed(7)
a1 = random.random()
random.seed(7)
a2 = random.random()
print(a1 == a2)                                     # Output: True      (module-level shared generator: seed se reset)
print(type(random._inst).__name__)                  # Output: Random    (module ke andar ek hi Random instance)

# logging ke module-level functions: root logger (Singleton)
print(logging.getLogger() is logging.getLogger())   # Output: True      (root logger ek)

# ------------------------------------------------------------
# 7.2 Django / Flask / popular libs
# ------------------------------------------------------------
#   - Django `settings`: `from django.conf import settings` (LazySettings: module-level singleton + lazy)
#   - Flask extensions: module-level `db = SQLAlchemy()` baad me app se bind
#   - requests: `requests.get` module-level facade; `requests.Session` class
#   - numpy/pandas: module hi bada namespace + __init__ me public API + lazy imports
#   - __init__.py me `from .x import y` se package ka chhota public face (4.1)
#
# `if __name__ == "__main__":` bhi module ka behaviour: file khud chalayi to __name__ == "__main__",
# import ki to module ka naam. Isse ek file library bhi aur script bhi ban sakti hai.
print(__name__)                                     # Output: __main__

# ------------------------------------------------------------
# 7.3 Module pattern kahan nahi dikhta (JavaScript me)
# ------------------------------------------------------------
# JS (purane ES5) me IIFE + closure se private state banate the (asli "Module Pattern"):
#   var counter = (function(){ var count = 0; return { inc: ()=>++count, get: ()=>count }; })();
# Python me closure se wahi:
def make_counter():
    count = 0                                       # "private": bahar se seedha nahi dikhta
    def inc():
        nonlocal count
        count += 1
        return count
    def get(): return count
    return types.SimpleNamespace(inc=inc, get=get)  # public API (facade)

counter = make_counter()
counter.inc(); counter.inc()
print(counter.get())                                # Output: 2
print(hasattr(counter, "count"))                    # Output: False     (count chhupa hai)
# Par Python me file-level module hi aksar kaafi: `_count = 0` + `def inc()` module me.

# Cleanup: temp modules/sys.path hatao
for name in ("app_config", "service_a", "service_b", "service_c", "mylib", "lazylib", "mylib._parser",
             "mylib._validator", "mylib._exporter", "lazylib._heavy"):
    sys.modules.pop(name, None)
sys.path.remove(work)
import shutil
shutil.rmtree(work)


# ============================================================
# 8. UML diagram
# ============================================================

#      +------------------------------ Module (package) ------------------------------+
#      |  __init__.py  (Facade / public API: __all__ = [process, parse, ...])           |
#      |        |                |                 |                                    |
#      |   +---------+     +------------+     +-----------+                            |
#      |   | _parser |     | _validator |     | _exporter |   (andar ke sub-modules)   |
#      |   +---------+     +------------+     +-----------+                            |
#      +--------------------------------------------------------------------------------+
#              ^
#              | import mylib  (sys.modules me ek hi object = Singleton)
#           Client
#
#      Module = Namespace (naam group) + Singleton (ek baar load) + Facade (__init__ ki public API)
#
# Mermaid:
mermaid_module = """
classDiagram
    class Package {
        <<module>>
        +__all__
        +process()
    }
    class _parser
    class _validator
    class _exporter
    class SysModules {
        <<registry>>
        +name -> module
    }
    Package --> _parser
    Package --> _validator
    Package --> _exporter
    SysModules o--> Package : caches (singleton)
    Client ..> Package : import
"""
print(mermaid_module.strip().splitlines()[0])       # Output: classDiagram

# Flow:  import mylib -> sys.modules me nahi? -> file chalao, module object banao, sys.modules me rakho
#        import mylib (dobara) -> sys.modules se wahi object
#        mylib.process() -> __init__ ka facade -> _parser, _validator, _exporter


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Python me built-in: koi extra code/boilerplate nahi
#   2. Namespace: naam-takrav nahi, code organized
#   3. Singleton ki guarantee import system se (import lock se thread-safe init)
#   4. Facade: __init__.py/__all__ se chhoti stable public API, andar ka design badalna aasan
#   5. Simple: ek variable/function se shared state/service
#   6. Testable (patch.object), mocking aasan
#   7. Lazy loading (PEP 562) se import time kam
#
# --- Nuksan ---
#   1. Global state: module-level mutable state bhi global hai (hidden dependency, test mushkil)
#   2. Import time side effects (top-level code chalta): slow imports, circular imports
#   3. Inheritance/interface nahi: polymorphism (alag implementation swap) mushkil
#   4. Constructor arguments nahi (import time par config tay)
#   5. `from m import X` copy ka jaal (updates nahi dikhte)
#   6. Reload/test me reset mushkil
#   7. Circular imports (a imports b, b imports a)
#   8. "Private" sirf convention hai (_naam), enforce nahi
#
# --- Kab USE karein ---
#   [ok] Shared config/constants/registry/logger/simple service (ek instance kaafi)
#   [ok] Code organize karna hai (namespace), related functions ek jagah
#   [ok] Package ki chhoti public API (__init__ + __all__)
#   [ok] Simple Singleton jo interface/subclass nahi chahta
#
# --- Kab NAHI karein ---
#   [x] Polymorphism chahiye (kai implementations swap) -> class + DI (file 33)
#   [x] Constructor arguments / lazy args ke saath instance chahiye -> class (ya factory function)
#   [x] Module-level mutable global state bahut jagah (test mushkil) -> DI se pass karo
#   [x] Import time par bhaari kaam (DB connect, network) -> lazy (function / cached_property)
#   [x] Per-user/per-request state -> object (module global nahi)


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. `from m import X` karke socha X update dikhega (value copy hai; module attribute ke liye `import m`)
#   2. Import time par bhaari kaam (DB connect, file read, network): import slow/fail
#   3. Circular imports (a <-> b): function ke andar import / structure badlo / teesra module
#   4. `from m import *` (namespace pollution, naam takrav)
#   5. Module-level mutable global ko har jagah badalna (hidden coupling, test mushkil)
#   6. __all__ bhoolna (public API unclear, import * sab utha leta hai)
#   7. Module ko script se alag na rakhna (`if __name__ == "__main__":` na lagana)
#   8. Module ko reload karke production me state reset karne ki umeed
#   9. Module ka naam stdlib se takrana (random.py, json.py, test.py): asli stdlib shadow ho jata
#   10. Test me module-level state reset na karna (ek test dusre ko bigaadta)
#   11. Singleton ke liye class likhna jab module kaafi tha (over-engineering)
#   12. "Private" _naam ko enforcement samajhna
#
# Interview Q&A:
#   Q1. Python me Module Pattern kya hai?
#       A: Module hi Namespace + Singleton + Facade hai: naam group karta, ek baar load hota (sys.modules),
#          aur __init__.py/__all__ se chhoti public API de sakta hai.
#
#   Q2. Module Singleton kaise hai?
#       A: Import ek baar file chalata aur module object sys.modules me rakhta; dobara import wahi object deta.
#
#   Q3. sys.modules kya hai?
#       A: Import system ka cache (dict: naam -> module). Isi se Singleton behaviour milta; delete karke
#          fresh import ho sakta hai.
#
#   Q4. __init__.py ka kya kaam?
#       A: Folder ko package banata hai, aur public API expose karta hai (Facade): andar ke sub-modules chhupe.
#
#   Q5. __all__ kya karta hai?
#       A: `from m import *` ke liye public naam list; docs/linters ke liye bhi public API ka sanket.
#
#   Q6. `import m` aur `from m import x` me farak?
#       A: `import m` module object deta (attribute har baar fresh). `from m import x` x ka us waqt ka
#          reference/copy leta hai (baad me m.x rebind ho to nahi dikhta).
#
#   Q7. Module aur class-based Singleton me kab kya?
#       A: Simple shared state/config: module. Interface/polymorphism/constructor args chahiye: class + DI.
#
#   Q8. Circular import kaise roke?
#       A: Function ke andar import, shared cheez teesre module me, ya design badlo (dependency direction).
#
#   Q9. Module-level __getattr__ (PEP 562) kyun?
#       A: Lazy import (bhari sub-module tab hi load) aur deprecated attribute ke warning ke liye.
#
#   Q10. `if __name__ == "__main__"` kyun?
#        A: Same file ko script ki tarah chalane aur library ki tarah import karne dono ke liye (import par
#           script code na chale).
#
#   Q11. Module pattern Facade se kaise judta hai?
#        A: Package ka __init__.py kai internal modules ko chhoti public API (process, parse) me jodta, jaise
#           requests/pathlib/shutil.
#
#   Q12. Module me private kaise?
#        A: _naam convention + __all__ me na daalna. Python enforce nahi karta; closure me bhi chhupa sakte ho.


# ============================================================
# Quick Comparison
# ============================================================

# Module            -> Namespace + Singleton + Facade (Python me built-in)
# Class Singleton   -> interface/polymorphism/args chahiye to
# Facade (class)    -> kai classes ke upar simple interface; Python me aksar module/function
# Registry          -> module-level dict + decorator
# DI                -> module-level global ki jagah object bahar se do (test aasan)
#
# Module = "Python ka Swiss army knife (Singleton + Namespace + Facade)"


# ============================================================
# Quick Revision
# ============================================================

# Module Pattern
#     -> module = namespace + singleton + facade
#
# Namespace
#     -> naam group, takrav nahi; _naam private convention; __all__ public API
#
# Singleton
#     -> import ek baar (sys.modules), module-level state share; `import m` (fresh) vs `from m import x` (copy)
#
# Facade
#     -> package __init__.py me chhoti public API; sub-modules chhupe; PEP 562 se lazy import
#
# Dhyan
#     -> import-time side effects, circular imports, global state, stdlib naam shadow, reload
#
# Real-world
#     -> random/logging/os/json, Django settings, requests, numpy/pandas __init__
#
# vs class Singleton
#     -> module chhota/simple; class me interface/args/polymorphism
#
# Principles
#     -> SRP (organize), information hiding, YAGNI (class ki zarurat nahi)


# ============================================================
# Easy Memory Trick
# ============================================================

# Module           -> "NAMESPACE + SINGLETON + FACADE"
# sys.modules      -> "IMPORT KA CACHE (EK HI BAAR)"
# import m         -> "MODULE MILA, HAR BAAR FRESH"
# from m import x  -> "COPY MILI, PURANI REH SAKTI HAI"
# __init__.py      -> "PACKAGE KA SAMNE WALA DARWAZA"
# __all__          -> "PUBLIC API KI LIST"
# _naam            -> "CONVENTION: MAT CHHUO"
# Module vs class  -> "SIMPLE = MODULE, POLYMORPHISM = CLASS + DI"
