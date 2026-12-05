# SOLID - O: Open/Closed Principle (OCP)

# "Software entities (class, module, function) extension ke liye OPEN hon,
#  modification ke liye CLOSED hon."  - Bertrand Meyer
#
# Matlab:
#   OPEN   for extension    -> naya behaviour/feature ADD kar sako
#   CLOSED for modification -> purana, chalta hua, tested code ko CHHEDNA na pade
#
# Real life: USB port. Naya device (pendrive, mouse, keyboard) lagao,
# computer ki motherboard kholni nahi padti. Port "closed" hai, devices se "open" hai.
#
# Fayda: Naya feature = naya code, purana code safe (bug aane ka darr kam).

'''
  1. OCP kya hai, kyun zaruri
  2. Bina OCP: if-elif ka jungle (Discount example)
  3. OCP ke saath: Inheritance/ABC se
  4. OCP ke saath: Protocol aur functions se (Pythonic)
  5. Example 2: Shape area calculator
  6. Example 3: Notification system
  7. Example 4: Registry decorator (plugin jaisa)
  8. Example 5: Export (File format)
  9. OCP ke liye kaunse patterns kaam aate hain
  10. OCP ki limits (sab kuch extensible mat banao)
  11. Common galtiyan
'''


# ============================================================
# 1. OCP kya hai
# ============================================================

# Jab bhi tum "naya type/case aaya to purana function kholna padega" dekho,
# wahan OCP toot raha hai.
#
# Smell: lamba if / elif / elif ya match-case jo "type" ke upar chalta hai.
#
# Solution: Behaviour ko alag classes/functions me daalo aur ek common interface se jodo.
# Naya case = naya class, if-elif me kuch nahi jodna.


# ============================================================
# 2. Bina OCP: Discount calculator
# ============================================================

class DiscountBad:
    def calculate(self, customer_type, amount):
        if customer_type == "regular":
            return amount * 0.95            # 5% off
        elif customer_type == "premium":
            return amount * 0.90            # 10% off
        elif customer_type == "vip":
            return amount * 0.80            # 20% off
        else:
            return amount

db = DiscountBad()
print(db.calculate("premium", 1000))        # Output: 900.0

# Ab "student" customer type aaya. Kya karna padega?
#   -> DiscountBad.calculate() KHOLNI padegi, ek aur elif jodna.
#
# Problems:
#   1. Purani tested function me change -> regular/premium/vip toot sakte hain
#   2. Function badhta jayega (10 types = 10 elif)
#   3. Har naye type pe saari team ek hi function badlegi (merge conflict)
#   4. Test: har change pe poori function dobara test


# ============================================================
# 3. OCP ke saath (ABC / Polymorphism)
# ============================================================

from abc import ABC, abstractmethod

class DiscountStrategy(ABC):
    @abstractmethod
    def apply(self, amount): ...

class RegularDiscount(DiscountStrategy):
    def apply(self, amount):
        return amount * 0.95

class PremiumDiscount(DiscountStrategy):
    def apply(self, amount):
        return amount * 0.90

class VIPDiscount(DiscountStrategy):
    def apply(self, amount):
        return amount * 0.80

class NoDiscount(DiscountStrategy):
    def apply(self, amount):
        return amount

class Checkout:
    """Ye class CLOSED hai: naye discount aane par isko nahi badalna."""
    def __init__(self, strategy: DiscountStrategy):
        self.strategy = strategy

    def total(self, amount):
        return self.strategy.apply(amount)

print(Checkout(PremiumDiscount()).total(1000))    # Output: 900.0
print(Checkout(VIPDiscount()).total(1000))        # Output: 800.0

# Naya "student" discount: sirf nayi class likho. Checkout ko haath bhi nahi lagana.
class StudentDiscount(DiscountStrategy):
    def apply(self, amount):
        return amount * 0.85

print(Checkout(StudentDiscount()).total(1000))    # Output: 850.0

# Dekho: pehle ka koi code (Checkout, RegularDiscount...) nahi badla -> CLOSED for modification
# Naya behaviour aa gaya                                        -> OPEN for extension


# ============================================================
# 4. Pythonic tareeke: Protocol aur functions
# ============================================================

# Python me chhote kaam ke liye ABC ki jagah simple function bhi strategy ban sakta hai.

# --- Functions ke saath ---
def regular(amount):  return amount * 0.95
def premium(amount):  return amount * 0.90
def vip(amount):      return amount * 0.80

def checkout_fn(amount, discount_fn):
    return discount_fn(amount)

print(checkout_fn(1000, premium))                 # Output: 900.0
print(checkout_fn(1000, lambda a: a - 100))       # Output: 900   (naya rule, bina kuch badle)

# --- Protocol ke saath (inherit karne ki zarurat nahi) ---
from typing import Protocol

class Discount(Protocol):
    def apply(self, amount: float) -> float: ...

class FestivalDiscount:                           # kisi se inherit nahi
    def apply(self, amount):
        return amount * 0.75

def final_price(amount: float, d: Discount) -> float:
    return d.apply(amount)

print(final_price(1000, FestivalDiscount()))      # Output: 750.0

# --- Dict-based dispatch (if-elif ka seedha badal) ---
DISCOUNTS = {
    "regular": regular,
    "premium": premium,
    "vip": vip,
}

def get_price(kind, amount):
    func = DISCOUNTS.get(kind, lambda a: a)       # default: koi discount nahi
    return func(amount)

print(get_price("vip", 1000))                     # Output: 800.0
print(get_price("unknown", 1000))                 # Output: 1000

DISCOUNTS["student"] = lambda a: a * 0.85         # naya case: sirf ek line, function waisa hi
print(get_price("student", 1000))                 # Output: 850.0


# ============================================================
# 5. Example 2: Shape area calculator
# ============================================================

# --- Bina OCP ---
import math

def total_area_bad(shapes):
    total = 0
    for s in shapes:
        if s["type"] == "circle":
            total += math.pi * s["r"] ** 2
        elif s["type"] == "rect":
            total += s["w"] * s["h"]
        # Triangle aaya to yahan naya elif
    return total

print(round(total_area_bad([{"type": "circle", "r": 1}, {"type": "rect", "w": 2, "h": 3}]), 2))
# Output: 9.14

# --- OCP ke saath ---
class Shape(ABC):
    @abstractmethod
    def area(self): ...

class Circle(Shape):
    def __init__(self, r): self.r = r
    def area(self): return math.pi * self.r ** 2

class Rectangle(Shape):
    def __init__(self, w, h): self.w, self.h = w, h
    def area(self): return self.w * self.h

def total_area(shapes):
    return sum(s.area() for s in shapes)          # kabhi nahi badlega

print(round(total_area([Circle(1), Rectangle(2, 3)]), 2))   # Output: 9.14

# Triangle jodo: purana kuch nahi badla
class Triangle(Shape):
    def __init__(self, b, h): self.b, self.h = b, h
    def area(self): return 0.5 * self.b * self.h

print(round(total_area([Circle(1), Rectangle(2, 3), Triangle(4, 5)]), 2))   # Output: 19.14


# ============================================================
# 6. Example 3: Notification system
# ============================================================

class Notifier(ABC):
    @abstractmethod
    def send(self, to, message): ...

class EmailNotifier(Notifier):
    def send(self, to, message):
        return f"EMAIL to {to}: {message}"

class SMSNotifier(Notifier):
    def send(self, to, message):
        return f"SMS to {to}: {message}"

class WhatsAppNotifier(Notifier):
    def send(self, to, message):
        return f"WHATSAPP to {to}: {message}"

class AlertService:
    def __init__(self, notifiers):
        self.notifiers = notifiers

    def alert(self, to, message):
        return [n.send(to, message) for n in self.notifiers]

svc = AlertService([EmailNotifier(), SMSNotifier()])
for line in svc.alert("Amit", "Server down"):
    print(line)
# Output:
# EMAIL to Amit: Server down
# SMS to Amit: Server down

# Telegram chahiye? Nayi class, AlertService same.
class TelegramNotifier(Notifier):
    def send(self, to, message):
        return f"TELEGRAM to {to}: {message}"

svc = AlertService([EmailNotifier(), TelegramNotifier()])
print(svc.alert("Riya", "Deploy done"))
# Output: ['EMAIL to Riya: Deploy done', 'TELEGRAM to Riya: Deploy done']


# ============================================================
# 7. Example 4: Registry + Decorator (naya plugin bina core badle)
# ============================================================

# Is tareeke me naya class likhne ke baad us ko kisi list/dict me jodna bhi nahi padta.
# Decorator khud register kar deta hai.

EXPORTERS = {}

def register_exporter(name):
    def decorator(cls):
        EXPORTERS[name] = cls
        return cls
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

def export_data(fmt, rows):
    exporter = EXPORTERS[fmt]()                   # ye function kabhi nahi badlega
    return exporter.export(rows)

rows = [[1, "a"], [2, "b"]]
print(export_data("csv", rows))
# Output:
# 1,a
# 2,b
print(export_data("json", rows))                  # Output: [[1, "a"], [2, "b"]]

# Naya XML exporter: sirf nayi class + decorator. export_data ko haath nahi.
@register_exporter("xml")
class XMLExporter:
    def export(self, rows):
        items = "".join(f"<row>{','.join(map(str, r))}</row>" for r in rows)
        return f"<rows>{items}</rows>"

print(export_data("xml", rows))                   # Output: <rows><row>1,a</row><row>2,b</row></rows>

# Naya feature kisi doosri file me bhi ho sakta hai (plugin). Core code bilkul alag.


# ============================================================
# 8. Example 5: Text processor pipeline (functions list)
# ============================================================

# Steps ki list: naya step = list me ek item. Process function waisa hi.

def strip_spaces(text):   return text.strip()
def to_lower(text):       return text.lower()
def remove_exclaim(text): return text.replace("!", "")

def process(text, steps):
    for step in steps:
        text = step(text)
    return text

print(process("  HELLO World!  ", [strip_spaces, to_lower, remove_exclaim]))
# Output: hello world

def add_prefix(text): return ">> " + text         # naya step
print(process("  HELLO World!  ", [strip_spaces, to_lower, add_prefix]))
# Output: >> hello world!


# ============================================================
# 9. OCP ke liye kaunse patterns kaam aate hain
# ============================================================

# Strategy          -> algorithm badalna (discount, sorting, payment)
# Decorator         -> behaviour upar se wrap karna
# Observer          -> naye listeners add karna
# Factory           -> naya type banane ka tareeka add karna
# Template Method   -> skeleton fixed, steps override
# Visitor           -> naye operations bina classes badle
# Plugin/Registry   -> naye module add
# (Ye sab aage ki files me padhoge. OCP inka "kyun" hai.)

# Chhota Template Method example:
class ReportBase:
    def generate(self):                           # skeleton CLOSED
        return f"{self.header()} | {self.body()} | {self.footer()}"
    def header(self): return "HEADER"
    def footer(self): return "FOOTER"
    def body(self): raise NotImplementedError     # extension point

class SalesReport(ReportBase):
    def body(self): return "Sales: 500"

print(SalesReport().generate())                   # Output: HEADER | Sales: 500 | FOOTER


# ============================================================
# 10. OCP ki limits
# ============================================================

# 1. 100% closed code possible nahi. Kuch na kuch change hamesha aayega.
# 2. Pehle se har cheez extensible mat banao (YAGNI). Pehli baar simple if likho.
#    Jab SAME jagah pe doosri baar badalna pade, tab OCP lagao. ("Rule of Three" jaisa)
# 3. Zyada abstraction = code samajhna mushkil. Sirf wahan lagao jahan badlav ki sambhavna hai.
# 4. Kuch cases me if-elif theek hai:
#    - 2-3 cases, jo kabhi nahi badlenge (jaise weekday/weekend)
#    - Simple script

def is_weekend(day):
    if day in ("sat", "sun"):                     # ye kabhi nahi badlega, OCP ki zarurat nahi
        return True
    return False

print(is_weekend("sat"))                          # Output: True

# Strategic closure: Pehle socho "kya badlega?" Wahi cheez abstraction ke peeche chhupao.
# (Design principle: "Encapsulate what varies", file 19.)


# ============================================================
# 11. Common galtiyan
# ============================================================

# Galti 1: isinstance / type check ka chain
def area_bad(shape):
    if isinstance(shape, Circle):
        return shape.area()
    elif isinstance(shape, Rectangle):
        return shape.area()
    # Ye bhi OCP tod raha hai, aur polymorphism bekaar kar diya.

# Galti 2: Naya case aane par parent class me flag/condition jodna
class BadReport:
    def generate(self, fmt):
        if fmt == "pdf":
            return "PDF"
        if fmt == "html":
            return "HTML"
# Isko Strategy / Registry banao.

# Galti 3: Abstract class me kuch aisa jodna jo sirf ek child ke kaam aaye
# (parent me ek child ka naam ya if-condition = tight coupling)

# Galti 4: Abstraction galat jagah. Agar naye case ke liye interface hi badalna pade
# (naya method add karna pade sab me), to abstraction sahi se design nahi hui.


# ============================================================
# Quick Comparison
# ============================================================

# Bina OCP                          | OCP ke saath
# ----------------------------------|----------------------------------
# if-elif jungle                    | Polymorphism / dict / registry
# Naya case = purana code khola     | Naya case = naya class/function
# Purane tests dobara chalane padte | Purana code safe
# Ek file pe sab ka kaam            | Alag alag files
#
# Techniques: ABC, Protocol, function passing, dict dispatch, registry decorator


# ============================================================
# Quick Revision
# ============================================================

# OCP
#     -> extension ke liye open, modification ke liye closed
#
# Smell
#     -> type pe chalne wala lamba if-elif / isinstance chain
#
# Fix
#     -> common interface (ABC/Protocol/function) + alag implementations
#
# Python ke tools
#     -> ABC, Protocol, functions, dict dispatch, registry decorator
#
# Limit
#     -> pehle simple, doosri baar badlav pe abstract karo


# ============================================================
# Easy Memory Trick
# ============================================================

# OCP        -> "NAYA JODO, PURANA MAT CHHEDO"
# Open       -> "NAYA FEATURE ADD HO"
# Closed     -> "PURANA CODE LOCKED"
# USB port   -> "PORT SAME, DEVICE NAYE"
# if-elif    -> "NAYE CASE = NAYI MUSIBAT"
# Over-engineer -> "HAR JAGAH OCP MAT LAGAO"
