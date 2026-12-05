# Python Modules & Packages (module = singleton jaisa)

# Module  = ek .py file
# Package = folder jisme modules hon (aur aksar __init__.py)
#
# Design pattern connection: Python module sirf ek baar import hota hai
# aur cache ho jata hai. Isiliye module khud ek natural SINGLETON hai.

'''
  1. Module basics (import styles)
  2. __name__ == "__main__"
  3. Module caching (sys.modules) -> Singleton
  4. Packages (__init__.py, __all__, relative imports)
  5. sys.path aur import kaise dhundta hai
'''


# ============================================================
# 1. Module basics (import styles)
# ============================================================

import math                          # poora module
print(math.sqrt(16))                 # Output: 4.0

from math import pi, floor           # sirf kuch cheezein
print(pi)                            # Output: 3.141592653589793
print(floor(3.7))                    # Output: 3

import math as m                     # alias
print(m.ceil(3.2))                   # Output: 4

from math import sqrt as root        # naam badal ke
print(root(25))                      # Output: 5.0

# from module import *  -> sab kuch aa jata hai, naam clash hota hai, AVOID karo.

# Module ke andar kya hai?
print(type(math))                    # Output: <class 'module'>
print(math.__name__)                 # Output: math
print("sqrt" in dir(math))           # Output: True

# Tumhari khud ki file bhi module hai. Maan lo mymath.py hai:
#   # mymath.py
#   PI = 3.14
#   def area(r): return PI * r * r
#
# Dusri file me:
#   import mymath
#   print(mymath.area(2))


# ============================================================
# 2. __name__ == "__main__"
# ============================================================

# Jab file seedha chalti hai    -> __name__ = "__main__"
# Jab file import hoti hai      -> __name__ = module ka naam
#
# Isse hum code ko "sirf seedha chalane par" run karwa sakte hain.

print(__name__)                      # Output: __main__   (is file ko chalane par)

def main():
    print("Main program chal raha hai")

if __name__ == "__main__":
    main()                           # Output: Main program chal raha hai
    # Import karne par ye nahi chalega (test code / demo yahan likhte hain)


# ============================================================
# 3. Module caching (sys.modules) -> Singleton
# ============================================================

# Import ke waqt Python:
#   1. sys.modules me dekhta hai (pehle se hai? to wahi de do)
#   2. Nahi hai to file dhundta, run karta, sys.modules me save karta
#
# Isiliye module ka code SIRF EK BAAR chalta hai, chahe kitni baar import karo.

import sys
print("math" in sys.modules)         # Output: True

# Demo: ek fake module banate hain (file banaye bina)
import types

settings = types.ModuleType("settings")
settings.DEBUG = True
settings.counter = 0
sys.modules["settings"] = settings   # registered

import settings as s1
import settings as s2

print(s1 is s2)                      # Output: True   (same object)

s1.counter += 1
print(s2.counter)                    # Output: 1      (shared state)

# --- Real life Singleton pattern in Python ---
# File: config.py
#   DB_URL = "postgres://localhost"
#   DEBUG = True
#
# Kisi bhi file me:
#   import config
#   print(config.DB_URL)
#
# Sab jagah wahi ek config object milega. Class wala Singleton likhne ki zarurat hi nahi!
#
# File: logger.py
#   import logging
#   logger = logging.getLogger("app")
#
# Sab files me:  from logger import logger   (same logger)

# --- Reload (development me) ---
import importlib
importlib.reload(math)               # dobara run karta hai (normally zarurat nahi)

# --- Circular import ka khatra ---
# a.py:  import b           b.py:  import a
# Dono ek doosre ko maangte hain -> error / adhoora module.
# Solution:
#   - Import function ke andar karo (late import)
#   - Common cheez teesri file me nikalo
#   - Design badlo (dependency ek hi direction me ho)


# ============================================================
# 4. Packages (__init__.py, __all__, relative imports)
# ============================================================

# Folder structure:
#
#   shop/                      <- package
#   |-- __init__.py
#   |-- models.py
#   |-- payments/              <- sub-package
#   |   |-- __init__.py
#   |   |-- upi.py
#   |   `-- card.py
#   `-- utils.py
#
# --- Import ke tareeke ---
#   import shop.models
#   from shop import models
#   from shop.payments.upi import UPIPayment
#   from shop.payments import card
#
# --- __init__.py ka kaam ---
# 1. Folder ko package banata hai (modern Python me optional, par rakhna achha hai)
# 2. Package import hote hi chalta hai
# 3. Public API chhota karne ke liye:
#
#   # shop/payments/__init__.py
#   from .upi import UPIPayment
#   from .card import CardPayment
#
# Ab bahar se seedha:
#   from shop.payments import UPIPayment       # lamba path nahi
#
# --- __all__ : "from package import *" me kya aaye ---
#   # shop/utils.py
#   __all__ = ["format_price", "calculate_tax"]
#   def format_price(): ...
#   def calculate_tax(): ...
#   def _helper(): ...      # underscore wala vaise bhi private hai
#
# --- Relative imports (package ke andar) ---
#   # shop/payments/upi.py
#   from . import card              # same folder (.)
#   from .card import CardPayment   # same folder ki file se
#   from .. import models           # ek level upar (..)
#   from ..utils import format_price
#
# Absolute (from shop.utils import ...) zyada saaf hota hai, aksar wahi prefer karte hain.
#
# --- Package chalana ---
#   python -m shop.main      (-m se chalao, relative imports sahi chalte hain)

# Is file me hi live demo: ek chhota package memory me banao
pkg = types.ModuleType("mypkg")
pkg.__path__ = []                     # package ka marker
sub = types.ModuleType("mypkg.tools")
sub.hello = lambda: "Hello from tools"
sys.modules["mypkg"] = pkg
sys.modules["mypkg.tools"] = sub

from mypkg.tools import hello
print(hello())                        # Output: Hello from tools

# Circular se bachne ka rule:  top = general (utils, models), neeche = specific (services, api)
# Dependency hamesha upar se neeche nahi, neeche se upar ki taraf jaye.


# ============================================================
# 5. sys.path aur import kaise dhundta hai
# ============================================================

# Import ke liye Python is order me dhundta hai (sys.path list):
#   1. Current script wala folder
#   2. PYTHONPATH environment variable
#   3. Standard library
#   4. site-packages (pip install wale)

print(type(sys.path))                 # Output: <class 'list'>
print(len(sys.path) > 0)              # Output: True

# Apna folder add karna (jaldi kaam ke liye, long term me package install karo)
# sys.path.append("/path/to/folder")

# Naam clash se bacho: apni file ka naam random.py, math.py, json.py mat rakho,
# warna standard library ki jagah tumhari file import ho jayegi!

# Module kahan se aaya?
print(math.__name__)
print(getattr(math, "__file__", "built-in module"))     # (built-in ya path dikhega)

# pip se install package bhi isi tarah site-packages me jata hai.
# Virtual environment (venv) har project ke packages alag rakhta hai:
#   python -m venv .venv
#   source .venv/bin/activate       (Windows: .venv\Scripts\activate)
#   pip install requests


# ============================================================
# Quick Comparison
# ============================================================

# Module            -> ek .py file
# Package           -> folder + (__init__.py)
# import x          -> x.cheez likhna padta hai
# from x import y   -> seedha y
# __init__.py       -> package ka entry point, public API
# __all__           -> import * me kya aaye
# sys.modules       -> import cache (isi se Singleton)


# ============================================================
# Quick Revision
# ============================================================

# import           -> pehli baar run, baad me cache
# __name__         -> "__main__" jab seedha chale
# sys.modules      -> loaded modules ki dict
# Module singleton -> shared state ke liye class ki zarurat nahi
# Relative import  -> from . import x  (package ke andar)
# Circular import  -> late import ya design badlo


# ============================================================
# Easy Memory Trick
# ============================================================

# module         -> "EK FILE"
# package        -> "FILES KA FOLDER"
# sys.modules    -> "IMPORT KI ALMARI"
# module singleton -> "EK BAAR RUN, SAB SHARE"
# __main__       -> "SEEDHA CHALA"
# __all__        -> "BAHAR KE LIYE LIST"
