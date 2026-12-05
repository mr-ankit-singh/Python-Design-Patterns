# Structural Patterns Comparison: Adapter vs Facade vs Proxy vs Decorator vs Bridge vs Composite
# (+ Flyweight, Module, Mixin, Private Class Data, Front Controller, Extension Object)

# Intent (maqsad):
#   Structural patterns "objects/classes ko JODNE ke tareeke" hain. Dikhne me kai (Adapter, Decorator, Proxy,
#   Facade) ek jaise lagte hain: sab "wrapper + forward". Farak INTENT (maqsad) me hai.
#   Is file me SAME starting point (ek Service) par har pattern lagake dekhenge ki wo kya badalta hai,
#   side by side farak samjhenge, aur seekhenge ki KAB KAUNSA chunna hai.
#
# Real life: Ek TV ke aas paas ke alag-alag cheezein.
#   Adapter   : HDMI-to-VGA converter (plug badla)
#   Decorator : TV pe screen guard + cover (TV wahi, upar se layers)
#   Proxy     : TV ka parental-lock / remote (access control)
#   Facade    : "Movie mode" button (lights + TV + sound ek click me)
#   Composite : Home theater system: TV, speakers, aur "sub-system" bhi ek hi tarah se on/off
#   Bridge    : Remote (basic/advanced) x TV (Sony/LG): koi bhi remote koi bhi TV
#   Flyweight : Lakhon pixels ke liye ek hi color palette
#
# Sawaal jo har pattern ka jawab hai: "kya badalna hai?" Interface? Behaviour? Access? Complexity? Structure?

'''
  1. Intent aur Problem (structural ke 6 sawaal)
  2. Ek hi starting point, har pattern se (side by side code)
     2.1 Adapter
     2.2 Decorator
     2.3 Proxy
     2.4 Facade
     2.5 Composite
     2.6 Bridge
     2.7 Flyweight
  3. Poori comparison table
  4. Kab kaunsa? (decision guide + chaalu chooser function)
  5. Confusing jodiyan (A vs B)
     5.1 Adapter vs Facade
     5.2 Decorator vs Proxy
     5.3 Adapter vs Bridge vs Strategy
     5.4 Composite vs Decorator
     5.5 Decorator vs Mixin
     5.6 Facade vs Mediator
  6. Patterns ek doosre ke saath (combinations)
  7. Python me kaun kitna lagta hai
  8. Scenario practice (problem -> pattern)
  9. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# Structural patterns ke 6 mukhya sawaal. Har pattern kisi ek ka jawab hai:
#
#   Sawaal                                                    Pattern
#   --------------------------------------------------------  -----------------------------
#   1. Interface incompatible hai, JODNA hai                  Adapter
#   2. Behaviour/responsibility JODNI hai (same interface)    Decorator
#   3. ACCESS control / lazy / cache / remote (same interface) Proxy
#   4. Kai classes ki complexity chhupa ke SIMPLE interface   Facade
#   5. TREE: single aur group ek tarah treat                  Composite
#   6. Do dimensions ALAG rakhne (M x N -> M + N)             Bridge
#   (extra)
#   7. Lakhon similar objects ki memory bachani (share)       Flyweight
#   8. Namespace + Singleton + Facade (Python built-in)       Module
#   9. Chhota behaviour class me mix (CAN-DO)                 Mixin
#  10. Data ko lock-box me (immutable, controlled access)     Private Class Data
#  11. Saari requests ek entry point                          Front Controller
#  12. Object ko baad me extensions jodna (query karke)       Extension Object
#
# Aam galti: Adapter, Decorator, Proxy, Facade ko ek jaisa samajhna, kyunki code (wrapper + forward) ek jaisa dikhta hai.
# Pehle "kya badal raha hai?" socho: INTERFACE, BEHAVIOUR, ACCESS ya COMPLEXITY. Phir pattern chuno.


# ============================================================
# 2. Ek hi starting point, har pattern se
# ============================================================

# Starting point: ek "Notifier" service jo email bhejti hai (Target interface: send(msg) -> str).

from abc import ABC, abstractmethod

class Notifier(ABC):                                # common interface (Subject/Component/Target)
    @abstractmethod
    def send(self, msg: str) -> str: ...

class EmailNotifier(Notifier):                      # asli service
    def send(self, msg): return f"EMAIL: {msg}"

print(EmailNotifier().send("hello"))                # Output: EMAIL: hello

# ------------------------------------------------------------
# 2.1 Adapter: INTERFACE badlo (incompatible ko compatible)
# ------------------------------------------------------------
class LegacySmsGateway:                             # 3rd-party: alag naam, alag arguments
    def push_text(self, number, text, urgent=False):
        return f"SMS[{number}] {'!' if urgent else ''}{text}"

class SmsAdapter(Notifier):                         # Adapter: Notifier interface me badla
    def __init__(self, gateway, number):
        self._g, self._n = gateway, number
    def send(self, msg):
        return self._g.push_text(self._n, msg)      # naam/arguments translate

print(SmsAdapter(LegacySmsGateway(), "99999").send("hello"))    # Output: SMS[99999] hello
# Interface BADLA: client send(msg) bolta, andar push_text(number, text). Behaviour/access nahi badla.

# ------------------------------------------------------------
# 2.2 Decorator: BEHAVIOUR jodo (same interface, wrap, stack)
# ------------------------------------------------------------
class NotifierDecorator(Notifier):
    def __init__(self, inner: Notifier): self._inner = inner
    def send(self, msg): return self._inner.send(msg)

class Uppercase(NotifierDecorator):
    def send(self, msg): return self._inner.send(msg.upper())

class Signature(NotifierDecorator):
    def send(self, msg): return self._inner.send(msg + " -Team")

stacked = Signature(Uppercase(EmailNotifier()))     # stack: client ne chuna kya wrap karna
print(stacked.send("hello"))                        # Output: EMAIL: HELLO -TEAM
print(isinstance(stacked, Notifier))                # Output: True
# Interface SAME (send), BEHAVIOUR badha (upper + signature). Client ne decorators chune aur stack kiye.
# Order: bahar wala (Signature) pehle: msg + ' -Team', phir andar Uppercase use bhi UPPER kar deta (-TEAM).

# ------------------------------------------------------------
# 2.3 Proxy: ACCESS control (same interface, aksar lifecycle khud sambhalta)
# ------------------------------------------------------------
class NotifierProxy(Notifier):                      # lazy + rate-limit
    def __init__(self, limit):
        self._real = None                           # asli abhi bana hi nahi (lazy)
        self._limit, self._count = limit, 0

    def send(self, msg):
        if self._count >= self._limit:
            return "BLOCKED: rate limit"            # access control
        if self._real is None:
            self._real = EmailNotifier()            # lifecycle proxy ke haath me (client ne nahi diya)
        self._count += 1
        return self._real.send(msg)

px = NotifierProxy(limit=2)
print(px.send("a"), "|", px.send("b"), "|", px.send("c"))
# Output: EMAIL: a | EMAIL: b | BLOCKED: rate limit
# Interface SAME. Output ka content nahi badla, bas KAB/KISE jaane diya wo control hua. Asli proxy ne khud banaya.

# ------------------------------------------------------------
# 2.4 Facade: COMPLEXITY chhupao (kai classes ke upar naya simple interface)
# ------------------------------------------------------------
class TemplateEngine:
    def render(self, name, data): return f"Dear {data['user']}, {name} ready."
class Validator:
    def check(self, user): 
        if not user: raise ValueError("user missing")
class AuditLog:
    def __init__(self): self.rows = []
    def add(self, row): self.rows.append(row)

class NotificationFacade:                           # NAYA simple interface: notify_user(user, event)
    def __init__(self):
        self.engine, self.validator, self.audit = TemplateEngine(), Validator(), AuditLog()
        self.channel = EmailNotifier()
    def notify_user(self, user, event):
        self.validator.check(user)
        text = self.engine.render(event, {"user": user})
        result = self.channel.send(text)
        self.audit.add((user, event))
        return result

facade = NotificationFacade()
print(facade.notify_user("Amit", "report"))         # Output: EMAIL: Dear Amit, report ready.
print(facade.audit.rows)                            # Output: [('Amit', 'report')]
# 4 classes ka flow ek call me. Interface NAYA (notify_user), Notifier jaisa nahi. Complexity chhupi.

# ------------------------------------------------------------
# 2.5 Composite: STRUCTURE (tree, single aur group same)
# ------------------------------------------------------------
class NotifierGroup(Notifier):                      # composite: Notifier jo kai Notifiers ko hold kare
    def __init__(self, *members): self.members = list(members)
    def add(self, n): self.members.append(n)
    def send(self, msg): return " & ".join(m.send(msg) for m in self.members)

group = NotifierGroup(EmailNotifier(), SmsAdapter(LegacySmsGateway(), "99999"))
nested = NotifierGroup(group, EmailNotifier())      # group ke andar group
print(nested.send("hi"))                            # Output: EMAIL: hi & SMS[99999] hi & EMAIL: hi
# Client ko pata nahi ek notifier hai ya paanch: sab Notifier. Operation sab bachchon ko delegate hua.

# ------------------------------------------------------------
# 2.6 Bridge: do DIMENSIONS alag (M x N -> M + N)
# ------------------------------------------------------------
# Dimension 1: message type (Alert, Reminder). Dimension 2: channel (Email, Sms). 2 + 2 classes, 4 combos.
class Channel(ABC):
    @abstractmethod
    def deliver(self, text: str) -> str: ...
class EmailChannel(Channel):
    def deliver(self, text): return f"EMAIL: {text}"
class SmsChannel(Channel):
    def deliver(self, text): return f"SMS: {text}"

class Message:                                      # Abstraction
    def __init__(self, channel: Channel): self.channel = channel
    def send(self, body): raise NotImplementedError
class Alert(Message):
    def send(self, body): return self.channel.deliver(f"ALERT {body.upper()}")
class Reminder(Message):
    def send(self, body): return self.channel.deliver(f"reminder: {body}")

for msg_cls in (Alert, Reminder):
    for ch in (EmailChannel(), SmsChannel()):
        print(msg_cls(ch).send("pay bill"))
# Output:
# EMAIL: ALERT PAY BILL
# SMS: ALERT PAY BILL
# EMAIL: reminder: pay bill
# SMS: reminder: pay bill
# 2 types x 2 channels = 4 combos, par classes 2 + 2. Abstraction (Message) aur implementor (Channel) alag badhte hain.

# ------------------------------------------------------------
# 2.7 Flyweight: MEMORY (lakhon similar objects, shared state)
# ------------------------------------------------------------
class TemplateStyle:                                # shared, immutable (intrinsic)
    __slots__ = ("name", "html")
    def __init__(self, name): self.name, self.html = name, f"<html>{name}-layout</html>" * 50

class StyleCache:
    _c = {}
    @classmethod
    def get(cls, name):
        return cls._c.setdefault(name, TemplateStyle(name))

emails = [(f"user{i}", StyleCache.get("promo" if i % 2 else "alert")) for i in range(1000)]    # context: (user, style)
print(len(emails), len(StyleCache._c))              # Output: 1000 2
print(emails[1][1] is emails[3][1])                 # Output: True
# 1000 emails, par bhari template styles sirf 2 (shared). Alag data (user) bahar.


# ============================================================
# 3. Poori comparison table
# ============================================================

# | Pattern          | Kya badalta/karta hai          | Interface         | Wrap karta?   | Kitne objects          | Kab design     |
# |------------------|--------------------------------|-------------------|---------------|------------------------|----------------|
# | Adapter          | Interface CONVERT              | BADALTA hai       | Haan (adaptee)| 1 adaptee              | Aksar BAAD me  |
# | Decorator        | BEHAVIOUR jodna                | SAME              | Haan (chain)  | 1 wrapped (stack)      | Kabhi bhi      |
# | Proxy            | ACCESS control / lazy / remote | SAME              | Haan (real)   | 1 real                 | Design me      |
# | Facade           | COMPLEXITY chhupana            | NAYA (simple)     | Nahi, use karta| KAI subsystem classes | Design me      |
# | Composite        | Tree structure (part-whole)    | SAME (leaf+group) | Bachche hold  | KAI bachche (tree)     | Design me      |
# | Bridge           | Abstraction + Impl ALAG        | Do interface      | Impl hold     | Do hierarchies         | PEHLE (upfront)|
# | Flyweight        | MEMORY (share)                 | SAME/chhota       | Shared state  | Lakhon objects         | Optimization   |
#
# Extra (Python / architectural):
# | Module           | Namespace + Singleton + Facade | -                 | -             | Ek module object       | Python built-in|
# | Mixin            | Behaviour class-level mix      | Host ka interface badhta| Nahi (inherit)| Kai mixins ek class| Class definition|
# | Private Class Data| Data lock-box (immutable)     | Read-only interface| Data holder  | Ek data object         | Design me      |
# | Front Controller | Ek entry point + pipeline      | Request in, response out| Haan (handlers)| Controller + handlers| Architecture   |
# | Extension Object | Baad me extensions, query karke| Subject + extension interfaces| Nahi  | Subject + extensions   | Design me      |
#
# Ek-ek line me:
#   Adapter          -> "PLUG CONVERTER: interface badlo"
#   Decorator        -> "NAYI PARAT: same interface, behaviour jodo"
#   Proxy            -> "DARWAZA: kaun, kab, kaise (access control)"
#   Facade           -> "WAITER: kai kitchens ke upar ek aasan darwaza"
#   Composite        -> "FOLDER/FILE: tree, dono se size() poocho"
#   Bridge           -> "REMOTE x TV: do dimensions, M + N"
#   Flyweight        -> "EK HI BLOCK, HAZAAR JAGAH"
#   Module           -> "PYTHON KA BUILT-IN (namespace + singleton + facade)"
#   Mixin            -> "TOPPING: kisi bhi pizza pe"
#   Private Class Data-> "DATA KA LOCK-BOX"
#   Front Controller -> "MALL KA EK MAIN GATE"
#   Extension Object -> "ACCESSORY JODO, query karke"


# ============================================================
# 4. Kab kaunsa? (decision guide + chaalu chooser function)
# ============================================================

# Decision guide: pehle ye puchho:
#   1. Interface MISMATCH hai (client kuch aur chahta, class kuch aur deti)?       -> Adapter
#   2. Same interface rakh ke EXTRA behaviour jodna hai (logging, cache, toppings)? -> Decorator
#   3. Same interface par ACCESS control/lazy/remote/cache lagana hai?              -> Proxy
#   4. Kai classes ka jhamela hai, client ko simple raasta chahiye?                  -> Facade
#   5. Data tree/hierarchy hai, leaf aur group ek tarah treat?                       -> Composite
#   6. Do dimensions (kya + kaise) ka M x N explosion?                               -> Bridge
#   7. Lakhon similar objects, memory problem (profile karke)?                       -> Flyweight
#   8. Shared config/registry/simple singleton Python me?                            -> Module
#   9. Chhota behaviour kai unrelated classes me chahiye (CAN-DO)?                   -> Mixin
#  10. Data ko immutable/controlled access me rakhna?                                -> Private Class Data
#  11. Kai handlers ke liye common pipeline (auth/log) + ek entry?                   -> Front Controller
#  12. Object ko baad me/plugin se features jodne (query karke)?                     -> Extension Object

def suggest_structural(*,
                       interface_mismatch=False,
                       add_behaviour_same_interface=False,
                       control_access=False,
                       simplify_many_classes=False,
                       tree_part_whole=False,
                       two_dimensions=False,
                       huge_number_similar_objects=False,
                       shared_simple_state_python=False,
                       small_reusable_behaviour=False,
                       immutable_controlled_data=False,
                       single_entry_pipeline=False,
                       plugin_style_features=False):
    picks = []
    if interface_mismatch:              picks.append("Adapter")
    if add_behaviour_same_interface:    picks.append("Decorator")
    if control_access:                  picks.append("Proxy")
    if simplify_many_classes:           picks.append("Facade")
    if tree_part_whole:                 picks.append("Composite")
    if two_dimensions:                  picks.append("Bridge")
    if huge_number_similar_objects:     picks.append("Flyweight")
    if shared_simple_state_python:      picks.append("Module")
    if small_reusable_behaviour:        picks.append("Mixin")
    if immutable_controlled_data:       picks.append("Private Class Data")
    if single_entry_pipeline:           picks.append("Front Controller")
    if plugin_style_features:           picks.append("Extension Object")
    return picks or ["Seedha code (koi structural pattern nahi chahiye)"]

print(suggest_structural())
# Output: ['Seedha code (koi structural pattern nahi chahiye)']
print(suggest_structural(interface_mismatch=True))
# Output: ['Adapter']
print(suggest_structural(add_behaviour_same_interface=True, control_access=True))
# Output: ['Decorator', 'Proxy']
print(suggest_structural(simplify_many_classes=True, single_entry_pipeline=True))
# Output: ['Facade', 'Front Controller']

# Pehle sabse simple (function, module, kwargs, composition). Jab dard aaye (explosion, duplication, mismatch)
# tab pattern. Structural patterns "kaise jodna hai" ke jawab hain, har jagah nahi.


# ============================================================
# 5. Confusing jodiyan (A vs B)
# ============================================================

# ------------------------------------------------------------
# 5.1 Adapter vs Facade
# ------------------------------------------------------------
#   Adapter : ek class ka interface client ke EXPECTED interface me badalta hai (compatibility)
#   Facade  : kai classes ke upar NAYA simple interface deta hai (simplification)
#   Test: "client ne pehle se koi interface tay kiya hua hai jise match karna hai?" haan -> Adapter. Nahi,
#         bas aasaan raasta chahiye -> Facade.

# ------------------------------------------------------------
# 5.2 Decorator vs Proxy
# ------------------------------------------------------------
#   Dono: same interface + wrapper + forward. Fark INTENT aur lifecycle me:
#   Decorator : behaviour/responsibility JODTA hai; wrapped object CLIENT bahar se deta (stack hota)
#   Proxy     : ACCESS control; aksar proxy KHUD asli object banata/sambhalta (lazy), aam taur par ek hi layer
#   Test: "output ya behaviour me kuch naya judta hai?" -> Decorator. "Kaun/kab/kaise access" -> Proxy.

# Side by side, same code shape par alag intent:
class Greeter:
    def hello(self): return "hello"

class UpperDecorator:                               # Decorator: output badla (behaviour juda), object bahar se mila
    def __init__(self, g): self._g = g
    def hello(self): return self._g.hello().upper()

class GatedProxy:                                   # Proxy: output wahi, bas pehle check; asli khud banaya (lazy)
    def __init__(self, allowed): self._allowed, self._real = allowed, None
    def hello(self):
        if not self._allowed: raise PermissionError("denied")
        self._real = self._real or Greeter()
        return self._real.hello()

print(UpperDecorator(Greeter()).hello(), GatedProxy(True).hello())     # Output: HELLO hello

# ------------------------------------------------------------
# 5.3 Adapter vs Bridge vs Strategy
# ------------------------------------------------------------
#   Adapter : BAAD me, pehle se bane alag classes ko jodta hai
#   Bridge  : PEHLE se, do dimensions (abstraction + implementation) ko alag hierarchies me rakhta hai
#   Strategy: ek context ka ek algorithm bahar se swap (chhota, ek behaviour)
#   Structure (HAS-A + interface) Bridge/Strategy ka lagbhag same; fark scale aur intent me.

# ------------------------------------------------------------
# 5.4 Composite vs Decorator
# ------------------------------------------------------------
#   Dono recursive composition. Composite: ek parent ke KAI bachche (tree), operation sab ko delegate karke
#   COMBINE. Decorator: ek hi wrapped object (chain), behaviour JODTA, combine nahi.
#   Test: "kai bachche (n)?" -> Composite. "ek wrapped (1)?" -> Decorator.

# ------------------------------------------------------------
# 5.5 Decorator vs Mixin
# ------------------------------------------------------------
#   Decorator : composition, runtime, per-object (wrap/unwrap kar sakte)
#   Mixin     : inheritance, class definition time, sab instances ke liye (static)
#   Test: "kya ek hi class ke kuch objects ko chahiye, kuch ko nahi, runtime pe?" -> Decorator.
#         "class ke sab objects ko chahiye?" -> Mixin.

# Code me farak:
import json
class JsonMixin:
    def to_json(self): return json.dumps(vars(self), sort_keys=True)

class Item(JsonMixin):                              # Mixin: sab Items ko to_json()
    def __init__(self, n): self.n = n

class LoudNotifier(NotifierDecorator):              # Decorator: sirf us object ko jise wrap kiya
    def send(self, msg): return self._inner.send(msg.upper() + "!!!")

print(Item(5).to_json())                            # Output: {"n": 5}
print(LoudNotifier(EmailNotifier()).send("hi"), "|", EmailNotifier().send("hi"))
# Output: EMAIL: HI!!! | EMAIL: hi    (wrap kiya wala loud, doosra normal: per-object, runtime)

# ------------------------------------------------------------
# 5.6 Facade vs Mediator
# ------------------------------------------------------------
#   Facade  : ek-taraf: client -> facade -> subsystem (subsystem ko facade ka pata nahi)
#   Mediator: do-taraf: colleagues mediator ke through aapas me baat karte (colleagues ko mediator ka pata)
#   (Mediator behavioral pattern hai; yahan sirf comparison ke liye.)


# ============================================================
# 6. Patterns ek doosre ke saath (combinations)
# ============================================================

# ------------------------------------------------------------
# 6.1 Adapter + Facade: facade ke andar adapters
# ------------------------------------------------------------
# NotificationFacade ke andar channel agar vendor SDK ho to SmsAdapter use. Client ko Facade, facade ko Notifier.
class MultiChannelFacade:
    def __init__(self):
        self.channels = [EmailNotifier(), SmsAdapter(LegacySmsGateway(), "99999")]   # adapter andar
    def broadcast(self, msg):
        return [c.send(msg) for c in self.channels]

print(MultiChannelFacade().broadcast("outage"))
# Output: ['EMAIL: outage', 'SMS[99999] outage']

# ------------------------------------------------------------
# 6.2 Decorator + Composite: same interface hone se decorator composite ko bhi wrap kare
# ------------------------------------------------------------
decorated_group = Signature(NotifierGroup(EmailNotifier(), SmsAdapter(LegacySmsGateway(), "1")))
print(decorated_group.send("ok"))                   # Output: EMAIL: ok -Team & SMS[1] ok -Team

# ------------------------------------------------------------
# 6.3 Proxy + Decorator + Real: stack ek hi interface par
# ------------------------------------------------------------
# Rate-limit proxy ke upar signature decorator: Notifier interface hone se sab ek ke upar ek.
chain = Signature(NotifierProxy(limit=1))
print(chain.send("a"), "|", chain.send("b"))        # Output: EMAIL: a -Team | BLOCKED: rate limit

# ------------------------------------------------------------
# 6.4 Composite + Flyweight: tree ke leaves share
# ------------------------------------------------------------
# Forest: Group (Composite) ke andar hazaaron Tree leaves, par TreeType flyweight shared.
class TreeType:
    def __init__(self, name): self.name = name
class TreeLeaf:
    def __init__(self, x, kind): self.x, self.kind = x, kind
    def count(self): return 1
class ForestGroup:
    def __init__(self, *children): self.children = list(children)
    def count(self): return sum(c.count() for c in self.children)

oak = TreeType("oak")
forest = ForestGroup(ForestGroup(*[TreeLeaf(i, oak) for i in range(5)]), TreeLeaf(99, oak))
print(forest.count(), len({id(l.kind) for g in forest.children[:1] for l in g.children}))     # Output: 6 1

# ------------------------------------------------------------
# 6.5 Bridge + Abstract Factory / DI
# ------------------------------------------------------------
# Bridge ka implementor kaunsa ho ye factory/config/DI (file 33) decide kare.
CHANNELS = {"email": EmailChannel, "sms": SmsChannel}
def make_alert(channel_name): return Alert(CHANNELS[channel_name]())
print(make_alert("sms").send("db down"))            # Output: SMS: ALERT DB DOWN

# ------------------------------------------------------------
# 6.6 Module + Facade / Front Controller + Facade
# ------------------------------------------------------------
# Package ka __init__.py = Facade (file 42). Front Controller (file 44) request-level entry; andar services ka
# Facade/service layer.


# ============================================================
# 7. Python me kaun kitna lagta hai
# ============================================================

# | Pattern          | Python me kaisa dikhta hai                                               | Zarurat kitni? |
# |------------------|---------------------------------------------------------------------------|----------------|
# | Adapter          | class, function/lambda, functools.partial/cmp_to_key, __getattr__         | Bahut aam      |
# | Decorator        | @decorator (function), class wrappers, io streams                         | Bahut aam      |
# | Proxy            | __getattr__/__getattribute__, weakref.proxy, descriptors/@property, mock  | Aam            |
# | Facade           | function, module (__init__), class (requests, shutil, subprocess.run)     | Bahut aam      |
# | Composite        | recursive class + generators (yield from), ast/xml.etree/TestSuite        | Aam            |
# | Bridge           | constructor injection (DI), Protocol/ABC implementor, callable            | Kabhi kabhi    |
# | Flyweight        | __slots__, sys.intern, functools.cache, frozen dataclass, small int cache | Built-in/rare  |
# | Module           | module khud (namespace + singleton + facade)                              | Hamesha        |
# | Mixin            | multiple inheritance (ThreadingMixIn, Django CBV mixins)                  | Aam            |
# | Private Class Data| frozen dataclass, _naam, @property, __slots__, MappingProxyType          | Aam            |
# | Front Controller | Django/Flask/FastAPI app + middleware (framework deta hai)                | Framework me   |
# | Extension Object | singledispatch, duck typing, registry/plugins, getattr(obj, x, None)      | Kam (alternatives)|
#
# Rule of thumb: Python me functions/modules/duck typing/decorators se zyadatar kaam ho jata, class-heavy
# Java style tabhi jab interface/state/runtime-swap chahiye.

# Chhote Python roop (ek hi jagah demo):
from functools import wraps, lru_cache, partial
import types

def adapter_fn(fn):                                 # Adapter (function): argument order/units badlo
    return lambda text, number: fn(number, text)

def decorator_fn(fn):                               # Decorator (function): behaviour jodo
    @wraps(fn)
    def w(*a, **k): return f"<{fn(*a, **k)}>"
    return w

push = LegacySmsGateway().push_text
send_sms = adapter_fn(push)                         # (text, number) interface
print(send_sms("hi", "123"))                        # Output: SMS[123] hi

@decorator_fn
def greet(name): return f"hello {name}"
print(greet("amit"))                                # Output: <hello amit>

@lru_cache(maxsize=None)                            # Proxy (caching) function-level
def slow_double(x):
    return x * 2
print(slow_double(4), slow_double(4), slow_double.cache_info().hits)      # Output: 8 8 1

mod = types.SimpleNamespace(VERSION="1.0")          # Module-jaisa namespace/singleton
print(mod.VERSION)                                  # Output: 1.0


# ============================================================
# 8. Scenario practice (problem -> pattern)
# ============================================================

scenarios = [
    ("Naye payment vendor ka SDK alag naam/arguments ka, hamara PaymentProcessor interface same rakhna", "Adapter"),
    ("Har function me logging/timing/retry jodna bina us function ko badle",                              "Decorator"),
    ("Mehenga image tab load ho jab pehli baar dikhe",                                                    "Proxy (virtual)"),
    ("Role ke hisaab se kuch methods block karne hain, asli class badle bina",                            "Proxy (protection)"),
    ("5 classes ko sahi order me chalane wala ek simple 'place_order()'",                                 "Facade"),
    ("File/folder dono ka size() ek jaisa",                                                               "Composite"),
    ("Shape x Renderer, 10 x 10 classes ka explosion",                                                    "Bridge"),
    ("10 lakh trees, texture same, sirf position alag",                                                   "Flyweight"),
    ("Config sab modules me ek hi, Python me kam code",                                                   "Module"),
    ("Kai unrelated models ko to_json() chahiye",                                                         "Mixin"),
    ("Money object bante hi lock, badalne par naya object",                                               "Private Class Data"),
    ("Saare URLs pehle auth/log se guzre phir handler tak jaye",                                          "Front Controller"),
    ("Plugin se Document ko PDF export jodna, Document class badle bina",                                 "Extension Object"),
    ("requests.get() ke andar Session, adapters, pool, SSL ka jhamela chhupana",                          "Facade"),
    ("io.TextIOWrapper (bytes stream ko text stream ki tarah)",                                           "Adapter"),
    ("BufferedReader(GzipFile(file)) stack",                                                              "Decorator"),
]
answers = dict(scenarios)
for problem, pattern in scenarios[:5]:
    print(f"{problem}\n    -> {pattern}")
# Output: (pehle 5 scenarios ke neeche unka jawab)
assert answers["File/folder dono ka size() ek jaisa"] == "Composite"
assert len(scenarios) == 16
print(len(scenarios), "scenarios")                  # Output: 16 scenarios

# Trick wale scenarios (pattern ki zarurat NAHI):
#   - Sirf ek function ka signature thoda alag                 -> lambda / functools.partial
#   - Ek hi class, ek hi implementation, kabhi nahi badlegi    -> Bridge/Adapter bekar (YAGNI)
#   - 2-3 simple classes, koi complexity nahi                  -> Facade bekar, seedha use karo
#   - Sirf 100 objects                                          -> Flyweight bekar (premature optimization)
#   - Ek hi level ka data (flat list)                          -> Composite bekar


# ============================================================
# 9. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Adapter, Decorator, Proxy, Facade ko ek samajhna (intent dekho: interface/behaviour/access/complexity)
#   2. Adapter ki jagah Facade (ya ulta): interface badalna vs simple karna
#   3. Decorator ki jagah Proxy: behaviour jodna vs access control/lifecycle
#   4. Bridge ko Adapter/Strategy samajhna (pehle design vs baad me jodna vs ek behaviour swap)
#   5. Composite me cycle / leaf par add() / interface bloat (Visitor)
#   6. Flyweight ko mutable rakhna ya bina profiling optimize karna
#   7. Decorators ka order galat (auth/cache) ya functools.wraps bhoolna
#   8. Facade ko God object banana ya subsystem ko lock samajhna
#   9. Proxy me remote ko local samajhna (latency/failure) ya cache invalidation bhoolna
#   10. Mixin ko "IS-A" samajhna, base ke BAAD likhna, ya 6+ mixins
#   11. Module-level mutable global ko har jagah badalna (test mushkil); `from m import x` copy ka jaal
#   12. Pattern naam ratna par sawaal na pehchanna; chhote problem par bhaari pattern (over-engineering)
#
# Interview Q&A:
#   Q1. Structural patterns kya hain? Kaun kaun se?
#       A: Classes/objects ko jodne ke tareeke. GoF ke 7: Adapter, Bridge, Composite, Decorator, Facade,
#          Flyweight, Proxy. Extra: Module, Mixin, Private Class Data, Front Controller, Extension Object.
#
#   Q2. Adapter vs Facade?
#       A: Adapter ek class ka interface client ke expected interface me badalta. Facade kai classes ke upar
#          naya simple interface deta.
#
#   Q3. Decorator vs Proxy?
#       A: Dono same interface wrapper. Decorator behaviour jodta (wrapped bahar se, stack). Proxy access control/
#          lazy/remote (aksar real khud banata).
#
#   Q4. Adapter vs Decorator vs Proxy (ek line)?
#       A: Adapter interface BADALTA, Decorator behaviour JODTA, Proxy access CONTROL karta.
#
#   Q5. Bridge vs Adapter vs Strategy?
#       A: Bridge pehle se abstraction aur implementation alag (M+N). Adapter baad me jodta. Strategy ek context ka
#          algorithm swap.
#
#   Q6. Composite vs Decorator?
#       A: Composite kai bachche (tree, combine). Decorator ek wrapped (chain, behaviour jodna).
#
#   Q7. Decorator vs Mixin?
#       A: Decorator composition, runtime, per-object. Mixin inheritance, class-time, sab instances.
#
#   Q8. Flyweight vs Singleton vs Object Pool?
#       A: Flyweight: kai clients share immutable intrinsic state. Singleton: ek instance. Pool: exclusive udhaar.
#
#   Q9. Python me Module pattern?
#       A: Module = namespace + singleton (sys.modules) + facade (__init__.py/__all__). Aksar class-based
#          Singleton ki jagah kaafi.
#
#   Q10. Kaunsa structural pattern kab?
#        A: Interface mismatch -> Adapter; behaviour jodna -> Decorator; access control -> Proxy; complexity
#           chhupana -> Facade; tree -> Composite; do dimensions -> Bridge; memory -> Flyweight.
#
#   Q11. Real-world examples?
#        A: Adapter: io.TextIOWrapper, sqlite3 adapters. Decorator: io streams, @lru_cache. Proxy: ORM lazy loading,
#           weakref.proxy, mock(wraps). Facade: requests, shutil, subprocess.run. Composite: ast, DOM,
#           TestSuite. Bridge: matplotlib backends, logging Handler. Flyweight: small int/str intern. Module: sys.modules.
#
#   Q12. Kai patterns ek saath kab?
#        A: Facade ke andar Adapters, Decorator composite ko wrap, Composite + Flyweight (leaves share),
#           Bridge + DI/Factory (implementor chunna), Front Controller + Facade (service layer).


# ============================================================
# Quick Comparison
# ============================================================

# Adapter    -> interface BADLO
# Decorator  -> behaviour JODO (same interface)
# Proxy      -> access CONTROL (same interface)
# Facade     -> complexity CHHUPAO (naya simple interface)
# Composite  -> tree: leaf aur group same
# Bridge     -> do dimensions ALAG (M + N)
# Flyweight  -> memory SHARE
# Module     -> namespace + singleton + facade
# Mixin      -> class-level behaviour mix
#
# "Kya badal raha hai?"  Interface / Behaviour / Access / Complexity / Structure / Memory


# ============================================================
# Quick Revision
# ============================================================

# Pehchano sawaal:
#     interface mismatch                -> Adapter
#     same interface + extra behaviour  -> Decorator
#     same interface + access control   -> Proxy
#     kai classes ko simple raasta      -> Facade
#     tree (single = group)             -> Composite
#     do dimensions                     -> Bridge
#     lakhon similar objects            -> Flyweight
#     Python shared namespace/singleton -> Module
#     chhota CAN-DO behaviour           -> Mixin
#     data lock-box                     -> Private Class Data
#     ek entry point pipeline           -> Front Controller
#     object ko baad me extensions      -> Extension Object
#
# Python: functions/modules/decorators/duck typing pehle; class-heavy tab jab interface/state/runtime-swap chahiye
# Rule: pehle simple, pattern tab jab dard ho (mismatch, duplication, explosion, memory)


# ============================================================
# Easy Memory Trick
# ============================================================

# Adapter    -> "PLUG CONVERTER"
# Decorator  -> "NAYI PARAT"
# Proxy      -> "DARWAZA / CHOWKIDAAR"
# Facade     -> "WAITER (EK AASAN DARWAZA)"
# Composite  -> "FOLDER AUR FILE"
# Bridge     -> "REMOTE x TV (M + N)"
# Flyweight  -> "EK BLOCK, HAZAAR JAGAH"
# Module     -> "PYTHON KA SWISS ARMY KNIFE"
# Mixin      -> "TOPPING"
# Pehchan    -> "INTERFACE / BEHAVIOUR / ACCESS / COMPLEXITY"
# Aakhri rule-> "PEHLE SAWAAL, PHIR PATTERN"
