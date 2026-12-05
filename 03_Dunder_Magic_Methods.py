# Python Dunder (Magic) Methods

# Dunder = Double UNDERscore. Jaise __init__, __str__, __len__
# Ye special methods hain jo Python khud call karta hai
# jab tum koi operation karte ho.
#
#   print(obj)    -> obj.__str__()
#   len(obj)      -> obj.__len__()
#   a + b         -> a.__add__(b)
#   obj()         -> obj.__call__()
#   for x in obj  -> obj.__iter__()
#
# Matlab: apni class ko built-in types jaisa behave karwana.

'''
  1. __str__, __repr__
  2. __eq__, __hash__, __lt__ (comparison)
  3. Operator overloading (__add__, __mul__ ...)
  4. __call__ (callable objects)
  5. __iter__, __next__, __getitem__, __len__, __contains__
  6. __enter__, __exit__ (context managers)
  7. __new__ vs __init__
  8. __getattr__, __getattribute__, __setattr__
  9. __slots__
'''


# ============================================================
# 1. __str__ and __repr__
# ============================================================

# __str__  -> user ke liye (readable)    -> print(), str()
# __repr__ -> developer ke liye (exact)  -> debugging, repr(), list ke andar

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"({self.x}, {self.y})"

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

p = Point(1, 2)
print(p)            # Output: (1, 2)         (__str__)
print(repr(p))      # Output: Point(1, 2)    (__repr__)
print([p])          # Output: [Point(1, 2)]  (list repr use karti hai)

# Tip: Agar sirf ek likhna ho to __repr__ likho. __str__ na ho to Python __repr__ use karta hai.


# ============================================================
# 2. __eq__, __hash__, __lt__
# ============================================================

# Default me == object ka address compare karta hai.
# __eq__ likhoge to value se compare hoga.
# IMPORTANT: __eq__ likhne par __hash__ bhi likhna chahiye
# (warna object set/dict key me use nahi ho sakta).

from functools import total_ordering

@total_ordering          # sirf __eq__ aur __lt__ do, baaki (<=, >, >=) free
class Student:
    def __init__(self, name, marks):
        self.name = name
        self.marks = marks

    def __eq__(self, other):
        if not isinstance(other, Student):
            return NotImplemented
        return self.marks == other.marks

    def __lt__(self, other):
        return self.marks < other.marks

    def __hash__(self):
        return hash(self.marks)

    def __repr__(self):
        return f"Student({self.name}, {self.marks})"

a = Student("Amit", 80)
b = Student("Riya", 90)
c = Student("Aman", 80)

print(a == c)                  # Output: True
print(a < b)                   # Output: True
print(a >= b)                  # Output: False  (total_ordering se free)
print(sorted([b, a]))          # Output: [Student(Amit, 80), Student(Riya, 90)]
print(len({a, c}))             # Output: 1   (hash + eq same hain, to set me ek hi)


# ============================================================
# 3. Operator Overloading (__add__, __mul__, __bool__ ...)
# ============================================================

class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __add__(self, other):          # v1 + v2
        return Vector(self.x + other.x, self.y + other.y)

    def __mul__(self, k):              # v * 3
        return Vector(self.x * k, self.y * k)

    def __rmul__(self, k):             # 3 * v  (right side)
        return self * k

    def __neg__(self):                 # -v
        return Vector(-self.x, -self.y)

    def __bool__(self):                # if v:
        return self.x != 0 or self.y != 0

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

v1 = Vector(1, 2)
v2 = Vector(3, 4)
print(v1 + v2)                 # Output: Vector(4, 6)
print(v1 * 3)                  # Output: Vector(3, 6)
print(3 * v1)                  # Output: Vector(3, 6)
print(-v1)                     # Output: Vector(-1, -2)
print(bool(Vector(0, 0)))      # Output: False


# ============================================================
# 4. __call__ (callable objects)
# ============================================================

# __call__ likhne par object ko function ki tarah call kar sakte ho: obj()
# Fayda: function + state (memory) dono chahiye ho.

class Counter:
    def __init__(self):
        self.count = 0

    def __call__(self):
        self.count += 1
        return self.count

counter = Counter()
print(counter())               # Output: 1
print(counter())               # Output: 2
print(callable(counter))       # Output: True

class Multiplier:
    def __init__(self, n):
        self.n = n
    def __call__(self, x):
        return x * self.n

double = Multiplier(2)
print(double(10))              # Output: 20
print(list(map(Multiplier(3), [1, 2, 3])))   # Output: [3, 6, 9]


# ============================================================
# 5. __iter__, __next__, __getitem__, __len__, __contains__
# ============================================================

class Playlist:
    def __init__(self, songs):
        self.songs = songs

    def __len__(self):                 # len(p)
        return len(self.songs)

    def __getitem__(self, index):      # p[0], p[1:3]
        return self.songs[index]

    def __contains__(self, song):      # "x" in p
        return song in self.songs

    def __iter__(self):                # for s in p
        return iter(self.songs)

pl = Playlist(["Kesariya", "Apna Bana Le", "Tum Hi Ho"])
print(len(pl))                 # Output: 3
print(pl[0])                   # Output: Kesariya
print(pl[1:])                  # Output: ['Apna Bana Le', 'Tum Hi Ho']
print("Tum Hi Ho" in pl)       # Output: True
for s in pl:
    print(s)
# Output:
# Kesariya
# Apna Bana Le
# Tum Hi Ho

# Apna iterator (__iter__ + __next__)
class Countdown:
    def __init__(self, start):
        self.current = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        self.current -= 1
        return self.current + 1

print(list(Countdown(3)))      # Output: [3, 2, 1]


# ============================================================
# 6. __enter__, __exit__ (context managers)
# ============================================================

# "with" statement ke peeche yehi 2 methods hote hain.
# __enter__ -> with shuru hote hi
# __exit__  -> with khatam hote hi (error aaye tab bhi)

class Timer:
    def __enter__(self):
        print("Start")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print("End")
        return False           # False = exception ko dabana nahi

with Timer() as t:
    print("Kaam chal raha hai...")
# Output:
# Start
# Kaam chal raha hai...
# End

# Exception aaye tab bhi __exit__ chalta hai
try:
    with Timer():
        raise ValueError("oops")
except ValueError:
    print("Error pakda")
# Output:
# Start
# End
# Error pakda


# ============================================================
# 7. __new__ vs __init__
# ============================================================

# __new__  -> object BANATA hai (pehle chalta hai)     -> cls leta hai
# __init__ -> bane hue object ko SETUP karta hai (baad me) -> self leta hai
#
# Use case: Singleton (ek hi object), immutable types customize karna

class Singleton:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            print("Naya object ban raha hai")
            cls._instance = super().__new__(cls)
        return cls._instance

s1 = Singleton()               # Output: Naya object ban raha hai
s2 = Singleton()               # (kuch print nahi, wahi purana object)
print(s1 is s2)                # Output: True

# Order dekho
class Demo:
    def __new__(cls):
        print("1. __new__")
        return super().__new__(cls)
    def __init__(self):
        print("2. __init__")

Demo()
# Output:
# 1. __new__
# 2. __init__


# ============================================================
# 8. __getattr__, __getattribute__, __setattr__
# ============================================================

# __getattr__          -> SIRF tab chalta hai jab attribute MILA hi nahi
# __getattribute__     -> HAR attribute access pe chalta hai (dhyan se use karo)
# __setattr__          -> HAR attribute set karne pe chalta hai

class Config:
    def __init__(self):
        self.data = {"host": "localhost", "port": 8080}

    def __getattr__(self, name):               # fallback
        if name in self.data:
            return self.data[name]
        raise AttributeError(f"{name} nahi mila")

cfg = Config()
print(cfg.host)                # Output: localhost
print(cfg.port)                # Output: 8080
try:
    cfg.password
except AttributeError as e:
    print(e)                   # Output: password nahi mila

# __getattribute__ : har access spy karna
class Spy:
    def __init__(self):
        self.x = 10

    def __getattribute__(self, name):
        print(f"Accessing: {name}")
        return super().__getattribute__(name)   # super() zaruri, warna infinite loop

s = Spy()
print(s.x)
# Output:
# Accessing: x
# 10

# __setattr__ : validation / logging
class Person:
    def __setattr__(self, name, value):
        if name == "age" and value < 0:
            raise ValueError("Age negative nahi ho sakti")
        super().__setattr__(name, value)       # self.name = value likha to infinite loop!

p = Person()
p.age = 25
print(p.age)                   # Output: 25
try:
    p.age = -5
except ValueError as e:
    print(e)                   # Output: Age negative nahi ho sakti


# ============================================================
# 9. __slots__
# ============================================================

# Normal object me attributes ek __dict__ me store hote hain (memory zyada).
# __slots__ se fixed attributes allowed hote hain:
# - Memory kam
# - Thoda fast
# - Naye attribute add nahi kar sakte (typo se bachav)

class NormalPoint:
    def __init__(self, x, y):
        self.x, self.y = x, y

class SlotPoint:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x, self.y = x, y

n = NormalPoint(1, 2)
sp = SlotPoint(1, 2)

n.z = 99                       # chal jayega
print(n.z)                     # Output: 99
print(hasattr(n, "__dict__"))  # Output: True
print(hasattr(sp, "__dict__")) # Output: False

try:
    sp.z = 99
except AttributeError:
    print("Naya attribute allowed nahi")   # Output: Naya attribute allowed nahi


# ============================================================
# Quick Comparison
# ============================================================

# __str__          -> print() ke liye (readable)
# __repr__         -> debug ke liye (exact)
# __eq__ + __hash__-> value comparison + set/dict key
# __call__         -> object ko function banana
# __iter__/__next__-> for loop support
# __enter__/__exit__-> with statement
# __new__          -> object banata hai | __init__ -> setup karta hai
# __getattr__      -> sirf missing attribute pe
# __getattribute__ -> har attribute pe


# ============================================================
# Quick Revision
# ============================================================

# __str__ / __repr__
#     -> readable / developer view
#
# __eq__ likha to __hash__ bhi likho
#
# @total_ordering
#     -> __eq__ + __lt__ se baaki comparisons free
#
# __len__, __getitem__, __iter__, __contains__
#     -> custom container banane ke liye
#
# __enter__ / __exit__
#     -> with statement
#
# __slots__
#     -> memory bachao, naye attributes roko


# ============================================================
# Easy Memory Trick
# ============================================================

# __str__      -> "USER KO DIKHAO"
# __repr__     -> "DEV KO DIKHAO"
# __call__     -> "OBJECT() CHALAO"
# __new__      -> "PEHLE BANAO"
# __init__     -> "PHIR SAJAO"
# __getattr__  -> "JAB NA MILE"
# __getattribute__ -> "HAR BAAR"
# __slots__    -> "FIXED DABBA"
