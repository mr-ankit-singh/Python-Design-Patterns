# Structural Pattern (Python extra): Mixin

# Intent (maqsad):
#   Ek chhoti, reusable BEHAVIOUR ki class jo akele use hone ke liye nahi, balki doosri classes me
#   multiple inheritance se "mila di jaye" (mix-in), taaki wo behaviour bina duplicate kiye kai classes ko mil jaye.
#   Matlab: JsonMixin, LoggingMixin, TimestampMixin jaisi chhoti classes banao. Kisi bhi class me
#   `class User(JsonMixin, LoggingMixin, Base)` likh do: User ko dono ke methods mil gaye.
#
# Real life: Pizza ke toppings jo base ke saath mil jate hain. Ya Swiss-army knife me alag tools (blade, opener,
# scissors) jo ek body me jod diye. Toppings akele pizza nahi, par kisi bhi pizza pe lag sakti hain.
#
# Mixin = inheritance se behaviour "mix". Decorator (GoF) = composition se wrap (runtime, per-object).
# Mixin class-level (definition time par), Decorator object-level (runtime pe).

'''
  1. Intent aur Problem (code duplication, deep inheritance)
  2. Mixin kya hai, kab (small reusable behavior)
     2.1 Mixin ke niyam (rules of thumb)
     2.2 MRO (method resolution order): order matters
  3. Common mixins
     3.1 Serialization (to_dict / to_json)
     3.2 Comparison / ordering
     3.3 Logging / repr
     3.4 Timestamps, validation
  4. Cooperative super() (mixins me __init__ aur methods)
  5. Mixin vs Inheritance vs Composition vs Decorator
  6. Real-world examples
     6.1 Django class-based views mixins (mini simulation)
     6.2 Serialization mixins (marshmallow/pydantic jaisa)
     6.3 Std lib: socketserver.ThreadingMixIn, collections.abc mixin methods, enum.Enum mixins, total_ordering
     6.4 Logging mixins
  7. Pitfalls (diamond, name clash, state, testing)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem 1: wahi behaviour kai classes me copy-paste ---
import json

class UserBad:
    def __init__(self, name, age): self.name, self.age = name, age
    def to_json(self):                              # serialization code
        return json.dumps(vars(self), sort_keys=True)

class ProductBad:
    def __init__(self, title, price): self.title, self.price = title, price
    def to_json(self):                              # wahi code dobara
        return json.dumps(vars(self), sort_keys=True)

print(UserBad("Amit", 25).to_json())                # Output: {"age": 25, "name": "Amit"}

# --- Problem 2: ek hi base class me sab daal do = god base class ---
# BaseModel me to_json, log, validate, timestamps, cache...: har class ko sab milta, chahe zarurat ho ya na ho.
#
# --- Problem 3: single inheritance chain me behaviours chain karna (kaun kiska baap?)
#   Loggable -> Serializable -> Timestamped -> User   (chain me sab ek ke baad ek, order/coupling ki problem)
#
# NUKSAN:
# 1. Code duplication (har class me to_json copy)
# 2. God base class (zarurat se zyada behaviour sab ko)
# 3. Deep single inheritance chain (ek behaviour hatane ke liye poori chain todni padti)
# 4. Alag-alag, orthogonal behaviours ko ek hi inheritance line me thoosna
#
# Chahiye: har behaviour ek chhoti class me, aur jis class ko jo chahiye wo wahi mila le (mix).


# ============================================================
# 2. Mixin kya hai, kab
# ============================================================

#   Mixin = chhoti class jo ek hi focused behaviour deti hai (to_json, log, compare), jo
#           - akele instantiate hone ke liye nahi banti (incomplete/abstract jaisi),
#           - state kam (ya bilkul nahi) rakhti hai, aur "host" class ke attributes par depend kar sakti hai,
#           - multiple inheritance se doosri class me "mix" hoti hai.
#
# Kab: kai UNRELATED classes ko same chhota behaviour chahiye (IS-A nahi, "CAN-DO" hai). (Interface jaisa, par
#      implementation ke saath.)
#      Examples: "can be serialized", "can be compared", "can log", "has timestamps", "is cacheable".

# ------------------------------------------------------------
# 2.1 Mixin ke niyam (rules of thumb)
# ------------------------------------------------------------
#   1. Ek mixin = ek focused behaviour (SRP). Naam me `Mixin` suffix (JsonMixin) taaki pehchaan ho.
#   2. Mixin ko akele use mat karo (instantiate nahi), host class ke saath mix karo.
#   3. Mixin ko host ka internal state/constructor par kam se kam nirbhar rakho; jo chahiye uska clearly document.
#   4. Mixins ko BASE class se PEHLE (left me) likho: class C(MixinA, MixinB, Base).
#   5. Mixin ke methods me super() cooperate karo (agar override karte ho).
#   6. Mixin state (instance attributes) kam; hoon to unique naam (name clash se bachne ke liye).

# ------------------------------------------------------------
# 2.2 MRO (method resolution order): order matters
# ------------------------------------------------------------
# Python multiple inheritance me methods dhoondhne ka order = MRO (C3 linearization). Left se right, base last.
class A:
    def who(self): return "A"
class B:
    def who(self): return "B"
class C(A, B): pass
class D(B, A): pass

print(C().who(), D().who())                         # Output: A B       (jo pehle likha wo jeeta)
print([k.__name__ for k in C.__mro__])              # Output: ['C', 'A', 'B', 'object']
print([k.__name__ for k in D.__mro__])              # Output: ['D', 'B', 'A', 'object']

# Mixin ko base se PEHLE likhne ka karan: mixin ka method base ke method ko override/extend kar sake.
class Base:
    def greet(self): return "base"

class ShoutMixin:
    def greet(self): return super().greet().upper() + "!"      # base ka greet leke badhaya

class Good(ShoutMixin, Base): pass                  # mixin pehle
class Bad(Base, ShoutMixin): pass                   # mixin baad me: Base.greet pehle mil gaya

print(Good().greet())                               # Output: BASE!
print(Bad().greet())                                # Output: base      (ShoutMixin ka kabhi chala hi nahi)
print([k.__name__ for k in Good.__mro__])           # Output: ['Good', 'ShoutMixin', 'Base', 'object']


# ============================================================
# 3. Common mixins
# ============================================================

# ------------------------------------------------------------
# 3.1 Serialization (to_dict / to_json)
# ------------------------------------------------------------
class DictMixin:
    def to_dict(self):
        return {k: v for k, v in vars(self).items() if not k.startswith("_")}

class JsonMixin(DictMixin):
    def to_json(self):
        return json.dumps(self.to_dict(), sort_keys=True)

    @classmethod
    def from_json(cls, text):
        return cls(**json.loads(text))              # host ka __init__ keyword args se match kare

class User(JsonMixin):
    def __init__(self, name, age):
        self.name, self.age = name, age

class Product(JsonMixin):
    def __init__(self, title, price):
        self.title, self.price = title, price

u = User("Amit", 25)
print(u.to_json())                                  # Output: {"age": 25, "name": "Amit"}
print(Product("Pen", 10).to_json())                 # Output: {"price": 10, "title": "Pen"}
u2 = User.from_json('{"name": "Riya", "age": 22}')
print(u2.name, u2.age)                              # Output: Riya 22
# Ek jagah code, kai classes. User aur Product ko "IS-A JsonMixin" nahi, "CAN-DO JSON" samjho.

# ------------------------------------------------------------
# 3.2 Comparison / ordering
# ------------------------------------------------------------
# Host ko sirf ek key batani hai (_cmp_key), baaki __lt__, __le__, __gt__, __ge__, __eq__ mixin de.
class ComparableMixin:
    def _cmp_key(self):
        raise NotImplementedError("host ko _cmp_key() define karna hoga")

    def __eq__(self, other): return self._cmp_key() == other._cmp_key()
    def __lt__(self, other): return self._cmp_key() < other._cmp_key()
    def __le__(self, other): return self._cmp_key() <= other._cmp_key()
    def __gt__(self, other): return self._cmp_key() > other._cmp_key()
    def __ge__(self, other): return self._cmp_key() >= other._cmp_key()
    __hash__ = object.__hash__                      # __eq__ define karne par hash hat jata hai, wapas rakha

class Version(ComparableMixin):
    def __init__(self, major, minor):
        self.major, self.minor = major, minor
    def _cmp_key(self):
        return (self.major, self.minor)
    def __repr__(self): return f"v{self.major}.{self.minor}"

v1, v2, v3 = Version(1, 5), Version(2, 0), Version(1, 10)
print(v1 < v2, v1 < v3, v2 >= v3)                   # Output: True True True
print(sorted([v2, v1, v3]))                         # Output: [v1.5, v1.10, v2.0]
print(max(v1, v2, v3))                              # Output: v2.0

# Std lib ka ready tareeka: functools.total_ordering (class decorator, sirf __eq__ + ek aur chahiye)
from functools import total_ordering

@total_ordering
class Money:
    def __init__(self, amt): self.amt = amt
    def __eq__(self, o): return self.amt == o.amt
    def __lt__(self, o): return self.amt < o.amt
    def __repr__(self): return f"Rs{self.amt}"

print(Money(5) <= Money(9), Money(5) >= Money(9), sorted([Money(9), Money(1)]))
# Output: True False [Rs1, Rs9]

# ------------------------------------------------------------
# 3.3 Logging / repr
# ------------------------------------------------------------
class ReprMixin:
    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in vars(self).items())
        return f"{type(self).__name__}({fields})"

class LogMixin:
    def log(self, msg):
        line = f"[{type(self).__name__}] {msg}"
        self.__dict__.setdefault("_log_lines", []).append(line)
        return line

class Order(ReprMixin, LogMixin):                   # do mixins, koi base nahi
    def __init__(self, id_, total):
        self.id, self.total = id_, total

    def pay(self):
        return self.log(f"order {self.id} paid {self.total}")

o = Order(7, 500)
print(o)                                            # Output: Order(id=7, total=500)
print(o.pay())                                      # Output: [Order] order 7 paid 500
print(o._log_lines)                                 # Output: ['[Order] order 7 paid 500']
# Dhyan: ReprMixin ka repr `vars(self)` me _log_lines bhi dikhata jab log chal chuka; (mixin state ka asar).
print(o)                                            # Output: Order(id=7, total=500, _log_lines=['[Order] order 7 paid 500'])

# ------------------------------------------------------------
# 3.4 Timestamps, validation
# ------------------------------------------------------------
import itertools
_clock = itertools.count(1)                         # naqli clock (deterministic test ke liye)

class TimestampMixin:
    def touch(self):
        self.updated_at = next(_clock)
    def _init_timestamps(self):
        self.created_at = self.updated_at = next(_clock)

class ValidateMixin:
    required = ()                                   # host batata hai kaun si fields zaruri
    def validate(self):
        missing = [f for f in self.required if not getattr(self, f, None)]
        if missing:
            raise ValueError(f"missing fields: {', '.join(missing)}")
        return True

class Article(TimestampMixin, ValidateMixin, JsonMixin):
    required = ("title", "body")

    def __init__(self, title, body):
        self.title, self.body = title, body
        self._init_timestamps()

art = Article("Intro", "Hello")
print(art.created_at, art.updated_at)               # Output: 1 1
art.touch()
print(art.updated_at, art.created_at)               # Output: 2 1
print(art.validate())                               # Output: True
print(art.to_json())                                # Output: {"body": "Hello", "created_at": 1, "title": "Intro", "updated_at": 2}
try:
    Article("", "x").validate()
except ValueError as e:
    print(e)                                        # Output: missing fields: title
# Article ne teen alag behaviours (timestamps, validation, json) mix kiye; har ek ek chhoti class me.


# ============================================================
# 4. Cooperative super() (mixins me __init__ aur methods)
# ============================================================

# Mixin ko apne __init__ ya method me super() call karna chahiye taaki chain me baaki mixins/base bhi chalein.
# Bina super() ke chain toot jati hai.

class AuditMixin:
    def save(self):
        self.audit = getattr(self, "audit", []) + ["audit"]
        return super().save()                       # agle (mixin ya base) ko bhi chalne do

class CacheMixin:
    def save(self):
        self.cached = True
        return super().save()

class Model:
    def save(self):
        return "saved"

class Doc(AuditMixin, CacheMixin, Model): pass

d = Doc()
print(d.save(), d.audit, d.cached)                  # Output: saved ['audit'] True
print([k.__name__ for k in Doc.__mro__])            # Output: ['Doc', 'AuditMixin', 'CacheMixin', 'Model', 'object']
# MRO ke hisaab se: Audit.save -> Cache.save -> Model.save. Har ek ne super() se aage bheja.

# Super bhoole to:
class BrokenMixin:
    def save(self):
        self.broken = True
        return "broken-saved"                       # super() nahi bulaya, chain yahin ruk gayi

class Doc2(BrokenMixin, CacheMixin, Model): pass
d2 = Doc2()
print(d2.save(), hasattr(d2, "cached"))             # Output: broken-saved False   (CacheMixin aur Model ka save kabhi nahi chala)

# __init__ me cooperative: **kwargs forward karo
class NameMixin:
    def __init__(self, *args, name="unnamed", **kwargs):
        super().__init__(*args, **kwargs)           # baaki ko bhi
        self.name = name

class ColorMixin:
    def __init__(self, *args, color="black", **kwargs):
        super().__init__(*args, **kwargs)
        self.color = color

class Shape:
    def __init__(self, sides=0):
        self.sides = sides

class Triangle(NameMixin, ColorMixin, Shape): pass

t = Triangle(sides=3, name="tri", color="red")
print(t.sides, t.name, t.color)                     # Output: 3 tri red
print(Triangle(sides=3).name, Triangle(sides=3).color)       # Output: unnamed black
# Har mixin apna kwarg khaata hai, baaki **kwargs aage bhejta hai. (Mixins me __init__ kam hi rakho; zyada ho to
# composition behtar.)


# ============================================================
# 5. Mixin vs Inheritance vs Composition vs Decorator
# ============================================================

# | Point            | Mixin                        | Normal inheritance      | Composition (HAS-A)       | Decorator (GoF)            |
# |------------------|------------------------------|-------------------------|---------------------------|----------------------------|
# | Relationship     | "CAN-DO" (behaviour mix)     | "IS-A" (specialization) | "HAS-A" (delegate)        | Wrap + same interface      |
# | Kab lagta        | Class definition time        | Class definition time   | Runtime (object ke andar) | Runtime (per object)       |
# | Kitne combine    | Kai mixins ek class me       | Aam taur par ek parent  | Kai components rakh sakte | Kai decorators stack       |
# | State            | Kam / host par depend        | Poora parent state      | Alag object ka apna state | Wrapped object ka          |
# | Coupling         | Medium (MRO/attribute names) | Zyada (parent se bandha)| Kam (interface se)        | Kam                        |
# | Runtime badalna  | Nahi                         | Nahi                    | Haan (component swap)     | Haan (wrap/unwrap)         |
# | Python me aam    | Haan (chhote behaviours)     | Haan                    | Haan ("prefer composition")| Haan (@decorator)         |
#
# Ek line: Mixin = "class me behaviour milao (inheritance se)". Composition = "behaviour ko object ke andar rakho
#          aur delegate karo". Decorator = "object ko wrap karo". Mixin sabse tez/simple par sabse zyada coupling.
#
# Kab Mixin, kab Composition?
#   Mixin       : chhota, stateless/limited-state behaviour jo host ke self.x par chalta (to_json, compare, repr)
#   Composition : behaviour ka apna state/lifecycle hai ya runtime pe badalna hai (cache object, logger,
#                 strategy). "Favor composition over inheritance."

# Side by side: logging ko teen tareeke se
class WithMixin(LogMixin):                          # Mixin
    def run(self): return self.log("run")

class Logger:                                       # Composition
    def __init__(self): self.lines = []
    def log(self, msg): self.lines.append(msg); return msg

class WithComposition:
    def __init__(self, logger: Logger): self.logger = logger
    def run(self): return self.logger.log("run")

print(WithMixin().run())                            # Output: [WithMixin] run
print(WithComposition(Logger()).run())              # Output: run
# Mixin: simple, self.log(). Composition: logger swap kar sakte ho (file logger / fake test logger) bina class badle.


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 Django class-based views mixins (mini simulation)
# ------------------------------------------------------------
# Django me LoginRequiredMixin, PermissionRequiredMixin, FormMixin, SingleObjectMixin... `class MyView(LoginRequiredMixin, DetailView)`.
# Mixin pehle (left), base view baad me: mixin dispatch() me check karke super().dispatch() ko bulata hai.
class View:
    def dispatch(self, request):
        return f"200 OK for {request['path']}"

class LoginRequiredMixin:
    def dispatch(self, request):
        if not request.get("user"):
            return "302 redirect to /login"
        return super().dispatch(request)            # login ho to aage

class PermissionRequiredMixin:
    permission = None
    def dispatch(self, request):
        if self.permission not in request.get("perms", []):
            return "403 Forbidden"
        return super().dispatch(request)

class DashboardView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission = "view_dashboard"

dv = DashboardView()
print(dv.dispatch({"path": "/dash"}))                                           # Output: 302 redirect to /login
print(dv.dispatch({"path": "/dash", "user": "amit"}))                           # Output: 403 Forbidden
print(dv.dispatch({"path": "/dash", "user": "amit", "perms": ["view_dashboard"]}))     # Output: 200 OK for /dash
print([k.__name__ for k in DashboardView.__mro__][:4])
# Output: ['DashboardView', 'LoginRequiredMixin', 'PermissionRequiredMixin', 'View']
# Order matters: pehle login check, phir permission, phir view. Mixin ka order = checks ka order (decorator stacking jaisa).

# ------------------------------------------------------------
# 6.2 Serialization mixins (marshmallow / pydantic jaisa)
# ------------------------------------------------------------
# Kai ORMs/serializers me `SerializerMixin` (to_dict, from_dict) models me mix hoti hai (SQLAlchemy-serializer,
# Django `model_to_dict`). Upar JsonMixin wahi hai. Nested objects ke liye recursion:
class NestedDictMixin:
    def to_dict(self):
        out = {}
        for k, v in vars(self).items():
            if k.startswith("_"):
                continue
            if isinstance(v, NestedDictMixin):
                out[k] = v.to_dict()
            elif isinstance(v, list):
                out[k] = [i.to_dict() if isinstance(i, NestedDictMixin) else i for i in v]
            else:
                out[k] = v
        return out

class Address(NestedDictMixin):
    def __init__(self, city): self.city = city

class Customer(NestedDictMixin):
    def __init__(self, name, address, tags):
        self.name, self.address, self.tags = name, address, tags

cust = Customer("Amit", Address("Delhi"), ["vip", "early"])
print(cust.to_dict())                               # Output: {'name': 'Amit', 'address': {'city': 'Delhi'}, 'tags': ['vip', 'early']}

# ------------------------------------------------------------
# 6.3 Std lib: socketserver.ThreadingMixIn, collections.abc, enum, total_ordering
# ------------------------------------------------------------
# (a) socketserver.ThreadingMixIn: server me `ThreadingMixIn` mix karo to har request alag thread me.
#       class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer): pass
import socketserver
print([k.__name__ for k in
       type("ThreadedTCP", (socketserver.ThreadingMixIn, socketserver.TCPServer), {}).__mro__][:3])
# Output: ['ThreadedTCP', 'ThreadingMixIn', 'TCPServer']

# (b) collections.abc: abstract methods (__getitem__, __len__) define karo, baaki "mixin methods" free milte hain.
from collections.abc import Mapping

class FrozenConfig(Mapping):                        # sirf 3 methods likhe
    def __init__(self, **kw): self._d = dict(kw)
    def __getitem__(self, k): return self._d[k]
    def __iter__(self): return iter(self._d)
    def __len__(self): return len(self._d)

fc = FrozenConfig(a=1, b=2)
print(list(fc.keys()), list(fc.items()), fc.get("z", "none"), "a" in fc)
# Output: ['a', 'b'] [('a', 1), ('b', 2)] none True
# keys(), items(), values(), get(), __contains__, __eq__: Mapping ke mixin methods the, humne nahi likhe.

# (c) enum me mixin type: class Color(str, Enum) = str ka behaviour Enum me mix
from enum import Enum

class Status(str, Enum):                            # str mixin
    ACTIVE = "active"
    INACTIVE = "inactive"

print(Status.ACTIVE == "active", Status.ACTIVE.upper(), isinstance(Status.ACTIVE, str))
# Output: True ACTIVE True
print(json.dumps({"s": Status.ACTIVE}))             # Output: {"s": "active"}      (str mixin ki wajah se JSON me seedha)

# (d) total_ordering (3.2 me): class decorator se mixin jaisa kaam.

# ------------------------------------------------------------
# 6.4 Logging mixins
# ------------------------------------------------------------
# `self.logger` har class me: mixin se class-naam wala logger.
import logging
import io

buf = io.StringIO()
handler = logging.StreamHandler(buf)
handler.setFormatter(logging.Formatter("%(name)s | %(message)s"))
root = logging.getLogger("mixin-demo")
root.setLevel(logging.INFO); root.addHandler(handler); root.propagate = False

class LoggerMixin:
    @property
    def logger(self):
        return logging.getLogger(f"mixin-demo.{type(self).__name__}")

class PaymentService(LoggerMixin):
    def charge(self, amt):
        self.logger.info("charging %s", amt)
        return amt

class EmailService(LoggerMixin):
    def send(self, to):
        self.logger.info("sending to %s", to)

PaymentService().charge(100)
EmailService().send("amit")
print(buf.getvalue().strip().splitlines())
# Output: ['mixin-demo.PaymentService | charging 100', 'mixin-demo.EmailService | sending to amit']
# Har class ko apna named logger, ek hi mixin se.


# ============================================================
# 7. Pitfalls (diamond, name clash, state, testing)
# ============================================================

# --- 7.1 Name clash: do mixins me same naam ka method ---
class M1:
    def hello(self): return "M1"
class M2:
    def hello(self): return "M2"
class Host(M1, M2): pass
print(Host().hello())                               # Output: M1        (MRO me M1 pehle: M2 chupchap dab gaya)

# --- 7.2 Diamond (dono mixin same base se): MRO C3 sambhalta hai, par super() sahi chahiye ---
class Root:
    def go(self): return ["Root"]
class Left(Root):
    def go(self): return ["Left"] + super().go()
class Right(Root):
    def go(self): return ["Right"] + super().go()
class Bottom(Left, Right):
    def go(self): return ["Bottom"] + super().go()

print(Bottom().go())                                # Output: ['Bottom', 'Left', 'Right', 'Root']    (Root ek hi baar)
print([k.__name__ for k in Bottom.__mro__])         # Output: ['Bottom', 'Left', 'Right', 'Root', 'object']

# --- 7.3 Mixin ko host ke attribute par depend karna: clearly document / check karo ---
class NeedsNameMixin:
    def hello(self):
        return f"hello {self.name}"                 # host me `name` hona zaroori

class GoodHost(NeedsNameMixin):
    name = "amit"

class BadHost(NeedsNameMixin): pass

print(GoodHost().hello())                           # Output: hello amit
try:
    BadHost().hello()
except AttributeError as e:
    print("AttributeError:", e)                     # Output: AttributeError: 'BadHost' object has no attribute 'name'
# Behtar: abstract/NotImplementedError ya typing.Protocol se "host me ye hona chahiye" batao.

# --- 7.4 Mixin ko akele instantiate/test karna ---
# Mixin ko akele test karna ho to ek chhoti dummy host banao:
class DummyHost(JsonMixin):
    def __init__(self): self.x, self.y = 1, 2

print(DummyHost().to_json())                        # Output: {"x": 1, "y": 2}

# --- 7.5 Mixin me state: unique naam rakho (_log_lines jaisa), ya state mat rakho ---
# Do mixin ek hi attribute naam (self.cache) use karein to takrate hain.

# --- 7.6 Tab dikkat jab mixin badhte jayein: 6-7 mixins ki MRO padhna mushkil (design smell) ---
class Overloaded(ReprMixin, LogMixin, TimestampMixin, ValidateMixin, JsonMixin, ComparableMixin): pass
print(len(Overloaded.__mro__))                      # Output: 9       (6 mixins + DictMixin + Overloaded + object)
# Itne mixins = shayad class bahut kuch kar rahi hai (SRP) ya composition behtar hoga.


# ============================================================
# 8. UML diagram
# ============================================================

#      +-----------+     +------------+     +-----------------+
#      | JsonMixin |     | LogMixin   |     | TimestampMixin  |      (chhote, focused behaviours)
#      +-----------+     +------------+     +-----------------+
#      | to_json() |     | log()      |     | touch()         |
#      +-----------+     +------------+     +-----------------+
#            ^                 ^                    ^
#            |                 |                    |
#            +-----------------+--------------------+
#                              |   (multiple inheritance: mix)
#                       +--------------+      +-----------+
#                       |     User     |----->|   Base    |   (host: asli IS-A parent)
#                       +--------------+      +-----------+
#                       | + own methods|
#                       +--------------+
#
#      class User(JsonMixin, LogMixin, TimestampMixin, Base)
#      MRO: User -> JsonMixin -> LogMixin -> TimestampMixin -> Base -> object
#
# Mermaid:
mermaid_mixin = """
classDiagram
    class JsonMixin {
        +to_json()
    }
    class LogMixin {
        +log(msg)
    }
    class TimestampMixin {
        +touch()
    }
    class Base
    class User
    JsonMixin <|-- User
    LogMixin <|-- User
    TimestampMixin <|-- User
    Base <|-- User
"""
print(mermaid_mixin.strip().splitlines()[0])        # Output: classDiagram

# Flow:  class banate waqt mixins inherit -> user.to_json() -> JsonMixin ka method, self (User) ke attributes par chalta


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Code reuse bina duplication: ek behaviour, kai unrelated classes
#   2. Single Responsibility: har mixin ek chhota kaam
#   3. Flexible composition of behaviour (class definition time): jo chahiye wahi mix karo
#   4. God base class se bachav (zarurat wale behaviours hi)
#   5. Python me natural (multiple inheritance + MRO built-in), boilerplate kam
#   6. Std lib/frameworks me aam (Django CBV, socketserver, collections.abc), familiar idiom
#
# --- Nuksan ---
#   1. Coupling: mixin host ke attribute naam/MRO par chhupi nirbhar (fragile)
#   2. MRO ka order jaanna padta hai; galat order = galat behaviour (silent)
#   3. Name clashes (do mixins same method/attribute naam)
#   4. Diamond / super() cooperation ki complexity; chain toot sakti hai
#   5. Zyada mixins = padhna/debug mushkil (kaunsa method kahan se aaya)
#   6. Runtime pe badal nahi sakte (static, class level)
#   7. Testing: mixin akele nahi, host chahiye (dummy host)
#   8. "IS-A" nahi hota: inheritance ka misuse (type hierarchy gandi)
#
# --- Kab USE karein ---
#   [ok] Chhota, focused behaviour jo kai unrelated classes ko chahiye (serialize, compare, log, timestamps)
#   [ok] Behaviour host ke self attributes par chale, aur state kam/koi nahi
#   [ok] Framework hooks jahan MRO se chain banana (dispatch checks, Django CBV)
#   [ok] Python std lib/framework ki convention follow karni hai (ThreadingMixIn, Mapping)
#
# --- Kab NAHI karein ---
#   [x] Behaviour ka apna state/lifecycle hai ya runtime pe badalna hai -> Composition / Strategy / Decorator
#   [x] Mixins 5-6 se zyada ya unme apas me dependency -> design badlo (composition)
#   [x] Behaviour per-object wrap karna hai (runtime) -> Decorator (file 36)
#   [x] Do mixins me same naam ka kaam (conflict) -> composition
#   [x] Interface chahiye, implementation host decide kare -> ABC / Protocol
#   [x] Simple function kaafi (stateless utility) -> module-level function


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Mixin ko base ke BAAD likhna (`class C(Base, Mixin)`): mixin ka override chalega hi nahi
#   2. Mixin me super() na bulana (chain toot jati: baaki mixins/base ka kaam nahi chalta)
#   3. Mixin ko akele instantiate karna / host ke bina use karna
#   4. Mixin me bahut saara state / __init__ (constructor MRO ka jhamela)
#   5. Do mixins me same method/attribute naam (name clash)
#   6. Host ke attribute par chhupi nirbhar (document nahi, error runtime pe)
#   7. 6-7 mixins ki lambi chain (MRO padhna mushkil, design smell)
#   8. Mixin ko "IS-A" ki tarah model karna (Mixin "CAN-DO" hai)
#   9. __eq__ define karke __hash__ bhool jana (ComparableMixin me)
#   10. Mixin ko Decorator/Composition ka replacement samajhna (runtime swap nahi hota)
#   11. Mixin me host ki private details (self._x) par nirbhar
#   12. Django me mixins ka order galat (LoginRequiredMixin aakhir me: login check nahi chalta)
#
# Interview Q&A:
#   Q1. Mixin kya hai?
#       A: Chhoti, focused class jo ek behaviour deti hai aur multiple inheritance se doosri classes me "mix"
#          hoti hai, bina IS-A relationship ke; akele use ke liye nahi.
#
#   Q2. Mixin aur normal inheritance me farak?
#       A: Normal inheritance "IS-A" (specialization). Mixin "CAN-DO" (reusable behaviour), akele instantiate
#          nahi hota, aur ek class me kai mixins mil sakte hain.
#
#   Q3. MRO kya hai? Mixin order kyun matter?
#       A: Method Resolution Order (C3): methods dhoondhne ka order. Mixin ko base se pehle likho taaki uska
#          method base ko override/extend (super() se) kare. Order badla to behaviour badla.
#
#   Q4. super() mixins me kyun zaroori?
#       A: Cooperative multiple inheritance: har class super() se MRO ke agle ko bulaye, taaki sab mixins/base
#          ka kaam chale (chain na tute).
#
#   Q5. Mixin aur Composition me farak? Kab kaunsa?
#       A: Mixin: inheritance, static, simple, coupling zyada. Composition: HAS-A, runtime swap, alag
#          state/lifecycle. "Favor composition over inheritance"; chhote stateless behaviour ke liye mixin.
#
#   Q6. Mixin aur Decorator (GoF) me farak?
#       A: Mixin class-level (definition time) behaviour jodta. Decorator object ko runtime pe wrap karta (per-object,
#          stack). (Python @decorator function-level hai.)
#
#   Q7. Mixin aur Abstract Base Class (ABC) me farak?
#       A: ABC contract (abstract methods) batata. Mixin concrete behaviour deta. Kai baar saath: collections.abc
#          me abstract methods + mixin methods dono.
#
#   Q8. Real-world examples?
#       A: Django LoginRequiredMixin/FormMixin, socketserver.ThreadingMixIn, collections.abc.Mapping mixin methods,
#          enum str/int mixin, serializer mixins, logging mixins.
#
#   Q9. Diamond problem kya hai, Python me kaise?
#       A: Do parents ka ek hi base. Python C3 MRO use karta hai, base ek hi baar aata; super() ko cooperative
#          likhna zaruri.
#
#   Q10. Mixin ke nuksan?
#        A: Coupling/MRO fragility, name clashes, zyada mixins se complexity, runtime change nahi, testing me host chahiye.
#
#   Q11. Mixin ko test kaise karte hain?
#        A: Ek chhoti dummy host class banao jo mixin ko inherit kare aur chahiye attributes de.
#
#   Q12. Mixin ka naam me "Mixin" kyun?
#        A: Convention: dikhe ki ye akeli class nahi, mix hone ke liye hai (readability, tooling).


# ============================================================
# Quick Comparison
# ============================================================

# Mixin       -> class-level behaviour mix (multiple inheritance), "CAN-DO"
# Inheritance -> "IS-A" specialization
# Composition -> "HAS-A", runtime swap, delegate
# Decorator   -> object ko wrap (runtime, per-object)
# ABC/Protocol-> contract (interface), Mixin -> implementation
# Trait (Rust/Scala/PHP) -> Mixin jaisa concept (language-level)
#
# Mixin = "toppings: kisi bhi pizza pe"


# ============================================================
# Quick Revision
# ============================================================

# Mixin
#     -> chhoti focused behaviour class, multiple inheritance se mix, "CAN-DO"
#
# Rules
#     -> ek behaviour, "Mixin" suffix, base se PEHLE likho, kam state, super() cooperate
#
# MRO
#     -> C3 linearization: Class.__mro__; left se right, base last
#
# Common mixins
#     -> JsonMixin, ComparableMixin (ya total_ordering), ReprMixin, LogMixin, TimestampMixin, ValidateMixin
#
# Dhyan
#     -> order, super() chain, name clash, host dependency, zyada mixins = smell
#
# Real-world
#     -> Django CBV mixins, ThreadingMixIn, collections.abc.Mapping, enum str mixin
#
# vs Composition / Decorator
#     -> static class-level inheritance vs runtime delegate/wrap
#
# Principles
#     -> SRP, code reuse (DRY); careful: coupling


# ============================================================
# Easy Memory Trick
# ============================================================

# Mixin          -> "TOPPING: KISI BHI PIZZA PE (CAN-DO)"
# Order          -> "MIXIN PEHLE, BASE BAAD ME"
# MRO            -> "LEFT SE RIGHT, BASE AAKHIR"
# super()        -> "CHAIN MAT TODO"
# Zyada mixins   -> "6+ = SMELL, COMPOSITION SOCHO"
# vs Decorator   -> "MIXIN = CLASS-LEVEL, DECORATOR = OBJECT/RUNTIME"
# Test           -> "DUMMY HOST BANAO"
# Django         -> "LoginRequiredMixin PEHLE"
