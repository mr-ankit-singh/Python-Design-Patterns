# Python Abstract Classes & Interfaces

# Abstract class = aisi class jisse seedha object nahi ban sakta.
# Wo sirf "rules" (contract) define karti hai ki child class me kya hona chahiye.
#
# Interface = sirf "kya karna hai" batata hai, "kaise karna hai" nahi.
#
# Python me interface ke 2 tareeke hain:
# 1. abc.ABC        -> Nominal typing   (tumhe explicitly inherit karna padta hai)
# 2. typing.Protocol -> Structural typing (bas methods hone chahiye, inherit nahi karna)

'''
  1. abc.ABC, @abstractmethod
  2. typing.Protocol (structural subtyping)
  3. ABC vs Protocol (nominal vs structural)
  4. collections.abc (Iterable, Mapping, Sequence...)
'''


# ============================================================
# 1. abc.ABC, @abstractmethod
# ============================================================

from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        pass

    @abstractmethod
    def perimeter(self):
        pass

    def describe(self):                  # concrete method (normal method) bhi ho sakta hai
        return f"Area={self.area()}, Perimeter={self.perimeter()}"

# Abstract class ka object nahi ban sakta
try:
    s = Shape()
except TypeError as e:
    print("Error:", e)
    # Output: Error: Can't instantiate abstract class Shape ... 'area', 'perimeter'

# Child class ko SAARE abstract methods implement karne padte hain
class Rectangle(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h

    def area(self):
        return self.w * self.h

    def perimeter(self):
        return 2 * (self.w + self.h)

r = Rectangle(3, 4)
print(r.describe())     # Output: Area=12, Perimeter=14

# Agar ek bhi method chhoot gaya to child bhi abstract hi rahegi
class BadSquare(Shape):
    def area(self):
        return 4
    # perimeter nahi likha!

try:
    BadSquare()
except TypeError:
    print("BadSquare ka object nahi ban sakta")   # Output: BadSquare ka object nahi ban sakta


# --- Abstract property ---
class Vehicle(ABC):
    @property
    @abstractmethod
    def wheels(self):
        pass

class Bike(Vehicle):
    @property
    def wheels(self):
        return 2

print(Bike().wheels)    # Output: 2


# --- Abstract class me __init__ bhi ho sakta hai ---
class Payment(ABC):
    def __init__(self, amount):
        self.amount = amount

    @abstractmethod
    def pay(self):
        pass

class UPI(Payment):
    def pay(self):
        return f"Paid Rs.{self.amount} via UPI"

class Card(Payment):
    def pay(self):
        return f"Paid Rs.{self.amount} via Card"

for p in [UPI(500), Card(900)]:
    print(p.pay())
# Output:
# Paid Rs.500 via UPI
# Paid Rs.900 via Card

# Fayda: bahar ka code sirf Payment jaanta hai, UPI/Card kuch bhi ho sakta hai.


# ============================================================
# 2. typing.Protocol (structural subtyping)
# ============================================================

# Protocol = "Mujhe class ka naam nahi, bas ye methods chahiye."
# Ye duck typing ko type-checker (mypy/pyright) ke liye formal bana deta hai.
# Inherit karne ki zarurat NAHI.

from typing import Protocol, runtime_checkable

@runtime_checkable
class Speaker(Protocol):
    def speak(self) -> str: ...

class Dog:                       # Speaker se inherit nahi kiya
    def speak(self) -> str:
        return "Woof"

class Robot:
    def speak(self) -> str:
        return "Beep"

class Stone:
    pass

def make_speak(x: Speaker) -> None:
    print(x.speak())

make_speak(Dog())                # Output: Woof
make_speak(Robot())              # Output: Beep
# make_speak(Stone())            # mypy/pyright yahan error dega

# runtime_checkable lagane par isinstance bhi chalta hai
# (sirf method ka naam check karta hai, signature nahi)
print(isinstance(Dog(), Speaker))     # Output: True
print(isinstance(Stone(), Speaker))   # Output: False


# ============================================================
# 3. ABC vs Protocol (nominal vs structural)
# ============================================================

# ABC       -> Nominal   : "Tum meri family ke ho (inherit kiya) tabhi allowed"
# Protocol  -> Structural: "Tumhare paas required methods hain, bas kaafi hai"
#
# | Point               | ABC                       | Protocol                   |
# |---------------------|---------------------------|----------------------------|
# | Inherit karna padta | Haan                      | Nahi                       |
# | Runtime error       | Object banate waqt        | Nahi (type-checker dikhata)|
# | Shared code (method)| Haan, base me de sakte    | Nahi (sirf signature)      |
# | Third-party class   | Modify nahi kar sakte     | Bina chhede kaam karta hai |
# | Use kab             | Common logic + force karna| Loose coupling, flexibility|

# Example: dono tareeke se same kaam

class Logger(ABC):               # ABC way
    @abstractmethod
    def log(self, msg: str) -> None: ...

class FileLogger(Logger):        # inherit karna zaruri
    def log(self, msg: str) -> None:
        print("FILE:", msg)

class LoggerP(Protocol):         # Protocol way
    def log(self, msg: str) -> None: ...

class ConsoleLogger:             # koi inheritance nahi
    def log(self, msg: str) -> None:
        print("CONSOLE:", msg)

def run(logger: LoggerP):
    logger.log("hello")

run(FileLogger())                # Output: FILE: hello
run(ConsoleLogger())             # Output: CONSOLE: hello

# Thumb rule:
# - Base class me shared code + strict rule chahiye  -> ABC
# - Sirf "ye method hona chahiye" chahiye            -> Protocol


# ============================================================
# 4. collections.abc (Iterable, Mapping, Sequence...)
# ============================================================

# Python ke built-in containers ke "interfaces" collections.abc me hain.
# Inka use 2 jagah hota hai:
#   (a) isinstance check karne ke liye
#   (b) apni custom collection banane ke liye (free methods milte hain)

from collections.abc import Iterable, Iterator, Mapping, Sequence, Sized, Callable

# (a) isinstance check
print(isinstance([1, 2], Iterable))        # Output: True
print(isinstance("abc", Sequence))         # Output: True
print(isinstance({"a": 1}, Mapping))       # Output: True
print(isinstance(5, Iterable))             # Output: False
print(isinstance(len, Callable))           # Output: True

# Kuch ABC "hook" se kaam karte hain - inherit karne ki zarurat hi nahi
class Basket:
    def __len__(self):
        return 3

print(isinstance(Basket(), Sized))         # Output: True (kyunki __len__ hai)

# (b) Sequence inherit karo, sirf 2 method likho, baaki free!
class MyList(Sequence):
    def __init__(self, data):
        self._data = list(data)

    def __getitem__(self, i):
        return self._data[i]

    def __len__(self):
        return len(self._data)

m = MyList([10, 20, 30])
print(len(m))                # Output: 3
print(20 in m)               # Output: True   (free: __contains__)
print(list(reversed(m)))     # Output: [30, 20, 10]   (free: __reversed__)
print(m.index(30))           # Output: 2      (free)
print(m.count(10))           # Output: 1      (free)
for x in m:                  # free: __iter__
    print(x, end=" ")        # Output: 10 20 30
print()

# Type hints me kaam aata hai:
def total(items: Iterable[int]) -> int:      # list, tuple, set, generator sab chalega
    return sum(items)

print(total([1, 2, 3]))          # Output: 6
print(total(x for x in range(4)))  # Output: 6

# Kaun kya maangta hai (cheat sheet):
#   Iterable   -> __iter__
#   Iterator   -> __iter__ + __next__
#   Sized      -> __len__
#   Container  -> __contains__
#   Sequence   -> __getitem__ + __len__  (list, tuple, str)
#   Mapping    -> __getitem__ + __len__ + __iter__ (dict)


# ============================================================
# Quick Comparison
# ============================================================

# ABC            -> inherit karo, abstract methods implement karo (nahi to error)
# @abstractmethod -> child ko likhna hi padega
# Protocol       -> inherit nahi, bas methods hone chahiye
# collections.abc -> built-in containers ke interfaces


# ============================================================
# Quick Revision
# ============================================================

# ABC
#     -> abstract class, direct object nahi bana sakte
#
# @abstractmethod
#     -> child me implement karna compulsory
#
# Protocol
#     -> structural typing (duck typing + type checker)
#
# @runtime_checkable
#     -> Protocol pe isinstance() allow karta hai
#
# collections.abc
#     -> Iterable, Sequence, Mapping jaise standard interfaces


# ============================================================
# Easy Memory Trick
# ============================================================

# ABC        -> "FAMILY WALA" (inherit zaruri)
# Protocol   -> "SKILL WALA"  (methods hone chahiye, bas)
# abstractmethod -> "LIKHNA ZARURI HAI"
# Sequence   -> "2 DO, BAAKI FREE" (__getitem__, __len__)
