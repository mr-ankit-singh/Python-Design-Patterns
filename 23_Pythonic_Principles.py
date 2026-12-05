# Pythonic Principles

# "Pythonic" = code jo Python ki soch, style aur khoobiyon ke hisaab se likha gaya ho.
# Sirf kaam karna kaafi nahi, "Python jaisa" dikhna bhi zaruri hai.
# Java/C++ se aaye log aksar Python me Java jaisa code likhte hain (galat).
#
# Design patterns Python me kai jagah alag dikhte hain. Isliye Python ke principles samajhna zaruri hai.

'''
  1. Zen of Python (import this)  + har line ka matlab example ke saath
  2. Duck Typing
  3. EAFP vs LBYL
  4. "We are all consenting adults" (privacy by convention)
  5. Explicit is better than implicit
  6. Flat is better than nested
  7. PEP 8 (style guide)
  8. PEP 20 (Zen of Python)
  9. Aur kuch zaruri Pythonic idioms
  10. Un-Pythonic vs Pythonic (side by side table)
'''


# ============================================================
# 1. Zen of Python (import this)
# ============================================================

# Python ke 19 guiding principles, Tim Peters ne likhe. PEP 20 me hain.
# Terminal / file me:  import this
# Neeche sirf chalaane ke liye, ye khud print karta hai.

import io
import contextlib

buffer = io.StringIO()
with contextlib.redirect_stdout(buffer):
    import this                                  # Zen print hota hai (buffer me capture kiya)

zen_lines = [ln for ln in buffer.getvalue().splitlines() if ln.strip()]
print(len(zen_lines))                            # Output: 20   (1 title + 19 principles)
print(zen_lines[0])                              # Output: The Zen of Python, by Tim Peters

# Actual text dekhna ho to: python -c "import this"
# Ab har principle ka MATLAB aur EXAMPLE (apne shabdon me):

# --- 1.1 "Beautiful is better than ugly" ---
# Saaf, sundar code likho.
# Ugly:
def f(l):
    r=[]
    for i in range(len(l)):
        if l[i]%2==0: r.append(l[i]*2)
    return r
# Beautiful:
def double_evens(numbers):
    return [n * 2 for n in numbers if n % 2 == 0]

print(double_evens([1, 2, 3, 4]))                # Output: [4, 8]

# --- 1.2 "Explicit is better than implicit" (topic 5 me detail) ---

# --- 1.3 "Simple is better than complex" / "Complex is better than complicated" ---
# Simple solution pehle. Agar problem sach me complex hai to complex (organized) theek,
# par "complicated" (ulajha hua, bina wajah) nahi.

# --- 1.4 "Flat is better than nested" (topic 6 me detail) ---

# --- 1.5 "Sparse is better than dense" ---
# Ek line me sab kuch thoos mat do. Thoda khula, padhne layak.
# Dense:
result = [x for x in range(100) if x % 2 == 0 if x % 3 == 0 if x > 10]
# Sparse (readable):
result = [
    x
    for x in range(100)
    if x % 6 == 0 and x > 10
]
print(result[:3])                                # Output: [12, 18, 24]

# --- 1.6 "Readability counts" ---
# Code ek baar likha jata hai, sau baar padha jata hai. Naam saaf rakho.
d = 86400                                        # kya hai ye?
SECONDS_PER_DAY = 86400                          # saaf
print(SECONDS_PER_DAY)                           # Output: 86400

# --- 1.7 "Special cases aren't special enough to break the rules" ---
# "Bas ek baar ke liye" rule mat todo, code messy ho jata hai.
# "Although practicality beats purity" -> par kabhi vyavhaarikta zyada zaruri (pragmatic bano).

# --- 1.8 "Errors should never pass silently. Unless explicitly silenced." ---
# Bura:
def read_bad(path):
    try:
        return open(path).read()
    except:                                      # sab error chupa diye
        return ""
# Achha:
def read_good(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"{path} nahi mili") from None

try:
    read_good("nahi_hai.txt")
except FileNotFoundError as e:
    print(e)                                     # Output: nahi_hai.txt nahi mili

# Jaan-bujh ke chupana ho to explicit:
import contextlib
with contextlib.suppress(FileNotFoundError):
    open("nahi_hai.txt")
print("Jaan bujh ke chupaya")                    # Output: Jaan bujh ke chupaya

# --- 1.9 "In the face of ambiguity, refuse the temptation to guess" ---
# Andaza mat lagao. Pakka na ho to error do ya poochho.
def parse_bool(value):
    if value in ("true", "1", "yes"):
        return True
    if value in ("false", "0", "no"):
        return False
    raise ValueError(f"'{value}' samajh nahi aaya")   # guess nahi kiya

print(parse_bool("yes"))                         # Output: True

# --- 1.10 "There should be one obvious way to do it" ---
# Kaam karne ka ek hi saaf tareeka hona chahiye (Perl ke "TIMTOWTDI" se ulta).
# Example: list copy, loop, string join sab ke liye ek obvious tareeka.
print(", ".join(["a", "b", "c"]))                # Output: a, b, c

# --- 1.11 "Now is better than never. Although never is often better than *right* now." ---
# Kaam shuru karo, par bina soche jaldbaazi bhi nahi.

# --- 1.12 "If the implementation is hard to explain, it's a bad idea. If easy, may be a good idea." ---
# Samjhana mushkil = design kharab.

# --- 1.13 "Namespaces are one honking great idea" ---
# Module, class, function ke namespace se naam ki takraav nahi.
import math
import statistics
print(math.pow(2, 3), statistics.mean([1, 2, 3]))  # Output: 8.0 2


# ============================================================
# 2. Duck Typing
# ============================================================

# "Agar wo duck jaisa chalta aur quack karta hai, to wo duck hai."
# Object ka TYPE nahi, uske METHODS/BEHAVIOUR dekho. Inheritance zaruri nahi.
# (Protocol se type checker ko bhi iska pata chalta hai, file 02.)

class Duck:
    def quack(self): return "Quack!"

class Person:
    def quack(self): return "Main duck ban ke quack kar raha hoon"

class Robot:
    def quack(self): return "BEEP QUACK"

def make_it_quack(thing):                        # type check nahi
    return thing.quack()

for t in (Duck(), Person(), Robot()):
    print(make_it_quack(t))
# Output:
# Quack!
# Main duck ban ke quack kar raha hoon
# BEEP QUACK

# --- Built-in duck typing ---
# len() sab pe chalega jisme __len__ ho; for sab pe jisme __iter__ ho.
class Basket:
    def __init__(self, items): self._items = items
    def __len__(self): return len(self._items)
    def __iter__(self): return iter(self._items)

b = Basket(["apple", "mango"])
print(len(b), list(b))                           # Output: 2 ['apple', 'mango']

# --- File-like object ---
import io
def count_lines(f):
    return sum(1 for _ in f)                     # sirf iterate hona chahiye

print(count_lines(io.StringIO("a\nb\nc")))       # Output: 3
print(count_lines(["x", "y"]))                   # Output: 2

# Fayda: Flexible, kam code, testing me fake object aasan.
# Nuksan: galat object bhejo to error runtime pe aata hai -> isliye type hints/Protocol/tests.
# Galat: isinstance chain se type check karna (duck typing ka ulta).

def area_unpythonic(shape):
    if isinstance(shape, dict):
        return shape["w"] * shape["h"]
    elif isinstance(shape, list):
        return shape[0] * shape[1]


# ============================================================
# 3. EAFP vs LBYL
# ============================================================

# LBYL: Look Before You Leap   (pehle check, phir kaam)    -> C/Java style
# EAFP: Easier to Ask Forgiveness than Permission (pehle kaam karo, galti hui to pakdo) -> Pythonic
#
# EAFP kyun? 1) Race condition nahi (check aur use ke beech cheez badal sakti hai),
#            2) Normal (success) case me code seedha aur tez, 3) Duck typing ke saath fit.

# --- 3.1 Dict key ---
user = {"name": "Amit"}

# LBYL:
if "age" in user:
    age = user["age"]
else:
    age = None

# EAFP:
try:
    age = user["age"]
except KeyError:
    age = None
print(age)                                       # Output: None

# Aur seedha: user.get("age")                    # sabse Pythonic yaha

# --- 3.2 File ---
import os

# LBYL (race condition: check ke baad file delete ho sakti hai):
if os.path.exists("data.txt"):
    pass

# EAFP:
try:
    with open("data.txt") as f:
        content = f.read()
except FileNotFoundError:
    content = ""
print(repr(content))                             # Output: ''

# --- 3.3 Attribute ---
class A:
    pass

obj = A()
# LBYL:
if hasattr(obj, "name"):
    n = obj.name
# EAFP:
try:
    n = obj.name
except AttributeError:
    n = "unknown"
print(n)                                         # Output: unknown

# --- 3.4 Number conversion ---
def to_int(text):
    try:
        return int(text)                         # EAFP
    except ValueError:
        return None

print(to_int("42"), to_int("abc"))               # Output: 42 None

# LBYL me "text.isdigit()" negative numbers/spaces/unicode me galat nikalta hai:
print("-5".isdigit())                            # Output: False   (par int("-5") valid hai!)

# --- 3.5 try/except/else/finally ---
def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        return "Zero se divide nahi"
    else:                                        # try me error nahi aaya tab
        return result
    finally:                                     # hamesha chalta hai
        pass

print(divide(10, 2), divide(1, 0))               # Output: 5.0 Zero se divide nahi

# --- 3.6 Kab LBYL theek hai? ---
#   - Check sasta aur safe ho aur exception costly ho (bahut baar fail hone wala case)
#   - Jab user ko friendly message dena ho
#   - Jab operation ka side effect ho (aadha kaam hone ke baad fail)
# EAFP ke saath dhyan: try block chhota rakho (sirf wo line jo fail ho sakti hai), bare `except:` kabhi nahi.


# ============================================================
# 4. "We are all consenting adults" (privacy by convention)
# ============================================================

# Python ke core developers ka vishwas: programmer samajhdar hai. Language "private" ko
# zabardasti lock nahi karti, sirf ISHARA (convention) deti hai.
#
#   name      -> public
#   _name     -> "internal use, mat chhuo" (convention)
#   __name    -> name mangling (accidental override se bachav, security nahi)
#   name_     -> keyword se takraav bachane ke liye (class_, type_)
#
# Java: `private` -> compiler rokta hai. Python: "Main tumhe rokunga nahi, par tumhari zimmedari."

class Account:
    def __init__(self):
        self._balance = 100                      # "internal hai, tumhari marzi par mat chhuo"
        self.__secret = "xyz"                    # mangled

acc = Account()
print(acc._balance)                              # Output: 100   (chal jata hai, par galat)
print(acc._Account__secret)                      # Output: xyz   (mangled naam se mil jata hai)

# Fayda: Testing, debugging, monkey patching me aasani.
# Rule: Underscore wale attributes ko bahar se mat chhuo. Library ke `_private` API badal sakte hain
# bina notice ke. Public API (bina underscore) stable rehta hai.

# __all__ module level pe public API batata hai:
#   __all__ = ["public_func", "PublicClass"]       # `from module import *` me sirf ye aayenge

# Python me sab `property` se: pehle public attribute, zarurat par @property (getter/setter ki zarurat nahi).


# ============================================================
# 5. Explicit is better than implicit
# ============================================================

# Code ke andar kya ho raha hai wo SAAF dikhna chahiye. Jaadu (magic) kam.

# --- 5.1 import * (implicit) vs explicit import ---
# from math import *            # kaun sa naam kahan se aaya? Pata nahi.
from math import sqrt, pi        # explicit: saaf
print(round(sqrt(16) * pi, 2))                   # Output: 12.57

# --- 5.2 Hidden dependency vs explicit parameter ---
# Implicit (global se):
CONFIG = {"tax": 0.18}
def price_implicit(amount):
    return amount * (1 + CONFIG["tax"])          # tax kahan se aaya? chhupa hua

# Explicit:
def price_explicit(amount, tax):
    return amount * (1 + tax)

print(price_explicit(100, 0.18))                 # Output: 118.0

# --- 5.3 Keyword arguments (kya pass ho raha hai saaf) ---
def create_user(name, is_admin, is_active):
    return (name, is_admin, is_active)

print(create_user("Amit", True, False))          # Output: ('Amit', True, False)   (True/False kya hai?)
print(create_user("Amit", is_admin=True, is_active=False))   # saaf padhta hai

# Force: * ke baad sirf keyword
def create_user2(name, *, is_admin=False, is_active=True):
    return (name, is_admin, is_active)

try:
    create_user2("Amit", True)
except TypeError:
    print("Keyword zaruri")                      # Output: Keyword zaruri

# --- 5.4 Explicit return, None, type hints ---
def find(items, target) -> int | None:           # kya return hoga saaf
    return items.index(target) if target in items else None

print(find([1, 2, 3], 2))                        # Output: 1

# --- 5.5 Implicit truthiness ka khatra ---
def count_bad(items):
    if not items:                                # None aur [] dono ek jaise (kabhi chahiye alag?)
        return "khaali"
    return len(items)

def count(items):
    if items is None:                            # explicit
        return "None mila"
    if len(items) == 0:
        return "khaali"
    return len(items)

print(count(None), count([]), count([1]))        # Output: None mila khaali 1
# Note: `if items:` aam taur par Pythonic hai (PEP 8 kehta hai), bas jahan None aur empty alag
# matlab rakhte hon wahan explicit likho.

# --- 5.6 Magic ke bajaye explicit registration ---
# Bura: decorator ya metaclass jo chupke se sab kuch register kare, pata hi na chale.
# Achha: jahan zarurat ho wahan saaf likho, ya naam wala decorator (@register("csv")).


# ============================================================
# 6. Flat is better than nested
# ============================================================

# Zyada indentation = samajhna mushkil. Code ko chapta (flat) rakho.

# --- 6.1 Guard clauses / early return ---
# Nested:
def process_nested(user):
    if user:
        if user.get("active"):
            if user.get("email"):
                return f"Sending to {user['email']}"
            else:
                return "No email"
        else:
            return "Inactive"
    else:
        return "No user"

# Flat:
def process_flat(user):
    if not user:
        return "No user"
    if not user.get("active"):
        return "Inactive"
    if not user.get("email"):
        return "No email"
    return f"Sending to {user['email']}"

print(process_flat({"active": True, "email": "a@b.com"}))   # Output: Sending to a@b.com
print(process_flat({"active": False}))                       # Output: Inactive
print(process_flat(None))                                    # Output: No user

# --- 6.2 Nested loops ko comprehension / itertools se ---
matrix = [[1, 2], [3, 4], [5, 6]]

# Nested:
flat = []
for row in matrix:
    for x in row:
        flat.append(x)

# Flat:
flat = [x for row in matrix for x in row]
print(flat)                                      # Output: [1, 2, 3, 4, 5, 6]

from itertools import chain
print(list(chain.from_iterable(matrix)))         # Output: [1, 2, 3, 4, 5, 6]

# --- 6.3 Bada function ko chhote me todo ---
def validate(order):
    if not order.get("items"):
        raise ValueError("No items")

def total(order):
    return sum(p * q for p, q in order["items"])

def process(order):
    validate(order)
    return total(order)

print(process({"items": [(10, 2), (5, 3)]}))     # Output: 35

# --- 6.4 `continue` se nesting kam ---
def emails_of_active(users):
    result = []
    for u in users:
        if not u["active"]:
            continue
        if not u.get("email"):
            continue
        result.append(u["email"])
    return result

print(emails_of_active([{"active": True, "email": "a"}, {"active": False, "email": "b"}, {"active": True}]))
# Output: ['a']

# --- 6.5 Package structure bhi flat (zyada gehre folders nahi) ---
# a/b/c/d/e/module.py  (bura)   vs   shop/orders.py (flat)
# Rule of thumb: 3 se zyada level indentation = refactor ka sanket.


# ============================================================
# 7. PEP 8 (Style Guide)
# ============================================================

# PEP 8 Python code ka official style guide hai. Sab ek jaisa likhein to padhna aasan.
# Tool: black/ruff/flake8/pycodestyle se auto check ho jata hai (file 09).

# --- Naming ---
#   variables, functions, methods, modules : snake_case        -> user_name, calculate_total()
#   classes                                : PascalCase        -> UserAccount, HttpClient
#   constants                              : UPPER_SNAKE_CASE  -> MAX_RETRIES, PI
#   protected/internal                     : _leading_underscore
#   private (mangling)                     : __double_leading
#   module                                 : chhote, all lowercase  -> utils.py
#   package                                : chhote lowercase (underscore avoid)
#   Exceptions                             : PascalCase + "Error"  -> ValidationError
#   Type variable                          : T, KT, VT (short)

# --- Layout ---
#   Indentation: 4 spaces (tab nahi)
#   Line length: 79 (ya team ne 88/100 chuna ho, black ka default 88)
#   Top-level function/class ke beech 2 blank lines, class ke methods ke beech 1 blank line
#   Imports file ke upar, alag line pe, 3 group me (blank line se alag):
#       1. standard library   2. third-party   3. apna (local)
#   Operators ke aas-paas ek space: x = a + b      (par: f(x=1) me nahi)
#   Comma ke baad space, pehle nahi

# --- Comparison ---
x = None
print(x is None)                                 # Output: True    (None ke liye `is`, == nahi)
flag = True
if flag:                                         # `if flag == True` mat likho
    pass
items = []
if not items:                                    # `if len(items) == 0` ki jagah (sequences ke liye)
    print("khaali")                              # Output: khaali

# --- Strings ---
name = "Amit"
age = 25
print(f"{name} is {age}")                        # Output: Amit is 25   (f-string Pythonic, + ya % nahi)

# --- Comments & Docstrings ---
def area(r):
    """Circle ka area return karta hai.

    Args:
        r: radius (positive number)
    """
    return 3.14 * r * r

print(area.__doc__.splitlines()[0])              # Output: Circle ka area return karta hai.

# Comment "kyun" batata hai, "kya" nahi (kya to code khud batata hai).
# Bura:   i = i + 1   # i ko 1 se badhao
# Achha:  retries += 1   # server ne 503 diya, ek aur koshish

# --- Common PEP 8 galtiyan ---
# l, O, I jaise naam (1 aur 0 se confuse), camelCase function, lambda ko variable me assign
# (square = lambda x: x*x  ki jagah  def square(x): ...), bare except, mutable default argument.

def square(x):                                   # lambda assign karne ki jagah def
    return x * x


# ============================================================
# 8. PEP 20 (Zen of Python)
# ============================================================

# PEP 20 = "The Zen of Python". Upar topic 1 me dekha. Python ke saare design decisions ka saar.
# PEP (Python Enhancement Proposal) = Python me badlav ka official document.
# Kuch zaruri PEPs jo jaanne chahiye:
#   PEP 8   -> Style guide
#   PEP 20  -> Zen of Python
#   PEP 257 -> Docstring conventions
#   PEP 484 -> Type hints
#   PEP 526 -> Variable annotations
#   PEP 544 -> Protocol (structural subtyping)
#   PEP 557 -> dataclasses
#   PEP 572 -> Walrus operator :=
#   PEP 3156 / 492 -> asyncio, async/await

# Walrus operator (PEP 572) Pythonic example:
data = [1, 2, 3, 4, 5]
if (n := len(data)) > 3:
    print(f"List badi hai, size {n}")            # Output: List badi hai, size 5


# ============================================================
# 9. Aur kuch zaruri Pythonic idioms
# ============================================================

# --- enumerate (range(len()) ki jagah) ---
fruits = ["apple", "mango", "kiwi"]
for i, fruit in enumerate(fruits, start=1):
    print(i, fruit)
# Output:
# 1 apple
# 2 mango
# 3 kiwi

# --- zip ---
names = ["Amit", "Riya"]
marks = [90, 85]
print(dict(zip(names, marks)))                   # Output: {'Amit': 90, 'Riya': 85}

# --- Unpacking aur swap ---
a, b = 1, 2
a, b = b, a
print(a, b)                                      # Output: 2 1
first, *middle, last = [1, 2, 3, 4, 5]
print(first, middle, last)                       # Output: 1 [2, 3, 4] 5

# --- Comprehensions ---
print([x * x for x in range(5)])                 # Output: [0, 1, 4, 9, 16]
print({x: x * x for x in range(3)})              # Output: {0: 0, 1: 1, 2: 4}
print({x % 3 for x in range(10)})                # Output: {0, 1, 2}

# --- any / all ---
nums = [2, 4, 6]
print(all(n % 2 == 0 for n in nums))             # Output: True
print(any(n > 5 for n in nums))                  # Output: True

# --- with statement (resource safai) ---
with open("temp_demo.txt", "w") as f:
    f.write("hello")
os.remove("temp_demo.txt")

# --- Dict methods ---
inventory = {"apple": 3}
inventory["apple"] = inventory.get("apple", 0) + 2
inventory.setdefault("mango", 0)
print(inventory)                                 # Output: {'apple': 5, 'mango': 0}

from collections import Counter, defaultdict
print(Counter("banana").most_common(1))          # Output: [('a', 3)]
dd = defaultdict(list)
dd["x"].append(1)
print(dict(dd))                                  # Output: {'x': [1]}

# --- Generators (lazy) ---
total = sum(x * x for x in range(1000))
print(total)                                     # Output: 332833500

# --- String join (loop me += se bacho) ---
parts = ["a", "b", "c"]
print("-".join(parts))                           # Output: a-b-c

# --- Chained comparison ---
age = 25
print(18 <= age < 60)                            # Output: True

# --- Ternary ---
status = "adult" if age >= 18 else "minor"
print(status)                                    # Output: adult

# --- Default aur None ---
def greet(name=None):
    name = name or "guest"
    return f"Hi {name}"

print(greet(), greet("Amit"))                    # Output: Hi guest Hi Amit


# ============================================================
# 10. Un-Pythonic vs Pythonic (side by side)
# ============================================================

# Un-Pythonic (Java/C style)              | Pythonic
# ----------------------------------------|---------------------------------------
# for i in range(len(items)): items[i]    | for item in items:
# i = 0; while i < n ... i += 1           | for i, x in enumerate(items):
# if x == True:                           | if x:
# if len(items) == 0:                     | if not items:
# if x != None:                           | if x is not None:
# result = []; for ...: result.append()   | [expr for ...]
# s = ""; for w in ws: s += w             | "".join(ws)
# getters/setters get_x(), set_x()        | public attribute / @property
# isinstance chain                        | duck typing / polymorphism
# if key in d: v = d[key] else None       | d.get(key)
# "%s %s" % (a, b)  /  "a"+str(x)         | f"{a} {b}"
# tmp = a; a = b; b = tmp                 | a, b = b, a
# class with only static methods          | module level functions
# Singleton class                         | module (file 10)
# try...except: pass                      | except SpecificError (ya contextlib.suppress)
# open() bina close                       | with open(...)
# def f(x=[])                             | def f(x=None)
# lambda ko variable me                   | def
# manual file/path string jodna           | pathlib.Path


# ============================================================
# Quick Comparison
# ============================================================

# Duck typing   -> type nahi, behaviour dekho
# EAFP          -> try karo, galti pakdo      | LBYL -> pehle check
# Consenting adults -> convention, zabardasti lock nahi
# Explicit      -> saaf, jaadu nahi
# Flat          -> guard clauses, kam nesting
# PEP 8         -> naming + layout + style
# PEP 20        -> Zen of Python (19 principles)


# ============================================================
# Quick Revision
# ============================================================

# import this    -> Zen (Beautiful, Explicit, Simple, Flat, Readability, Errors not silent...)
# Duck typing    -> method hai to chalega
# EAFP           -> try/except; chhota try block; specific exception
# Privacy        -> _x convention, __x mangling (security nahi)
# Explicit       -> explicit import, keyword args, None check jahan zarurat
# Flat           -> early return, comprehension, chhote functions
# PEP 8          -> snake_case, PascalCase, UPPER_SNAKE, 4 spaces, f-strings, `is None`


# ============================================================
# Easy Memory Trick
# ============================================================

# Zen           -> "SUNDAR, SAAF, SIMPLE"
# Duck typing   -> "CHALTA QUACK KARTA, TO DUCK"
# EAFP          -> "PEHLE KARO, PHIR MAAFI"
# Consenting adults -> "ROKNA NAHI, ISHARA DENA"
# Explicit      -> "SAAF LIKHO, JAADU NAHI"
# Flat          -> "GEHRAI NAHI, CHAUDAI"
# PEP 8         -> "SAB EK JAISA LIKHO"
