# Python Memory Model (mutable vs immutable, copy, references)

# Python me variable ek "dabba" nahi, ek "naam ka label" hai
# jo kisi object ki taraf ishara karta hai.
#
#   a = [1, 2, 3]
#   b = a
#
# Yahan list ek hi hai, a aur b dono uske labels hain.
# Ye samajhna Prototype pattern (copy), Flyweight, aur bugs se bachne ke liye zaruri hai.

'''
  1. Variables = references (id, is vs ==)
  2. Mutable vs Immutable
  3. Shallow copy vs Deep copy
  4. Function arguments (pass by object reference)
  5. Mutable default argument trap
  6. Reference counting, garbage collection, weakref
'''


# ============================================================
# 1. Variables = references (id, is vs ==)
# ============================================================

a = [1, 2, 3]
b = a                        # naya object nahi bana, bas ek aur label
b.append(4)
print(a)                     # Output: [1, 2, 3, 4]   (a bhi badal gaya!)
print(a is b)                # Output: True
print(id(a) == id(b))        # Output: True

# id()  -> object ka unique pata (identity)
# is    -> same object hai? (identity check)
# ==    -> value same hai? (equality check)

x = [1, 2, 3]
y = [1, 2, 3]
print(x == y)                # Output: True    (value same)
print(x is y)                # Output: False   (alag objects)

# None ke liye hamesha "is" use karo
value = None
print(value is None)         # Output: True

# Chhote integers/strings cache hote hain (CPython detail, is par depend mat karo)
p = 100
q = 100
print(p is q)                # Output: True   (usually)
# Isiliye integers/strings compare karne ke liye == use karo, is nahi.


# ============================================================
# 2. Mutable vs Immutable
# ============================================================

# Immutable (object badal nahi sakta): int, float, str, tuple, bool, frozenset, bytes
# Mutable   (object badal sakta hai) : list, dict, set, custom class objects

# --- Immutable ---
s = "hello"
print(id(s))                 # (koi address)
s = s + " world"             # naya string bana, label naye object pe gaya
print(s)                     # Output: hello world

n = 10
old_id = id(n)
n += 1                       # naya int object
print(id(n) == old_id)       # Output: False

try:
    s[0] = "H"
except TypeError:
    print("String badal nahi sakti")    # Output: String badal nahi sakti

# --- Mutable ---
lst = [1, 2]
old_id = id(lst)
lst.append(3)                # wahi object badla
print(id(lst) == old_id)     # Output: True

# --- Tuple immutable hai, par uske andar mutable ho to? ---
t = (1, [2, 3])
t[1].append(4)               # list badal sakti hai
print(t)                     # Output: (1, [2, 3, 4])
try:
    t[0] = 99
except TypeError:
    print("Tuple ke elements replace nahi hote")   # Output: Tuple ke elements replace nahi hote

# --- Dict key sirf immutable (hashable) ho sakti hai ---
d = {(1, 2): "tuple key"}
print(d[(1, 2)])             # Output: tuple key
try:
    d2 = {[1, 2]: "list key"}
except TypeError:
    print("List key nahi ban sakti")               # Output: List key nahi ban sakti

# += ka farak
l1 = [1, 2]
l2 = l1
l1 += [3]                    # list ke liye same object badalta hai (in-place)
print(l2)                    # Output: [1, 2, 3]

t1 = (1, 2)
t2 = t1
t1 += (3,)                   # tuple ke liye naya object banta hai
print(t2, t1)                # Output: (1, 2) (1, 2, 3)


# ============================================================
# 3. Shallow copy vs Deep copy
# ============================================================

import copy

# --- Assignment (copy nahi hai) ---
orig = [1, 2, 3]
alias = orig
alias.append(4)
print(orig)                  # Output: [1, 2, 3, 4]

# --- Shallow copy : upar ka container naya, andar ke objects wahi ---
orig = [1, 2, 3]
sh = orig.copy()             # ya list(orig), orig[:], copy.copy(orig)
sh.append(4)
print(orig, sh)              # Output: [1, 2, 3] [1, 2, 3, 4]

# Problem: nested list ho to
orig = [[1, 2], [3, 4]]
sh = copy.copy(orig)
sh[0].append(99)             # andar ki list shared hai!
print(orig)                  # Output: [[1, 2, 99], [3, 4]]   (original bhi badal gaya)
print(orig[0] is sh[0])      # Output: True

# --- Deep copy : sab kuch naya (andar tak) ---
orig = [[1, 2], [3, 4]]
dp = copy.deepcopy(orig)
dp[0].append(99)
print(orig)                  # Output: [[1, 2], [3, 4]]    (safe)
print(dp)                    # Output: [[1, 2, 99], [3, 4]]
print(orig[0] is dp[0])      # Output: False

# --- Custom object ka copy ---
class Address:
    def __init__(self, city):
        self.city = city

class Person:
    def __init__(self, name, address):
        self.name = name
        self.address = address

p1 = Person("Amit", Address("Delhi"))
p2 = copy.copy(p1)           # shallow
p3 = copy.deepcopy(p1)       # deep

p1.address.city = "Mumbai"
print(p2.address.city)       # Output: Mumbai   (address shared)
print(p3.address.city)       # Output: Delhi    (alag copy)

# Famous bug: list multiplication
grid = [[0] * 3] * 3         # galat: teeno rows same list hain
grid[0][0] = 1
print(grid)                  # Output: [[1, 0, 0], [1, 0, 0], [1, 0, 0]]

grid = [[0] * 3 for _ in range(3)]   # sahi
grid[0][0] = 1
print(grid)                  # Output: [[1, 0, 0], [0, 0, 0], [0, 0, 0]]

# Prototype pattern me yahi copy.deepcopy use hota hai.


# ============================================================
# 4. Function arguments (pass by object reference)
# ============================================================

# Python "pass by value" ya "pass by reference" nahi, "pass by object reference" hai.
# Function ko object ka reference milta hai.
# - Mutable object badla (in-place)   -> bahar bhi dikhega
# - Naya assign kiya (rebind)         -> bahar asar nahi

def modify(items):
    items.append(100)         # wahi list badli

def rebind(items):
    items = [0, 0, 0]         # sirf local label naye object pe gaya

data = [1, 2]
modify(data)
print(data)                   # Output: [1, 2, 100]
rebind(data)
print(data)                   # Output: [1, 2, 100]   (koi asar nahi)

def change_number(n):
    n += 10                   # int immutable hai, naya object bana
    return n

num = 5
change_number(num)
print(num)                    # Output: 5

# Bachne ke liye: copy bhej do
def safe_modify(items):
    items = items.copy()
    items.append(100)
    return items

orig = [1, 2]
print(safe_modify(orig), orig)    # Output: [1, 2, 100] [1, 2]


# ============================================================
# 5. Mutable default argument trap
# ============================================================

# Default value function banate waqt EK BAAR banti hai, har call pe nahi.

def add_item(item, items=[]):         # GALAT
    items.append(item)
    return items

print(add_item("a"))          # Output: ['a']
print(add_item("b"))          # Output: ['a', 'b']    (pichla item chipka hua hai!)

def add_item_safe(item, items=None):  # SAHI
    if items is None:
        items = []
    items.append(item)
    return items

print(add_item_safe("a"))     # Output: ['a']
print(add_item_safe("b"))     # Output: ['b']

# Rule: default me list/dict/set kabhi mat likho, None use karo.
# (Dataclass me isi wajah se field(default_factory=list) hota hai.)


# ============================================================
# 6. Reference counting, garbage collection, weakref
# ============================================================

import sys
import gc

# Har object ke paas count hota hai: kitne labels us par ishara kar rahe hain.
# Count 0 hote hi object delete ho jata hai.

obj = []
print(sys.getrefcount(obj))   # Output: 2   (obj + getrefcount ka argument)
other = obj
print(sys.getrefcount(obj))   # Output: 3
del other
print(sys.getrefcount(obj))   # Output: 2

# __del__ : object delete hone par chalta hai (kam use karo, unreliable ho sakta)
class Resource:
    def __init__(self, name):
        self.name = name
    def __del__(self):
        print(f"{self.name} deleted")

r = Resource("R1")
del r                         # Output: R1 deleted   (count 0 ho gaya)

# Circular reference: A -> B -> A  (count kabhi 0 nahi hota)
# Isiliye Python me cyclic garbage collector (gc) alag se chalta hai.
class Node:
    def __init__(self, name):
        self.name = name
        self.other = None
    def __del__(self):
        print(f"{self.name} cleaned")

n1, n2 = Node("N1"), Node("N2")
n1.other = n2
n2.other = n1
del n1, n2                    # abhi delete nahi hue (ek doosre ko pakde hain)
gc.collect()                  # Output: N1 cleaned  /  N2 cleaned  (order alag ho sakta hai)

# --- weakref : bina count badhaye reference ---
# Cache / observer pattern me useful, taaki object memory me atka na rahe.
import weakref

class Big:
    pass

big = Big()
weak = weakref.ref(big)
print(weak() is big)          # Output: True
del big
print(weak())                 # Output: None   (object delete ho gaya, weak ne rok nahi rakha)

# WeakValueDictionary : cache jo apne aap saaf hota hai
cache = weakref.WeakValueDictionary()
item = Big()
cache["k"] = item
print("k" in cache)           # Output: True
del item
print("k" in cache)           # Output: False


# ============================================================
# Quick Comparison
# ============================================================

# is            -> same object?
# ==            -> same value?
# Immutable     -> int, str, tuple, frozenset (badla nahi jata, naya banta hai)
# Mutable       -> list, dict, set (wahi object badalta hai)
# Assignment    -> copy NAHI, bas naya label
# Shallow copy  -> upar naya, andar shared
# Deep copy     -> sab naya
# weakref       -> bina count badhaye ishara


# ============================================================
# Quick Revision
# ============================================================

# Variable
#     -> label (object ki taraf ishara)
#
# b = a
#     -> copy nahi, same object
#
# copy.copy() / copy.deepcopy()
#     -> shallow / deep
#
# Function arguments
#     -> object reference (mutable badlega, rebind nahi)
#
# def f(x=[])
#     -> GALAT, hamesha None use karo
#
# Refcount 0 -> delete; cycles ke liye gc


# ============================================================
# Easy Memory Trick
# ============================================================

# Variable     -> "LABEL, DABBA NAHI"
# is           -> "SAME OBJECT?"
# ==           -> "SAME VALUE?"
# Shallow copy -> "UPAR NAYA, ANDAR PURANA"
# Deep copy    -> "SAB NAYA"
# Default []   -> "EK BAAR BANI, SAB SHARE"
# weakref      -> "DEKHO, PAKDO NAHI"
