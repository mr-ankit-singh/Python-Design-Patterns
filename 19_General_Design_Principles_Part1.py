# General Design Principles - Part 1
# (DRY, KISS, YAGNI, Composition over Inheritance, Program to an Interface,
#  Encapsulate What Varies, Separation of Concerns, High Cohesion & Low Coupling)

# SOLID ke alawa kuch aur "thumb rules" hain jo har achha programmer follow karta hai.
# Ye principles design patterns ki jad hain. Har pattern in me se ek ya zyada ko lagu karta hai.

'''
  1. DRY  (Don't Repeat Yourself)
  2. KISS (Keep It Simple, Stupid)
  3. YAGNI (You Aren't Gonna Need It)
  4. Composition over Inheritance
  5. Program to an Interface, not an Implementation
  6. Encapsulate What Varies
  7. Separation of Concerns (SoC)
  8. High Cohesion & Low (Loose) Coupling
'''


# ============================================================
# 1. DRY (Don't Repeat Yourself)
# ============================================================

# "Har knowledge ka system me EK hi, saaf, authoritative jagah hona chahiye."
# Matlab: Same logic / rule / data kai jagah copy-paste mat karo.
# Ek jagah badlo, sab jagah badal jaye.

# --- 1.1 Code duplication ---
# Bura:
def price_with_tax_book(price):
    return price + price * 0.18

def price_with_tax_pen(price):
    return price + price * 0.18

def price_with_tax_bag(price):
    return price + price * 0.18

# GST 18% se 12% hua -> teeno jagah badlo, ek bhool gaye to bug.

# Achha:
GST_RATE = 0.18

def price_with_tax(price, rate=GST_RATE):
    return round(price * (1 + rate), 2)

print(price_with_tax(100))              # Output: 118.0
print(price_with_tax(100, 0.12))        # Output: 112.0

# --- 1.2 Magic numbers / strings ka duplicate ---
# Bura: "pending" 10 jagah likha hai, ek me spelling galat ("pendng") -> bug
# Achha: ek constant / Enum
from enum import Enum

class Status(Enum):
    PENDING = "pending"
    DONE = "done"

def is_pending(status):
    return status == Status.PENDING

print(is_pending(Status.PENDING))       # Output: True

# --- 1.3 Logic ka duplicate: loop/validation ---
# Bura:
def validate_user_email(email):
    if "@" not in email or "." not in email:
        raise ValueError("Bad email")

def validate_admin_email(email):
    if "@" not in email or "." not in email:
        raise ValueError("Bad email")

# Achha: ek validator, dono jagah use
def validate_email(email):
    if "@" not in email or "." not in email:
        raise ValueError("Bad email")
    return email

print(validate_email("a@b.com"))        # Output: a@b.com

# --- 1.4 Copy-paste se alag alag classes: common cheez ek jagah ---
class Logger:
    def log(self, msg):
        return f"[{type(self).__name__}] {msg}"

class OrderService(Logger):
    def place(self):
        return self.log("order placed")

class UserService(Logger):
    def create(self):
        return self.log("user created")

print(OrderService().place())           # Output: [OrderService] order placed
print(UserService().create())           # Output: [UserService] user created

# --- 1.5 Decorator se cross-cutting duplicate hatana ---
import functools

def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"-> {func.__name__}{args}")
        return func(*args, **kwargs)
    return wrapper

@log_calls
def add(a, b): return a + b

@log_calls
def mul(a, b): return a * b

add(1, 2)                               # Output: -> add(1, 2)
mul(3, 4)                               # Output: -> mul(3, 4)

# --- 1.6 DRY ki GALAT samajh (accidental duplication) ---
# DRY "knowledge" ka duplicate rokta hai, "jo code dikhne me ek jaisa lagta hai" uska nahi.
# Do alag business rules jo ABHI same lagte hain par alag wajah se badlenge, unhe zabardasti
# merge mat karo.

def shipping_fee_domestic(weight):      # abhi: weight * 10
    return weight * 10

def packaging_fee(weight):              # abhi: weight * 10  (par ye alag business rule hai)
    return weight * 10

# Dono ko ek function bana diya to kal shipping badli, packaging bhi badal jayegi (galat).
# "Wrong abstraction is worse than duplication."  - Sandi Metz

# --- 1.7 Rule of Three se milana ---
# Pehli baar likho. Doosri baar copy chalega. Teesri baar refactor karo (isko file 20 me dekhoge).

# DRY ke nuksan ke bina: DRY ka aur matlab:
#   - Database schema, API docs, tests, config me bhi duplicate se bacho (single source of truth)


# ============================================================
# 2. KISS (Keep It Simple, Stupid)
# ============================================================

# "Sabse simple jo kaam kare wahi sabse achha."
# Complexity = bugs ki maa. Samajhne me mushkil code = maintain karne me mushkil.

# --- 2.1 Over-engineered vs Simple ---
# Bura: ek simple addition ke liye poora framework
class AdderStrategy:
    def execute(self, a, b): return a + b

class AdderFactory:
    def create(self): return AdderStrategy()

class Calculator:
    def __init__(self, factory):
        self.strategy = factory.create()
    def calculate(self, a, b):
        return self.strategy.execute(a, b)

print(Calculator(AdderFactory()).calculate(2, 3))   # Output: 5

# Achha:
def add_numbers(a, b):
    return a + b

print(add_numbers(2, 3))                # Output: 5

# --- 2.2 Clever vs Clear ---
# Bura (clever, samajhna mushkil):
def check_clever(n):
    return not n % 2 and n > 0 and not n % 3 or n == 0

# Achha (clear):
def is_positive_multiple_of_six(n):
    return n > 0 and n % 6 == 0

print(is_positive_multiple_of_six(12))  # Output: True
print(is_positive_multiple_of_six(10))  # Output: False

# --- 2.3 Nested ko seedha karna ---
# Bura:
def discount_bad(user):
    if user is not None:
        if user.get("active"):
            if user.get("age", 0) > 60:
                return 20
            else:
                return 0
        else:
            return 0
    else:
        return 0

# Achha (guard clauses):
def discount(user):
    if not user or not user.get("active"):
        return 0
    return 20 if user.get("age", 0) > 60 else 0

print(discount({"active": True, "age": 65}))     # Output: 20
print(discount(None))                            # Output: 0

# --- 2.4 Python ki built-in cheezein use karo ---
nums = [1, 2, 3, 4]

# Bura:
total = 0
for n in nums:
    total = total + n

# Achha:
print(sum(nums))                         # Output: 10

# Bura:
found = False
for n in nums:
    if n == 3:
        found = True

# Achha:
print(3 in nums)                         # Output: True

# KISS ke tarike:
#   - Chhote functions, saaf naam
#   - Built-ins / standard library use karo
#   - Pehle simple solution, zarurat par complex
#   - "Kya ek naya developer 5 min me samajh lega?"


# ============================================================
# 3. YAGNI (You Aren't Gonna Need It)
# ============================================================

# "Wo feature abhi mat banao jiski abhi zarurat nahi hai."
# "Shayad aage kaam aaye" soch ke likha gaya code aksar kabhi use nahi hota,
# par maintain karna padta hai, test karna padta hai, aur samajhna padta hai.

# --- 3.1 Zarurat se zyada ---
# Zarurat: user ka naam save karna.
# YAGNI tod (bahut zyada):
class UserOverBuilt:
    def __init__(self, name, plugins=None, cache=None, event_bus=None, config=None, retry=3):
        self.name = name
        self.plugins = plugins or []
        self.cache = cache or {}
        self.event_bus = event_bus
        self.config = config or {}
        self.retry = retry
    # "kabhi plugin chahiye ho sakte hain", "kabhi cache lagega"...

# YAGNI follow:
class User:
    def __init__(self, name):
        self.name = name

print(User("Amit").name)                 # Output: Amit

# --- 3.2 Abhi ek hi database hai, to abstract layer kyun? ---
# Agar sach me aage Postgres jaane ki yojana nahi, to MySQL ke liye seedha simple code likho.
# Jab zarurat aayegi tab refactor karo (aur tests tumhe safe rakhenge).

# --- 3.3 Chhota example: Config loader ---
# Bura: JSON, YAML, TOML, XML, ENV sab ka support bana diya, par sirf JSON use hota hai.
import json

def load_config(text):                   # bas JSON, kaam chal raha hai
    return json.loads(text)

print(load_config('{"debug": true}'))    # Output: {'debug': True}

# --- 3.4 YAGNI vs OCP/DIP ---
# Confusion: "To kya hum kabhi abstraction na banayein?"
# Jawab: Abstraction tab banao jab:
#   (a) SACH ME doosra case aa gaya, ya
#   (b) Testing ke liye zaruri hai, ya
#   (c) Badlav kaafi pakka hai
# Sirf "shayad aage" ke naam pe nahi.
#
# YAGNI = "zarurat nahi to mat banao".
# Par wo cheezein jo baad me badalna bahut mehnga hoga (database schema, public API),
# unpar pehle thoda socho.

# YAGNI ke nuksan: feature chhodna nahi, "faltu preparation" chhodna.


# ============================================================
# 4. Composition over Inheritance
# ============================================================

# "Class ko kisi parent se inherit karne ki jagah, doosri classes ke objects ko ANDAR rakho (has-a)."
# Kyunki inheritance tight (strong) coupling banata hai aur hierarchy fix ho jati hai.

# --- 4.1 Class explosion ka problem ---
# Maan lo: Duck. Kuch flying karte hain, kuch swim, kuch quack.
# Inheritance se: FlyingDuck, SwimmingDuck, FlyingSwimmingDuck, RubberDuck(quack nahi karta, fly nahi)...
# Har naye combination ke liye nayi class -> explosion (2^n).

# --- 4.2 Composition se: behaviours alag objects, jodo jaise chahiye ---
class FlyHigh:
    def fly(self): return "Flying high"

class NoFly:
    def fly(self): return "Can't fly"

class QuackLoud:
    def quack(self): return "QUACK!"

class Squeak:
    def quack(self): return "squeak"

class Duck:
    def __init__(self, name, fly_behavior, quack_behavior):
        self.name = name
        self.fly_behavior = fly_behavior         # has-a
        self.quack_behavior = quack_behavior     # has-a

    def perform(self):
        return f"{self.name}: {self.fly_behavior.fly()}, {self.quack_behavior.quack()}"

mallard = Duck("Mallard", FlyHigh(), QuackLoud())
rubber = Duck("Rubber", NoFly(), Squeak())
print(mallard.perform())                 # Output: Mallard: Flying high, QUACK!
print(rubber.perform())                  # Output: Rubber: Can't fly, squeak

# Runtime pe behaviour badlo (inheritance me ye possible hi nahi):
mallard.fly_behavior = NoFly()           # chot lag gayi
print(mallard.perform())                 # Output: Mallard: Can't fly, QUACK!

# --- 4.3 Galat inheritance vs sahi composition ---
# Galat: Stack(list)  -> list ke saare methods (insert, sort...) ke saath stack nahi rahega
# Sahi: Stack ke andar list rakho (has-a), sirf push/pop dikhao
class Stack:
    def __init__(self):
        self._items = []
    def push(self, x): self._items.append(x)
    def pop(self): return self._items.pop()
    def __len__(self): return len(self._items)

s = Stack()
s.push(1); s.push(2)
print(s.pop(), len(s))                   # Output: 2 1

# --- 4.4 Kab inheritance theek hai? ---
#   - Saaf "is-a" ho, aur LSP follow hota ho
#   - Framework ka base class extend karna (Django Model, unittest.TestCase)
#   - ABC / abstract interface implement karna
#   - Shallow hierarchy (1-2 level), deep nahi
#
# Kab composition?
#   - "has-a" ya "uses-a"
#   - Behaviour runtime me badalna ho
#   - Parent ke saare methods nahi chahiye
#   - Multiple behaviours mix karne hon

# --- 4.5 Mixin / delegation ---
class Engine:
    def start(self): return "Engine on"

class Car:
    def __init__(self):
        self._engine = Engine()
    def start(self):                     # delegation: kaam engine ko de diya
        return self._engine.start()

print(Car().start())                     # Output: Engine on

# __getattr__ se automatic delegation
class Wrapper:
    def __init__(self, obj):
        self._obj = obj
    def __getattr__(self, name):
        return getattr(self._obj, name)

w = Wrapper([3, 1, 2])
w.sort()
print(w._obj)                            # Output: [1, 2, 3]


# ============================================================
# 5. Program to an Interface, not an Implementation
# ============================================================

# "Concrete class ke bajaye interface/abstraction se baat karo."
# Variable/parameter ka type "kya kar sakta hai" ho, "kaun hai" nahi.

# --- 5.1 Implementation se bandha code ---
class ArrayListStorage:
    def __init__(self):
        self.items = []
    def add(self, x):
        self.items.append(x)

def fill_bad(storage: ArrayListStorage):     # sirf ArrayListStorage chalega
    for i in range(3):
        storage.add(i)

# --- 5.2 Interface se baat karne wala ---
from typing import Protocol

class Adder(Protocol):
    def add(self, x) -> None: ...

class SetStorage:
    def __init__(self):
        self.items = set()
    def add(self, x):
        self.items.add(x)

def fill(storage: Adder):                    # jo bhi add() jaanta hai
    for i in range(3):
        storage.add(i)

a = ArrayListStorage()
b = SetStorage()
fill(a); fill(b)
print(a.items, b.items)                  # Output: [0, 1, 2] {0, 1, 2}

# --- 5.3 Built-in me ye principle: sabse broad type maango ---
from collections.abc import Iterable

def total_len(items: Iterable[str]) -> int:   # list kyun? koi bhi iterable chalega
    return sum(len(x) for x in items)

print(total_len(["ab", "c"]))            # Output: 3
print(total_len(("xyz",)))               # Output: 3
print(total_len({"hello": 1}))           # Output: 5   (dict ki keys)

# Python me variable ka type hint dena: "list[int]" ki jagah "Sequence[int]" ya "Iterable[int]" socho.

# --- 5.4 Variable declaration me ---
# Java me: List<String> items = new ArrayList<>();  (type interface, object concrete)
# Python me hum seedha object banate hain, par function parameters / return types me interface likho.


# ============================================================
# 6. Encapsulate What Varies
# ============================================================

# "Jo cheez badalti rehti hai usko alag kar do (class/function me chhupa do),
#  jo nahi badalti usse mat milao."
# Isse jab badlav aaye to sirf ek jagah badalna padta hai.
# (Ye principle Strategy, Factory, State, Template Method jaise kai patterns ki jad hai.)

# --- 6.1 Bura: badalne wali cheez bich me ghuli hui ---
def shipping_cost_bad(order_total, method):
    cost = order_total * 0.01                # ye nahi badalta
    if method == "air":
        cost += 100
    elif method == "sea":
        cost += 20
    elif method == "road":
        cost += 50
    return cost
# Shipping method badalte rehte hain (naye aate hain). Wo if-elif me bandhe hain.

# --- 6.2 Achha: jo badalta hai usko alag ---
SHIPPING_FEES = {"air": 100, "sea": 20, "road": 50}      # yahan badlav hoga

def shipping_cost(order_total, method):
    base = order_total * 0.01                            # ye stable hai
    return base + SHIPPING_FEES[method]

print(shipping_cost(1000, "air"))        # Output: 110.0
SHIPPING_FEES["drone"] = 200             # naya method, function nahi badla
print(shipping_cost(1000, "drone"))      # Output: 210.0

# --- 6.3 Class level: tax calculator ---
class IndiaTax:
    def calc(self, amt): return amt * 0.18

class USTax:
    def calc(self, amt): return amt * 0.07

class Invoice:
    def __init__(self, amount, tax_calc):
        self.amount = amount
        self.tax_calc = tax_calc                # jo badalta hai wo andar plug

    def total(self):
        return self.amount + self.tax_calc.calc(self.amount)

print(Invoice(1000, IndiaTax()).total())        # Output: 1180.0
print(Invoice(1000, USTax()).total())           # Output: 1070.0

# Pehchano: "Is code ka kaunsa hissa baar baar badalta hai?" -> usko encapsulate karo.
# Common varying cheezein: algorithm, tax/discount rule, output format, data source,
# notification channel, object creation, state-wise behaviour.


# ============================================================
# 7. Separation of Concerns (SoC)
# ============================================================

# "Programme ko alag alag hisson me baanto, har hissa ek 'concern' (chinta) sambhale."
# Concern = ek alag kaam ka area: UI, business logic, data access, logging, security...
# (SRP class level pe, SoC poore system/layer level pe.)

# --- 7.1 Sab kuch mila hua (bura) ---
def process_bad():
    raw = "10,20,30"                                  # data lena
    nums = [int(x) for x in raw.split(",")]           # parsing
    total = sum(nums)                                 # business logic
    print(f"Total is {total}")                        # presentation
    return total

# --- 7.2 Alag alag concerns (achha) ---
def read_data():                         # DATA concern
    return "10,20,30"

def parse(raw):                          # PARSING concern
    return [int(x) for x in raw.split(",")]

def compute_total(nums):                 # BUSINESS concern
    return sum(nums)

def show(total):                         # PRESENTATION concern
    return f"Total is {total}"

print(show(compute_total(parse(read_data()))))    # Output: Total is 60

# Ab HTML me dikhana ho -> sirf show() badlo. Data DB se aaye -> sirf read_data() badlo.

# --- 7.3 Layered architecture (SoC ka bada roop) ---
#   Presentation layer  (UI, API endpoints, templates)
#   Business layer      (rules, services)
#   Data layer          (repository, DB)
#
# Rule: Upar wali layer neeche wali ko bulaye, ulta nahi. UI me SQL nahi, DB me HTML nahi.

class UserRepository:                     # Data layer
    def find(self, uid):
        return {"id": uid, "name": "amit", "active": True}

class UserService:                        # Business layer
    def __init__(self, repo):
        self.repo = repo
    def display_name(self, uid):
        user = self.repo.find(uid)
        return user["name"].title()

class UserController:                     # Presentation layer
    def __init__(self, service):
        self.service = service
    def get(self, uid):
        return f"<h1>{self.service.display_name(uid)}</h1>"

print(UserController(UserService(UserRepository())).get(1))     # Output: <h1>Amit</h1>

# Isi tarah MVC (Model-View-Controller): data, UI, aur beech ka control alag.

# --- 7.4 Cross-cutting concerns (logging, auth, caching) ---
# Ye har layer me aate hain. Inko decorator / middleware se alag rakho.
def require_login(func):
    def wrapper(user, *a, **kw):
        if not user.get("logged_in"):
            return "Login required"
        return func(user, *a, **kw)
    return wrapper

@require_login
def dashboard(user):
    return f"Welcome {user['name']}"

print(dashboard({"name": "Amit", "logged_in": True}))     # Output: Welcome Amit
print(dashboard({"name": "Guest", "logged_in": False}))   # Output: Login required


# ============================================================
# 8. High Cohesion & Low (Loose) Coupling
# ============================================================

# COHESION  = class/module ke ANDAR ke hisse ek doosre se kitne jude hain.   (HIGH achha)
# COUPLING  = alag alag classes/modules ek doosre par kitne nirbhar hain.    (LOW achha)
#
# Ghar ka example:
#   High cohesion: kitchen me sirf kitchen ka saman (bartan, gas).
#   Low coupling: ek kamre ka bijli ka switch badlo to doosre kamre ka kaam na ruke.

# --- 8.1 Low cohesion (bura): sab alag alag kaam ek class me ---
class Utils:
    def send_email(self): ...
    def calculate_tax(self): ...
    def format_date(self): ...
    def connect_db(self): ...

# --- 8.2 High cohesion (achha): ek hi topic ke methods ek saath ---
class ShoppingCart:
    def __init__(self):
        self.items = []
    def add(self, name, price):
        self.items.append((name, price))
    def total(self):
        return sum(p for _, p in self.items)
    def count(self):
        return len(self.items)

cart = ShoppingCart()
cart.add("Pen", 10); cart.add("Book", 90)
print(cart.total(), cart.count())        # Output: 100 2

# --- 8.3 Tight coupling (bura) ---
class Engine2:
    def __init__(self):
        self.hp = 100

class CarTight:
    def __init__(self):
        self.engine = Engine2()                     # concrete bana li
    def power(self):
        return self.engine.hp * 2                   # engine ka andar ka attribute (hp) seedha chhua

# Engine2 me hp ka naam badla to CarTight toot'ti hai.

# --- 8.4 Loose coupling (achha) ---
class EngineAPI(Protocol):
    def horsepower(self) -> int: ...

class PetrolEngine:
    def horsepower(self): return 100

class ElectricEngine:
    def horsepower(self): return 250

class CarLoose:
    def __init__(self, engine: EngineAPI):          # abstraction + inject
        self.engine = engine
    def power(self):
        return self.engine.horsepower() * 2         # public method se baat

print(CarLoose(PetrolEngine()).power())      # Output: 200
print(CarLoose(ElectricEngine()).power())    # Output: 500

# --- 8.5 Coupling ke kisme (kam se zyada bura) ---
#   1. Data coupling      : sirf zaruri value parameter me bheji          (BEST)
#   2. Interface coupling : abstraction ke through baat
#   3. Concrete coupling  : specific class se baat
#   4. Content coupling   : doosre ka andar ka data seedha chheda         (WORST)
#   5. Global coupling    : global variables share kiye

# Global state ka coupling:
counter = 0
def increment_bad():
    global counter                     # kahin se bhi badal sakta hai
    counter += 1

# Achha: state ko parameter / object me do
def increment(c):
    return c + 1

print(increment(5))                      # Output: 6

# --- 8.6 Cohesion/Coupling ka rishta ---
# High cohesion  -> classes chhoti aur focused -> kam dependency -> Low coupling (aksar saath aate hain)
# SRP follow karo -> High cohesion
# DIP / Interface use karo -> Low coupling
# Law of Demeter (file 20) -> Low coupling


# ============================================================
# Quick Comparison
# ============================================================

# DRY          -> code/knowledge ek hi jagah    (par galat abstraction se bacho)
# KISS         -> simple rakho
# YAGNI        -> zarurat nahi to mat banao
# Composition  -> has-a (flexible)  | Inheritance -> is-a (rigid)
# Interface    -> "kya kar sakta hai", implementation -> "kaun hai"
# Encapsulate varies -> jo badalta hai usko alag
# SoC          -> alag alag chinta, alag alag hisse
# Cohesion     -> andar se jude (HIGH)
# Coupling     -> bahar se nirbhar (LOW)


# ============================================================
# Quick Revision
# ============================================================

# DRY          -> copy-paste nahi, constant/function/decorator; accidental duplicate ko merge mat karo
# KISS         -> clever nahi clear; guard clauses; built-ins
# YAGNI        -> abhi jo chahiye wahi; aage ka sirf zarurat par
# Composition  -> class explosion se bachao, runtime pe behaviour badlo
# Interface    -> Protocol/ABC, Iterable jaise broad types
# Encapsulate  -> varying part ko dict/class/function me daalo
# SoC          -> layers (UI / business / data), cross-cutting ko decorator
# Cohesion/Coupling -> ek class ek topic; inject karke dependency kam


# ============================================================
# Easy Memory Trick
# ============================================================

# DRY          -> "COPY-PASTE MAT KARO"
# KISS         -> "SIMPLE RAKHO"
# YAGNI        -> "ABHI NAHI TO BAAD ME"
# Composition  -> "HAS-A, NA KI IS-A"
# Interface    -> "KAAM DEKHO, NAAM NAHI"
# Encapsulate varies -> "BADALTA HAI TO ALAG KARO"
# SoC          -> "ALAG ALAG DEPARTMENT"
# Cohesion     -> "ANDAR SE MAZBOOT"
# Coupling     -> "BAHAR SE DHEELA"
