# Python Properties & Descriptors

# Problem: Hum chahte hain ki attribute normal jaisa dikhe (obj.age),
# lekin andar validation / calculation bhi ho.
# Java me getAge() / setAge() likhte hain. Python me @property use hota hai.

'''
  1. @property (getter, setter, deleter)
  2. Descriptor protocol (__get__, __set__, __set_name__)
'''


# ============================================================
# 1. @property (getter, setter, deleter)
# ============================================================

# --- Bina property ke problem ---
class PersonBad:
    def __init__(self, age):
        self.age = age

p = PersonBad(25)
p.age = -100                   # koi rok nahi raha!
print(p.age)                   # Output: -100

# --- Property ke saath ---
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age             # ye bhi setter se hokar jayega

    @property
    def age(self):                 # GETTER: p.age padhne par
        return self._age

    @age.setter
    def age(self, value):          # SETTER: p.age = x karne par
        if value < 0:
            raise ValueError("Age negative nahi ho sakti")
        self._age = value

    @age.deleter
    def age(self):                 # DELETER: del p.age karne par
        print("Age delete ho rahi hai")
        del self._age

p = Person("Amit", 25)
print(p.age)                   # Output: 25     (bahar se normal attribute jaisa)
p.age = 30
print(p.age)                   # Output: 30

try:
    p.age = -5
except ValueError as e:
    print(e)                   # Output: Age negative nahi ho sakti

del p.age                      # Output: Age delete ho rahi hai

# Note: andar ka asli data _age me hota hai, property naam age rakhte hain.
# Setter ke andar self.age = value likha to infinite recursion ho jayega!


# --- Read-only property (sirf getter) ---
class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def area(self):                # computed value, store nahi hoti
        return round(3.14 * self.radius ** 2, 2)

c = Circle(2)
print(c.area)                  # Output: 12.56
c.radius = 3
print(c.area)                  # Output: 28.26   (hamesha latest radius se calculate)

try:
    c.area = 100
except AttributeError:
    print("area read-only hai")    # Output: area read-only hai


# --- Real example: Temperature converter ---
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @property
    def fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, f):
        self.celsius = (f - 32) * 5 / 9

t = Temperature(0)
print(t.fahrenheit)            # Output: 32.0
t.fahrenheit = 212
print(t.celsius)               # Output: 100.0

# Property ka fayda: pehle attribute normal tha, baad me validation chahiye
# to bahar ka code (obj.age) change kiye bina logic add kar sakte ho.


# ============================================================
# 2. Descriptor protocol (__get__, __set__)
# ============================================================

# Descriptor = aisi class jisme __get__ / __set__ / __delete__ me se koi ho,
# aur wo kisi doosri class ka ATTRIBUTE ban jaye.
# Property khud ek descriptor hai! Descriptor = property ka reusable version.
#
# Problem jo solve karta hai: 10 attributes pe same validation -> 10 property likhna padega.
# Descriptor ek baar likho, kahin bhi lagao.

class Positive:
    def __set_name__(self, owner, name):
        self.name = "_" + name           # attribute ka naam automatically mil jata hai

    def __get__(self, obj, objtype=None):
        if obj is None:                  # Class se access (Product.price) par
            return self
        return getattr(obj, self.name)

    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.name[1:]} positive hona chahiye")
        setattr(obj, self.name, value)

class Product:
    price = Positive()          # same descriptor,
    quantity = Positive()       # alag attributes pe

    def __init__(self, price, quantity):
        self.price = price
        self.quantity = quantity

item = Product(100, 5)
print(item.price)               # Output: 100
print(item.quantity)            # Output: 5

try:
    item.price = -10
except ValueError as e:
    print(e)                    # Output: price positive hona chahiye

try:
    Product(50, 0)
except ValueError as e:
    print(e)                    # Output: quantity positive hona chahiye


# --- Data descriptor vs Non-data descriptor ---
# Data descriptor     -> __get__ + __set__ dono (instance __dict__ se bhi upar rehta hai)
# Non-data descriptor -> sirf __get__ (instance ka apna attribute isse override kar sakta hai)
# Functions (methods) non-data descriptors hote hain.

class Meter:
    def __get__(self, obj, objtype=None):
        return "descriptor ki value"

class Demo:
    m = Meter()                  # non-data descriptor

d = Demo()
print(d.m)                       # Output: descriptor ki value
d.m = "meri apni value"          # instance dict me gaya, descriptor override ho gaya
print(d.m)                       # Output: meri apni value


# --- Asli me property aise bani hai (simplified) ---
class MyProperty:
    def __init__(self, fget):
        self.fget = fget

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return self.fget(obj)

class Box:
    def __init__(self, side):
        self.side = side

    @MyProperty
    def volume(self):
        return self.side ** 3

print(Box(3).volume)             # Output: 27


# --- Lazy / cached property (functools.cached_property) ---
from functools import cached_property

class Report:
    @cached_property
    def data(self):
        print("Heavy calculation...")
        return [1, 2, 3]

r = Report()
print(r.data)                    # Output: Heavy calculation...  phir  [1, 2, 3]
print(r.data)                    # Output: [1, 2, 3]   (dobara calculate nahi hua)


# ============================================================
# Quick Comparison
# ============================================================

# Normal attribute -> koi control nahi
# @property        -> ek attribute pe getter/setter/validation
# Descriptor       -> reusable property (kai attributes/classes me)
# cached_property  -> ek baar calculate, phir store


# ============================================================
# Quick Revision
# ============================================================

# @property            -> getter
# @x.setter            -> setter
# @x.deleter           -> deleter
# Read-only property   -> setter mat likho
# Descriptor           -> __get__ / __set__ / __set_name__
# Property             -> khud ek descriptor hai
# Data descriptor      -> __get__ + __set__ (priority zyada)


# ============================================================
# Easy Memory Trick
# ============================================================

# @property       -> "METHOD, ATTRIBUTE JAISA"
# setter          -> "RULE LAGAO"
# Descriptor      -> "REUSABLE PROPERTY"
# __set_name__    -> "NAAM KHUD MIL JAYE"
# cached_property -> "EK BAAR GINO, YAAD RAKHO"
