# Structural Pattern: Proxy

# Intent (maqsad):
#   Provide a SURROGATE or PLACEHOLDER for another object to CONTROL ACCESS to it.
#   Matlab: Asli object ke aage ek "pratinidhi" (proxy) khada karo jo SAME interface rakhta hai.
#   Client proxy se baat karta hai (use lagta hai asli se kar raha hai), proxy decide karta hai:
#   asli object kab banana hai, kisko access dena hai, result cache karna hai, network se bulana hai, log karna hai.
#
# Real life: Cheque / credit card (paise ka proxy), receptionist (manager tak seedha nahi, pehle receptionist),
# office ka security guard (access control), DNS cache, "Out of office" auto-reply.
#
# Proxy = interface SAME, ACCESS CONTROL (lazy / protection / cache / remote / log).
# Decorator = interface SAME, behaviour JODNA. Adapter = interface BADALNA.

'''
  1. Intent aur Problem (asli object mehenga / khatarnak / door)
  2. Structure (Subject, RealSubject, Proxy, Client)
  3. Types
     3.1 Virtual Proxy (lazy loading)
     3.2 Protection Proxy (access control)
     3.3 Remote Proxy (network object)
     3.4 Caching Proxy
     3.5 Logging / Smart Reference Proxy
  4. Python tools
     4.1 __getattr__ (dynamic forwarding)
     4.2 __getattribute__ (har access intercept)
     4.3 weakref.proxy
     4.4 Descriptors (attribute level proxy)
  5. Proxy vs Decorator vs Adapter
  6. Real-world examples
     6.1 unittest.mock (asli chalega)
     6.2 ORM lazy loading
     6.3 multiprocessing proxies (asli chalega)
     6.4 API gateways / rate limiters
     6.5 Aur jagah
  7. UML diagram
  8. Fayde-Nuksan, kab use karein / kab nahi
  9. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: asli object banane/use karne me dikkat ---
#   1. Mehenga: bada image/video/ML model load karna (shayad use na ho)          -> Virtual proxy
#   2. Khatarnak: har koi delete/withdraw na kar sake                            -> Protection proxy
#   3. Door: object doosre server par hai, network call chahiye                  -> Remote proxy
#   4. Dheema: same result baar baar compute/fetch                               -> Caching proxy
#   5. Dikhna chahiye: kaun kab kya call kar raha hai                            -> Logging proxy

class HeavyImageBad:
    loads = 0
    def __init__(self, path):
        HeavyImageBad.loads += 1                    # disk se bada image padhna (mehenga)
        self.path = path
        self.pixels = f"<pixels of {path}>"
    def display(self):
        return f"showing {self.pixels}"

gallery_bad = [HeavyImageBad(f"photo{i}.jpg") for i in range(5)]    # gallery khulte hi saari load
print(HeavyImageBad.loads)                          # Output: 5      (user ne ek bhi image dekhi nahi, par 5 load)

# NUKSAN:
# 1. Zarurat se pehle mehenga kaam (startup dheema, memory barbaad)
# 2. Client ke code me access-control/caching/logging ke if-else (asli kaam chhup jata hai)
# 3. Asli class me ye extra concerns daalo to wo bhaari ho jati hai (SRP toot)
# 4. Remote object ko local jaisa use karna chahiye par network ki details client me aa jati hain
#
# Chahiye: asli object jaisa hi dikhne wala stand-in jo kab/kaise/kisko ka faisla le.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Subject      : common interface (Image.display())
#   RealSubject  : asli kaam karne wala object (RealImage)
#   Proxy        : Subject implement karta hai, RealSubject ka reference rakhta hai (ya banata hai),
#                  access control/lazy/cache/log karke RealSubject ko forward karta hai
#   Client       : Subject ke interface se kaam karta hai (pata nahi proxy hai ya asli)
#
# Flow:  Client -> proxy.display() -> (check/lazy create/cache/log) -> realSubject.display() -> Client
#
# Decorator se farak (intent): Decorator caller ke diye hue component ko wrap karke BEHAVIOUR jodta hai.
# Proxy aksar KHUD asli object banata/sambhalta hai (lifecycle) aur ACCESS control karta hai.


# ============================================================
# 3. Types
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Virtual Proxy (lazy loading)
# ------------------------------------------------------------
# Mehenga object tab banao jab pehli baar sach me chahiye (Lazy Init, file 31, ka Proxy roop).

class Image(ABC):                                   # Subject
    @abstractmethod
    def display(self) -> str: ...
    @abstractmethod
    def filename(self) -> str: ...

class RealImage(Image):                             # RealSubject
    loads = 0
    def __init__(self, path):
        RealImage.loads += 1                        # mehenga load
        self._path = path
        self._pixels = f"<pixels of {path}>"
    def display(self): return f"showing {self._pixels}"
    def filename(self): return self._path

class ImageProxy(Image):                            # Virtual Proxy
    def __init__(self, path):
        self._path = path                           # sirf path yaad, image load nahi
        self._real = None

    def filename(self):
        return self._path                           # asli load kiye bina jawab (sasta kaam)

    def display(self):
        if self._real is None:                      # pehli baar display par hi load
            self._real = RealImage(self._path)
        return self._real.display()

gallery = [ImageProxy(f"photo{i}.jpg") for i in range(5)]
print(RealImage.loads)                              # Output: 0      (gallery bani, par kuch load nahi)
print([g.filename() for g in gallery][:2])          # Output: ['photo0.jpg', 'photo1.jpg']
print(RealImage.loads)                              # Output: 0      (filename ne load nahi karaya)

print(gallery[2].display())                         # Output: showing <pixels of photo2.jpg>
print(gallery[2].display())                         # Output: showing <pixels of photo2.jpg>
print(RealImage.loads)                              # Output: 1      (sirf ek image load, wo bhi ek baar)

# ------------------------------------------------------------
# 3.2 Protection Proxy (access control)
# ------------------------------------------------------------
class BankAccount(ABC):
    @abstractmethod
    def balance(self) -> int: ...
    @abstractmethod
    def withdraw(self, amount: int) -> int: ...

class RealAccount(BankAccount):
    def __init__(self, balance): self._b = balance
    def balance(self): return self._b
    def withdraw(self, amount):
        self._b -= amount
        return self._b

class AccountProxy(BankAccount):                    # Protection Proxy
    def __init__(self, account: BankAccount, user, role):
        self._acc, self._user, self._role = account, user, role

    def balance(self):
        return self._acc.balance()                  # sab dekh sakte hain

    def withdraw(self, amount):
        if self._role != "owner":                   # sirf owner nikaal sakta hai
            raise PermissionError(f"{self._user} ({self._role}) withdraw nahi kar sakta")
        if amount > self._acc.balance():
            raise ValueError("insufficient funds")
        return self._acc.withdraw(amount)

real = RealAccount(1000)
owner = AccountProxy(real, "amit", "owner")
guest = AccountProxy(real, "riya", "guest")

print(guest.balance())                              # Output: 1000
try:
    guest.withdraw(100)
except PermissionError as e:
    print(e)                                        # Output: riya (guest) withdraw nahi kar sakta
print(owner.withdraw(300))                          # Output: 700
try:
    owner.withdraw(5000)
except ValueError as e:
    print(e)                                        # Output: insufficient funds
# RealAccount me permission ka koi code nahi (SRP). Client ko jo proxy mila uska role hi uski limit.

# ------------------------------------------------------------
# 3.3 Remote Proxy (network object)
# ------------------------------------------------------------
# Object doosre process/server par hai. Proxy local object jaisa dikhta hai, andar serialize karke
# "network" par bhejta hai aur jawab laata hai. (Simulation: asli network nahi, JSON string pass hoti hai.)
import json

class CalculatorServer:                             # "remote machine" par chalne wala asli object
    def handle(self, request_json: str) -> str:
        req = json.loads(request_json)
        fn = {"add": lambda a, b: a + b, "mul": lambda a, b: a * b}[req["method"]]
        return json.dumps({"result": fn(*req["args"])})

class Calculator(ABC):
    @abstractmethod
    def add(self, a, b): ...
    @abstractmethod
    def mul(self, a, b): ...

class RemoteCalculatorProxy(Calculator):            # Remote Proxy
    def __init__(self, server):
        self._server = server                       # asli me: socket/HTTP client
        self.wire_log = []

    def _call(self, method, *args):
        payload = json.dumps({"method": method, "args": list(args)})   # serialize
        self.wire_log.append(payload)
        reply = self._server.handle(payload)                           # "network" call
        return json.loads(reply)["result"]                             # deserialize

    def add(self, a, b): return self._call("add", a, b)
    def mul(self, a, b): return self._call("mul", a, b)

calc = RemoteCalculatorProxy(CalculatorServer())
print(calc.add(2, 3), calc.mul(4, 5))               # Output: 5 20      (client ko lagta hai local call)
print(calc.wire_log[0])                             # Output: {"method": "add", "args": [2, 3]}
# Client ko serialization/network ka kuch pata nahi. Real: gRPC stubs, XML-RPC ServerProxy, Java RMI,
# Pyro, multiprocessing managers (6.3), REST SDK clients.

# ------------------------------------------------------------
# 3.4 Caching Proxy
# ------------------------------------------------------------
class DataService(ABC):
    @abstractmethod
    def get(self, key): ...

class SlowDB(DataService):
    def __init__(self):
        self.hits = 0
    def get(self, key):
        self.hits += 1                              # mehenga query
        return f"value-of-{key}"

class CachingProxy(DataService):
    def __init__(self, service: DataService, max_size=2):
        self._svc = service
        self._cache = {}
        self._max = max_size

    def get(self, key):
        if key in self._cache:
            return self._cache[key]                 # cache hit: asli ko bulaya hi nahi
        value = self._svc.get(key)
        if len(self._cache) >= self._max:
            self._cache.pop(next(iter(self._cache)))   # sabse purana nikaalo (FIFO, simple)
        self._cache[key] = value
        return value

db = SlowDB()
cached = CachingProxy(db)
print(cached.get("a"), cached.get("a"), cached.get("a"))    # Output: value-of-a value-of-a value-of-a
print(db.hits)                                      # Output: 1     (3 baar maanga, DB ek baar)
cached.get("b"); cached.get("c")                    # size 2: "a" nikal gaya
cached.get("a")                                     # dobara DB
print(db.hits)                                      # Output: 4     (a, b, c, a)
# Dhyan: cache invalidation (data badle to purana jawab), TTL, thread-safety: cache ke asli sawaal.

# ------------------------------------------------------------
# 3.5 Logging / Smart Reference Proxy
# ------------------------------------------------------------
# Smart reference: access par extra kaam (call count, log, reference counting, lock).
class LoggingProxy:
    def __init__(self, target):
        object.__setattr__(self, "_target", target)
        object.__setattr__(self, "log", [])
        object.__setattr__(self, "calls", 0)

    def __getattr__(self, name):                    # jo attribute proxy me nahi, target se
        attr = getattr(self._target, name)
        if not callable(attr):
            return attr
        def logged(*args, **kwargs):
            self.log.append(f"{name}{args}")
            object.__setattr__(self, "calls", self.calls + 1)
            return attr(*args, **kwargs)
        return logged

lp = LoggingProxy(RealAccount(500))
print(lp.balance(), lp.withdraw(120), lp.balance())     # Output: 500 380 380
print(lp.log)                                       # Output: ['balance()', 'withdraw(120,)', 'balance()']
print(lp.calls)                                     # Output: 3


# ============================================================
# 4. Python tools
# ============================================================

# ------------------------------------------------------------
# 4.1 __getattr__ (dynamic forwarding)
# ------------------------------------------------------------
# Upar LoggingProxy me dekha: __getattr__ sirf tab chalta jab attribute proxy me na mile.
# Isse ek generic proxy likh sakte ho jo kisi bhi object ko wrap kare (har method likhna nahi).
class GenericProxy:
    def __init__(self, target):
        self._target = target
    def __getattr__(self, name):
        return getattr(self._target, name)

gp = GenericProxy([3, 1, 2])
gp.sort()
print(gp._target, gp.index(3))                      # Output: [1, 2, 3] 2
# Limit: special methods (len(gp), gp[0], for x in gp) __getattr__ se nahi aate (class par dhundhe jate hain).
try:
    len(gp)
except TypeError:
    print("len() ke liye __len__ explicitly chahiye")    # Output: len() ke liye __len__ explicitly chahiye

# ------------------------------------------------------------
# 4.2 __getattribute__ (HAR attribute access intercept)
# ------------------------------------------------------------
# __getattr__ sirf "missing" par chalta hai; __getattribute__ HAR access par (properties/methods/attributes).
# Zyada power, par sambhal ke: andar self.x likha to infinite recursion (object.__getattribute__ use karo).
class AccessCounter:
    def __init__(self, target):
        object.__setattr__(self, "_target", target)
        object.__setattr__(self, "_counts", {})

    def __getattribute__(self, name):
        if name in ("_target", "_counts", "report"):
            return object.__getattribute__(self, name)          # apne internals normal
        counts = object.__getattribute__(self, "_counts")
        counts[name] = counts.get(name, 0) + 1
        return getattr(object.__getattribute__(self, "_target"), name)

    def report(self):
        return dict(object.__getattribute__(self, "_counts"))

class Config:
    def __init__(self): self.host, self.port = "localhost", 8080

ac = AccessCounter(Config())
ac.host; ac.host; ac.port
print(ac.report())                                  # Output: {'host': 2, 'port': 1}

# ------------------------------------------------------------
# 4.3 weakref.proxy
# ------------------------------------------------------------
# weakref.proxy(obj): obj ka proxy jo obj ko zinda NAHI rakhta. Obj free hone ke baad access = ReferenceError.
# Kab: cache/observer/parent-child back-reference me memory leak se bachne ke liye.
import weakref
import gc

class Node:
    def __init__(self, name): self.name = name
    def hello(self): return f"hi {self.name}"

node = Node("A")
p = weakref.proxy(node)                             # weak proxy
print(p.name, p.hello())                            # Output: A hi A       (proxy asli jaisa kaam karta)
print(isinstance(p, Node))                          # Output: True         (proxy type check bhi guzar jata hai)

del node                                            # asli object ka last strong reference gaya
gc.collect()
try:
    p.name
except ReferenceError:
    print("asli object khatam, weak proxy ne bata diya")   # Output: asli object khatam, weak proxy ne bata diya

# Parent-child cycle toDne ke liye: child.parent = weakref.proxy(parent)  (parent ko zinda rakhne ka bojh nahi)

# ------------------------------------------------------------
# 4.4 Descriptors (attribute level proxy)
# ------------------------------------------------------------
# Descriptor = ek attribute ka proxy: us attribute ko padhne/likhne par kya hoga ye control karta hai.
# (@property, classmethod, staticmethod, functools.cached_property sab descriptors hain.)
class Positive:                                     # protection proxy ek attribute ke liye
    def __set_name__(self, owner, name):
        self.name = "_" + name
    def __get__(self, obj, owner=None):
        return self if obj is None else getattr(obj, self.name)
    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.name[1:]} positive hona chahiye")
        setattr(obj, self.name, value)

class Product:
    price = Positive()
    qty = Positive()
    def __init__(self, price, qty):
        self.price, self.qty = price, qty

pr = Product(100, 2)
print(pr.price, pr.qty)                             # Output: 100 2
try:
    pr.price = -5
except ValueError as e:
    print(e)                                        # Output: price positive hona chahiye


# ============================================================
# 5. Proxy vs Decorator vs Adapter
# ============================================================

# | Point            | Proxy                                  | Decorator                         | Adapter                         |
# |------------------|----------------------------------------|-----------------------------------|---------------------------------|
# | Interface        | SAME                                   | SAME                              | BADALTA hai                     |
# | Maqsad           | ACCESS CONTROL (lazy/protect/cache/remote) | BEHAVIOUR/responsibility JODNA | COMPATIBLE banana               |
# | Real object kaun | Proxy aksar KHUD banata/sambhalta hai  | Client bahar se de deta hai       | Client/adapter ke paas hota hai |
# | Client ko pata   | Nahi (transparent)                     | Haan, wo chunta hai kya wrap karna| Haan                            |
# | Stack karna      | Aam taur par ek proxy                  | Kai decorators stack hote hain    | Ek adapter                      |
# | Lifecycle        | Control karta hai (kab banega)         | Control nahi karta                | Control nahi karta              |
# | Example          | ImageProxy, ORM lazy, RPC stub         | Coffee toppings, io streams       | TextIOWrapper                   |
#
# Ek line: Proxy = "DARWAZA" (kaun, kab, kaise). Decorator = "NAYI PARAT" (extra kaam). Adapter = "CONVERTER".
#
# Dhyan: code se dono (Proxy aur Decorator) ek jaise dikhte hain (wrapper + forward). Fark INTENT me hai.

# Side by side:
class Greeter:
    def hello(self): return "hello"

class GreeterDecorator:                             # Decorator: caller ne diya hua object wrap, behaviour jodna
    def __init__(self, greeter): self._g = greeter
    def hello(self): return self._g.hello().upper() + "!"

class GreeterProxy:                                 # Proxy: khud banata hai (lazy), access control
    def __init__(self, allowed):
        self._real = None
        self._allowed = allowed
    def hello(self):
        if not self._allowed:
            raise PermissionError("access denied")
        if self._real is None:
            self._real = Greeter()                  # lifecycle proxy ke haath me
        return self._real.hello()

print(GreeterDecorator(Greeter()).hello())          # Output: HELLO!
print(GreeterProxy(allowed=True).hello())           # Output: hello
try:
    GreeterProxy(allowed=False).hello()
except PermissionError as e:
    print(e)                                        # Output: access denied
# Decorator ne output badla (behaviour jodi). Proxy ne output nahi badla, bas access/lazy control kiya.


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 unittest.mock (ASLI chalega)
# ------------------------------------------------------------
# Mock(wraps=real): asli object ko forward karta hai AUR calls record karta hai (logging/spy proxy).
# Mock khud test double (stub/mock) bhi hai, par `wraps` se ye proxy ki tarah kaam karta hai.
from unittest.mock import Mock

real_acc = RealAccount(100)
spy = Mock(wraps=real_acc)                          # asli ko wrap karta hai
print(spy.withdraw(30))                             # Output: 70          (asli withdraw chala)
print(spy.balance())                                # Output: 70
spy.withdraw.assert_called_once_with(30)            # kya call hua record bhi
print(spy.method_calls)                             # Output: [call.withdraw(30), call.balance()]

# patch.object bhi ek tarah ka proxy: temporary replacement jo original ko wapas kar deta hai (with block ke baad).

# ------------------------------------------------------------
# 6.2 ORM lazy loading
# ------------------------------------------------------------
# SQLAlchemy/Django: author.books pehli baar chhune par query chalti hai (virtual proxy).
# Mini version: LazyList proxy jo pehli access par "DB" se laata hai.
class LazyBooks:
    queries = 0
    def __init__(self, author_id):
        self._author_id = author_id
        self._data = None

    def _load(self):
        if self._data is None:
            LazyBooks.queries += 1                  # "SELECT * FROM books WHERE author_id=..."
            self._data = ["Book A", "Book B"]
        return self._data

    def __iter__(self): return iter(self._load())
    def __len__(self): return len(self._load())
    def __getitem__(self, i): return self._load()[i]

class Author:
    def __init__(self, id_):
        self.id = id_
        self.books = LazyBooks(id_)                 # query abhi nahi

a = Author(1)
print(LazyBooks.queries)                            # Output: 0
print(len(a.books), list(a.books), a.books[0])      # Output: 2 ['Book A', 'Book B'] Book A
print(LazyBooks.queries)                            # Output: 1      (teen access, query ek baar)
# (N+1 problem: loop me har author ke books lazy load = 1 + N queries; eager loading se bachna, file 31.)

# ------------------------------------------------------------
# 6.3 multiprocessing proxies (ASLI chalega)
# ------------------------------------------------------------
# multiprocessing.Manager(): ek server process me asli list/dict rakhta hai, aur aapko ProxyObjects deta hai.
# Proxy ka method call serialize hoke manager process me chalta hai (Remote Proxy ka asli udaharan).
from multiprocessing import Manager

if __name__ == "__main__":
    with Manager() as mgr:
        shared = mgr.list([1, 2])                   # shared = proxy (asli list manager process me)
        shared.append(3)                            # proxy ke zariye remote list me append
        print(type(shared).__name__, list(shared))  # Output: ListProxy [1, 2, 3]
        d = mgr.dict()
        d["x"] = 10
        print(dict(d))                              # Output: {'x': 10}

# ------------------------------------------------------------
# 6.4 API gateways / rate limiters
# ------------------------------------------------------------
# Rate limiter proxy: kisi service ke aage lagao, limit se zyada calls par roko (protection proxy ka roop).
class RateLimitedProxy:
    def __init__(self, service, max_calls, window, clock):
        self._svc, self._max, self._window, self._clock = service, max_calls, window, clock
        self._calls = []

    def request(self, payload):
        now = self._clock()
        self._calls = [t for t in self._calls if now - t < self._window]   # purani calls hatao
        if len(self._calls) >= self._max:
            return "429 Too Many Requests"
        self._calls.append(now)
        return self._svc.request(payload)

class Api:
    def request(self, payload): return f"200 OK {payload}"

now = [0.0]                                         # naqli clock (test me time control)
limited = RateLimitedProxy(Api(), max_calls=2, window=10, clock=lambda: now[0])
print(limited.request("a"))                         # Output: 200 OK a
print(limited.request("b"))                         # Output: 200 OK b
print(limited.request("c"))                         # Output: 429 Too Many Requests
now[0] = 11.0                                       # 11 second baad window nikal gayi
print(limited.request("d"))                         # Output: 200 OK d
# API Gateway (Kong, NGINX, AWS API Gateway) = backend services ka bada proxy:
# auth, rate limit, caching, logging, routing. (Reverse proxy = server ke aage; Forward proxy = client ke aage.)

# ------------------------------------------------------------
# 6.5 Aur jagah jahan Proxy dikhta hai
# ------------------------------------------------------------
#   - Python: weakref.proxy, unittest.mock (wraps), multiprocessing.Manager proxies, descriptors/@property,
#             functools.lru_cache (caching), werkzeug LocalProxy (Flask `request`, `current_app`, `g`)
#   - ORM: SQLAlchemy / Django lazy loading, Hibernate lazy proxies (bytecode generated)
#   - Networking: nginx/HAProxy reverse proxy, forward proxy, CDN, VPN, DNS cache, API gateway
#   - RPC: gRPC stub, XML-RPC ServerProxy, Java RMI stub, Thrift clients, REST SDK clients
#   - Security: protection proxy / authorization layer, firewalls
#   - Java: java.lang.reflect.Proxy, Spring AOP (@Transactional, @Cacheable proxies)
#   - JS: ES6 Proxy object (get/set traps), Vue 3 reactivity (Proxy)
#   - Smart pointers: C++ shared_ptr (smart reference proxy)
#
# Flask ka `request` ek LocalProxy hai: global jaisa dikhta hai, par har thread/request ka apna asli object.
# Mini version (contextvars se):
import contextvars

_current = contextvars.ContextVar("current_request")

class LocalProxy:
    def __getattr__(self, name):
        return getattr(_current.get(), name)        # har baar ASLI current object se

class FakeRequest:
    def __init__(self, path): self.path = path

request = LocalProxy()                              # global "request"

_current.set(FakeRequest("/home"))
print(request.path)                                 # Output: /home
_current.set(FakeRequest("/login"))
print(request.path)                                 # Output: /login   (same global naam, alag asli object)


# ============================================================
# 7. UML diagram
# ============================================================

#      +----------+          +-----------------+
#      |  Client  |--------->|  <<interface>>  |
#      +----------+          |   Subject       |
#                            +-----------------+
#                            | + request()     |
#                            +-----------------+
#                                 ^        ^
#                     +-----------+        +---------------+
#                     |                                    |
#           +------------------+   realSubject   +------------------+
#           |   RealSubject    |<----------------|      Proxy       |
#           +------------------+                 +------------------+
#           | + request()      |                 | - realSubject    |
#           +------------------+                 | + request()      |
#                                                |   (check/lazy/cache/log)
#                                                |   realSubject.request()
#                                                +------------------+
#
# Mermaid:
mermaid_proxy = """
classDiagram
    class Subject {
        <<interface>>
        +request()
    }
    class RealSubject {
        +request()
    }
    class Proxy {
        -realSubject: RealSubject
        +request()
    }
    class Client
    Subject <|.. RealSubject
    Subject <|.. Proxy
    Proxy --> RealSubject : controls access
    Client ..> Subject : uses
"""
print(mermaid_proxy.strip().splitlines()[0])        # Output: classDiagram

# Flow:  Client -> proxy.request() -> [auth? cache hit? lazy create? log?] -> realSubject.request()


# ============================================================
# 8. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Access control: asli object ko chhue bina permission/validation (SRP)
#   2. Lazy loading: mehenga object tab banao jab chahiye (startup tez, memory bachat)
#   3. Caching: bar-bar ke mehenge calls bachte hain
#   4. Remote transparency: network object local jaisa dikhta hai
#   5. Logging/monitoring/metrics: asli code badle bina
#   6. Open/Closed: naya proxy lagao, client aur asli dono safe
#   7. Lifecycle control: object kab banega/khatam hoga proxy decide kare (smart reference)
#
# --- Nuksan ---
#   1. Extra layer: indirection aur response me thodi der
#   2. Complexity: naya class + sahi interface (jitne methods utni forwarding)
#   3. Transparency ki jhooth: remote proxy ko local samajhne par network failures/latency bhool jana
#   4. Cache staleness / invalidation ke bugs
#   5. Proxy me galti = silent behaviour change (client ko pata hi nahi)
#   6. Identity/isinstance problem: proxy `is` asli nahi hota
#   7. Dynamic proxies (__getattr__) me special methods/type hints/IDE support nahi
#
# --- Kab USE karein ---
#   [ok] Mehenga object lazy banana hai (virtual proxy)
#   [ok] Access/permission/rate limit lagana hai (protection proxy)
#   [ok] Object doosre process/server par hai (remote proxy: RPC stub, SDK client)
#   [ok] Results cache karne hain (caching proxy)
#   [ok] Asli class chhue bina logging/metrics/counting chahiye (smart reference)
#
# --- Kab NAHI karein ---
#   [x] Interface badalna hai -> Adapter
#   [x] Behaviour/responsibility jodni hai, stack me -> Decorator
#   [x] Bas ek function ka caching (functools.lru_cache kaafi hai)
#   [x] Object sasta aur safe hai (extra layer ka faida nahi)
#   [x] Kai classes ke upar simple interface -> Facade


# ============================================================
# 9. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Proxy aur Decorator ko ek samajhna (intent: access control vs behaviour jodna)
#   2. Proxy ka interface asli se alag kar dena (Subject se same hona chahiye, warna Adapter ban gaya)
#   3. Remote proxy ko bilkul local samajhna (timeouts, retries, partial failures ka dhyan)
#   4. Caching proxy me invalidation/TTL na rakhna (stale data)
#   5. Cache thread-safe na banana (race conditions)
#   6. Lazy proxy me thread-safe lazy init bhoolna (do baar load, file 31)
#   7. __getattr__ proxy me special methods (__len__, __iter__, __enter__) bhool jana
#   8. __getattribute__ me self.x use karna (infinite recursion): object.__getattribute__
#   9. Protection proxy ko security ka akela upay samajhna (asli object ko seedha access mil jaye to bypass)
#   10. weakref.proxy ko bina check ke use karna (ReferenceError)
#   11. Proxy me business logic daalna (proxy sirf control kare)
#   12. Proxy aur asli object ka identity (`is`) / equality compare karna
#
# Interview Q&A:
#   Q1. Proxy pattern kya hai?
#       A: Kisi object ka same-interface wala placeholder jo uske access ko control karta hai (lazy, protection,
#          caching, remote, logging).
#
#   Q2. Proxy ke types?
#       A: Virtual (lazy), Protection (access control), Remote (network object), Caching, Logging/Smart reference.
#
#   Q3. Proxy aur Decorator me farak?
#       A: Dono same interface aur wrapper. Proxy ka intent access control/lifecycle (aksar asli khud banata).
#          Decorator ka intent behaviour/responsibility jodna (asli bahar se milta, stack hota).
#
#   Q4. Proxy aur Adapter me farak?
#       A: Proxy same interface; Adapter interface badalta hai.
#
#   Q5. Virtual proxy aur Lazy initialization me farak?
#       A: Lazy init ek object/value ka late creation (cached_property). Virtual proxy usi idea ko ek alag
#          stand-in object (same interface) ke roop me lagu karta hai taaki client ko pata na chale.
#
#   Q6. Remote proxy kya hai? Example?
#       A: Doosre machine ke object ka local stand-in. gRPC stub, XML-RPC ServerProxy, Java RMI,
#          multiprocessing.Manager proxies.
#
#   Q7. Python me proxy banane ke tareeke?
#       A: Class (Subject interface implement), __getattr__/__getattribute__ dynamic forwarding,
#          weakref.proxy, descriptors/@property, unittest.mock(wraps=...).
#
#   Q8. __getattr__ aur __getattribute__ me farak?
#       A: __getattr__ sirf tab jab attribute normal tareeke se na mile; __getattribute__ har access par.
#
#   Q9. weakref.proxy kab?
#       A: Jab asli object ko zinda na rakhna ho (cache, observer, parent link) aur memory leak/cycle se bachna ho.
#
#   Q10. Real-world examples?
#        A: ORM lazy loading, Flask LocalProxy (request/g), Spring AOP proxies, nginx reverse proxy,
#           API gateway, rate limiter, unittest.mock wraps.
#
#   Q11. Forward proxy aur reverse proxy?
#        A: Forward: client ke aage (client ki taraf se server se baat). Reverse: server ke aage (clients ko
#           backend servers chhupa deta, load balancing/caching).
#
#   Q12. Proxy SOLID ka kaun sa principle follow karta hai?
#        A: SRP (access/lazy/cache logic alag), OCP (naya proxy), LSP (proxy asli ki jagah chal sake),
#           DIP (client Subject abstraction par).


# ============================================================
# Quick Comparison
# ============================================================

# Proxy     -> same interface, ACCESS CONTROL / lazy / cache / remote / log
# Decorator -> same interface, BEHAVIOUR JODO (stack)
# Adapter   -> interface BADLO
# Facade    -> kai classes simple
# Flyweight -> bahut chhote objects SHARE (memory)
#
# Proxy = "darwaza / chowkidaar"


# ============================================================
# Quick Revision
# ============================================================

# Proxy
#     -> asli object ka same-interface stand-in jo access control karta hai
#
# Participants
#     -> Subject, RealSubject, Proxy, Client
#
# Types
#     -> Virtual (lazy), Protection, Remote, Caching, Logging/Smart reference
#
# Python tools
#     -> __getattr__ (missing), __getattribute__ (har access), weakref.proxy, descriptors, mock(wraps)
#
# Dhyan
#     -> interface same rakho, remote ko local mat samjho, cache invalidation, special methods forward
#
# Real-world
#     -> ORM lazy loading, RPC stubs, Flask LocalProxy, API gateway, rate limiter, Spring AOP
#
# vs Decorator
#     -> access control/lifecycle vs behaviour jodna
#
# Principles
#     -> SRP, OCP, LSP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Proxy        -> "DARWAZA: KAUN, KAB, KAISE"
# Virtual      -> "LAZY: JAB CHAHIYE TAB LOAD"
# Protection   -> "ROLE DEKHO, PHIR ANDAR JAO"
# Remote       -> "DOOR KA OBJECT, LOCAL JAISA"
# Caching      -> "PEHLE CACHE, PHIR ASLI"
# Smart ref    -> "LOG / COUNT / LOCK"
# __getattr__  -> "MISSING PAR", __getattribute__ -> "HAR ACCESS PAR"
# vs Decorator -> "PROXY = CONTROL, DECORATOR = NAYI PARAT"
