# Structural Patterns (overview): Private Class Data, Front Controller, Extension Object

# Intent (maqsad) - teeno ek line me:
#   PRIVATE CLASS DATA : class ke data (attributes) ko ek alag object me rakho aur bahar se read/write ka
#                        access control karo, taaki object bante hi data badalne se bach jaye.
#                        Matlab: "data ko lock-box me daalo, bahar sirf dekhne do."
#   FRONT CONTROLLER   : saari requests ke liye EK hi entry point (controller). Wo auth/logging jaisa common kaam
#                        karke sahi handler tak request bhejta hai.
#                        Matlab: "mall ka ek hi main gate: security check phir andar jis dukaan jana ho."
#   EXTENSION OBJECT   : kisi object me naya functionality bina uski class badle jodna: object se
#                        "extension" maango (naam/type se), agar ho to use karo.
#                        Matlab: "phone me alag accessories (case, stand): phone nahi badla, accessory jodi."
#
# Ye teeno GoF ke 23 me nahi hain (overview level, ⭐⭐). Real projects me kam, par concepts roz kaam aate hain.

'''
  1. Private Class Data
     1.1 Intent aur Problem (data khula, koi bhi badal de)
     1.2 Structure
     1.3 Python implementation: frozen dataclass, __slots__, _naam, name mangling, property
     1.4 Read-only view: MappingProxyType, tuple/frozenset
     1.5 Fayde-Nuksan
  2. Front Controller
     2.1 Intent aur Problem (har handler me auth/log duplicate)
     2.2 Structure
     2.3 Mini front controller (router + middleware)
     2.4 Real-world: Django/Flask/FastAPI, Spring DispatcherServlet, PHP index.php
     2.5 Fayde-Nuksan
  3. Extension Object
     3.1 Intent aur Problem (class me har feature thoosna)
     3.2 Structure
     3.3 Implementation (get_extension) + Python alternatives (singledispatch, Protocol, plugins)
     3.4 Fayde-Nuksan
  4. Teeno ka comparison (doosre patterns se)
  5. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Private Class Data
# ============================================================

# ------------------------------------------------------------
# 1.1 Intent aur Problem
# ------------------------------------------------------------
# Problem: class ke attributes public hain. Object banne ke baad koi bhi unhe badal sakta hai
# (galti se ya jaan-boojh ke), jisse invariants (rules) toot jate hain.

class CircleBad:
    def __init__(self, radius):
        self.radius = radius                        # public, kabhi bhi badal do

    def area(self):
        return round(3.14159 * self.radius ** 2, 2)

cb = CircleBad(5)
cb.radius = -10                                     # koi bhi badal sakta hai, validation nahi
print(cb.area())                                    # Output: 314.16        (negative radius ka area bekaar, kyunki radius negative hai)

# NUKSAN:
# 1. Invariants (radius > 0) ki guarantee nahi
# 2. Data aur uska use alag nahi: bahar wale code bhi internal data par nirbhar ho jate hain (coupling)
# 3. Object ke bante hi data ko "set once, read forever" banana ho to rasta nahi
# 4. Thread-safety/caching ke liye immutable data chahiye tab bhi nahi mil raha
#
# Chahiye: data ko ek alag "private" holder me rakho (aksar immutable), aur class sirf use read karne
# ya controlled tareeke se badalne de.

# ------------------------------------------------------------
# 1.2 Structure
# ------------------------------------------------------------
#   Main class (Circle)        : behaviour (area(), perimeter()) rakhti hai
#   Data class (CircleData)    : data rakhti hai, aam taur par immutable (private data holder)
#   Main class data class ko HOLD karti hai; bahar wale data ko sirf read kar sakte hain (ya bilkul nahi).
#   Maqsad: "behaviour" aur "data" alag, data ka access control.
#
# Flow:  Circle(radius) -> CircleData(radius) bana, private rakha -> area() data se padh ke compute

# ------------------------------------------------------------
# 1.3 Python implementation
# ------------------------------------------------------------
from dataclasses import dataclass, FrozenInstanceError, replace

# (a) Frozen dataclass = private class data ka sabse Pythonic roop
@dataclass(frozen=True)
class CircleData:                                   # Data holder (immutable)
    radius: float

    def __post_init__(self):                        # invariant ek hi jagah check
        if self.radius <= 0:
            raise ValueError("radius positive hona chahiye")

class Circle:                                       # Main class (behaviour)
    def __init__(self, radius):
        self._data = CircleData(radius)             # private (convention)

    @property
    def radius(self):                               # read-only access
        return self._data.radius

    def area(self):
        return round(3.14159 * self._data.radius ** 2, 2)

    def with_radius(self, radius):                  # badalna ho to NAYA object (immutable style)
        c = Circle.__new__(Circle)
        c._data = replace(self._data, radius=radius)
        return c

c = Circle(5)
print(c.radius, c.area())                           # Output: 5 78.54
try:
    c.radius = 10                                   # property read-only
except AttributeError:
    print("radius direct set nahi hota")            # Output: radius direct set nahi hota
try:
    c._data.radius = 10                             # data holder frozen
except FrozenInstanceError:
    print("data frozen: object bante hi lock")      # Output: data frozen: object bante hi lock
try:
    Circle(-3)
except ValueError as e:
    print(e)                                        # Output: radius positive hona chahiye
bigger = c.with_radius(10)
print(c.radius, bigger.radius)                      # Output: 5 10      (purana nahi badla, naya mila)

# (b) __slots__: naye attribute jodne se roko (dynamic attributes band)
class Point:
    __slots__ = ("_x", "_y")
    def __init__(self, x, y): self._x, self._y = x, y
    @property
    def x(self): return self._x
    @property
    def y(self): return self._y

p = Point(1, 2)
try:
    p.z = 3
except AttributeError:
    print("naya attribute nahi jod sakte (__slots__)")      # Output: naya attribute nahi jod sakte (__slots__)

# (c) _naam (convention) vs __naam (name mangling)
class Account:
    def __init__(self, balance):
        self._balance = balance                     # "protected" convention: mat chhuo
        self.__pin = 1234                           # name mangling: _Account__pin ban jata

    def check_pin(self, pin):
        return pin == self.__pin

acc = Account(100)
print(acc.check_pin(1234))                          # Output: True
try:
    acc.__pin
except AttributeError:
    print("acc.__pin seedha nahi milta")            # Output: acc.__pin seedha nahi milta
print(acc._Account__pin)                            # Output: 1234        (mangled naam se mil gaya: ye security nahi, sirf accident se bachav)
# Python me asli private nahi hota. Mangling "galti se override" (subclass me same naam) rokne ke liye hai,
# secret chhupane ke liye nahi.

# (d) property + setter me validation (controlled write)
class Thermostat:
    def __init__(self, temp):
        self._temp = None
        self.temp = temp                            # setter se hi (validation chalega)

    @property
    def temp(self):
        return self._temp

    @temp.setter
    def temp(self, value):
        if not (10 <= value <= 35):
            raise ValueError("temp 10-35 ke beech hona chahiye")
        self._temp = value

t = Thermostat(22)
t.temp = 25
print(t.temp)                                       # Output: 25
try:
    t.temp = 99
except ValueError as e:
    print(e)                                        # Output: temp 10-35 ke beech hona chahiye

# ------------------------------------------------------------
# 1.4 Read-only view: MappingProxyType, tuple/frozenset
# ------------------------------------------------------------
# Internal collection bahar dena ho to read-only view/immutable copy do (referance nahi).
from types import MappingProxyType

class Registry:
    def __init__(self):
        self._items = {"a": 1}                      # private mutable

    @property
    def items(self):
        return MappingProxyType(self._items)        # read-only view (live, par badal nahi sakte)

    def add(self, k, v):
        self._items[k] = v                          # sirf class ke andar se badlao

r = Registry()
view = r.items
print(dict(view))                                   # Output: {'a': 1}
try:
    view["b"] = 2
except TypeError:
    print("view read-only hai")                     # Output: view read-only hai
r.add("b", 2)
print(dict(view))                                   # Output: {'a': 1, 'b': 2}      (view live hai: andar ka badlav dikhta)

class Team:
    def __init__(self, members):
        self._members = list(members)               # apni copy (bahar wali list se alag)

    @property
    def members(self):
        return tuple(self._members)                 # tuple (immutable) copy bahar

lst = ["amit", "riya"]
tm = Team(lst)
lst.append("karan")                                 # bahar ki list badli: Team safe
print(tm.members)                                   # Output: ('amit', 'riya')
tm.members                                          # tuple badal nahi sakte: aur member list ka reference bahar nahi gaya

# ------------------------------------------------------------
# 1.5 Fayde-Nuksan (Private Class Data)
# ------------------------------------------------------------
#   Fayde : invariants ki guarantee, immutable data (thread-safe, cacheable, hashable), coupling kam,
#           data aur behaviour alag (testing aasan)
#   Nuksan: extra class (data holder), badlav ke liye naya object banana padta (copy cost), Python me
#           "private" sirf convention hai (enforce nahi), chhote objects ke liye over-engineering
#   Kab   : value objects (Money, Point, Config), shared/cached data, jahan invariants zaruri hon
#   Kab nahi: simple mutable data-bag (DTO/dict kaafi), performance-critical hot path me bahut copy


# ============================================================
# 2. Front Controller
# ============================================================

# ------------------------------------------------------------
# 2.1 Intent aur Problem
# ------------------------------------------------------------
# Problem: har page/handler me wahi common kaam (login check, logging, error handling) copy-paste.

def home_page_bad(request):
    print("   [log] /home")                         # logging har handler me
    if not request.get("user"):                     # auth har handler me
        return "401 login karo"
    return "Home!"

def profile_page_bad(request):
    print("   [log] /profile")                      # wahi dobara
    if not request.get("user"):
        return "401 login karo"
    return "Profile!"

print(home_page_bad({"user": "amit"}))
# Output:    [log] /home
# Home!

# NUKSAN:
# 1. Common logic (auth, log, errors, headers) har handler me duplicate
# 2. Koi ek handler me auth lagana bhool gaya = security hole
# 3. Naya common kaam (rate limit, CORS) = saare handlers badlo
# 4. Routing (URL -> handler) bikhri hui, ek jagah nahi
#
# Chahiye: ek hi entry point. Common kaam ek baar. Phir sahi handler ko dispatch.

# ------------------------------------------------------------
# 2.2 Structure
# ------------------------------------------------------------
#   Front Controller : EK entry point (har request pehle yahin aati hai)
#   Dispatcher/Router: URL ke hisaab se handler chunta hai
#   Handlers (Commands/Views) : asli kaam
#   (Middleware/Filters): auth/logging/errors jaisa common kaam (pipeline)
#
# Flow:  request -> FrontController -> [middleware: log, auth, ...] -> router -> handler -> response

# ------------------------------------------------------------
# 2.3 Mini front controller (router + middleware)
# ------------------------------------------------------------
class FrontController:
    def __init__(self):
        self.routes = {}                            # path -> handler
        self.middlewares = []                       # common kaam ki pipeline
        self.log = []

    def route(self, path):                          # decorator se handler register (registry, file 32)
        def deco(fn):
            self.routes[path] = fn
            return fn
        return deco

    def use(self, mw):
        self.middlewares.append(mw)

    def handle(self, request):
        def dispatch(req):                          # sabse andar: asli handler
            handler = self.routes.get(req["path"])
            return handler(req) if handler else "404 Not Found"

        call = dispatch
        for mw in reversed(self.middlewares):       # middlewares ko andar-andar lapeto (Decorator/Chain jaisa)
            call = mw(call, self)
        try:
            return call(request)
        except Exception as e:                      # central error handling
            return f"500 {type(e).__name__}: {e}"

app = FrontController()

def logging_mw(next_call, fc):
    def wrapped(req):
        fc.log.append(f"-> {req['path']}")
        res = next_call(req)
        fc.log.append(f"<- {res[:3]}")
        return res
    return wrapped

def auth_mw(next_call, fc):
    def wrapped(req):
        if req["path"] != "/login" and not req.get("user"):      # /login ko chhod ke sab protected
            return "401 login karo"
        return next_call(req)
    return wrapped

app.use(logging_mw)
app.use(auth_mw)

@app.route("/login")
def login(req): return "200 login page"

@app.route("/home")
def home(req): return f"200 Home for {req['user']}"

@app.route("/boom")
def boom(req): raise RuntimeError("handler fata")

print(app.handle({"path": "/login"}))                       # Output: 200 login page
print(app.handle({"path": "/home"}))                        # Output: 401 login karo
print(app.handle({"path": "/home", "user": "amit"}))        # Output: 200 Home for amit
print(app.handle({"path": "/nope", "user": "amit"}))        # Output: 404 Not Found
print(app.handle({"path": "/boom", "user": "amit"}))        # Output: 500 RuntimeError: handler fata
print(app.log)
# Output: ['-> /login', '<- 200', '-> /home', '<- 401', '-> /home', '<- 200', '-> /nope', '<- 404', '-> /boom']
# Ek jagah auth/logging/error-handling: kisi handler me copy nahi. Naya handler = ek @route.
# (/boom me exception logging_mw ke "<-" se pehle fata, isliye uska "<-" log nahi.)

# ------------------------------------------------------------
# 2.4 Real-world: Django/Flask/FastAPI, Spring DispatcherServlet, PHP index.php
# ------------------------------------------------------------
#   - Web frameworks: Django (WSGI/ASGI handler + URL conf + middleware), Flask (`app` + url_map + before_request),
#     FastAPI/Starlette (app + router + middleware), Express.js (app.use middleware + routes)
#   - Java Spring MVC: DispatcherServlet (har request pehle yahin), Struts ActionServlet
#   - PHP: index.php (saari requests .htaccess se isi par), Laravel/Symfony front controller
#   - API Gateway: saari microservice requests ka single entry (auth, rate limit, routing)
#   - CLI: `git` ek hi command, subcommands (git commit/push): chhota front controller
#   - Mobile apps: ek navigation controller / router
#
# CLI ka chhota front controller (argparse subparsers, ASLI):
import argparse

cli = argparse.ArgumentParser(prog="tool")
sub = cli.add_subparsers(dest="cmd")
sub.add_parser("start").set_defaults(func=lambda a: "starting")
sub.add_parser("stop").set_defaults(func=lambda a: "stopping")

for argv in (["start"], ["stop"]):
    ns = cli.parse_args(argv)
    print(ns.func(ns))                              # Output: starting      (phir) stopping
# Ek hi entry (`tool`), subcommand se handler dispatch.

# Django ka asli flow (concept):
#   browser -> web server -> WSGI/ASGI -> Django handler (front controller)
#           -> middleware chain (security, session, auth, ...) -> URL resolver -> view -> response (middleware ulta)

# ------------------------------------------------------------
# 2.5 Fayde-Nuksan (Front Controller)
# ------------------------------------------------------------
#   Fayde : common logic ek jagah (DRY), consistent security/logging, routing ek jagah, naya cross-cutting
#           kaam aasan, handlers patle
#   Nuksan: single point of failure/bottleneck, controller bhaari ho sakta (God controller), debug me layers,
#           chhote app ke liye overkill
#   Kab   : web apps/APIs/CLIs jahan kai handlers common pipeline chahte hain
#   Kab nahi: ek-do hi handler, ya jahan har endpoint ki policy bilkul alag ho (page controller behtar)
#   Page Controller (alag pattern): har page ka apna controller (simple, par duplication)


# ============================================================
# 3. Extension Object
# ============================================================

# ------------------------------------------------------------
# 3.1 Intent aur Problem
# ------------------------------------------------------------
# Problem: ek class (Document) ko baad me naye features chahiye (export PDF, spell-check, stats). Har feature
# uski class me daalte gaye to wo phool jati hai, aur naye feature ke liye class badalni padti (OCP toot raha).

class DocumentBad:
    def __init__(self, text): self.text = text
    def to_pdf(self): return f"PDF({self.text})"                 # feature 1
    def spell_check(self): return "ok"                          # feature 2
    def word_count(self): return len(self.text.split())         # feature 3
    # ... har naye feature par yahi class badlo, aur sab clients ko sab features dikhte

# NUKSAN:
# 1. Class bloat (God class), sab features ek jagah
# 2. Naya feature = class modify (OCP toota), aur uske sab clients/subclasses recompile/retest
# 3. Alag teams/plugins ko features jodne ke liye class ka source chahiye
# 4. Sab objects ko sab features (har Document ko spell-check nahi chahiye)
#
# Chahiye: object ko "extension" se baad me naya functionality de sako, bina class badle, aur client puch sake
#          "kya tum ye extension support karte ho?"

# ------------------------------------------------------------
# 3.2 Structure
# ------------------------------------------------------------
#   Subject (Extensible object) : get_extension(name) deta hai (extension dhoondhta hai)
#   Extension                    : ek alag object jo ek specific functionality (interface) deta hai
#   Client                       : subject se extension maangta hai; mila to use karta, nahi to alag raasta
#
# Flow:  client -> subject.get_extension("pdf") -> PdfExtension | None -> ext.export(subject)

# ------------------------------------------------------------
# 3.3 Implementation
# ------------------------------------------------------------
from abc import ABC, abstractmethod

class Extensible:
    def __init__(self):
        self._extensions = {}                       # naam -> extension

    def add_extension(self, name, ext):
        self._extensions[name] = ext
        return self

    def get_extension(self, name):
        return self._extensions.get(name)           # None agar support nahi

class Document(Extensible):
    def __init__(self, text):
        super().__init__()
        self.text = text

class PdfExport:                                    # Extension 1
    def export(self, doc): return f"PDF<{doc.text}>"

class WordStats:                                    # Extension 2
    def count(self, doc): return len(doc.text.split())

class SpellCheck:                                   # Extension 3 (sirf kuch documents ko)
    def check(self, doc): return [w for w in doc.text.split() if w.islower() is False and w.istitle() is False]

plain = Document("hello world")
report = Document("Quarterly Report Q3 final").add_extension("pdf", PdfExport()).add_extension("stats", WordStats())

for doc in (plain, report):
    pdf = doc.get_extension("pdf")
    stats = doc.get_extension("stats")
    print(pdf.export(doc) if pdf else "pdf support nahi",
          "|", stats.count(doc) if stats else "stats support nahi")
# Output:
# pdf support nahi | stats support nahi
# PDF<Quarterly Report Q3 final> | 4

# Document class me ek line nahi badli; extensions bahar se jude. Alag documents ko alag extensions.
# Client "kya tum PDF kar sakte ho?" puchta hai (get_extension), na ki maan leta hai.

# --- Type se extension (naam ki jagah interface type) ---
class Exporter(ABC):
    @abstractmethod
    def export(self, doc) -> str: ...

class HtmlExporter(Exporter):
    def export(self, doc): return f"<p>{doc.text}</p>"

class TypedExtensible:
    def __init__(self): self._ext = {}
    def add(self, interface, impl): self._ext[interface] = impl; return self
    def get(self, interface): return self._ext.get(interface)

d2 = TypedExtensible().add(Exporter, HtmlExporter())
exp = d2.get(Exporter)
print(exp.export(Document("hi")))                   # Output: <p>hi</p>
print(d2.get(WordStats))                            # Output: None        (ye extension jura hi nahi)

# --- Python alternatives (Extension Object ka kaam aksar bina is pattern ke) ---
# (1) functools.singledispatch: functions ko type ke hisaab se "bahar se" jodna
from functools import singledispatch

@singledispatch
def to_text(obj):                                   # default
    return f"obj:{obj}"

@to_text.register
def _(obj: list):                                   # list ke liye extension
    return "list:" + ",".join(map(str, obj))

@to_text.register
def _(obj: dict):                                   # dict ke liye extension
    return "dict:" + ",".join(f"{k}={v}" for k, v in obj.items())

print(to_text(5), to_text([1, 2]), to_text({"a": 1}))       # Output: obj:5 list:1,2 dict:a=1

# (2) Protocol/duck typing: "kya ye method hai?" (hasattr / try-except)
class Dog:
    def speak(self): return "woof"
class Rock: pass

for thing in (Dog(), Rock()):
    print(thing.speak() if hasattr(thing, "speak") else "chup")     # Output: woof (phir) chup

# (3) Monkey patching / setattr (khatarnak, test me kabhi): `Document.to_pdf = lambda self: ...` (class badal jati hai)
# (4) Plugin systems (entry points, registry, file 32): features bahar se register
# (5) Mixins (file 43): class definition time par; Extension Object runtime pe object par.
# (6) Decorator (file 36): wrap karke behaviour; Extension Object alag functionality (naye interface) deta.

# Real-world: Eclipse (IAdaptable.getAdapter), Android Context.getSystemService, COM QueryInterface,
#   Microsoft's IServiceProvider, Rails ActiveSupport concerns, Java ServiceLoader. Sab "mujhse ye extension maango".
# `getattr(obj, "feature", None)` aur `obj.get_service(Type)` isi ka halka roop hai.

# ------------------------------------------------------------
# 3.4 Fayde-Nuksan (Extension Object)
# ------------------------------------------------------------
#   Fayde : class badle bina naya functionality, per-object extensions, class bloat nahi, third-party/plugin
#           features, client capability check kar sakta (None ya extension)
#   Nuksan: client ko extension ka naam/type pata hona chahiye (loose, string typos), runtime errors (None),
#           type-safety kam, jyada indirection, Python me aksar singledispatch/duck typing/registry kaafi
#   Kab   : plugin-style extensibility, objects ke alag-alag capabilities, third-party class ko extend karna
#   Kab nahi: features fixed aur sab objects ko chahiye (seedha methods), chhota/stable class (over-engineering)


# ============================================================
# 4. Teeno ka comparison (doosre patterns se)
# ============================================================

# | Pattern             | Maqsad                                  | Kis cheez par                     | Doosre se alag kaise                          |
# |---------------------|-----------------------------------------|-----------------------------------|-----------------------------------------------|
# | Private Class Data  | Data ka access control / immutable      | Ek object ka apna data            | Proxy (access control) se alag: yahan DATA ko alag object me lock; Proxy dusre object ko control karta |
# | Front Controller    | Saari requests ek entry point           | Request handling pipeline         | Facade (andar chhupana) / Chain of Responsibility (filters) / Router                              |
# | Extension Object    | Naya functionality bina class badle     | Ek object ko baad me extend       | Decorator (wrap, same interface) / Visitor (operation bahar) / Mixin (class-time)                 |
#
# Kaise yaad rakhein:
#   Private Class Data : "DATA KA LOCK-BOX"       (encapsulation + immutability)
#   Front Controller   : "EK MAIN GATE"           (single entry point)
#   Extension Object   : "ACCESSORY JODO"         (object ko baad me extend)

# Chhota demo: Front Controller (entry) + Private Class Data (config) + Extension Object (plugins) milke
@dataclass(frozen=True)
class AppConfig:                                    # Private Class Data
    name: str
    debug: bool = False

class MiniApp(Extensible):                          # Extension Object
    def __init__(self, config: AppConfig):
        super().__init__()
        self._config = config                       # private data
        self.fc = FrontController()                 # Front Controller

mini = MiniApp(AppConfig("shop"))
mini.add_extension("greeter", lambda req: f"welcome to {mini._config.name}")

@mini.fc.route("/")
def index(req):
    return mini.get_extension("greeter")(req)

print(mini.fc.handle({"path": "/"}))                # Output: welcome to shop
try:
    mini._config.debug = True
except FrozenInstanceError:
    print("config lock hai")                        # Output: config lock hai


# ============================================================
# 5. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Python ke `__naam` mangling ko "private/secure" samajhna (sirf accident se bachav; _Class__naam se mil jata)
#   2. Private Class Data me mutable internal list/dict seedha return karna (reference leak): copy/tuple/MappingProxy
#   3. Frozen dataclass me mutable field (list) rakhna (frozen hone par bhi list badal sakti)
#   4. Front Controller ko God controller bana dena (sab logic usi me): middleware/handlers me baanto
#   5. Front Controller me business logic daalna (wo handlers/services ka kaam)
#   6. Middleware ka order galat (auth se pehle cache = security bug, file 36)
#   7. Central error handler me exception nigal jana bina log kiye
#   8. Extension Object me extension ka naam string typos (Enum/type key use karo)
#   9. Extension None check na karna (client crash)
#   10. Extension Object ko Decorator ya Mixin samajhna (extension naya interface/functionality deta, wrap nahi)
#   11. Extension se subject ka internal state tod dena (extension ko subject ka private data chhuna)
#   12. In patterns ko chhote problem par laga dena (over-engineering)
#
# Interview Q&A:
#   Q1. Private Class Data pattern kya hai?
#       A: Class ka data ek alag (aksar immutable) object me rakhna taaki bahar se uska access control ho
#          aur invariants bane rahein.
#
#   Q2. Python me private data kaise?
#       A: _naam convention, __naam name mangling, @property (read-only/validation), frozen dataclass,
#          __slots__, MappingProxyType / tuple se read-only view. Asli enforcement nahi hota.
#
#   Q3. Front Controller kya hai?
#       A: Saari requests ke liye ek single entry point jo common kaam (auth, log, errors) karke sahi handler
#          ko dispatch karta hai. Django/Spring DispatcherServlet/PHP index.php.
#
#   Q4. Front Controller aur Page Controller me farak?
#       A: Front: ek controller sab requests ke liye (centralized common logic). Page: har page/action ka
#          apna controller (simple, par logic duplicate).
#
#   Q5. Front Controller aur Facade me farak?
#       A: Facade andar ki complexity chhupa kar simple interface deta. Front Controller request routing +
#          common pipeline (entry point) hai.
#
#   Q6. Front Controller aur middleware (Chain of Responsibility)?
#       A: Front Controller entry point hai; middleware uski pipeline (Chain of Responsibility/Decorator jaisi).
#
#   Q7. Extension Object kya hai?
#       A: Object me naya functionality bina class badle jodna: object se extension maango (naam/type se); ho to use.
#
#   Q8. Extension Object aur Decorator me farak?
#       A: Decorator wrap karke same interface par behaviour jodta. Extension Object alag interface/functionality
#          deta, client explicitly maangta.
#
#   Q9. Extension Object aur Visitor?
#       A: Visitor operations ko object structure se bahar (double dispatch). Extension Object object ko extensions
#          attach karta aur client unhe query karta.
#
#   Q10. Python me Extension Object ke alternatives?
#        A: functools.singledispatch, duck typing/hasattr, registry/plugins, Protocol, Mixin (class-time).
#
#   Q11. In teeno ka real-world?
#        A: Private Class Data: frozen dataclass/Money/Config. Front Controller: Django/Flask/Spring. Extension
#           Object: Eclipse getAdapter, Android getSystemService, plugin systems.
#
#   Q12. Ye GoF me kyun nahi?
#        A: Ye baad ke/architectural patterns hain (POSA, Fowler PoEAA, Lea): GoF 23 se alag, par kaam ke.


# ============================================================
# Quick Comparison
# ============================================================

# Private Class Data -> data ko lock-box me (encapsulation, immutability)
# Front Controller   -> saari requests ek entry point (auth/log/dispatch)
# Extension Object   -> object ko baad me extensions jodo (query karke use)
# Proxy              -> kisi object ke access ko control (same interface)
# Facade             -> kai classes ko simple interface
# Decorator          -> wrap karke behaviour jodo
# Mixin              -> class-time behaviour mix


# ============================================================
# Quick Revision
# ============================================================

# Private Class Data
#     -> data alag (frozen dataclass), read-only access; _naam, __naam (mangling), property, __slots__,
#        MappingProxyType, tuple copies
#
# Front Controller
#     -> ek entry point: middleware (auth/log/errors) + router + handlers
#
# Extension Object
#     -> get_extension(name/type) -> extension ya None; Python me singledispatch/duck typing/registry
#
# Dhyan
#     -> mangling != security, mutable fields frozen me, God controller, extension None check
#
# Real-world
#     -> frozen dataclass, Django/Spring DispatcherServlet/PHP index.php, Eclipse getAdapter, Android getSystemService


# ============================================================
# Easy Memory Trick
# ============================================================

# Private Class Data -> "DATA KA LOCK-BOX"
# Front Controller   -> "MALL KA EK MAIN GATE"
# Extension Object   -> "ACCESSORY JODO, PHONE MAT BADLO"
# Mangling           -> "__x = ACCIDENT SE BACHAV, SECURITY NAHI"
# Frozen             -> "BANTE HI LOCK"
# Middleware         -> "GATE PAR SECURITY CHECK"
# Extension          -> "MAANGO, NAHI TO NONE"
