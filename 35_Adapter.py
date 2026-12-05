# Structural Pattern: Adapter

# Intent (maqsad):
#   Convert the interface of a class into another interface that clients EXPECT.
#   Adapter lets classes work together that couldn't otherwise because of INCOMPATIBLE interfaces.
#   Matlab: Do cheezein jinke "plug" ka shape alag hai, unke beech ek converter laga do.
#   Client ko jo interface chahiye wahi milta hai, andar purani/thirdparty class apna kaam karti hai.
#
# Real life: Travel plug adapter. India ka 3-pin charger US ke 2-pin socket me nahi lagta.
# Adapter beech me lagao: charger ko pata nahi, socket ko pata nahi, par bijli aa jati hai.
# Ya: card reader (SD card ko USB jaisa dikhana).
#
# Adapter = interface BADALTA hai (naya interface deta hai, kaam wahi).
# Decorator = interface SAME, behaviour badhata hai. Proxy = interface SAME, access control.
# Facade = interface SIMPLE banata hai (kai classes ke upar).

'''
  1. Intent aur Problem (incompatible interface, har jagah conversion)
  2. Structure (Target, Adaptee, Adapter, Client)
  3. Object Adapter (composition)
     3.1 Payment gateway example
     3.2 Ek hi client, kai adapters
     3.3 Adapter me error/data translation
  4. Class Adapter (multiple inheritance)
  5. Function-based adapter
     5.1 functools.cmp_to_key / partial / lambda
     5.2 Decorator se arguments adapt karna
  6. Python: __getattr__ delegation
     6.1 Poora delegate (sirf kuch methods badlo)
     6.2 Naming convention adapter (camelCase <-> snake_case)
  7. Real-world examples
     7.1 3rd-party API wrapper (weather)
     7.2 io.TextIOWrapper (asli, bytes -> text)
     7.3 DB driver (sqlite3 adapters / converters)
     7.4 Payment SDKs, legacy code integration
     7.5 Aur jagah
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: hamara code ek interface expect karta hai, vendor ka SDK alag ---
# Hamare checkout ko PaymentProcessor chahiye: pay(user_id, amount_rupees) -> txn id string.
# Vendor SDK (FastPay): make_charge(customer, amount_paise, currency) -> dict. Naam alag, unit alag, return alag.

class FastPaySDK:                                  # 3rd-party, hum badal nahi sakte
    def make_charge(self, customer, amount_paise, currency="INR"):
        return {"status": "OK", "txn": f"FP-{customer}-{amount_paise}", "currency": currency}

def checkout_bad(user_id, amount_rupees):
    sdk = FastPaySDK()
    # Har jagah conversion likhna padega (rupees -> paise, dict -> txn id):
    result = sdk.make_charge(user_id, int(round(amount_rupees * 100)))
    if result["status"] != "OK":
        raise RuntimeError("payment failed")
    return result["txn"]

print(checkout_bad("u1", 499.5))                   # Output: FP-u1-49950

# NUKSAN:
# 1. Conversion logic (rupees -> paise, dict parse) har us jagah copy-paste jahan payment hota hai
# 2. Client SDK ke naam/units se bandha: vendor badla (Razorpay) to har jagah code badlo
# 3. Testing mushkil: asli SDK ke bina checkout test nahi
# 4. Dusre vendor ka interface bilkul alag (transfer(acct, "499.50")) to if-elif ka jungle
#
# Chahiye: ek apna standard interface (PaymentProcessor), aur har vendor ke liye ek chhota converter.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Target    : jo interface CLIENT expect karta hai (PaymentProcessor.pay)
#   Adaptee   : maujooda class jiska interface alag hai (FastPaySDK)
#   Adapter   : Target implement karta hai, andar Adaptee ko call karke translate karta hai
#   Client    : sirf Target ko jaanta hai
#
# Do roop:
#   Object Adapter : Adaptee ko HOLD karta hai (composition)            <- zyada flexible, Python me aam
#   Class Adapter  : Target aur Adaptee dono se INHERIT (multiple inheritance)
#
# Flow:  Client -> adapter.pay(...) -> (translate) -> adaptee.make_charge(...) -> (translate back) -> Client


# ============================================================
# 3. Object Adapter (composition)
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Payment gateway example
# ------------------------------------------------------------

class PaymentProcessor(ABC):                       # Target
    @abstractmethod
    def pay(self, user_id: str, amount_rupees: float) -> str: ...

class FastPayAdapter(PaymentProcessor):            # Adapter
    def __init__(self, sdk: FastPaySDK):
        self._sdk = sdk                            # Adaptee ko hold (composition)

    def pay(self, user_id, amount_rupees):
        paise = int(round(amount_rupees * 100))                  # unit translate
        result = self._sdk.make_charge(user_id, paise)           # alag naam wala call
        if result["status"] != "OK":                             # return translate
            raise RuntimeError("FastPay failed")
        return result["txn"]

def checkout(processor: PaymentProcessor, user_id, amount):     # Client: sirf Target jaanta hai
    return f"paid -> {processor.pay(user_id, amount)}"

print(checkout(FastPayAdapter(FastPaySDK()), "u1", 499.5))      # Output: paid -> FP-u1-49950

# ------------------------------------------------------------
# 3.2 Ek hi client, kai adapters
# ------------------------------------------------------------
class OldBankAPI:                                  # doosra vendor, bilkul alag interface
    def transfer(self, acct, rupees_str):
        return f"BANK-OK:{acct}:{rupees_str}"

class OldBankAdapter(PaymentProcessor):
    def __init__(self, api: OldBankAPI):
        self._api = api

    def pay(self, user_id, amount_rupees):
        reply = self._api.transfer(user_id, f"{amount_rupees:.2f}")      # float -> "499.50"
        status, _, ref = reply.partition(":")
        if status != "BANK-OK":
            raise RuntimeError("bank failed")
        return ref                                 # "u1:499.50"

class FakeProcessor(PaymentProcessor):             # test ke liye: ye bhi ek "adapter" ki tarah plug hota hai
    def pay(self, user_id, amount_rupees):
        return f"FAKE-{user_id}-{amount_rupees}"

for proc in (FastPayAdapter(FastPaySDK()), OldBankAdapter(OldBankAPI()), FakeProcessor()):
    print(checkout(proc, "u1", 499.5))
# Output:
# paid -> FP-u1-49950
# paid -> u1:499.50
# paid -> FAKE-u1-499.5

# checkout() ki ek line nahi badli, teen alag vendors plug ho gaye. Naya vendor = naya adapter (OCP).

# ------------------------------------------------------------
# 3.3 Adapter me error/data translation
# ------------------------------------------------------------
# Adapter sirf naam nahi, errors/data format bhi translate karta hai: vendor ke exceptions ko
# apne exceptions me badlo, taaki client vendor ke bare me jaane hi nahi.

class PaymentError(Exception):                     # hamara apna error
    pass

class FlakySDK:
    def make_charge(self, customer, amount_paise, currency="INR"):
        raise ConnectionError("vendor server down")

class SafeFastPayAdapter(PaymentProcessor):
    def __init__(self, sdk):
        self._sdk = sdk

    def pay(self, user_id, amount_rupees):
        try:
            result = self._sdk.make_charge(user_id, int(round(amount_rupees * 100)))
        except ConnectionError as e:
            raise PaymentError(f"payment service unavailable: {e}") from e
        return result["txn"]

try:
    checkout(SafeFastPayAdapter(FlakySDK()), "u1", 10)
except PaymentError as e:
    print(e)                                       # Output: payment service unavailable: vendor server down
# Client sirf PaymentError jaanta hai, vendor ka ConnectionError nahi (leaky abstraction se bachav).


# ============================================================
# 4. Class Adapter (multiple inheritance)
# ============================================================

# Adapter, Target AUR Adaptee dono se inherit karta hai. Adaptee ke methods seedha self se mil jate hain.
# Python me multiple inheritance hai, to ye possible hai (Java me nahi, wahan interface + extends).

class Logger(ABC):                                 # Target
    @abstractmethod
    def log(self, level: str, message: str) -> str: ...

class LegacyLogger:                                # Adaptee: level number leta hai
    LEVELS = {"debug": 10, "info": 20, "error": 40}

    def write_log(self, message, level_no):
        return f"[{level_no}] {message}"

class LegacyLoggerAdapter(Logger, LegacyLogger):   # Class Adapter
    def log(self, level, message):
        return self.write_log(message, self.LEVELS[level])   # Adaptee ka method seedha self se

lg = LegacyLoggerAdapter()
print(lg.log("info", "started"))                   # Output: [20] started
print(lg.log("error", "boom"))                     # Output: [40] boom
print(isinstance(lg, Logger), isinstance(lg, LegacyLogger))      # Output: True True

# Object Adapter vs Class Adapter:
#   Object Adapter: composition, Adaptee ki KAI subclasses ke saath chalta hai, runtime pe Adaptee badal sakte ho,
#                   Adaptee ke saare methods expose nahi hote (zyada safe). -> aam taur par yehi chuno
#   Class Adapter : ek concrete Adaptee se bandha, par Adaptee ke methods ko override kar sakta hai,
#                   ek hi object (chhota). Multiple inheritance ki MRO complexity aur Adaptee ke saare
#                   public methods client ko dikhte hain.

# Class Adapter me Adaptee ka behaviour override bhi:
class LoudLegacyAdapter(Logger, LegacyLogger):
    def write_log(self, message, level_no):        # adaptee ka method badla
        return super().write_log(message.upper(), level_no)
    def log(self, level, message):
        return self.write_log(message, self.LEVELS[level])

print(LoudLegacyAdapter().log("info", "started"))  # Output: [20] STARTED


# ============================================================
# 5. Function-based adapter
# ============================================================

# Python me functions first-class hain: chhote mismatch ke liye class ki zarurat nahi, function/lambda kaafi.

# ------------------------------------------------------------
# 5.1 functools.cmp_to_key / partial / lambda
# ------------------------------------------------------------
# sorted() ko key function chahiye (ek argument). Purana cmp(a, b) function (do argument) alag interface.
# functools.cmp_to_key = standard library ka asli adapter.
from functools import cmp_to_key, partial

def old_compare(a, b):                             # purane style ka comparator
    return len(a) - len(b)

words = ["banana", "fig", "apple", "kiwi"]
print(sorted(words, key=cmp_to_key(old_compare)))  # Output: ['fig', 'kiwi', 'apple', 'banana']

# Event handler adapt karna: system handler(event_dict) bulata hai, hamara function (user, action) leta hai
def record_action(user, action):
    return f"{user} did {action}"

def adapt_handler(fn):                             # (user, action) -> handler(event)
    return lambda event: fn(event["user"], event["action"])

handler = adapt_handler(record_action)
print(handler({"user": "amit", "action": "login"}))      # Output: amit did login

# partial: arguments pehle se bharke interface chhota karna
def send(channel, level, text):
    return f"{channel}/{level}: {text}"

alert = partial(send, "ops", "CRITICAL")           # ab sirf text chahiye
print(alert("disk full"))                          # Output: ops/CRITICAL: disk full

# ------------------------------------------------------------
# 5.2 Decorator se arguments adapt karna
# ------------------------------------------------------------
# Purane function ko naye naam/units ke saath expose karna (decorator style adapter)
def km_to_miles_adapter(fn):
    def wrapper(miles):
        return fn(miles * 1.609344)                # miles -> km, phir purana km function
    return wrapper

@km_to_miles_adapter
def fuel_needed(km):                               # purana function km leta hai
    return round(km / 15, 2)

print(fuel_needed(100))                            # Output: 10.73       (100 miles ke liye)


# ============================================================
# 6. Python: __getattr__ delegation
# ============================================================

# ------------------------------------------------------------
# 6.1 Poora delegate (sirf kuch methods badlo)
# ------------------------------------------------------------
# __getattr__ tab chalta jab attribute adapter me na mile. Wahan Adaptee ko forward kar do.
# Adaptee ke 50 methods me se 2 hi badalne hain to baaki 48 ke liye boilerplate nahi.

class Camera:                                      # Adaptee
    def take_photo(self): return "photo"
    def zoom(self, x): return f"zoom x{x}"
    def flash(self, on): return f"flash {'on' if on else 'off'}"

class PhoneCameraAdapter:
    def __init__(self, camera):
        self._camera = camera

    def snap(self):                                # naya naam (Target interface)
        return self._camera.take_photo()

    def __getattr__(self, name):                   # baaki sab adaptee ko forward
        return getattr(self._camera, name)

ph = PhoneCameraAdapter(Camera())
print(ph.snap())                                   # Output: photo        (adapt hua)
print(ph.zoom(3))                                  # Output: zoom x3      (forward hua)
print(ph.flash(True))                              # Output: flash on     (forward hua)
try:
    ph.nothing()
except AttributeError:
    print("jo adaptee me bhi nahi wo error")       # Output: jo adaptee me bhi nahi wo error

# Dhyan: __getattr__ se isinstance/type-check/mypy kuch nahi jaanta; special methods (len(), iter())
# __getattr__ se forward NAHI hote (wo class par dekhe jate hain). Unke liye explicitly define karo.
class ListAdapter:
    def __init__(self, items): self._items = items
    def __getattr__(self, name): return getattr(self._items, name)

la = ListAdapter([1, 2, 3])
print(la.count(2))                                 # Output: 1     (normal method forward)
try:
    len(la)                                        # __len__ forward nahi hota
except TypeError:
    print("len() kaam nahi karta, __len__ define karo")   # Output: len() kaam nahi karta, __len__ define karo

# ------------------------------------------------------------
# 6.2 Naming convention adapter (camelCase <-> snake_case)
# ------------------------------------------------------------
import re

class JavaStyleAPI:                                # Adaptee: camelCase methods
    def getUserName(self, uid): return f"user-{uid}"
    def setUserAge(self, uid, age): return f"age of {uid} = {age}"

def to_camel(snake):
    first, *rest = snake.split("_")
    return first + "".join(w.capitalize() for w in rest)

class SnakeCaseAdapter:
    def __init__(self, adaptee):
        self._adaptee = adaptee

    def __getattr__(self, name):                   # get_user_name -> getUserName
        return getattr(self._adaptee, to_camel(name))

api = SnakeCaseAdapter(JavaStyleAPI())
print(api.get_user_name(7))                        # Output: user-7
print(api.set_user_age(7, 30))                     # Output: age of 7 = 30
print(to_camel("get_user_name"))                   # Output: getUserName


# ============================================================
# 7. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 7.1 3rd-party API wrapper (weather)
# ------------------------------------------------------------
from dataclasses import dataclass

@dataclass
class Weather:                                     # hamara standard format
    celsius: float
    condition: str

class WeatherSource(ABC):                          # Target
    @abstractmethod
    def current(self, city: str) -> Weather: ...

class ProviderA:                                   # Adaptee: Fahrenheit + CAPS
    def fetch(self, q):
        return {"tempF": 77.0, "cond": "SUNNY", "city": q}

class ProviderB:                                   # Adaptee: Kelvin + nested JSON
    def get_weather(self, city):
        return {"main": {"kelvin": 300.15}, "weather": [{"text": "cloudy"}]}

class ProviderAAdapter(WeatherSource):
    def __init__(self, p): self.p = p
    def current(self, city):
        d = self.p.fetch(city)
        return Weather(round((d["tempF"] - 32) * 5 / 9, 1), d["cond"].lower())

class ProviderBAdapter(WeatherSource):
    def __init__(self, p): self.p = p
    def current(self, city):
        d = self.p.get_weather(city)
        return Weather(round(d["main"]["kelvin"] - 273.15, 1), d["weather"][0]["text"])

def show(source: WeatherSource, city):
    w = source.current(city)
    return f"{city}: {w.celsius}C, {w.condition}"

print(show(ProviderAAdapter(ProviderA()), "Delhi"))   # Output: Delhi: 25.0C, sunny
print(show(ProviderBAdapter(ProviderB()), "Delhi"))   # Output: Delhi: 27.0C, cloudy
# App ek format (Weather) jaanta hai. Provider badalna = adapter badalna.

# ------------------------------------------------------------
# 7.2 io.TextIOWrapper (ASLI: bytes stream -> text stream)
# ------------------------------------------------------------
# Binary stream (bytes) ko text stream (str, encoding ke saath) ke interface me adapt karta hai.
import io

raw = io.BytesIO("namaste\nduniya\nहिंदी\n".encode("utf-8"))   # bytes (Adaptee)
text = io.TextIOWrapper(raw, encoding="utf-8")                # Adapter: text interface
print(list(text))                                              # Output: ['namaste\n', 'duniya\n', 'हिंदी\n']
print(text.encoding)                                           # Output: utf-8

# Ulta bhi: text ko bytes stream ki tarah likhna
buf = io.BytesIO()
w = io.TextIOWrapper(buf, encoding="utf-8", write_through=True)
w.write("hello हिंदी")
print(buf.getvalue())                                          # Output: b'hello \xe0\xa4\xb9\xe0\xa4\xbf\xe0\xa4\x82\xe0\xa4\xa6\xe0\xa5\x80'
# Aur: codecs.getreader/getwriter, io.BufferedReader, zipfile.ZipExtFile ... stream adapters ka poora jungle.

# ------------------------------------------------------------
# 7.3 DB driver (sqlite3 adapters / converters)
# ------------------------------------------------------------
# DB sirf int/str/float/bytes samajhta hai. Python object ko DB type me "adapt" karne ke hooks hain.
import sqlite3

class Point:
    def __init__(self, x, y): self.x, self.y = x, y

sqlite3.register_adapter(Point, lambda p: f"{p.x};{p.y}")                          # Python -> DB
sqlite3.register_converter("POINT", lambda b: Point(*map(int, b.decode().split(";"))))   # DB -> Python

conn = sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_DECLTYPES)
conn.execute("CREATE TABLE places (name TEXT, loc POINT)")
conn.execute("INSERT INTO places VALUES (?, ?)", ("home", Point(3, 4)))      # Point seedha de diya
row = conn.execute("SELECT loc FROM places").fetchone()[0]
print(type(row).__name__, row.x, row.y)                                      # Output: Point 3 4
print(conn.execute("SELECT typeof(loc) FROM places").fetchone()[0])          # Output: text

# DB-API (PEP 249) khud ek Adapter-style standard hai: sqlite3, psycopg2, mysql-connector ke interface
# (connect, cursor, execute, fetchall) same; neeche driver alag. SQLAlchemy dialects bhi isi idea par.

# ------------------------------------------------------------
# 7.4 Payment SDKs, legacy code integration
# ------------------------------------------------------------
# Payment: Razorpay/Stripe/PayU ke SDK alag. Apna PaymentProcessor interface + har ek ka adapter (upar 3.x).
# Legacy: purani class naye code me chalani ho to adapter (purani class chhue bina).

class LegacyEmployee:                              # purani, badal nahi sakte
    def get_name_and_dept(self):
        return "Amit Kumar|Engineering"

@dataclass
class Employee:                                    # naya model
    first_name: str
    last_name: str
    department: str

class EmployeeAdapter:
    def __init__(self, legacy: LegacyEmployee):
        self._legacy = legacy

    def to_employee(self) -> Employee:
        full, dept = self._legacy.get_name_and_dept().split("|")
        first, last = full.split(" ", 1)
        return Employee(first, last, dept)

print(EmployeeAdapter(LegacyEmployee()).to_employee())
# Output: Employee(first_name='Amit', last_name='Kumar', department='Engineering')

# ------------------------------------------------------------
# 7.5 Aur jagah jahan Adapter dikhta hai
# ------------------------------------------------------------
#   - Python std lib: io.TextIOWrapper, functools.cmp_to_key, codecs, logging.LoggerAdapter,
#                     collections.abc registration, asyncio loop.run_in_executor (sync -> async)
#   - Frameworks: SQLAlchemy dialects, Django DB backends / storage backends, WSGI <-> ASGI adapters (asgiref)
#   - Cloud: boto3 resource wrappers, fsspec (alag filesystems ek interface), libcloud
#   - Hardware: USB-C to HDMI, card reader, voltage converter (real adapters)
#   - Data: CSV/JSON/XML reader ko common record format me badalna, ETL connectors
#   - Java: InputStreamReader (bytes -> chars), Arrays.asList (array -> List), Collections wrappers
#   - Frontend: API response ko UI model me adapt karna (DTO mapper)
#   - Legacy/modernization: "Anti-corruption layer" (DDD) = bada Adapter

# logging.LoggerAdapter (asli): logger me extra context jodna, interface same
import logging
base = logging.getLogger("adapter-demo")
base.setLevel(logging.INFO)
stream = io.StringIO()
handler_ = logging.StreamHandler(stream)
handler_.setFormatter(logging.Formatter("%(request_id)s | %(message)s"))
base.addHandler(handler_)
base.propagate = False

adapter = logging.LoggerAdapter(base, {"request_id": "req-42"})
adapter.info("user logged in")
print(stream.getvalue().strip())                   # Output: req-42 | user logged in
# (LoggerAdapter me interface same hai, data ka adaptation (context) hota hai; GoF se thoda alag use.)

# asyncio: sync function ko async interface me adapt karna
import asyncio

def blocking_square(n):
    return n * n

async def main():
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, blocking_square, 7)    # sync -> awaitable

print(asyncio.run(main()))                         # Output: 49


# ============================================================
# 8. UML diagram
# ============================================================

#      +--------------+         +----------------------+
#      |   Client     |-------->|  <<interface>>       |
#      +--------------+         |  Target              |
#                               +----------------------+
#                               | + request()          |
#                               +----------------------+
#                                         ^
#                                         |
#                               +----------------------+      adaptee      +------------------+
#                               |      Adapter         |------------------>|     Adaptee      |
#                               +----------------------+                   +------------------+
#                               | + request()          |                   | + specificRequest()|
#                               |   adaptee.specificRequest()              +------------------+
#                               +----------------------+
#
#      Class Adapter:   Adapter ---|> Target  aur  Adapter ---|> Adaptee  (dono se inherit)
#
# Mermaid:
mermaid_adapter = """
classDiagram
    class Target {
        <<interface>>
        +request()
    }
    class Adaptee {
        +specificRequest()
    }
    class Adapter {
        -adaptee: Adaptee
        +request()
    }
    class Client
    Target <|.. Adapter
    Adapter o--> Adaptee : wraps
    Client ..> Target : uses
"""
print(mermaid_adapter.strip().splitlines()[0])     # Output: classDiagram

# Flow:  Client -> Target.request() -> Adapter.request() -> translate -> Adaptee.specificRequest()
#                                   <- translate back <-


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Incompatible classes saath chalti hain, bina un classes ko badle (3rd-party / legacy)
#   2. Single Responsibility: translation logic ek jagah (adapter), business logic alag
#   3. Open/Closed: naya vendor/format = naya adapter, client safe
#   4. Vendor lock-in kam: vendor badalna aasan (client apna interface jaanta hai)
#   5. Testing: Target ke fake se client test (asli SDK ki zarurat nahi)
#   6. Error/data translation: vendor ki details client tak nahi pahunchti
#
# --- Nuksan ---
#   1. Extra class/layer (code aur indirection badhta hai)
#   2. Chhoti si mismatch ke liye bhaari (function/lambda kaafi ho sakta hai)
#   3. Performance: ek aur call/translation (aam taur par negligible)
#   4. Adaptee ke saare features expose karna mushkil: sirf common denominator milta hai
#   5. Leaky adapter: vendor ke errors/types bahar nikal jate hain agar translate nahi kiye
#   6. __getattr__ delegation me type-checker/IDE/special methods ka support nahi
#
# --- Kab USE karein ---
#   [ok] 3rd-party/legacy class ka interface hamare client se match nahi karta aur use badal nahi sakte
#   [ok] Kai alag providers (payment, storage, SMS) ek common interface ke peeche chahiye
#   [ok] Naye system me purane module ko integrate karna hai (anti-corruption layer)
#   [ok] Test me asli service ki jagah fake plug karna hai
#
# --- Kab NAHI karein ---
#   [x] Apni hi class hai aur interface badal sakte ho -> seedha badlo (refactor)
#   [x] Interface already compatible hai -> adapter bekar layer
#   [x] Bahut saare complex classes ko simple karna hai -> Facade
#   [x] Behaviour/features jodna hai (interface same) -> Decorator
#   [x] Access control/lazy loading chahiye (interface same) -> Proxy
#   [x] Sirf ek function ka signature badalna -> lambda / functools.partial


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Adapter, Facade, Proxy, Decorator me confuse (interface badalna vs simple karna vs same interface)
#   2. Adapter me business logic daalna (sirf translate karo)
#   3. Vendor ke exceptions/types client tak leak hone dena (apne exceptions me translate karo)
#   4. Adaptee ko hi badal dena (vendor library edit) jab adapter se ho sakta tha
#   5. __getattr__ delegation me special methods (__len__, __iter__) bhool jana
#   6. Har chhoti mismatch ke liye class (function/partial kaafi tha)
#   7. Adapter me state/caching jod dena (ye Proxy/Decorator ka kaam hai)
#   8. Class Adapter me multiple inheritance ki MRO ke jhamele (object adapter safer)
#   9. Target interface vendor ke jaisa bana dena (apna interface apni zarurat se banao)
#   10. Do-taraf ka adapter (two-way) bina zarurat ke
#
# Interview Q&A:
#   Q1. Adapter pattern kya hai?
#       A: Ek class ke interface ko doosre interface me convert karna jo client expect karta hai, taaki
#          incompatible classes saath chal sakein.
#
#   Q2. Object Adapter aur Class Adapter me farak?
#       A: Object Adapter composition (Adaptee ko hold), Class Adapter multiple inheritance (Target aur
#          Adaptee dono se inherit). Object adapter zyada flexible aur safe.
#
#   Q3. Adapter aur Facade me farak?
#       A: Adapter ek class ka interface BADALTA hai (client ke expected interface me). Facade kai classes
#          ke upar SIMPLE interface deta hai (naya interface banata hai, kuch ko compatible nahi banata).
#
#   Q4. Adapter aur Decorator me farak?
#       A: Adapter interface badalta hai. Decorator interface SAME rakh ke behaviour/responsibility jodta hai.
#
#   Q5. Adapter aur Proxy me farak?
#       A: Proxy interface SAME, access control/lazy/caching. Adapter alag interface.
#
#   Q6. Adapter aur Bridge me farak?
#       A: Adapter BAAD me (after-the-fact) jodta hai jo pehle se alag bane the. Bridge PEHLE se design
#          karta hai taaki abstraction aur implementation alag badlein.
#
#   Q7. Python me Adapter ke chhote roop?
#       A: Function/lambda, functools.partial, cmp_to_key, __getattr__ delegation, @classmethod wrappers.
#
#   Q8. Real-world example?
#       A: io.TextIOWrapper, functools.cmp_to_key, sqlite3 adapters, SQLAlchemy dialects, payment SDK
#          wrappers, logging.LoggerAdapter, Java InputStreamReader.
#
#   Q9. Anti-corruption layer kya hai?
#       A: DDD me naye system ko purane/external system ke model se bachane wala adapter layer.
#
#   Q10. Adapter SOLID ka kaun sa principle follow karta hai?
#        A: SRP (translation alag), OCP (naya adapter), DIP (client Target abstraction par).
#
#   Q11. Two-way adapter kya hai?
#        A: Jo dono interfaces implement kare, taaki dono taraf ke clients use kar sakein (kam use hota hai).
#
#   Q12. Adapter me __getattr__ ki dikkat?
#        A: Special methods forward nahi hote, type-checking/IDE nahi samajhte, typo ka error late aata hai.


# ============================================================
# Quick Comparison
# ============================================================

# Adapter   -> interface BADLO (incompatible ko compatible)
# Decorator -> interface SAME, behaviour JODO
# Proxy     -> interface SAME, access CONTROL karo
# Facade    -> kai classes ke upar SIMPLE interface
# Bridge    -> abstraction aur implementation ALAG (pehle se design)
#
# Adapter = "plug converter"


# ============================================================
# Quick Revision
# ============================================================

# Adapter
#     -> incompatible interface ko client ke expected interface me convert karna
#
# Participants
#     -> Target, Adaptee, Adapter, Client
#
# Roop
#     -> Object Adapter (composition, aam), Class Adapter (multiple inheritance), function adapter,
#        __getattr__ delegation
#
# Python
#     -> lambda / partial / cmp_to_key; class tab jab translation (units, errors, data) ho
#
# Dhyan
#     -> sirf translate karo, errors bhi translate karo, special methods __getattr__ se forward nahi
#
# Real-world
#     -> io.TextIOWrapper, sqlite3 adapters, payment SDK wrappers, weather/API providers, legacy code
#
# vs Facade
#     -> ek interface badalna vs kai classes simple karna
#
# Principles
#     -> SRP, OCP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Adapter        -> "PLUG CONVERTER: INTERFACE BADLO"
# Decorator      -> "SAME INTERFACE, NAYA BEHAVIOUR"
# Proxy          -> "SAME INTERFACE, DARWAZA (CONTROL)"
# Facade         -> "KAI KO EK SIMPLE DARWAZA"
# Object Adapter -> "HAS-A (COMPOSITION)"
# Class Adapter  -> "IS-A DONO (MULTIPLE INHERITANCE)"
# __getattr__    -> "BAAKI SAB FORWARD"
# Errors         -> "VENDOR KE ERROR APNE ERROR ME"
