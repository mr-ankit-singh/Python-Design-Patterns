# Creational Pattern: Factory Method

# Intent (maqsad):
#   Define an interface for creating an object, but let SUBCLASSES decide which class to instantiate.
#   Matlab: Object banane ka kaam ek alag method (factory method) me daal do. Kaunsi class ka
#   object banega, ye fayesla child class (ya runtime ki value) kare. Baaki code ko sirf
#   "interface" pata ho, concrete class ka naam nahi.
#
# Real life: Pizza ka order. Tum "pizza do" bolte ho. Delhi ki shop veg pizza deti hai,
# Mumbai ki shop cheese-burst. Order ka tareeka same hai, par kaunsa pizza banega
# ye har shop (subclass) tay karti hai.
#
# Ek line me: "new" (Class()) ko seedha mat likho, ek method/function se object maango.
# Fayda: Jab naya type aaye to purana code (jo object use karta hai) nahi badalna padta.

'''
  1. Intent aur Problem (bina pattern ka code, usme dard)
  2. Simple Factory (function / static method)           <- GoF pattern nahi, par bahut use hota hai
  3. Classic Factory Method (Creator + ConcreteCreator)   <- asli GoF pattern
     3.1 Logistics example (Truck / Ship / Plane)
     3.2 Factory method ek hook ki tarah (UI Dialog)
     3.3 Parameterized factory method
     3.4 Testing: factory method override karke fake dena
  4. @classmethod alternative constructors (from_json, from_dict ...)
  5. Registry / dict based factory
  6. Factory with decorator registration (+ __init_subclass__)
  7. Pythonic: classes first-class hain (factory = class / callable)
  8. Real-world: datetime.fromtimestamp, dict.fromkeys, Django managers ...
  9. Factory Method vs Simple Factory vs Abstract Factory vs Builder
  10. UML diagram
  11. Fayde-Nuksan, kab use karein / kab nahi
  12. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: client khud concrete classes banata hai ---
# Notification bhejne wala code. Teen type: Email, SMS, Push.

class EmailNotification:
    def send(self, msg): return f"EMAIL: {msg}"

class SMSNotification:
    def send(self, msg): return f"SMS: {msg}"

class PushNotification:
    def send(self, msg): return f"PUSH: {msg}"

def notify_bad(channel, msg):
    # Client ko SAARI concrete classes ke naam pata hain
    if channel == "email":
        n = EmailNotification()
    elif channel == "sms":
        n = SMSNotification()
    elif channel == "push":
        n = PushNotification()
    else:
        raise ValueError("Unknown channel")
    return n.send(msg)

print(notify_bad("sms", "OTP 1234"))          # Output: SMS: OTP 1234

# NUKSAN:
# 1. Naya channel (WhatsApp) aaya -> notify_bad() kholni padegi (OCP tuta)
# 2. Ye if-elif har us jagah copy hoga jahan notification banana ho (DRY tuta)
# 3. Client ko "kaise banta hai" (object creation) ki detail pata hai (tight coupling)
# 4. Test me fake notification dena mushkil (kyunki class andar hi hard-coded hai)
#
# Chahiye: client bole "mujhe ek notification do" aur kaunsi class banegi wo kahin aur tay ho.


# ============================================================
# 2. Simple Factory (function / static method)
# ============================================================

# Simple Factory = ek function (ya static method) jo input ke hisaab se sahi object bana ke de.
# DHYAN: Ye GoF ka official pattern nahi hai, ek "idiom" hai. Par industry me sabse zyada
# yehi use hota hai, aur Factory Method ka pehla kadam hai.

# --- 2.1 Function factory ---
def create_notification(channel):
    if channel == "email":
        return EmailNotification()
    if channel == "sms":
        return SMSNotification()
    if channel == "push":
        return PushNotification()
    raise ValueError(f"Unknown channel: {channel}")

def notify(channel, msg):
    n = create_notification(channel)          # client ko class ka naam nahi pata
    return n.send(msg)

print(notify("email", "Welcome"))             # Output: EMAIL: Welcome
print(notify("push", "New offer"))            # Output: PUSH: New offer

try:
    notify("fax", "hi")
except ValueError as e:
    print(e)                                  # Output: Unknown channel: fax

# --- 2.2 Static method factory (class ke andar grouped) ---
class NotificationFactory:
    @staticmethod
    def create(channel):
        mapping = {
            "email": EmailNotification,
            "sms": SMSNotification,
            "push": PushNotification,
        }
        if channel not in mapping:
            raise ValueError(f"Unknown channel: {channel}")
        return mapping[channel]()

print(NotificationFactory.create("sms").send("Hi"))    # Output: SMS: Hi

# Fayda: object creation ek jagah (DRY), client simple.
# Limit: Naya type = is function me naya elif/entry (OCP poora nahi). Par change ek hi jagah hai,
# aur ye bahut chhote/medium project ke liye kaafi hai.
# Agar naye types baar baar aate hain -> Registry factory (section 5) ya Factory Method (section 3).


# ============================================================
# 3. Classic Factory Method (Creator + ConcreteCreator)
# ============================================================

# GoF ka asli pattern. 4 participants:
#   Product          : interface jo banne wali cheez ka hai                 (Transport)
#   ConcreteProduct  : asli classes                                         (Truck, Ship)
#   Creator          : abstract class jisme factory method hai + woh logic
#                      jo Product use karta hai                             (Logistics)
#   ConcreteCreator  : factory method override karke sahi ConcreteProduct banata hai
#                                                                           (RoadLogistics, SeaLogistics)
#
# Khaas baat: Creator ka apna business logic (plan_delivery) Product ke interface par chalta hai,
# aur "kaunsa product" ka decision subclass ko deta hai (factory method ke through).

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Logistics example
# ------------------------------------------------------------

# --- Product interface ---
class Transport(ABC):
    @abstractmethod
    def deliver(self, cargo): ...

# --- Concrete Products ---
class Truck(Transport):
    def deliver(self, cargo):
        return f"Truck delivers {cargo} by road"

class Ship(Transport):
    def deliver(self, cargo):
        return f"Ship delivers {cargo} by sea"

# --- Creator ---
class Logistics(ABC):
    @abstractmethod
    def create_transport(self) -> Transport:       # <<<< FACTORY METHOD
        ...

    def plan_delivery(self, cargo):                # core logic: Transport interface par chalta hai
        transport = self.create_transport()        # concrete class ka naam yahan nahi
        return f"Plan: {transport.deliver(cargo)}"

# --- Concrete Creators ---
class RoadLogistics(Logistics):
    def create_transport(self):
        return Truck()

class SeaLogistics(Logistics):
    def create_transport(self):
        return Ship()

def run(logistics: Logistics):                     # client sirf Creator jaanta hai
    return logistics.plan_delivery("Laptops")

print(run(RoadLogistics()))                        # Output: Plan: Truck delivers Laptops by road
print(run(SeaLogistics()))                         # Output: Plan: Ship delivers Laptops by sea

# Naya transport (Plane): sirf 2 nayi classes. Logistics, run(), Truck, Ship koi nahi badla (OCP).
class Plane(Transport):
    def deliver(self, cargo):
        return f"Plane delivers {cargo} by air"

class AirLogistics(Logistics):
    def create_transport(self):
        return Plane()

print(run(AirLogistics()))                         # Output: Plan: Plane delivers Laptops by air

# Dhyan: Creator ka naam "Creator" hona zaruri nahi, aur wo sirf object banane tak seemit nahi.
# Uska main kaam Product ke saath business logic hota hai (plan_delivery). Factory method uska ek step hai.
# (Isiliye ye Template Method pattern se bahut milta hai: factory method = template ka ek step.)

# ------------------------------------------------------------
# 3.2 Factory method ek hook ki tarah (default implementation ke saath)
# ------------------------------------------------------------
# Factory method abstract hi ho zaruri nahi. Default implementation de sakte ho,
# subclass chahe to override kare.

class Button:
    def render(self):
        return "[ Generic Button ]"

class WindowsButton(Button):
    def render(self):
        return "[ Windows Button ]"

class WebButton(Button):
    def render(self):
        return "<button>Web Button</button>"

class Dialog:
    def create_button(self):                       # default factory method
        return Button()

    def show(self):
        button = self.create_button()
        return f"Dialog with {button.render()}"

class WindowsDialog(Dialog):
    def create_button(self):
        return WindowsButton()

class WebDialog(Dialog):
    def create_button(self):
        return WebButton()

print(Dialog().show())                             # Output: Dialog with [ Generic Button ]
print(WindowsDialog().show())                      # Output: Dialog with [ Windows Button ]
print(WebDialog().show())                          # Output: Dialog with <button>Web Button</button>

# ------------------------------------------------------------
# 3.3 Parameterized factory method
# ------------------------------------------------------------
# Ek hi factory method, argument ke hisaab se alag alag product. Subclass naye types jod sakta hai
# aur baaki ke liye parent ko call kare (super()).

class DocumentBase:
    def render(self): raise NotImplementedError

class PDFDoc(DocumentBase):
    def render(self): return "PDF document"

class WordDoc(DocumentBase):
    def render(self): return "Word document"

class ExcelDoc(DocumentBase):
    def render(self): return "Excel document"

class Application:
    def create_document(self, kind):               # parameterized factory method
        if kind == "pdf":
            return PDFDoc()
        if kind == "word":
            return WordDoc()
        raise ValueError(f"Unsupported: {kind}")

    def open_document(self, kind):
        doc = self.create_document(kind)
        return f"Opened {doc.render()}"

class OfficeApplication(Application):
    def create_document(self, kind):
        if kind == "excel":
            return ExcelDoc()                      # naya type
        return super().create_document(kind)       # baaki ke liye parent

app = OfficeApplication()
print(app.open_document("excel"))                  # Output: Opened Excel document
print(app.open_document("pdf"))                    # Output: Opened PDF document

# ------------------------------------------------------------
# 3.4 Testing: factory method override karke fake dena
# ------------------------------------------------------------
class FakeTransport(Transport):
    def __init__(self):
        self.delivered = []
    def deliver(self, cargo):
        self.delivered.append(cargo)
        return "fake delivery"

class TestLogistics(Logistics):
    def __init__(self):
        self.fake = FakeTransport()
    def create_transport(self):
        return self.fake

t = TestLogistics()
print(t.plan_delivery("Pens"))                     # Output: Plan: fake delivery
print(t.fake.delivered)                            # Output: ['Pens']
# Asli Truck/Ship ke bina plan_delivery() ka logic test ho gaya.


# ============================================================
# 4. @classmethod alternative constructors
# ============================================================

# Python me ek class ka __init__ sirf ek hi hota hai (overloading nahi).
# Par object kai tareeke se banana ho (dict se, JSON se, CSV se, alag unit se).
# Solution: @classmethod "named constructors" = factory methods ka Pythonic roop.
# Naam batata hai ki kaise ban raha hai: User.from_json(...), Temperature.from_celsius(...)

import json

class User:
    def __init__(self, name, age, email=""):
        self.name = name
        self.age = age
        self.email = email

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["age"], data.get("email", ""))

    @classmethod
    def from_json(cls, text):
        return cls.from_dict(json.loads(text))

    @classmethod
    def from_csv_row(cls, row):
        name, age, email = row.split(",")
        return cls(name, int(age), email)

    @classmethod
    def guest(cls):
        return cls("Guest", 0)

    def __repr__(self):
        return f"{type(self).__name__}(name={self.name!r}, age={self.age}, email={self.email!r})"

print(User("Amit", 25, "a@x.com"))                # Output: User(name='Amit', age=25, email='a@x.com')
print(User.from_dict({"name": "Riya", "age": 22}))
# Output: User(name='Riya', age=22, email='')
print(User.from_json('{"name": "Ravi", "age": 30, "email": "r@x.com"}'))
# Output: User(name='Ravi', age=30, email='r@x.com')
print(User.from_csv_row("Neha,28,n@x.com"))        # Output: User(name='Neha', age=28, email='n@x.com')
print(User.guest())                                # Output: User(name='Guest', age=0, email='')

# --- cls ka jaadu: subclass ke saath sahi kaam ---
class AdminUser(User):
    pass

admin = AdminUser.from_dict({"name": "Root", "age": 40})
print(type(admin).__name__)                        # Output: AdminUser   (cls = AdminUser)
# classmethod me cls = jis class pe call kiya wahi. To subclass ko free me sahi object milta hai.

# --- staticmethod se banaoge to galat (class hard-coded) ---
class UserStatic:
    def __init__(self, name):
        self.name = name

    @staticmethod
    def from_name(name):
        return UserStatic(name)                    # class ka naam hard-coded

class AdminStatic(UserStatic):
    pass

print(type(AdminStatic.from_name("x")).__name__)   # Output: UserStatic   (AdminStatic chahiye tha!)
# Isiliye alternative constructor ke liye @classmethod, staticmethod nahi.

# --- Named constructors: alag units se ---
class Temperature:
    def __init__(self, kelvin):
        self.kelvin = kelvin

    @classmethod
    def from_celsius(cls, c):
        return cls(c + 273.15)

    @classmethod
    def from_fahrenheit(cls, f):
        return cls((f - 32) * 5 / 9 + 273.15)

    def to_celsius(self):
        return round(self.kelvin - 273.15, 2)

print(Temperature.from_celsius(25).to_celsius())        # Output: 25.0
print(Temperature.from_fahrenheit(212).to_celsius())    # Output: 100.0
# Temperature(25) likhoge to samajh nahi aata 25 kis unit me hai. from_celsius(25) saaf hai.

# --- Environment se object ---
import os

class Config:
    def __init__(self, host, port, debug):
        self.host, self.port, self.debug = host, port, debug

    @classmethod
    def from_env(cls):
        return cls(
            os.environ.get("APP_HOST", "localhost"),
            int(os.environ.get("APP_PORT", "8000")),
            os.environ.get("APP_DEBUG", "0") == "1",
        )

os.environ["APP_PORT"] = "9090"
cfg = Config.from_env()
print(cfg.host, cfg.port, cfg.debug)               # Output: localhost 9090 False
del os.environ["APP_PORT"]

# Kab __init__, kab classmethod?
#   __init__     : "primary / sabse natural" tareeka (seedha values do)
#   classmethod  : baaki sab tareeke (dict, json, file, alag unit, default object)


# ============================================================
# 5. Registry / dict based factory
# ============================================================

# if-elif ki jagah dict: "naam -> class". Naya type = dict me ek entry.
# Factory function kabhi nahi badalta (OCP ke kareeb).

class JSONParser:
    def parse(self, text):
        return json.loads(text)

class CSVParser:
    def parse(self, text):
        return [line.split(",") for line in text.splitlines()]

PARSERS = {
    "json": JSONParser,
    "csv": CSVParser,
}

def get_parser(kind, **kwargs):
    try:
        cls = PARSERS[kind]
    except KeyError:
        raise ValueError(f"Unknown parser '{kind}'. Available: {sorted(PARSERS)}") from None
    return cls(**kwargs)

print(get_parser("json").parse('{"a": 1}'))        # Output: {'a': 1}
print(get_parser("csv").parse("a,b\nc,d"))         # Output: [['a', 'b'], ['c', 'd']]

try:
    get_parser("xml")
except ValueError as e:
    print(e)                                       # Output: Unknown parser 'xml'. Available: ['csv', 'json']

# Naya parser: factory function ko haath bhi nahi lagaya
class XMLParser:
    def parse(self, text):
        return f"xml-parsed:{text}"

PARSERS["xml"] = XMLParser
print(get_parser("xml").parse("<a/>"))             # Output: xml-parsed:<a/>

# --- Constructor arguments pass karna ---
class Logger:
    def __init__(self, level="INFO"):
        self.level = level

PARSERS_WITH_ARGS = {"logger": Logger}
lg = PARSERS_WITH_ARGS["logger"](level="DEBUG")
print(lg.level)                                    # Output: DEBUG

# --- Lazy loading: string path se class (import tabhi jab zarurat ho) ---
import importlib

LAZY = {
    "ordered": "collections.OrderedDict",
    "counter": "collections.Counter",
    "decimal": "decimal.Decimal",
}

def load_class(path):
    module_name, class_name = path.rsplit(".", 1)
    return getattr(importlib.import_module(module_name), class_name)

def create_lazy(kind, *args):
    return load_class(LAZY[kind])(*args)

print(create_lazy("ordered"))                      # Output: OrderedDict()
print(create_lazy("counter", "banana"))            # Output: Counter({'a': 3, 'n': 2, 'b': 1})
print(create_lazy("decimal", "1.5"))               # Output: 1.5
# Plugin systems / config se class naam padhne (settings.py me "myapp.backends.RedisCache") me yehi hota hai.


# ============================================================
# 6. Factory with decorator registration
# ============================================================

# Naya class likho aur uspar @register("naam") laga do, ho gaya. Dict me khud likhna nahi padta,
# aur class kisi bhi file me ho sakti hai (plugin jaisa).

EXPORTERS = {}

def register(name):
    def decorator(cls):
        EXPORTERS[name] = cls
        return cls                                 # class waisi ki waisi wapas
    return decorator

@register("csv")
class CSVExporter:
    def export(self, rows):
        return "\n".join(",".join(map(str, r)) for r in rows)

@register("json")
class JSONExporter:
    def export(self, rows):
        return json.dumps(rows)

def create_exporter(name):
    if name not in EXPORTERS:
        raise ValueError(f"No exporter '{name}'. Available: {sorted(EXPORTERS)}")
    return EXPORTERS[name]()

rows = [[1, "a"], [2, "b"]]
print(create_exporter("csv").export(rows))
# Output:
# 1,a
# 2,b
print(create_exporter("json").export(rows))        # Output: [[1, "a"], [2, "b"]]

# Naya format: sirf nayi class + decorator
@register("tsv")
class TSVExporter:
    def export(self, rows):
        return "\n".join("\t".join(map(str, r)) for r in rows)

print(sorted(EXPORTERS))                           # Output: ['csv', 'json', 'tsv']
print(repr(create_exporter("tsv").export(rows)))   # Output: '1\ta\n2\tb'

# --- __init_subclass__: inherit karte hi auto-register (decorator bhi nahi) ---
class Shape:
    registry = {}

    def __init_subclass__(cls, key=None, **kwargs):
        super().__init_subclass__(**kwargs)
        Shape.registry[key or cls.__name__.lower()] = cls

    @classmethod
    def create(cls, kind, *args, **kwargs):        # factory method
        if kind not in cls.registry:
            raise ValueError(f"Unknown shape: {kind}")
        return cls.registry[kind](*args, **kwargs)

class Circle(Shape):
    def __init__(self, r): self.r = r
    def area(self): return round(3.14 * self.r ** 2, 2)

class Square(Shape, key="sq"):                     # custom key
    def __init__(self, s): self.s = s
    def area(self): return self.s ** 2

print(sorted(Shape.registry))                      # Output: ['circle', 'sq']
print(Shape.create("circle", 2).area())            # Output: 12.56
print(Shape.create("sq", 3).area())                # Output: 9

# Real-world: Django ke model/field registry, pytest plugins, Flask extensions, serialization libraries.
# Dhyan: Registration tabhi hoti hai jab wo module import ho. Class kisi aisi file me ho jo kabhi
# import hi nahi hui, to registry me nahi aayegi (common bug).


# ============================================================
# 7. Pythonic: classes first-class hain (factory = class / callable)
# ============================================================

# Python me class khud ek object hai, aur class ko call karna (Dog()) object banata hai.
# Isliye class ko variable me rakh sakte ho, function me pass kar sakte ho, dict me store kar sakte ho.
# Java me Factory Method ke liye poori class hierarchy chahiye. Python me aksar ek callable kaafi hai.

class Dog:
    def speak(self): return "Woof"

class Cat:
    def speak(self): return "Meow"

# --- 7.1 Class ko argument me pass karo (factory = class) ---
def make_many(factory, n):
    return [factory() for _ in range(n)]

print(make_many(list, 2))                          # Output: [[], []]
print(make_many(dict, 1))                          # Output: [{}]
print([a.speak() for a in make_many(Dog, 2)])      # Output: ['Woof', 'Woof']

# --- 7.2 Creator ko factory inject karo (subclass ki jagah) ---
# Classic Factory Method ka "subclass banao" wala hissa, Python me callable pass karke ho jata hai.

class Zoo:
    def __init__(self, animal_factory=Dog):
        self.animal_factory = animal_factory
        self.animals = []

    def adopt(self):
        animal = self.animal_factory()             # factory method ki jagah callable
        self.animals.append(animal)
        return animal.speak()

print(Zoo().adopt())                               # Output: Woof   (default Dog)
print(Zoo(Cat).adopt())                            # Output: Meow
print(Zoo(lambda: Cat()).adopt())                  # Output: Meow   (lambda bhi factory)

# Logistics ko bhi isi tarah chhota bana sakte hain (subclass ki zarurat nahi):
class SimpleLogistics:
    def __init__(self, transport_factory):
        self.transport_factory = transport_factory

    def plan_delivery(self, cargo):
        return f"Plan: {self.transport_factory().deliver(cargo)}"

print(SimpleLogistics(Truck).plan_delivery("TVs"))   # Output: Plan: Truck delivers TVs by road
print(SimpleLogistics(Ship).plan_delivery("TVs"))    # Output: Plan: Ship delivers TVs by sea
# Subclass wala (classic) tab behtar jab Creator ka logic bada aur kai steps ke saath factory method ho.

# --- 7.3 type(obj)() : same type ka naya object ---
def empty_like(obj):
    return type(obj)()

print(empty_like([1, 2, 3]), empty_like({"a": 1}), empty_like("abc") == "")
# Output: [] {} True

# --- 7.4 functools.partial : pehle se bhara factory ---
from functools import partial

class Account:
    def __init__(self, name, role="user", active=True):
        self.name, self.role, self.active = name, role, active
    def __repr__(self):
        return f"Account({self.name}, {self.role}, active={self.active})"

make_admin = partial(Account, role="admin")
make_inactive = partial(Account, active=False)
print(make_admin("Root"))                          # Output: Account(Root, admin, active=True)
print(make_inactive("Old"))                        # Output: Account(Old, user, active=False)

# --- 7.5 Closure factory: function banane wala function ---
def make_multiplier(n):
    def multiply(x):
        return x * n
    return multiply

double = make_multiplier(2)
triple = make_multiplier(3)
print(double(5), triple(5))                        # Output: 10 15

# --- 7.6 Class banane wala factory (class factory): type() ya namedtuple ---
from collections import namedtuple

Point = namedtuple("Point", "x y")                 # namedtuple khud ek CLASS FACTORY hai
print(Point(1, 2))                                 # Output: Point(x=1, y=2)

def make_model(name, fields):
    def __init__(self, **kwargs):
        for f in fields:
            setattr(self, f, kwargs.get(f))
    return type(name, (object,), {"__init__": __init__, "fields": fields})

Product = make_model("Product", ["name", "price"])
p = Product(name="Pen", price=10)
print(type(p).__name__, p.name, p.price)           # Output: Product Pen 10

# --- 7.7 dataclass default_factory (Factory idea ka chhota roop) ---
from dataclasses import dataclass, field

@dataclass
class Team:
    name: str
    members: list = field(default_factory=list)    # har object ke liye naya list banane ka factory

t1, t2 = Team("A"), Team("B")
t1.members.append("Ravi")
print(t1.members, t2.members)                      # Output: ['Ravi'] []

# --- 7.8 defaultdict(factory) ---
from collections import defaultdict

groups = defaultdict(list)                         # list = factory (missing key pe list() bana do)
groups["fruits"].append("apple")
groups["fruits"].append("mango")
print(dict(groups))                                # Output: {'fruits': ['apple', 'mango']}

# Pythonic summary:
#   Java: Creator abstract class + ConcreteCreator subclasses + Product interface
#   Python: kai baar bas ek function / class / dict / partial kaafi hai
#   Classic Factory Method tab use karo jab Creator ka kaafi business logic ho aur factory method uska ek step ho.


# ============================================================
# 8. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 8.1 datetime.fromtimestamp / fromisoformat (alternative constructors)
# ------------------------------------------------------------
from datetime import date, datetime, timezone

print(datetime.fromtimestamp(0, tz=timezone.utc))          # Output: 1970-01-01 00:00:00+00:00
print(date.fromisoformat("2026-01-15"))                    # Output: 2026-01-15
print(datetime.fromisoformat("2026-01-15T10:30:00"))       # Output: 2026-01-15 10:30:00
print(date.fromordinal(1))                                 # Output: 0001-01-01
# datetime(...) seedha bhi bana sakte ho, par timestamp/ISO string se banane ke alag named constructors hain.

# cls ka jaadu (subclass ko sahi type milta hai):
class MyDate(date):
    pass

print(type(MyDate.fromisoformat("2026-01-15")).__name__)   # Output: MyDate

# ------------------------------------------------------------
# 8.2 dict.fromkeys
# ------------------------------------------------------------
print(dict.fromkeys(["a", "b", "c"], 0))                   # Output: {'a': 0, 'b': 0, 'c': 0}
print(dict.fromkeys("xyz"))                                # Output: {'x': None, 'y': None, 'z': None}

class MyDict(dict):
    pass

print(type(MyDict.fromkeys("ab")).__name__)                # Output: MyDict   (cls se bana)

# Dhyan: dict.fromkeys(keys, []) me sab keys ek hi list share karti hain (mutable shared bug).
shared = dict.fromkeys(["a", "b"], [])
shared["a"].append(1)
print(shared)                                              # Output: {'a': [1], 'b': [1]}

# ------------------------------------------------------------
# 8.3 Aur built-in named constructors
# ------------------------------------------------------------
print(int.from_bytes(b"\x01\x00", "big"))                  # Output: 256
print(bytes.fromhex("48656c6c6f"))                         # Output: b'Hello'
print(float.fromhex("0x1.8p1"))                            # Output: 3.0

from decimal import Decimal
from fractions import Fraction
print(Decimal.from_float(0.5))                             # Output: 0.5
print(Fraction.from_float(0.75))                           # Output: 3/4

# ------------------------------------------------------------
# 8.4 open() aur re.compile() : factory functions (alag input = alag class ka object)
# ------------------------------------------------------------
import re
import tempfile

with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "demo.bin")
    with open(path, "wb") as f:
        f.write(b"abc")
    print(type(open(path, "r")).__name__)                  # Output: TextIOWrapper
    print(type(open(path, "rb")).__name__)                 # Output: BufferedReader
    print(type(open(path, "rb", buffering=0)).__name__)    # Output: FileIO
# open() ek factory function hai: mode ke hisaab se alag alag class ka object deta hai.
# Hum TextIOWrapper/BufferedReader ke naam jaante bhi nahi, sirf interface (read/write) use karte hain.

pattern = re.compile(r"\d+")
print(type(pattern).__name__)                              # Output: Pattern
print(pattern.findall("a1b22c333"))                        # Output: ['1', '22', '333']

# ------------------------------------------------------------
# 8.5 logging.getLogger : naam se object (factory + registry)
# ------------------------------------------------------------
import logging
print(logging.getLogger("app") is logging.getLogger("app"))   # Output: True

# ------------------------------------------------------------
# 8.6 Django managers (Model.objects.create / create_user)
# ------------------------------------------------------------
# Django me `Product.objects.create(name="Pen")` aur `User.objects.create_user(...)` asal me
# Manager ke factory methods hain. Object banane + save karne ka tareeka ek jagah.
# Django install kiye bina uska chhota version:

class Manager:
    def __init__(self, model):
        self.model = model
        self._store = []

    def create(self, **kwargs):                    # factory method
        obj = self.model(**kwargs)
        self._store.append(obj)
        return obj

    def count(self):
        return len(self._store)

class Model:
    objects = None

    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.objects = Manager(cls)                 # har model ko apna manager mil jata hai

class ProductModel(Model):
    pass

item = ProductModel.objects.create(name="Pen", price=10)
print(item.name, item.price, ProductModel.objects.count())   # Output: Pen 10 1

# Custom manager: domain-specific factory methods (create_user, create_superuser)
class UserManager(Manager):
    def create_user(self, name, password):
        return self.create(name=name, password="hashed:" + password, is_admin=False)

    def create_superuser(self, name, password):
        return self.create(name=name, password="hashed:" + password, is_admin=True)

class UserModel(Model):
    pass

UserModel.objects = UserManager(UserModel)

u = UserModel.objects.create_user("amit", "secret")
root = UserModel.objects.create_superuser("root", "toor")
print(u.is_admin, root.is_admin, root.password)            # Output: False True hashed:toor
print(UserModel.objects.count())                           # Output: 2
# Fayda: password hashing, default flags jaise rules ek jagah. Client ko model ka andar ka pata nahi.

# ------------------------------------------------------------
# 8.7 Aur jagah jahan Factory Method dikhta hai
# ------------------------------------------------------------
#   - Python: str.maketrans, pathlib.Path.home()/cwd(), collections.Counter.fromkeys, array.array.fromlist
#   - sqlite3.connect() / socket.create_connection() : naya connection object banate hain
#   - Django: Model.objects.create(), forms ke field classes, serializers
#   - SQLAlchemy: create_engine(), sessionmaker() (factory of sessions)
#   - Frameworks: UI toolkits (Button banane ka platform-specific tareeka), document apps (new file)
#   - Games: enemy/spawner factory (har level ka alag spawner)
#   - Parsers/Exporters: file type ke hisaab se sahi parser/exporter


# ============================================================
# 9. Factory Method vs Simple Factory vs Abstract Factory vs Builder
# ============================================================

# | Cheez             | Kya karta hai                           | Kaise                         | Python me                  |
# |-------------------|-----------------------------------------|-------------------------------|----------------------------|
# | Simple Factory    | input se sahi object bana ke deta hai   | ek function/static method     | function / dict            |
# | Factory Method    | subclass decide karta hai kaunsa object | inheritance (Creator subclass)| classmethod / callable     |
# | Abstract Factory  | RELATED objects ka poora family banata  | kai factory methods ek class me| (agli file/pattern)       |
# | Builder           | ek complex object STEP BY STEP banata   | chain of methods              | kwargs / dataclass         |
# | Singleton         | sirf ek hi object                       | class control                 | module-level (file 25)     |
#
# Simple Factory vs Factory Method (sabse zyada puchha jaane wala farak):
#   Simple Factory : ek jagah if-elif, SABKUCH ek function me. Naya type = function badlo.
#   Factory Method : har type ka apna Creator subclass. Naya type = nayi subclass (purana code safe).
#   Simple Factory "ek decision point" hai, Factory Method "decision subclass ko delegate" hai.
#
# Factory Method vs Abstract Factory:
#   Factory Method : EK product banata hai, inheritance se.
#   Abstract Factory: product FAMILY banata hai (jaise Button + Checkbox + Menu, ek hi style me),
#                     aur aksar andar kai Factory Methods hote hain. (Agla pattern.)
#
# Factory Method vs Template Method:
#   Factory Method asal me Template Method ka ek special case hai jahan template ka ek step
#   "object banana" hota hai.


# ============================================================
# 10. UML diagram
# ============================================================

#        +--------------------+                  +-------------------+
#        |   <<abstract>>     |   creates        |  <<interface>>    |
#        |      Creator       |- - - - - - - - ->|      Product      |
#        +--------------------+                  +-------------------+
#        | + factoryMethod()  |                  | + operation()     |
#        | + someOperation()  |                  +-------------------+
#        +--------------------+                            ^
#                 ^                                        |
#                 |                                +-------+--------+
#      +----------+-----------+                    |                |
#      |                      |             +--------------+ +--------------+
# +-----------------+  +-----------------+  |ConcreteProdA | |ConcreteProdB |
# |ConcreteCreatorA |  |ConcreteCreatorB |  +--------------+ +--------------+
# +-----------------+  +-----------------+
# | + factoryMethod |  | + factoryMethod |
# |   -> ProdA()    |  |   -> ProdB()    |
# +-----------------+  +-----------------+
#
# Mermaid:
mermaid_factory_method = """
classDiagram
    class Creator {
        <<abstract>>
        +factoryMethod() Product
        +someOperation()
    }
    class Product {
        <<interface>>
        +operation()
    }
    class ConcreteCreatorA {
        +factoryMethod() ProductA
    }
    class ConcreteCreatorB {
        +factoryMethod() ProductB
    }
    class ConcreteProductA
    class ConcreteProductB
    Creator <|-- ConcreteCreatorA
    Creator <|-- ConcreteCreatorB
    Product <|.. ConcreteProductA
    Product <|.. ConcreteProductB
    Creator ..> Product : uses
    ConcreteCreatorA ..> ConcreteProductA : creates
    ConcreteCreatorB ..> ConcreteProductB : creates
"""
print(mermaid_factory_method.strip().splitlines()[0])      # Output: classDiagram

# Flow:  Client -> creator.someOperation()
#          someOperation() -> self.factoryMethod()  (subclass jo Product banata hai)
#          phir Product ka operation() use karta hai (concrete class ka naam pata nahi)


# ============================================================
# 11. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Loose coupling: Creator concrete product se nahi, interface se juda hai (DIP)
#   2. Single Responsibility: object banane ka code ek jagah
#   3. Open/Closed: naya product = nayi subclass / registry entry, purana code safe
#   4. Testing aasan: factory method override karke fake product do
#   5. Duplicate "if-elif" object creation se chhutkara (DRY)
#
# --- Nuksan ---
#   1. Class explosion: har product ke liye naya Creator subclass (Java-style me bahut classes)
#   2. Chhote kaam ke liye zyada complexity (over-engineering)
#   3. Indirection badhta hai (code padhne me "ye object kahan ban raha?" dhundna padta hai)
#   4. Registry/plugin tareeke me: import order aur "kahin register hi nahi hua" jaise bugs
#
# --- Kab USE karein ---
#   [ok] Pehle se pata nahi kaunsa exact class banega (runtime/config/input par depend)
#   [ok] Library/framework likh rahe ho aur user ko extend karne ka tareeka dena hai
#   [ok] Naye types baar baar aate hain (payment method, exporter, parser, notification channel)
#   [ok] Object banane ka logic complex ya duplicate ho raha hai
#   [ok] Testing me object creation ko fake karna hai
#   [ok] Alag alag object kai tareeko se banana hai (from_json, from_dict) -> classmethod
#
# --- Kab NAHI karein ---
#   [x] Sirf ek hi class hai aur aage naye aane ki sambhavna nahi (seedha Class() likho, YAGNI)
#   [x] Simple function/dict kaafi hai (Python me aksar yehi)
#   [x] Object banana trivial hai (Point(1, 2))
#   [x] Product ki poori family chahiye -> Abstract Factory (agla pattern)
#   [x] Object bahut saare steps me banta hai -> Builder
#
# --- Python me kya chunein? (chhote se bade tak) ---
#   1. Seedha Class()                              -> sabse simple
#   2. @classmethod named constructors             -> ek class ke kai tareeke
#   3. Simple Factory function / dict registry     -> type input se aata hai
#   4. Registry + decorator / __init_subclass__    -> plugins, naye types baar baar
#   5. Classic Creator/ConcreteCreator             -> Creator ka bada logic + factory method uska step


# ============================================================
# 12. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Simple Factory ko Factory Method samajhna (dono alag hain)
#   2. @classmethod ki jagah @staticmethod se alternative constructor likhna (subclass ka type kho jata hai)
#   3. Factory me bahut zyada if-elif jo badhta hi jaye (registry/dict use karo)
#   4. Factory function ka return type alag alag interface ka dena (sab products ka common interface hona chahiye)
#   5. Factory ke andar business logic daalna (factory sirf object banaye, kaam na kare)
#   6. Registry me class daalna par module import hi na hona (register hi nahi hua)
#   7. Har chhote object ke liye factory bana dena (over-engineering)
#   8. Unknown key par chupchap None return karna (fail fast, ValueError do)
#   9. Mutable default ke saath fromkeys / factory use karna (shared list bug)
#
# Interview Q&A:
#   Q1. Factory Method kya hai?
#       A: Object banane ka interface define karna, par kaunsi class instantiate hogi ye subclass decide kare.
#
#   Q2. Simple Factory aur Factory Method me farak?
#       A: Simple Factory ek function me if-elif se object deta hai (pattern nahi, idiom). Factory Method me
#          Creator ke subclasses factory method override karke decide karte hain (inheritance, OCP).
#
#   Q3. Factory Method aur Abstract Factory me farak?
#       A: Factory Method ek product banata hai (inheritance). Abstract Factory related products ki family
#          banata hai (aksar kai factory methods ke saath).
#
#   Q4. Python me Factory Method ka Pythonic roop?
#       A: @classmethod alternative constructors, dict/registry, decorator registration, class/callable
#          ko argument me pass karna (classes first-class hain).
#
#   Q5. @classmethod aur @staticmethod me alternative constructor ke liye kaunsa?
#       A: @classmethod, kyunki cls milta hai, to subclass par call karne par subclass ka object banta hai.
#
#   Q6. Factory Method kaun se SOLID principles follow karta hai?
#       A: OCP (naya product bina purana code badle), DIP (abstraction par depend), SRP (creation alag).
#
#   Q7. Factory Method ke nuksan?
#       A: Class explosion, extra indirection, chhote kaam ke liye over-engineering.
#
#   Q8. Standard library me Factory Method ke example?
#       A: datetime.fromtimestamp, dict.fromkeys, int.from_bytes, open(), re.compile(), logging.getLogger.
#
#   Q9. Factory me naya type kaise add karein bina function badle?
#       A: Registry dict / decorator registration / __init_subclass__.
#
#   Q10. Kya Python me hamesha poori Creator hierarchy zaruri hai?
#       A: Nahi. Callable/factory function inject karna aksar kaafi hai. Classic tab jab Creator ka
#          core logic bada ho aur factory method uska ek step ho.
#
#   Q11. Factory Method aur Template Method ka rishta?
#       A: Factory Method Template Method ka special case hai, jisme ek step "object banana" hai.
#
#   Q12. Dependency Injection aur Factory me farak?
#       A: DI me object bahar se milta hai (taiyar). Factory me object banane ka kaam factory karta hai.
#          Dono saath use hote hain (factory ko inject karna).


# ============================================================
# Quick Comparison
# ============================================================

# Direct Class()         -> simple, par concrete class se bandha
# Simple Factory         -> ek function me if-elif/dict, creation ek jagah
# Factory Method         -> subclass decide kare kaunsa object
# classmethod constructor-> ek class ke kai named tareeke (cls ke saath inheritance-friendly)
# Registry factory       -> dict/decorator, naya type = ek entry
# Abstract Factory       -> related objects ki family
# Builder                -> complex object step by step


# ============================================================
# Quick Revision
# ============================================================

# Factory Method
#     -> object banane ka interface; kaunsi class ban'ni hai, subclass tay kare
#
# Participants
#     -> Product, ConcreteProduct, Creator (factory method + logic), ConcreteCreator
#
# Simple Factory
#     -> function/static method me if-elif (idiom, GoF pattern nahi)
#
# Alternative constructors
#     -> @classmethod (from_json, from_dict, from_celsius), cls ki wajah se subclass-friendly
#
# Registry / Decorator
#     -> dict {naam: class}, @register("naam"), __init_subclass__; naya type = ek entry
#
# Pythonic
#     -> class/callable ko pass karo (Zoo(Cat)), partial, dict, namedtuple (class factory)
#
# Real-world
#     -> datetime.fromtimestamp, dict.fromkeys, int.from_bytes, open(), Django Manager.create
#
# Principles
#     -> OCP, DIP, SRP


# ============================================================
# Easy Memory Trick
# ============================================================

# Factory Method   -> "BANANE KA FAISLA, BACHCHE KA"
# Simple Factory   -> "EK DUKAAN, SAB MAAL"
# Classic          -> "HAR SHOP KA APNA PIZZA"
# classmethod      -> "CLS = JIS CLASS PE BULAYA"
# staticmethod ctor-> "CLASS HARD-CODED, GALAT"
# Registry         -> "NAAM SE CLASS, DICT ME"
# Decorator        -> "LIKHO AUR LAGAO @register"
# Pythonic         -> "CLASS BHI OBJECT HAI, PASS KARO"
# Class factory    -> "CLASS BANANE WALA FACTORY (namedtuple)"
