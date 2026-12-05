# Behavioral Pattern (extra): Null Object

# Intent (maqsad):
#   Provide an object as a SURROGATE for the lack of an object of a given type. The Null Object provides INTELLIGENT
#   "DO NOTHING" behavior, hiding the details from its collaborators.
#   Matlab: Jab koi cheez "nahi hai" (None), to har jagah `if x is not None` likhne ke bajaye ek aisa object do jo wahi
#   interface rakhta hai par "kuch nahi karta" (ya sensible default deta hai). Client ko pata hi nahi chalta ki asli
#   object hai ya nahi: seedha method bula leta hai.
#
# Real life: Khali (blank) cheque nahi, balki "zero rupee" ka note; ya "Guest" ka naam jab user ne login nahi kiya;
# ya TV ka "mute" (awaaz ka button dabate ho, par awaaz ke bina bhi kaam chalta); ya "Do Not Disturb" phone (notification
# aati hai par kuch nahi karti). Ya: bina naam wale visitor ke liye "Guest" badge: sab jagah chalta, koi special check nahi.
#
# Null Object = "kuch na karne wala" object (None ki jagah). Strategy ka "do nothing" strategy bhi ek Null Object hai.
# Special Case (Fowler) = Null Object ka bada roop (sirf "kuch na kare" nahi, specific default behaviour bhi).

'''
  1. Intent aur Problem (None checks har jagah)
  2. Structure (AbstractObject, RealObject, NullObject, Client)
  3. Implementation
     3.1 Null logger (do-nothing)
     3.2 Null customer (sensible defaults, Special Case)
     3.3 Universal Null (__getattr__ chaining, safe navigation)
     3.4 Null singleton / immutable
  4. Python tools
     4.1 logging.NullHandler (asli)
     4.2 contextlib.nullcontext (asli)
     4.3 os.devnull, subprocess.DEVNULL, redirect_stdout (asli)
     4.4 Empty collections, dict.get/getattr defaults, no-op callables
     4.5 Optional / None checks / exceptions se tulna
  5. Real-world examples
     5.1 Anonymous user (Django AnonymousUser jaisa)
     5.2 Dummy cache, null encryptor/compressor, no-op strategy
     5.3 Event handlers / hooks ka default no-op
     5.4 Test doubles / Mock
     5.5 Aur jagah
  6. Null Object vs None vs Optional vs Exceptions vs Strategy
  7. Pitfalls (silent errors, galat jagah par null, shared mutable state)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: optional dependency ya "nahi mila" ko None se dikhana: har jagah check ---
class Logger:
    def __init__(self): self.lines = []
    def log(self, msg): self.lines.append(msg)

class ServiceBad:
    def __init__(self, logger=None):
        self.logger = logger                         # optional

    def run(self):
        if self.logger is not None:                  # check 1
            self.logger.log("start")
        result = 42
        if self.logger is not None:                  # check 2
            self.logger.log(f"result {result}")
        if self.logger:                              # check 3 (alag style: truthiness)
            self.logger.log("done")
        return result

print(ServiceBad().run())                            # Output: 42
log = Logger(); ServiceBad(log).run()
print(log.lines)                                     # Output: ['start', 'result 42', 'done']

# Ek check bhool gaye to production me crash:
class ServiceForgot(ServiceBad):
    def run(self):
        self.logger.log("start")                     # check bhool gaye
        return 42

try:
    ServiceForgot().run()
except AttributeError as e:
    print(e)                                         # Output: 'NoneType' object has no attribute 'log'

# NUKSAN:
# 1. `if x is not None` har jagah (duplicate, shor): asli logic dab jata
# 2. Ek check bhool gaye to AttributeError/TypeError (None par method call)
# 3. Checks alag-alag style (is not None, truthiness, try/except): inconsistent
# 4. Naya method/use-site = phir se check yaad rakho
# 5. "Nahi hai" ka matlab (kuch na karo) har client ko dohrana padta
#
# Chahiye: "nahi hai" ko ek object banao jo wahi interface rakhe aur "kuch na kare": client bina check ke seedha call kare.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   AbstractObject  : common interface (Logger.log)
#   RealObject      : asli kaam karne wala (FileLogger, ConsoleLogger)
#   NullObject      : wahi interface, "kuch nahi karta" / sensible default (NullLogger)
#   Client          : AbstractObject se kaam karta; pata nahi (aur parwah nahi) ki Real hai ya Null
#
# Flow:  client -> collaborator.method() ; collaborator = RealObject YA NullObject (same interface)
#
# Kuncha: None ki jagah NullObject do (default argument me ya "nahi mila" par return me). Polymorphism se checks gayab.


# ============================================================
# 3. Implementation
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Null logger (do-nothing)
# ------------------------------------------------------------
class LoggerBase(ABC):                               # AbstractObject
    @abstractmethod
    def log(self, msg: str) -> None: ...

class ListLogger(LoggerBase):                        # RealObject
    def __init__(self): self.lines = []
    def log(self, msg): self.lines.append(msg)

class NullLogger(LoggerBase):                        # NullObject
    def log(self, msg): pass                         # kuch nahi karta

class Service:
    def __init__(self, logger: LoggerBase = None):
        self.logger = logger or NullLogger()         # None ki jagah NullObject (EK jagah)

    def run(self):
        self.logger.log("start")                     # koi check nahi
        result = 42
        self.logger.log(f"result {result}")
        self.logger.log("done")
        return result

print(Service().run())                               # Output: 42       (logger nahi diya: NullLogger, koi error nahi)
real = ListLogger()
Service(real).run()
print(real.lines)                                    # Output: ['start', 'result 42', 'done']
# Service.run() me ek bhi `if` nahi. Logger do to log, na do to chup. Naya log() call add karo: check ki zarurat nahi.

# ------------------------------------------------------------
# 3.2 Null customer (sensible defaults, Special Case)
# ------------------------------------------------------------
# Repository me "id se customer dhoondho": nahi mila to None return karne ke bajaye NullCustomer. Null sirf "kuch
# nahi" nahi, sensible DEFAULTS bhi deta (guest, discount 0).
class Customer(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...
    @abstractmethod
    def discount_percent(self) -> int: ...
    @abstractmethod
    def greeting(self) -> str: ...
    is_null = False                                   # explicit check ka rasta (zarurat par)

class RealCustomer(Customer):
    def __init__(self, name, plan): self._name, self.plan = name, plan
    @property
    def name(self): return self._name
    def discount_percent(self): return {"gold": 15, "silver": 5}.get(self.plan, 0)
    def greeting(self): return f"Welcome back, {self._name}!"

class NullCustomer(Customer):
    is_null = True
    @property
    def name(self): return "Guest"
    def discount_percent(self): return 0
    def greeting(self): return "Welcome! Sign up for offers."

CUSTOMERS = {1: RealCustomer("Amit", "gold"), 2: RealCustomer("Riya", "silver")}

def find_customer(cid) -> Customer:
    return CUSTOMERS.get(cid) or NullCustomer()       # None kabhi nahi

def checkout_total(cid, amount):
    customer = find_customer(cid)                     # koi `if customer is None` nahi
    discount = amount * customer.discount_percent() / 100
    return f"{customer.greeting()} Total: {amount - discount}"

print(checkout_total(1, 1000))                        # Output: Welcome back, Amit! Total: 850.0
print(checkout_total(2, 1000))                        # Output: Welcome back, Riya! Total: 950.0
print(checkout_total(99, 1000))                       # Output: Welcome! Sign up for offers. Total: 1000.0
print(find_customer(99).name, find_customer(99).is_null)      # Output: Guest True

# ------------------------------------------------------------
# 3.3 Universal Null (__getattr__ chaining, safe navigation)
# ------------------------------------------------------------
# Ek aisa Null jo KISI BHI attribute/call/index par khud ko hi return kare (chain me kitna bhi andar jao, kabhi crash
# nahi). Doosri bhasha ke `?.` (safe navigation / optional chaining) jaisa. Dhyan: typos bhi chhup jate (7).
class Null:
    def __getattr__(self, name): return self           # null.anything -> null
    def __call__(self, *args, **kwargs): return self   # null() -> null
    def __getitem__(self, key): return self            # null[0] -> null
    def __iter__(self): return iter(())                # for x in null -> kuch nahi
    def __bool__(self): return False                   # if null: -> False
    def __len__(self): return 0
    def __eq__(self, other): return isinstance(other, Null)
    def __hash__(self): return 0
    def __repr__(self): return "Null"
    def __str__(self): return ""

NULL = Null()
print(NULL.config.db.host.upper(), bool(NULL), len(NULL), list(NULL))     # Output: Null False 0 []
print(NULL["a"][0].b(), repr(NULL.x(1, 2).y), str(NULL) == "")            # Output: Null Null True
print("[" + str(NULL.user.name) + "]")                # Output: []        (str(Null) khali: template me chhup jata)

# None se tulna: None par chain karte hi crash
class Address:
    def __init__(self, city): self.city = city
class User:
    def __init__(self, address): self.address = address

def city_of_bad(user):                                # None-checks ka pyramid
    if user is not None and user.address is not None and user.address.city is not None:
        return user.address.city.upper()
    return "UNKNOWN"

def city_of(user):                                    # Null ke saath
    return str(user.address.city.upper()) or "UNKNOWN"

print(city_of_bad(User(Address("delhi"))), city_of_bad(None), city_of_bad(User(None)))    # Output: DELHI UNKNOWN UNKNOWN
print(city_of(User(Address("delhi"))), city_of(NULL), city_of(User(NULL)))                 # Output: DELHI UNKNOWN UNKNOWN
try:
    None.address.city
except AttributeError as e:
    print(e)                                          # Output: 'NoneType' object has no attribute 'address'

# ------------------------------------------------------------
# 3.4 Null singleton / immutable
# ------------------------------------------------------------
# Null Object me aam taur par koi state nahi: ek hi instance sab share (Singleton/Flyweight). Naya object har baar
# banane ki zarurat nahi. State ho to null shared hone par ek client dusre ko bigaad dega (7.3).
class NullLoggerSingleton(LoggerBase):
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    def log(self, msg): pass

print(NullLoggerSingleton() is NullLoggerSingleton())     # Output: True
# Python me aksar module-level constant: NULL_LOGGER = NullLogger() aur sab use karein (file 42: module = singleton).
NULL_LOGGER = NullLogger()
print(Service(NULL_LOGGER).logger is NULL_LOGGER)     # Output: True


# ============================================================
# 4. Python tools
# ============================================================

import io, os, sys, logging, contextlib, subprocess

# ------------------------------------------------------------
# 4.1 logging.NullHandler (asli)
# ------------------------------------------------------------
# Library likhte waqt: logger.warning(...) karo, par handlers configure NAHI karna (wo app ka kaam). Handler na ho to
# Python ka lastResort handler stderr par likh deta (library ka shor user ko). Library apne logger par NullHandler
# lagati hai: handler hai (null), isliye lastResort nahi chalta.
def capture_stderr(fn):
    buf = io.StringIO()
    with contextlib.redirect_stderr(buf):
        fn()
    return buf.getvalue()

noisy = logging.getLogger("noisylib")                 # NullHandler ke bina
quiet = logging.getLogger("quietlib")
quiet.addHandler(logging.NullHandler())               # NullObject handler

print(repr(capture_stderr(lambda: noisy.warning("boom"))))       # Output: 'boom\n'     (lastResort ne stderr par likha)
print(repr(capture_stderr(lambda: quiet.warning("boom"))))       # Output: ''           (NullHandler ne chup chaap le liya)
# NullHandler.handle/emit/createLock sab pass. Standard library me recommended library-logging practice.

# ------------------------------------------------------------
# 4.2 contextlib.nullcontext (asli)
# ------------------------------------------------------------
# `with` ke liye "kuch na karne wala" context manager: kabhi lock chahiye kabhi nahi, to dono me ek hi `with` likho.
import threading
from contextlib import nullcontext

def process(items, lock=None):
    with (lock if lock is not None else nullcontext()):    # lock ho to wo, warna Null
        return sum(items)

print(process([1, 2, 3]), process([1, 2, 3], lock=threading.Lock()))     # Output: 6 6

# nullcontext(enter_result): `as` me value bhi de sakta
with nullcontext("default-resource") as res:
    print(res)                                         # Output: default-resource
# Bina nullcontext ke: if lock: with lock: ... else: ... (code duplicate).

# ------------------------------------------------------------
# 4.3 os.devnull, subprocess.DEVNULL, redirect_stdout (asli)
# ------------------------------------------------------------
# /dev/null (Windows: nul) = OS ka Null Object: likho to sab gayab, padho to khali.
with open(os.devnull, "w") as sink:
    print("ye kahin nahi jaayega", file=sink)           # likhna chalta, kuch nahi hota
with open(os.devnull) as empty:
    print(repr(empty.read()))                           # Output: ''

# subprocess: child ka output chup karwana
r = subprocess.run([sys.executable, "-c", "print('hello'); import sys; print('err', file=sys.stderr)"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(r.returncode, r.stdout, r.stderr)                 # Output: 0 None None

# stdout ko Null file se badalna
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    print("shor mat karo")                              # screen par nahi aaya
print(repr(buf.getvalue()))                             # Output: 'shor mat karo\n'
with contextlib.redirect_stdout(io.StringIO()):         # seedha fenk do
    print("gayab")

# ------------------------------------------------------------
# 4.4 Empty collections, dict.get/getattr defaults, no-op callables
# ------------------------------------------------------------
# (a) Collection return karne wale function: None nahi, KHALI collection (list/tuple/dict/set): for loop chal jata.
def find_tags(post):
    return post.get("tags", [])                          # None nahi, [] (empty list = null object for sequences)

for tag in find_tags({"title": "x"}):                    # koi `if tags is not None` nahi
    print(tag)
print(sum(1 for _ in find_tags({"title": "x"})), list(find_tags({"tags": ["a", "b"]})))     # Output: 0 ['a', 'b']

def find_tags_bad(post):
    return post.get("tags")                              # None

try:
    for tag in find_tags_bad({"title": "x"}):
        pass
except TypeError as e:
    print(e)                                             # Output: 'NoneType' object is not iterable

# (b) dict.get(key, default), getattr(obj, name, default), `or` default: chhote Null Objects
d = {"theme": "dark"}
print(d.get("font", "Arial"), getattr(object(), "nickname", "none"), (None or "fallback"))     # Output: Arial none fallback
# `or` ka dhyan: 0, "", [] bhi falsy: `count or 10` me count=0 bhi 10 ban jata. Behtar: `x if x is not None else 10`.
count = 0
print(count or 10, count if count is not None else 10)  # Output: 10 0

# (c) no-op callable: hook/callback ka default
def noop(*args, **kwargs):
    return None

class Downloader:
    def __init__(self, on_progress=noop, on_done=noop):  # koi None-check nahi
        self.on_progress, self.on_done = on_progress, on_done
    def run(self):
        for pct in (50, 100):
            self.on_progress(pct)
        self.on_done("file.zip")
        return "ok"

print(Downloader().run())                                 # Output: ok        (callbacks nahi diye: noop)
seen = []
print(Downloader(on_progress=seen.append).run(), seen)    # Output: ok [50, 100]

# ------------------------------------------------------------
# 4.5 Optional / None checks / exceptions se tulna
# ------------------------------------------------------------
# "Nahi hai" dikhane ke tareeke:
#   1. None return + client check (Optional[X]): simple, par check bhool sakte (type-checker pakadta)
#   2. Exception (KeyError/LookupError): "nahi mila" ek exceptional case ho to; EAFP
#   3. Default value (dict.get(k, default)): chhoti cheez
#   4. Null Object: interface same, kuch na kare / default de (client simple)
#   5. Option/Maybe type (returns/pymaybe libraries): explicit "kuch hai ya nahi"
from typing import Optional

def find_user_none(uid) -> Optional[str]:
    return {1: "amit"}.get(uid)                           # None ho sakta (caller check kare)

def find_user_exc(uid) -> str:
    return {1: "amit"}[uid]                               # KeyError

print(find_user_none(2))                                  # Output: None
try:
    find_user_exc(2)
except KeyError:
    print("KeyError: nahi mila")                          # Output: KeyError: nahi mila

# Kab kaunsa?
#   Null Object : "nahi hai" ka matlab "kuch na karo / default behaviour" ho (logging, guest user, no-op hook)
#   None/Optional : "nahi hai" ek VALID jawab ho jis par caller ko alag action lena (login page par bhejna)
#   Exception : "nahi hona" error hai (config file zaruri, galat id jo kabhi nahi honi chahiye)


# ============================================================
# 5. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 5.1 Anonymous user (Django AnonymousUser jaisa)
# ------------------------------------------------------------
# Django: request.user hamesha ek object (login nahi to AnonymousUser). View me `request.user.is_authenticated`
# bina None-check ke chalta. AnonymousUser ek Null Object (Special Case) hai.
class UserBase(ABC):
    @property
    @abstractmethod
    def is_authenticated(self) -> bool: ...
    @abstractmethod
    def has_perm(self, perm: str) -> bool: ...

class AuthUser(UserBase):
    def __init__(self, username, perms): self.username, self._perms = username, set(perms)
    is_authenticated = True
    def has_perm(self, perm): return perm in self._perms

class AnonymousUser(UserBase):                            # Null Object
    username = ""
    is_authenticated = False
    def has_perm(self, perm): return False

def get_request_user(session):
    return AuthUser(session["user"], session.get("perms", [])) if "user" in session else AnonymousUser()

def dashboard(session):
    user = get_request_user(session)                      # kabhi None nahi
    if not user.is_authenticated:
        return "redirect to login"
    return f"dashboard for {user.username} (admin={user.has_perm('admin')})"

print(dashboard({"user": "amit", "perms": ["admin"]}))    # Output: dashboard for amit (admin=True)
print(dashboard({}))                                      # Output: redirect to login
print(get_request_user({}).has_perm("anything"))          # Output: False       (null: har permission se inkaar)

# ------------------------------------------------------------
# 5.2 Dummy cache, null encryptor/compressor, no-op strategy
# ------------------------------------------------------------
# Django ka DummyCache: cache ka interface, par kuch store nahi (dev/test me caching band karne ke liye): code same.
class Cache(ABC):
    @abstractmethod
    def get(self, key, default=None): ...
    @abstractmethod
    def set(self, key, value): ...

class MemoryCache(Cache):
    def __init__(self): self.data = {}
    def get(self, key, default=None): return self.data.get(key, default)
    def set(self, key, value): self.data[key] = value

class DummyCache(Cache):                                  # Null Object
    def get(self, key, default=None): return default
    def set(self, key, value): pass

calls = {"n": 0}
def expensive(x, cache):
    hit = cache.get(x)
    if hit is not None:
        return hit
    calls["n"] += 1
    cache.set(x, x * x)
    return x * x

mem, dummy = MemoryCache(), DummyCache()
print(expensive(4, mem), expensive(4, mem), calls["n"])            # Output: 16 16 1      (cache chala)
calls["n"] = 0
print(expensive(4, dummy), expensive(4, dummy), calls["n"])        # Output: 16 16 2      (dummy: har baar compute)
# Dev/test me DummyCache lagao: expensive() ka code nahi badla.

# Null strategy: "kuch na karo" strategy (Strategy ka NullObject)
class Compressor(ABC):
    @abstractmethod
    def compress(self, data: bytes) -> bytes: ...
class ZlibCompressor(Compressor):
    def compress(self, data):
        import zlib; return zlib.compress(data)
class NoCompression(Compressor):                          # Null Object: identity
    def compress(self, data): return data

payload = b"abc" * 100
print(len(ZlibCompressor().compress(payload)) < len(payload), NoCompression().compress(payload) == payload)    # Output: True True
# "Compression nahi chahiye" ko if-else se nahi, NoCompression object se. (Strategy file 46: NoDiscount, FreeShipping bhi null.)

# ------------------------------------------------------------
# 5.3 Event handlers / hooks ka default no-op
# ------------------------------------------------------------
# Framework base class me hooks ke default khali (Template Method ke hooks, file 50): subclass chahe to override.
class Plugin:
    def before(self, ctx): pass                           # default null behaviour
    def after(self, ctx): pass

class AuditPlugin(Plugin):
    def __init__(self): self.log = []
    def before(self, ctx): self.log.append(f"before {ctx}")

def run_with(plugin, ctx):
    plugin.before(ctx); result = ctx * 2; plugin.after(ctx)
    return result

audit = AuditPlugin()
print(run_with(Plugin(), 5), run_with(audit, 5), audit.log)       # Output: 10 10 ['before 5']

# ------------------------------------------------------------
# 5.4 Test doubles / Mock
# ------------------------------------------------------------
# Tests me asli service (email, payment) ki jagah "kuch na karne wala" double: NullObject (ya Mock). Service ko
# constructor se do (DI, file 33).
class EmailSender(ABC):
    @abstractmethod
    def send(self, to, body): ...
class NullEmailSender(EmailSender):
    def __init__(self): self.sent = []                    # kuch yaad rakhe to Spy
    def send(self, to, body): self.sent.append((to, body))
class Signup:
    def __init__(self, sender: EmailSender): self.sender = sender
    def register(self, email):
        self.sender.send(email, "welcome")
        return "registered"

null_sender = NullEmailSender()
print(Signup(null_sender).register("a@x.com"), null_sender.sent)  # Output: registered [('a@x.com', 'welcome')]

from unittest.mock import MagicMock
mock = MagicMock()                                         # MagicMock: universal null (har attribute/call chalta, yaad rakhta)
mock.anything.at_all(1, 2)
print(mock.anything.at_all.call_args)                      # Output: call(1, 2)
# MagicMock ek "Universal Null + spy" hai (3.3 ka Null jaisa, par calls record karta).

# ------------------------------------------------------------
# 5.5 Aur jagah jahan Null Object dikhta hai
# ------------------------------------------------------------
#   - Python std lib: logging.NullHandler, contextlib.nullcontext, os.devnull, subprocess.DEVNULL, io.StringIO
#                     (kheench ke fenkne ko), itertools.repeat/chain (empty), `()`/`[]` empty collections,
#                     unittest.mock.Mock/MagicMock, warnings.catch_warnings, threading.Lock vs dummy lock
#   - Frameworks: Django AnonymousUser, DummyCache, DummyBackend (email: locmem/dummy), null storage, Django
#                 TemplateDoesNotExist ignoring, SQLAlchemy NullPool, Flask NullSession, Rails (NullObject gems)
#   - Libraries: structlog/loguru no-op logger, tqdm(disable=True), OpenTelemetry NoOp tracer/meter (library trace
#                chalu ho ya na ho, code same), requests-mock
#   - OOP idioms: NullLogger, NullIterator, NoOpStrategy, NullState, EmptyList, GuestUser, DefaultConfig
#   - Java: Collections.emptyList(), Optional.empty(), NullAppender (log4j), Objects.requireNonNullElse
#   - Frontend: noop callbacks `() => {}`, empty array `[]`, React `null` render (alag), Redux initial state
#   - Real life: guest badge, zero rupee note, mute button
#
# tqdm(disable=True) aur OpenTelemetry NoOp: observability library ka noop mode: instrumentation code same, chalu ya band.
# threading me dummy lock:
class DummyLock:
    def __enter__(self): return self
    def __exit__(self, *exc): return False
    def acquire(self, *a, **k): return True
    def release(self): pass

with DummyLock():
    print("single-thread mode: lock ke bina chala")        # Output: single-thread mode: lock ke bina chala


# ============================================================
# 6. Null Object vs None vs Optional vs Exceptions vs Strategy
# ============================================================

# | Point            | Null Object                          | None / Optional                    | Exception                      | Strategy (no-op)             |
# |------------------|--------------------------------------|------------------------------------|--------------------------------|------------------------------|
# | "Nahi hai" kaise | Wahi interface ka object, kuch na kare| None (caller check kare)          | Error phenkna                  | "kuch na karo" algorithm     |
# | Client code      | Simple (koi check nahi)              | Check har jagah                    | try/except                     | Simple                       |
# | Bhool ka asar    | Safe (kuch nahi hota)                | AttributeError/TypeError           | Unhandled crash                | Safe                         |
# | Chhupe errors    | Haan (silent) - khatra               | Nahi (crash: visible)              | Nahi (visible)                 | Haan                         |
# | "Nahi hai" ka matlab | Default behaviour OK             | Caller ko alag action              | Error hai                      | Default behaviour OK         |
# | Example          | NullLogger, AnonymousUser, DummyCache| dict.get() -> None                 | KeyError, FileNotFoundError    | NoDiscount, NoCompression    |
#
# Ek line: Null Object = "kuch na karne wala object None ki jagah". None = "kuch nahi" ka sanket (check zaruri).
#          Exception = "ye hona nahi chahiye tha".
#
# Null Object aur Strategy: NoDiscount/NoCompression Strategy ka Null Object hai (same interface, kuch na kare).
# Null Object aur State: "NullState" (idle, kuch nahi) bhi.
# Null Object aur Proxy: Proxy asli ko forward karta, Null kuch nahi.
# Null Object aur Special Case (Fowler): Special Case Null Object ka bada roop: sirf kuch na karna nahi, kuch
# specific default (guest greeting, 0 discount) deta.

# Same kaam teen tarah se: discount nikalna
def discount_none(customer):                              # None
    return customer.discount_percent() if customer is not None else 0

def discount_exc(customers, cid):                         # Exception
    try:
        return customers[cid].discount_percent()
    except KeyError:
        return 0

def discount_null(cid):                                   # Null Object
    return find_customer(cid).discount_percent()

print(discount_none(None), discount_exc(CUSTOMERS, 99), discount_null(99), discount_null(1))   # Output: 0 0 0 15


# ============================================================
# 7. Pitfalls (silent errors, galat jagah par null, shared mutable state)
# ============================================================

# --- 7.1 Null Object bug chhupa deta (silent failure) ---
# "Nahi mila" kabhi-kabhi error hota. NullCustomer se aage chalta rahe to galat kaam ho sakta.
def send_invoice_email(customer):
    return f"invoice sent to {customer.name}"             # Guest ko bhej diya?!

print(send_invoice_email(find_customer(99)))              # Output: invoice sent to Guest      (galat id thi, par kisi ko pata nahi chala)
# Fix: jahan "nahi hai" matlab error hai wahan explicit check ya exception:
def send_invoice_email_safe(customer):
    if customer.is_null:
        raise LookupError("customer maujood nahi: invoice nahi bhej sakte")
    return f"invoice sent to {customer.name}"

try:
    send_invoice_email_safe(find_customer(99))
except LookupError as e:
    print(e)                                              # Output: customer maujood nahi: invoice nahi bhej sakte
# Rule: Null Object tab jab "kuch na karna" SAHI behaviour ho; warna None/exception.

# --- 7.2 Universal Null typos chhupa deta ---
class Config:
    def __init__(self): self.port = 8080
cfg = Config()
print(getattr(cfg, "prot", NULL))                          # Output: Null        (typo: "port" nahi, "prot" likha: error nahi mila)
# Universal Null (3.3) kaafi dangerous: typos/bugs silently pass. Sirf wahan jahan optional chaining zaruri (data/JSON
# navigation), aur logging/metrics jaisi non-critical jagah.

# --- 7.3 Null me state: shared hone par dikkat ---
class BadNullCounter:
    def __init__(self): self.calls = 0
    def record(self, x): self.calls += 1                  # null par state!
shared_null = BadNullCounter()
a, b = shared_null, shared_null
a.record(1); b.record(2)
print(a.calls)                                            # Output: 2        (do clients ka null state mix)
# Null Object stateless/immutable rakho (ya per-client naya).

# --- 7.4 Null Object ko poora interface implement karna padta ---
# Interface bada ho to Null me bahut methods (boilerplate): ABC se enforce, ya __getattr__ universal null (khatra 7.2).
# Naya method interface me jode to NullObject me bhi jodo (ABC abstract method se pakda jayega).
class LoggerV2(LoggerBase):
    @abstractmethod
    def warn(self, msg): ...
class OldNullLogger(NullLogger, LoggerV2): pass           # warn nahi likha
try:
    OldNullLogger()
except TypeError:
    print("naye abstract method (warn) ka null implement nahi: TypeError")   # Output: naye abstract method (warn) ka null implement nahi: TypeError

# --- 7.5 `or` se default ka jaal (falsy values) ---
# `logger or NullLogger()` theek (logger object truthy), par `count or 10` me 0 bhi default ho jata (4.4). Objects ke
# liye `x if x is not None else Null()` safe; agar object __bool__/__len__ define kare (jaise khali collection-like) to `or`
# galat NullLogger de sakta.
class EmptyLogger(ListLogger):
    def __len__(self): return len(self.lines)             # shuru me 0 -> falsy
empty_but_real = EmptyLogger()
print((empty_but_real or NullLogger()).__class__.__name__)    # Output: NullLogger      (real logger ko falsy samajh ke null laga diya!)
print((empty_but_real if empty_but_real is not None else NullLogger()).__class__.__name__)    # Output: EmptyLogger

# --- 7.6 Null ko check karna (is_null) ---
# Kabhi caller ko pata hona chahiye ki null mila (UI par "login karo" dikhana). is_null property/isinstance ya
# `user.is_authenticated` jaisi MEANINGFUL property do (is_null se behtar: domain ki bhasha).

# --- 7.7 Overuse ---
# Har jagah NullObject (har class ke liye) mat banao. Sirf jahan None-checks bahut aate aur "kuch na karo" sahi hai.


# ============================================================
# 8. UML diagram
# ============================================================

#      +----------+          +------------------------+
#      |  Client  |--------->|   <<interface>>        |
#      +----------+          |   AbstractObject       |
#                            +------------------------+
#                            | + request()            |
#                            +------------------------+
#                                      ^
#                         +------------+-------------+
#                +----------------+        +----------------+
#                |  RealObject    |        |  NullObject    |
#                +----------------+        +----------------+
#                | + request():   |        | + request():   |
#                |   asli kaam    |        |   (kuch nahi)  |
#                +----------------+        +----------------+
#
#      Client ko pata nahi Real hai ya Null: dono same interface.
#
# Mermaid:
mermaid_null = """
classDiagram
    class AbstractObject {
        <<interface>>
        +request()
    }
    class RealObject {
        +request()
    }
    class NullObject {
        +request()
    }
    class Client
    AbstractObject <|.. RealObject
    AbstractObject <|.. NullObject
    Client ..> AbstractObject : uses
"""
print(mermaid_null.strip().splitlines()[0])                # Output: classDiagram

# Flow:  collaborator = real_object or NullObject()  ->  client.collaborator.request()  (check ke bina)
#        Real: asli kaam | Null: kuch nahi (ya default)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. None-checks gayab: client code saaf (`if x is not None` ka shor khatam)
#   2. Polymorphism: Real aur Null same interface, client ko farak nahi
#   3. Crash kam: AttributeError/TypeError (None par call) ki jagah safe default
#   4. Defaults ek jagah (NullObject me), har client me nahi (DRY)
#   5. Optional dependencies (logger, cache, callback) aasan: default Null do
#   6. Testing: Null/Dummy se asli service ko badalna aasan
#   7. Python me halka: no-op function, empty collection, nullcontext, NullHandler
#
# --- Nuksan ---
#   1. Silent failures: galat input/missing data ka error chhup jata (sabse bada khatra)
#   2. Debugging mushkil: "kuch hua kyun nahi?" (Null ne chup chaap kha liya)
#   3. Har abstraction ke liye NullObject banana (boilerplate, interface badhe to sab Null update)
#   4. Client ko kabhi Null pehchanna padta (is_null) to pattern ka fayda kam
#   5. Universal Null (__getattr__) typos chhupata, type-checker/IDE confuse
#   6. Null me state ho to share karna khatarnak
#   7. Semantics galat: "nahi hai" ka matlab hamesha "kuch na karo" nahi hota
#
# --- Kab USE karein ---
#   [ok] "Nahi hai" par "kuch na karo / default" sahi behaviour ho (logging, guest user, no-op hook, dummy cache)
#   [ok] Bahut jagah `if x is not None` check ho raha ho aur sab me same default
#   [ok] Optional collaborator (logger, metrics, callback, plugin) jise default me chup rehna ho
#   [ok] Python me chhote roop (empty collection, noop, nullcontext, NullHandler) ki jagah
#
# --- Kab NAHI karein ---
#   [x] "Nahi mila" ek ERROR hai (galat id, missing config) -> exception, silent null nahi
#   [x] Caller ko alag action lena hai (redirect, 404) -> Optional/None ya explicit result (domain property)
#   [x] Sirf ek jagah check hai -> seedha if
#   [x] Interface bahut bada aur Null ka matlab har method ke liye tay nahi -> None/exception
#   [x] "Nahi hai" aur "khali hai" me farak zaruri (alag semantics) -> Optional / Result type
#   [x] Python me dict.get(default)/getattr default kaafi hai


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Error-case me Null Object (galat id par Guest): bug chhup jata; exception ya explicit check do
#   2. Universal Null (__getattr__) har jagah: typos chhup jate; limited use
#   3. Null Object me state rakhna aur share karna (clients ka state mix)
#   4. `x or NullObject()` jab x falsy-but-real ho sakta (khali collection-like): `is not None` use karo
#   5. Null aur None dono mix (kabhi None, kabhi Null): consistent rakho (kabhi None return na karo)
#   6. Null Object ka interface adhura (naya method add hone par Null me bhool): ABC abstractmethod
#   7. Client me `isinstance(x, NullObject)` bahut check karna (pattern ka point khatam): meaningful property do
#   8. "Kuch na karo" semantics poochhe bina Null lagana (payment null: paise gaye?)
#   9. Null Object ka naam/doc na dena ("kya karta?"): docstring me batao
#  10. Empty collection ki jagah None return karna (caller check kare): [] / () / {} return karo
#  11. Mutable default argument se confuse (def f(logger=[]) ka bug): None/Null default (`logger or NullLogger()`)
#  12. Null Object ko Strategy/State/Proxy ka replacement samajhna (ye unka ek special roop hai)
#
# Interview Q&A:
#   Q1. Null Object pattern kya hai?
#       A: None ki jagah ek object dena jo wahi interface rakhta aur "kuch nahi karta" (ya default deta), taaki client ko
#          None-checks na karne padein.
#
#   Q2. Kab use karte hain?
#       A: Jab "nahi hai" par default/no-op behaviour sahi ho aur kai jagah None-check ho raha ho: logger, guest user,
#          dummy cache, no-op callbacks.
#
#   Q3. Null Object aur None/Optional me farak?
#       A: None ko caller ko check karna padta (nahi to crash). Null Object same interface ka object, check ki zarurat
#          nahi (polymorphism). Par None errors visible rakhta, Null chhupa sakta.
#
#   Q4. Null Object ka sabse bada khatra?
#       A: Silent failure: missing data/galat input ko chup chaap ignore karke bug chhupa deta.
#
#   Q5. Null Object aur Special Case me farak?
#       A: Null Object: "kuch na karo". Special Case (Fowler): kisi special situation ka object jo specific default
#          behaviour deta (AnonymousUser, guest greeting, 0 discount). Null Object uska ek roop.
#
#   Q6. Python me Null Object ke udaharan?
#       A: logging.NullHandler, contextlib.nullcontext, os.devnull / subprocess.DEVNULL, empty list/dict, no-op
#          lambda, Django AnonymousUser/DummyCache, unittest.mock.MagicMock.
#
#   Q7. Null Object aur Strategy me rishta?
#       A: "Kuch na karne wali" strategy (NoDiscount, NoCompression) khud ek Null Object hai.
#
#   Q8. Null Object stateless kyun hona chahiye?
#       A: Aam taur par ek hi instance share hota; state ho to ek client ka asar doosre par.
#
#   Q9. Empty collection aur Null Object?
#       A: Khali list/dict/tuple sequences ka natural Null Object: for loop chalta, len 0, koi None-check nahi.
#
#   Q10. Universal Null (__getattr__) ke fayde-nuksan?
#        A: Safe navigation (chain me crash nahi), par typos/bugs chhup jate, IDE/type-checker confuse.
#
#   Q11. Null Object ko pehchane kaise (zarurat par)?
#        A: Meaningful domain property (is_authenticated, is_guest), ya is_null; isinstance kam.
#
#   Q12. Null Object SOLID ka kaun sa principle follow karta hai?
#        A: LSP (Null har jagah Real ki jagah chale), OCP (naya Null client badle bina), DIP (client abstraction par).


# ============================================================
# Quick Comparison
# ============================================================

# Null Object   -> "kuch na karne wala" object (None ki jagah), same interface
# None/Optional -> "kuch nahi" ka sanket, caller check kare
# Exception     -> "nahi hona chahiye tha": error
# Default value -> chhoti cheez (dict.get(k, d))
# Strategy(no-op)-> Null Object ka ek roop (NoDiscount, NoCompression)
# Special Case  -> Null Object + specific defaults (AnonymousUser)
# Empty collection -> sequences ka Null Object ([] / () / {})
#
# Null Object = "mute button: awaaz ka button dabao, kuch nahi hota par chalta rehta"


# ============================================================
# Quick Revision
# ============================================================

# Null Object
#     -> None ki jagah wahi-interface ka "kuch na karne wala" object
#
# Participants
#     -> AbstractObject, RealObject, NullObject, Client
#
# Python
#     -> NullLogger class, empty collections, noop callables, logging.NullHandler, contextlib.nullcontext,
#        os.devnull / DEVNULL, `x or NullObject()` ya `is not None`, universal Null (__getattr__, careful)
#
# Kab
#     -> "nahi hai" par default/no-op sahi ho; None-checks bahut
#
# Dhyan
#     -> silent failures (error case me nahi), stateless/shared, poora interface, falsy-but-real (`or` jaal)
#
# Real-world
#     -> NullHandler, nullcontext, AnonymousUser, DummyCache, no-op hooks, MagicMock, OpenTelemetry NoOp
#
# vs None/Exception
#     -> default behaviour vs caller ko alag action vs error
#
# Principles
#     -> LSP, polymorphism, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Null Object    -> "MUTE BUTTON: KUCH NAHI HOTA PAR CHALTA HAI"
# None           -> "CHECK KARO, WARNA CRASH"
# Null           -> "SAME INTERFACE, KUCH NA KARE"
# Danger         -> "ERROR CHHUP JATA (SILENT)"
# Stateless      -> "SHARED NULL ME STATE MAT RAKHO"
# Collections    -> "None NAHI, [] RETURN KARO"
# or             -> "x or Null: FALSY-REAL KA JAAL (is not None)"
# Python         -> "NullHandler / nullcontext / DEVNULL / noop"
