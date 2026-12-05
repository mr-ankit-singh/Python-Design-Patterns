# Creational Pattern (alternative): Dependency Injection (DI)

# Intent (maqsad):
#   Ek object ko apni dependencies (jin objects par wo nirbhar hai) KHUD BANANE ke bajaye,
#   BAHAR SE DE do (inject karo). Object sirf "mujhe kya chahiye" (interface) batata hai,
#   "kaun sa concrete, kaise bana" ye bahar wala decide karta hai.
#   Matlab: `self.db = MySQL()` mat likho. `def __init__(self, db)` likho aur bahar se do.
#
# Real life: Torch me batteries. Torch khud battery nahi banati, aap daalte ho (inject).
# Aaj AA battery, kal rechargeable, torch ko farak nahi. Ya: laptop charger ke liye alag socket,
# jis bhi wall se plug karo (dependency bahar se aati hai).
#
# Factory/Singleton = "object KAUN banayega" ka sawaal (creation ke patterns).
# DI = "object ko apne dependencies KHUD banane ki zarurat hi na pade" (creation ka alternative,
#      kai baar in patterns ki jagah DI lagta hai).

'''
  1. Intent aur Problem (hard-coded dependency, tight coupling)
  2. Structure (Client, Service/Interface, Injector/Composition root)
  3. Teen tarah ka injection
     3.1 Constructor injection (sabse achha)
     3.2 Setter / attribute injection
     3.3 Method (parameter) injection
  4. Interface ke liye ABC / Protocol
  5. Testing: fake, stub, mock (DI ka sabse bada fayda)
  6. Composition root (ek jagah wiring)
  7. DI Container (auto-wiring, singleton / transient, circular detect)
  8. Service Locator (anti-pattern) vs DI
  9. DI se creational patterns ki jagah
     9.1 Singleton ki jagah (ek instance inject karo)
     9.2 Factory inject karna
     9.3 Config inject karna
  10. Real-world examples
     10.1 FastAPI Depends (mini version)
     10.2 pytest fixtures
     10.3 Flask/Django, Spring, .NET, Angular
  11. Pythonic tareeke (default args, callable, functools.partial)
  12. UML diagram
  13. Fayde-Nuksan, kab use karein / kab nahi
  14. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: class apni dependencies khud banati hai ---
class SmtpEmailSender:
    def send(self, to, text):
        return f"SMTP email sent to {to}: {text}"       # asli me network/server

class OrderServiceBad:
    def __init__(self):
        self.mailer = SmtpEmailSender()                 # concrete class HARD-CODED, khud bana li

    def place_order(self, user, item):
        return self.mailer.send(user, f"order placed: {item}")

print(OrderServiceBad().place_order("amit@x.com", "book"))
# Output: SMTP email sent to amit@x.com: order placed: book

# NUKSAN:
# 1. Tight coupling: OrderService SmtpEmailSender se chipki hai. SMS ya Slack bhejna ho to class badlo.
# 2. Test nahi ho sakta: place_order test karte hi asli SMTP chalega (network, mehenga, side-effect)
#    "Mail bheji kya?" ye bina asli mail bheje check hi nahi kar sakte.
# 3. Config badalna mushkil: dev me console print, prod me SMTP (code badalna padega)
# 4. Dependencies chhupi hui: bahar se dekh ke pata nahi OrderService ko kya kya chahiye
# 5. Reuse nahi: SmtpEmailSender ka naya object har OrderService me (shared ek hona chahiye to?)
#
# Chahiye: OrderService ko bas "ek sender jo send() kare" chahiye. Kaun sa sender ye BAHAR se aaye.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Client (Consumer)   : jisko dependency chahiye (OrderService)
#   Service (Dependency): jo chahiye (EmailSender interface + concrete implementations)
#   Interface           : Client sirf isko jaanta hai (ABC / Protocol / duck typing)
#   Injector            : jo concrete dependency bana ke Client ko deta hai
#                         (simple: main() / composition root; bada: DI container)
#
# Flow:
#   Injector -> Service banao -> Client(service) banao (service inject) -> Client use kare
#
# Do alag cheezein (confuse mat karna):
#   Dependency INVERSION (DIP)  : principle. Upar wali class neeche wali ke CONCRETE par nahi,
#                                 ABSTRACTION par nirbhar ho.
#   Dependency INJECTION (DI)   : technique. Dependency bahar se dena.
#   IoC (Inversion of Control)  : bada idea. Control bahar wale ke paas (framework/container).
#   DI Container                : tool jo injection automatic karta hai.
# DI, DIP ko lagu karne ka tareeka hai.


# ============================================================
# 3. Teen tarah ka injection
# ============================================================

# ------------------------------------------------------------
# 3.1 Constructor injection (sabse achha)
# ------------------------------------------------------------
class ConsoleSender:
    def send(self, to, text):
        return f"CONSOLE to {to}: {text}"

class SmsSender:
    def send(self, to, text):
        return f"SMS to {to}: {text}"

class OrderService:
    def __init__(self, sender):                          # dependency bahar se aati hai
        self.sender = sender

    def place_order(self, user, item):
        return self.sender.send(user, f"order placed: {item}")

print(OrderService(ConsoleSender()).place_order("amit", "book"))     # Output: CONSOLE to amit: order placed: book
print(OrderService(SmsSender()).place_order("amit", "book"))         # Output: SMS to amit: order placed: book

# OrderService ki ek line nahi badli, sender badla to behaviour badla. Dependency __init__ ke signature me
# DIKHTI hai (saaf), aur object bante hi poori tarah ready (adhura nahi).
# Fayde: dependency required (bhool nahi sakte), object immutable-friendly, sabse saaf.

# ------------------------------------------------------------
# 3.2 Setter / attribute injection
# ------------------------------------------------------------
class ReportService:
    def __init__(self):
        self.formatter = None                            # baad me set hoga

    def set_formatter(self, formatter):                  # setter injection
        self.formatter = formatter

    def render(self, data):
        if self.formatter is None:
            raise RuntimeError("formatter set nahi hua")
        return self.formatter(data)

rs = ReportService()
try:
    rs.render([1, 2])
except RuntimeError as e:
    print(e)                                             # Output: formatter set nahi hua
rs.set_formatter(lambda d: ", ".join(map(str, d)))
print(rs.render([1, 2]))                                 # Output: 1, 2
# Kab: dependency optional hai, ya baad me badalni hai, ya circular dependency todni hai.
# Nuksan: object adhura ban sakta hai (set karna bhool gaye), dependency chhupi hui.

# ------------------------------------------------------------
# 3.3 Method (parameter) injection
# ------------------------------------------------------------
class Exporter:
    def export(self, data, writer):                      # writer har call me alag ho sakta hai
        return writer(data)

ex = Exporter()
print(ex.export([1, 2], writer=lambda d: f"A:{d}"))      # Output: A:[1, 2]
print(ex.export([1, 2], writer=lambda d: f"B:{len(d)}")) # Output: B:2
# Kab: dependency sirf ek method ko chahiye aur har call me badal sakti hai (current user, request, clock).

# Teeno ka summary:
#   Constructor : zaruri aur lambe time ki dependency (DEFAULT yahi chuno)
#   Setter      : optional / baad me badalne wali
#   Method      : sirf us call ke liye
# (Interface injection bhi hota hai, Java me; Python me aksar nahi.)


# ============================================================
# 4. Interface ke liye ABC / Protocol
# ============================================================

from abc import ABC, abstractmethod
from typing import Protocol

# --- ABC: explicit contract (inherit karna padta hai) ---
class Notifier(ABC):
    @abstractmethod
    def notify(self, user: str, message: str) -> str: ...

class EmailNotifier(Notifier):
    def notify(self, user, message):
        return f"EMAIL({user}): {message}"

class PushNotifier(Notifier):
    def notify(self, user, message):
        return f"PUSH({user}): {message}"

# --- Protocol: structural (inherit nahi karna, bas methods hon) ---
class UserRepository(Protocol):
    def add(self, name: str) -> int: ...
    def get(self, user_id: int) -> str | None: ...

class InMemoryUserRepository:                            # kisi se inherit nahi
    def __init__(self):
        self._data = {}
        self._next = 1
    def add(self, name):
        uid = self._next
        self._data[uid] = name
        self._next += 1
        return uid
    def get(self, user_id):
        return self._data.get(user_id)

class UserService:
    def __init__(self, repo: UserRepository, notifier: Notifier):
        self.repo = repo
        self.notifier = notifier

    def register(self, name):
        uid = self.repo.add(name)
        note = self.notifier.notify(name, "welcome!")
        return uid, note

svc = UserService(InMemoryUserRepository(), EmailNotifier())
print(svc.register("Amit"))                              # Output: (1, 'EMAIL(Amit): welcome!')
print(svc.register("Riya"))                              # Output: (2, 'EMAIL(Riya): welcome!')
print(svc.repo.get(2))                                   # Output: Riya

svc2 = UserService(InMemoryUserRepository(), PushNotifier())
print(svc2.register("Karan"))                            # Output: (1, 'PUSH(Karan): welcome!')

# UserService ko pata hi nahi repo memory me hai ya DB me, notifier email hai ya push.
# (ABC vs Protocol: Protocol ka detail file 02 me; library likhte ho to Protocol, app me ABC bhi theek.)

try:
    Notifier()
except TypeError:
    print("abstract Notifier ka seedha object nahi")    # Output: abstract Notifier ka seedha object nahi


# ============================================================
# 5. Testing: fake, stub, mock
# ============================================================

# DI ka sabse bada fayda: test me asli (mehenge/side-effect wale) ki jagah naqli dependency daal do.
#   Stub : fixed jawab deta hai
#   Fake : halka kaam karne wala asli jaisa (in-memory DB)
#   Mock : kya-kya call hua ye yaad rakhta hai, baad me verify karte hain
#   Spy  : asli ke saath-saath record bhi karta hai

class SpyNotifier(Notifier):                             # hamara apna fake/spy
    def __init__(self):
        self.sent = []
    def notify(self, user, message):
        self.sent.append((user, message))
        return "fake-sent"

repo = InMemoryUserRepository()                          # asli DB nahi, in-memory fake
spy = SpyNotifier()
service = UserService(repo, spy)

uid, note = service.register("Test User")
print(uid, note)                                         # Output: 1 fake-sent
print(spy.sent)                                          # Output: [('Test User', 'welcome!')]
print(repo.get(uid))                                     # Output: Test User
# Bina SMTP/DB/network ke poora register() flow test ho gaya, aur verify bhi kiya ki mail gayi.

# --- unittest.mock se mock ---
from unittest.mock import Mock

mock_notifier = Mock(spec=Notifier)                      # spec: sirf Notifier ke methods allowed (typo pakda jata hai)
mock_notifier.notify.return_value = "mocked"
service = UserService(InMemoryUserRepository(), mock_notifier)

print(service.register("Amit"))                          # Output: (1, 'mocked')
mock_notifier.notify.assert_called_once_with("Amit", "welcome!")
print(mock_notifier.notify.call_count)                   # Output: 1
try:
    mock_notifier.send("x")                              # Notifier me send() hai hi nahi
except AttributeError:
    print("spec ne galat method pakda")                  # Output: spec ne galat method pakda

# --- Bina DI wala code test karne ki koshish (patch se, jugaad) ---
# OrderServiceBad ko test karne ke liye `unittest.mock.patch("module.SmtpEmailSender")` karna padta hai:
# yani kaam to ho jata hai, par code ki design ki kamzori ke upar patch. DI me patch ki zarurat hi nahi.
from unittest.mock import patch

with patch(f"{__name__}.SmtpEmailSender") as FakeSmtp:
    FakeSmtp.return_value.send.return_value = "patched"
    print(OrderServiceBad().place_order("a", "b"))       # Output: patched
# Chalta hai, par module path string par nirbhar, tootne wala (rename kiya to test tut gaya).


# ============================================================
# 6. Composition root (ek jagah wiring)
# ============================================================

# Saari dependencies BANANE aur JODNE ka kaam ek hi jagah: application ke entry point (main) par.
# Baaki code me kahin `SmtpSender()` nahi banta: sirf constructor se aata hai.
#
#   def main():                      # <- composition root
#       config = load_config()
#       db = Database(config.db_url)
#       repo = SqlUserRepository(db)
#       notifier = EmailNotifier(config.smtp)
#       service = UserService(repo, notifier)
#       app = Application(service)
#       app.run()

class Config:
    def __init__(self, env):
        self.env = env

def build_app(config: Config) -> UserService:
    # saara wiring ek function me
    repo = InMemoryUserRepository()
    notifier = PushNotifier() if config.env == "prod" else EmailNotifier()
    return UserService(repo, notifier)

dev_app = build_app(Config("dev"))
prod_app = build_app(Config("prod"))
print(dev_app.register("Amit")[1])                       # Output: EMAIL(Amit): welcome!
print(prod_app.register("Amit")[1])                      # Output: PUSH(Amit): welcome!

# Faida: env badla, ek jagah badla. UserService, repo, notifier ke andar koi `if env == "prod"` nahi.
# Yehi wo "composition root" hai jiska zikr file 18 (SOLID, DIP) me hua tha.
# Galti: wiring ke if-else ko service ke andar daalna (phir DI ka matlab hi kya raha).


# ============================================================
# 7. DI Container (auto-wiring, singleton / transient, circular detect)
# ============================================================

# Bahut saari classes ho to haath se wiring (6) lambi ho jati hai. DI Container type hints dekh ke
# khud dependencies bana ke deta hai (auto-wiring). Python me libraries: dependency-injector,
# injector, punq, lagom, FastAPI Depends. Neeche mini container (samajhne ke liye).

import inspect
import typing

class Container:
    def __init__(self):
        self._providers = {}      # abstract -> (impl_or_factory, singleton?)
        self._singletons = {}
        self._resolving = []      # circular dependency pakadne ke liye

    def register(self, abstract, impl=None, *, singleton=False, factory=None):
        self._providers[abstract] = (factory or impl or abstract, singleton, factory is not None)

    def resolve(self, abstract):
        if abstract in self._singletons:                 # singleton pehle se bana hai
            return self._singletons[abstract]

        if abstract in self._resolving:
            chain = " -> ".join(c.__name__ for c in self._resolving + [abstract])
            raise RuntimeError(f"Circular dependency: {chain}")

        target, singleton, is_factory = self._providers.get(abstract, (abstract, False, False))
        self._resolving.append(abstract)
        try:
            if is_factory:
                instance = target(self)                   # factory ko container do
            else:
                if inspect.isabstract(target) or (isinstance(target, type) and getattr(target, "_is_protocol", False)):
                    raise LookupError(f"{target.__name__} register nahi hai (interface hai, implementation batao)")
                instance = self._build(target)
        finally:
            self._resolving.pop()

        if singleton:
            self._singletons[abstract] = instance
        return instance

    def _build(self, cls):
        hints = typing.get_type_hints(cls.__init__)       # {"repo": UserRepository, "notifier": Notifier, ...}
        params = inspect.signature(cls.__init__).parameters
        kwargs = {}
        for name, param in params.items():
            if name == "self" or param.kind in (param.VAR_POSITIONAL, param.VAR_KEYWORD):
                continue
            if name in hints and hints[name] is not inspect.Parameter.empty:
                kwargs[name] = self.resolve(hints[name])  # dependency recursively banao
            elif param.default is param.empty:
                raise LookupError(f"{cls.__name__}.{name} ka type hint nahi, resolve nahi kar sakta")
        return cls(**kwargs)

container = Container()
container.register(Notifier, EmailNotifier)                       # interface -> implementation
container.register(UserRepository, InMemoryUserRepository, singleton=True)   # ek hi repo sabko

# UserService ke __init__ me type hints (repo: UserRepository, notifier: Notifier): container khud bharega
s1 = container.resolve(UserService)
s2 = container.resolve(UserService)
print(type(s1.notifier).__name__, type(s1.repo).__name__)         # Output: EmailNotifier InMemoryUserRepository
print(s1 is s2)                                                   # Output: False    (UserService transient: har baar naya)
print(s1.repo is s2.repo)                                         # Output: True     (repo singleton: sab share)
print(s1.notifier is s2.notifier)                                 # Output: False    (notifier transient)

s1.register("Amit")
print(s2.repo.get(1))                                             # Output: Amit    (same repo, to s2 ko bhi dikha)

# Implementation badalna = ek line (composition root me), UserService me kuch nahi:
container.register(Notifier, PushNotifier)
print(type(container.resolve(UserService).notifier).__name__)     # Output: PushNotifier

# --- Factory se register (config/args chahiye wale objects) ---
class SmtpNotifier(Notifier):
    def __init__(self, host: str, port: int):
        self.host, self.port = host, port
    def notify(self, user, message):
        return f"SMTP[{self.host}:{self.port}]({user}): {message}"

container.register(Notifier, factory=lambda c: SmtpNotifier("mail.example.com", 587), singleton=True)
n1, n2 = container.resolve(Notifier), container.resolve(Notifier)
print(n1 is n2, n1.host)                                          # Output: True mail.example.com
print(container.resolve(UserService).register("Riya")[1])         # Output: SMTP[mail.example.com:587](Riya): welcome!

# --- Interface register na ho to saaf error ---
class Cache(ABC):
    @abstractmethod
    def get(self, key): ...

class NeedsCache:
    def __init__(self, cache: Cache):
        self.cache = cache

try:
    container.resolve(NeedsCache)
except LookupError as e:
    print(e)                                                      # Output: Cache register nahi hai (interface hai, implementation batao)

# --- Circular dependency detect ---
class A:
    def __init__(self, b: "B"):
        self.b = b

class B:
    def __init__(self, a: A):
        self.a = a

try:
    Container().resolve(A)
except RuntimeError as e:
    print(e)                                                      # Output: Circular dependency: A -> B -> A
# (Fix: dependency ka design badlo (teesri class nikalo), ya setter injection se ek taraf todo.)

# Scopes (real containers me): singleton (poore app me ek), transient (har baar naya),
# scoped/request (ek request me ek, jaise DB session). Mini container me singleton + transient hain.


# ============================================================
# 8. Service Locator (anti-pattern) vs DI
# ============================================================

# Service Locator: class global registry (file 32) se khud maangti hai: `Locator.get(Notifier)`.
# Dikhne me DI jaisa, par dependency ab chhupi hui hai.

class Locator:
    _services = {}

    @classmethod
    def register(cls, key, svc):
        cls._services[key] = svc

    @classmethod
    def get(cls, key):
        return cls._services[key]

class LocatorUserService:
    def register(self, name):
        notifier = Locator.get(Notifier)                 # andar se maanga: bahar se dikhta nahi!
        return notifier.notify(name, "welcome!")

Locator.register(Notifier, EmailNotifier())
print(LocatorUserService().register("Amit"))             # Output: EMAIL(Amit): welcome!

# Dikkat: LocatorUserService() ko banate waqt pata nahi chalta ki use Notifier chahiye.
try:
    Locator._services.clear()                            # kisi ne register nahi kiya ya test me clear ho gaya
    LocatorUserService().register("Amit")
except KeyError as e:
    print("runtime pe phata, KeyError:", e.args[0].__name__)    # Output: runtime pe phata, KeyError: Notifier

# DI me:  UserService(repo, notifier)  -> kya chahiye signature me dikhta hai, bina diye object banta hi nahi.
#
# | Point               | DI (constructor)               | Service Locator                    |
# |---------------------|--------------------------------|------------------------------------|
# | Dependencies        | Signature me dikhti hain       | Andar chhupi hui                   |
# | Test                | Seedha fake pass karo          | Locator me register/clear karna    |
# | Galat config        | Object banate hi / compile ke paas | Runtime pe, bahut baad me      |
# | Global state        | Nahi                           | Haan (global registry)             |
# | Kab theek           | Almost hamesha                 | Legacy / framework internals       |
#
# Container ko app code me globally `container.resolve()` bulane lage to wo bhi Service Locator ban gaya.
# Container sirf composition root me chale; baaki classes constructor se pate hain.


# ============================================================
# 9. DI se creational patterns ki jagah
# ============================================================

# ------------------------------------------------------------
# 9.1 Singleton ki jagah (ek instance inject karo)
# ------------------------------------------------------------
# Singleton = global access (chhupi dependency, test mushkil). DI me ek hi instance banao
# aur sab ko wohi pass kar do: "ek hi instance" bhi mila, global bhi nahi.

class Database:
    instances = 0
    def __init__(self, url):
        Database.instances += 1
        self.url = url
    def query(self, sql):
        return f"[{self.url}] {sql}"

class UserDao:
    def __init__(self, db: Database): self.db = db
    def find(self, uid): return self.db.query(f"SELECT * FROM users WHERE id={uid}")

class OrderDao:
    def __init__(self, db: Database): self.db = db
    def find(self, oid): return self.db.query(f"SELECT * FROM orders WHERE id={oid}")

db = Database("sqlite:///app.db")                        # ek baar bana (composition root me)
users, orders = UserDao(db), OrderDao(db)                # dono ko wohi inject
print(users.db is orders.db, Database.instances)         # Output: True 1
print(users.find(1))                                     # Output: [sqlite:///app.db] SELECT * FROM users WHERE id=1

# Test me alag Database(":memory:") pass kar do. Singleton me ye mushkil hota (global reset karna padta).

# ------------------------------------------------------------
# 9.2 Factory inject karna
# ------------------------------------------------------------
# Kabhi class ko kai objects banane padte hain (har request ke liye naya). Tab object nahi, FACTORY
# (callable) inject karo.

class Job:
    def __init__(self, job_id): self.job_id = job_id
    def run(self): return f"job {self.job_id} done"

class Scheduler:
    def __init__(self, job_factory):                     # callable inject
        self.job_factory = job_factory
    def run_many(self, n):
        return [self.job_factory(i).run() for i in range(n)]    # har baar naya Job

print(Scheduler(Job).run_many(3))                        # Output: ['job 0 done', 'job 1 done', 'job 2 done']
# Class khud factory hai (callable). Test me `lambda i: FakeJob(i)` pass kar do.
# (Abstract Factory/Factory Method ko DI se milao: factory ko inject karo, file 24-27.)

# ------------------------------------------------------------
# 9.3 Config inject karna
# ------------------------------------------------------------
from dataclasses import dataclass

@dataclass(frozen=True)
class SmtpConfig:
    host: str
    port: int
    use_tls: bool = True

class MailClient:
    def __init__(self, cfg: SmtpConfig):                 # os.environ seedha andar se nahi padhna
        self.cfg = cfg
    def describe(self):
        return f"{self.cfg.host}:{self.cfg.port} tls={self.cfg.use_tls}"

print(MailClient(SmtpConfig("smtp.test", 25, False)).describe())      # Output: smtp.test:25 tls=False
# Config bhi dependency hai: os.environ["SMTP_HOST"] class ke andar mat padho (global, test mushkil).
# Bahar (composition root) padho aur SmtpConfig bana ke inject karo.

# Time/random bhi inject karo (determinism ke liye):
import datetime

class Greeter:
    def __init__(self, clock=datetime.datetime.now):     # default asli clock, test me fake
        self.clock = clock
    def greet(self):
        return "Good morning" if self.clock().hour < 12 else "Good afternoon"

fixed_morning = lambda: datetime.datetime(2026, 1, 1, 9, 0)
fixed_evening = lambda: datetime.datetime(2026, 1, 1, 18, 0)
print(Greeter(fixed_morning).greet())                    # Output: Good morning
print(Greeter(fixed_evening).greet())                    # Output: Good afternoon
# Bina datetime.now() ko patch kiye test ho gaya (kabhi bhi, kisi bhi time par same result).


# ============================================================
# 10. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 10.1 FastAPI Depends (mini version)
# ------------------------------------------------------------
# FastAPI me function ke parameter me `Depends(fn)` likhte ho, framework fn chalake result inject karta hai:
#
#   from fastapi import Depends, FastAPI
#   app = FastAPI()
#
#   def get_db():
#       db = SessionLocal()
#       try:
#           yield db                       # request ke dauran
#       finally:
#           db.close()                     # response ke baad cleanup
#
#   @app.get("/users/{uid}")
#   def read_user(uid: int, db = Depends(get_db)):
#       return db.query(User).get(uid)
#
# Test me: app.dependency_overrides[get_db] = get_test_db   (asli ki jagah fake DB inject)
#
# Mini version (samajhne ke liye):

class Depends:
    def __init__(self, provider):
        self.provider = provider

def call_with_deps(fn, overrides=None, **given):
    overrides = overrides or {}
    sig = inspect.signature(fn)
    kwargs = dict(given)
    for name, param in sig.parameters.items():
        if isinstance(param.default, Depends):
            provider = overrides.get(param.default.provider, param.default.provider)   # override ho to wo
            kwargs[name] = provider()
    return fn(**kwargs)

def get_db():
    return {"engine": "real-db"}

def get_current_user():
    return "amit"

def read_profile(uid: int, db=Depends(get_db), user=Depends(get_current_user)):
    return f"{user} read profile {uid} using {db['engine']}"

print(call_with_deps(read_profile, uid=7))               # Output: amit read profile 7 using real-db

# Test: dependency override (asli ko chhue bina)
print(call_with_deps(read_profile, overrides={get_db: lambda: {"engine": "fake-db"},
                                              get_current_user: lambda: "tester"}, uid=7))
# Output: tester read profile 7 using fake-db

# ------------------------------------------------------------
# 10.2 pytest fixtures
# ------------------------------------------------------------
# pytest ka fixture = DI (parameter ke naam se dependency inject). Test function ke argument me naam likho,
# pytest fixture ko dhoondh ke chalata hai aur value deta hai.
#
#   import pytest
#
#   @pytest.fixture
#   def repo():
#       return InMemoryUserRepository()
#
#   @pytest.fixture
#   def service(repo):                 # fixture khud doosre fixture par nirbhar (auto-wiring)
#       return UserService(repo, SpyNotifier())
#
#   def test_register(service):        # <- inject ho gaya
#       uid, _ = service.register("Amit")
#       assert uid == 1
#
# Mini version:
FIXTURES = {}

def fixture(fn):
    FIXTURES[fn.__name__] = fn
    return fn

def run_test(test_fn):
    cache = {}                                           # ek test ke andar har fixture EK hi baar banta hai (pytest jaisa)
    def provide(name):
        if name not in cache:
            provider = FIXTURES[name]
            deps = {n: provide(n) for n in inspect.signature(provider).parameters}
            cache[name] = provider(**deps)
        return cache[name]
    kwargs = {n: provide(n) for n in inspect.signature(test_fn).parameters}
    return test_fn(**kwargs)

@fixture
def repo():
    return InMemoryUserRepository()

@fixture
def service(repo):
    return UserService(repo, SpyNotifier())

def test_register(service, repo):
    uid, note = service.register("Amit")
    return uid == 1 and note == "fake-sent" and repo.get(1) == "Amit"

print(run_test(test_register))                           # Output: True    (service aur test ko wahi repo mila)

# ------------------------------------------------------------
# 10.3 Flask/Django, Spring, .NET, Angular
# ------------------------------------------------------------
#   - Python: FastAPI Depends, pytest fixtures, dependency-injector, injector, punq,
#             Flask extensions pattern (init_app), Django settings (DB/cache/email backend config se inject)
#   - Java: Spring (@Autowired, @Component, constructor injection, ApplicationContext = container),
#           Guice, Dagger (Android), CDI
#   - .NET: built-in IServiceCollection (AddSingleton / AddScoped / AddTransient)
#   - JS/TS: Angular (providers, constructor injection), NestJS, InversifyJS
#   - Go: wire (compile time DI), constructor functions (Go me aksar manual DI)
#   - Android: Hilt/Dagger
#   Bahut jagah "Inversion of Control container" naam se milta hai (Spring IoC container).


# ============================================================
# 11. Pythonic tareeke
# ============================================================

# Python me bahut baar container ki zarurat hi nahi; language khud kaafi hai.

# ------------------------------------------------------------
# 11.1 Default argument = production dependency, test me override
# ------------------------------------------------------------
import random

class Dice:
    def __init__(self, rng=random):                      # default asli random module
        self.rng = rng
    def roll(self):
        return self.rng.randint(1, 6)

class FixedRng:
    def randint(self, a, b): return 4

print(Dice(FixedRng()).roll())                           # Output: 4     (test: hamesha 4)
print(1 <= Dice().roll() <= 6)                           # Output: True  (asli random)
# Dhyan: default me mutable/mehenga object mat rakho (def time par ek baar banta hai). Module ya function chalega.

# ------------------------------------------------------------
# 11.2 Functions bhi dependency (class zaruri nahi)
# ------------------------------------------------------------
def make_total(price_of):
    def total(items):
        return sum(price_of(i) for i in items)
    return total

prices = {"pen": 10, "book": 100}
total_real = make_total(lambda i: prices[i])
total_test = make_total(lambda i: 1)
print(total_real(["pen", "book"]), total_test(["pen", "book"]))      # Output: 110 2
# Python me functions first-class hain, to chhoti dependency ke liye ABC/class overkill ho sakti hai.

# ------------------------------------------------------------
# 11.3 functools.partial se pehle se wiring
# ------------------------------------------------------------
from functools import partial

def send_alert(sender, level, message):
    return sender.send("ops", f"[{level}] {message}")

alert_critical = partial(send_alert, SmsSender(), "CRITICAL")    # sender aur level pehle se bandh
print(alert_critical("disk full"))                       # Output: SMS to ops: [CRITICAL] disk full

# ------------------------------------------------------------
# 11.4 Module-level wiring (chhote app me)
# ------------------------------------------------------------
# Chhote app me `container.py`/`deps.py` me objects bana do aur import karo. Ye bhi composition root hai
# (par services andar se import na karein, sirf entry point pe). Bada ho to container library.
#
# Kab container library, kab nahi?
#   Haath se wiring / functions kaafi: chhota app, kam dependencies, wiring saaf dikhti hai
#   Container: bahut saari classes, scopes (request-level), config-driven, team standard (Spring jaisa)


# ============================================================
# 12. UML diagram
# ============================================================

#   +------------------+                +---------------------+
#   |    Injector      |  creates &     |  <<interface>>      |
#   | (main/Container) |--------------->|  Service            |
#   +------------------+  injects       +---------------------+
#           |                           | + operation()       |
#           | creates                   +---------------------+
#           v                                     ^
#   +------------------+                  +------+-------+
#   |     Client       |----- uses ------>|              |
#   +------------------+            +-----------+  +-----------+
#   | - service        |            | ServiceA  |  | ServiceB  |
#   | + Client(service)|            +-----------+  +-----------+
#   +------------------+
#
#   Client sirf Service interface jaanta hai. Injector concrete chunta hai aur Client me daalta hai.
#
# Mermaid:
mermaid_di = """
classDiagram
    class Service {
        <<interface>>
        +operation()
    }
    class ServiceA
    class ServiceB
    class Client {
        -service: Service
        +Client(service: Service)
    }
    class Injector {
        +build() Client
    }
    Service <|.. ServiceA
    Service <|.. ServiceB
    Client o--> Service : uses
    Injector ..> Client : creates
    Injector ..> ServiceA : creates and injects
"""
print(mermaid_di.strip().splitlines()[0])                # Output: classDiagram

# Flow:  main() -> Injector chuno concrete -> Service banao -> Client(service) -> app.run()
#        Client -> service.operation()   (interface ke through)


# ============================================================
# 13. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Loose coupling: class concrete par nahi, interface par nirbhar (DIP)
#   2. Testability: fake/mock aasani se inject (patch jugaad nahi)
#   3. Flexibility: implementation badalna ek jagah (composition root / config)
#   4. Dependencies saaf dikhti hain (constructor signature = documentation)
#   5. Reuse: ek instance kai jagah share (singleton ki jagah, bina global ke)
#   6. Parallel kaam: alag teams interface par alag-alag implementation likh sakti hain
#   7. Singleton, Factory jaise creational patterns ke global-state wale nuksan se bachav
#
# --- Nuksan ---
#   1. Wiring ka kaam badhta hai (kisi ko to sab jodna padta hai)
#   2. Chhote app me over-engineering (Python me aksar default args kaafi)
#   3. Bahut saari constructor arguments = class ka design ganda (SRP toot raha hai ka signal)
#   4. Container "magic": debug mushkil, "ye object kahan se aaya" dhundhna
#   5. Runtime errors (container me register bhool gaye) vs compile-time (static languages me)
#   6. Service Locator me badal jane ka khatra (container ko har jagah bulana)
#   7. Learning curve (scopes, lifecycle, circular dependency)
#
# --- Kab USE karein ---
#   [ok] Class ke dependencies me I/O hai (DB, network, file, time, random): inject karo
#   [ok] Test me naqli version chahiye
#   [ok] Implementation environment ke hisaab se badalti hai (dev/test/prod)
#   [ok] Ek hi dependency kai classes me share (shared DB connection, config)
#   [ok] Bada app, kai layers (controller -> service -> repository)
#
# --- Kab NAHI karein / zyada na karein ---
#   [x] Pure, sasti, stable cheezein (math, list, dataclass, chhoti helper): seedha banao/use karo
#   [x] 2-3 class ka chhota script: haath se wiring, container library mat lao
#   [x] Value objects (Point, Money) ko inject mat karo
#   [x] Har chhoti cheez ke liye interface+container (over-abstraction)
#   [x] Container ko app code me globally bulana (Service Locator)


# ============================================================
# 14. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Dependency ko __init__ ke andar `self.x = X()` se banana (DI nahi hua)
#   2. Service Locator/container ko class ke andar se bulana (chhupi dependency)
#   3. Wiring ko business class ke andar `if env == "prod"` se karna (composition root me karo)
#   4. Bahut saari dependencies (7+) constructor me (class bahut kaam kar rahi hai, SRP todo)
#   5. Concrete class type hint karna (Interface/Protocol type hint karo)
#   6. Mutable default argument/mehenga default (def time par ek baar banta hai)
#   7. Circular dependency (A->B->A): design me teesri class nikalo ya setter injection
#   8. DI aur DIP ko ek samajhna (DIP principle hai, DI technique)
#   9. Sab kuch singleton scope me daal dena (shared state ke bugs, thread-safety)
#   10. Request-specific cheez (DB session) ko singleton banana (alag request ko wahi session mil jata)
#   11. Chhote app ke liye bhaari container framework
#   12. os.environ / datetime.now() / random seedha class ke andar (inject nahi kiya, test mushkil)
#
# Interview Q&A:
#   Q1. Dependency Injection kya hai?
#       A: Object apni dependencies khud nahi banata, bahar se milti hain (constructor/setter/method se).
#
#   Q2. DI ke teen types?
#       A: Constructor (sabse achha, required), Setter (optional/baad me), Method/parameter (per call).
#
#   Q3. DI aur DIP (Dependency Inversion Principle) me farak?
#       A: DIP principle: high-level module low-level ke concrete par nahi, abstraction par nirbhar ho.
#          DI technique: dependency bahar se dena (DIP lagu karne ka tareeka).
#
#   Q4. IoC kya hai? DI se rishta?
#       A: Inversion of Control: flow/creation ka control bahar wale (framework/container) ke paas.
#          DI IoC ko lagu karne ka ek tareeka hai.
#
#   Q5. DI container kya karta hai?
#       A: Dependencies ko register/resolve karta hai (auto-wiring), lifecycle (singleton/transient/scoped)
#          sambhalta hai. Spring, .NET, dependency-injector, FastAPI Depends.
#
#   Q6. Composition root kya hai?
#       A: Application ka ek entry point jahan saari dependencies banti aur jud-ti hain. Baaki code me nahi.
#
#   Q7. DI se testing aasan kyun?
#       A: Fake/mock constructor se pass kar do; asli DB/network/time ko patch nahi karna padta.
#
#   Q8. Service Locator aur DI me farak? Locator kyun bura?
#       A: Locator me class khud registry se maangti hai (chhupi dependency, runtime error, global state).
#          DI me dependency signature me dikhti hai aur bahar se aati hai.
#
#   Q9. DI Singleton se kaise behtar?
#       A: Ek hi instance ban sakta hai (composition root me) par global nahi hota, to test me badal sakte hain.
#
#   Q10. Constructor injection kyun best?
#        A: Dependencies required aur saaf, object bante hi poori tarah ready, immutable-friendly.
#
#   Q11. Scopes kya hote hain?
#        A: Singleton (poore app me ek), Transient (har baar naya), Scoped (ek request/unit of work me ek).
#
#   Q12. Python me DI ke bina container ke kaise?
#        A: Constructor args, default arguments, functions/callables pass karna, functools.partial,
#           module-level wiring (composition root).


# ============================================================
# Quick Comparison
# ============================================================

# Simple Factory   -> ek function, input se ek object
# Factory Method   -> subclass decide kare, EK product
# Abstract Factory -> factory object, product ki FAMILY, sab match
# Builder          -> ek complex object STEP BY STEP
# Prototype        -> existing CLONE
# Singleton        -> ek hi instance (global access)
# Registry         -> naam se lookup (global)
# DI               -> dependency BAHAR SE DO (global nahi, test aasan)
#
# Singleton/Registry/Locator -> "andar se maango"  (chhupi, global)
# DI                         -> "bahar se pao"     (dikhti, test aasan)


# ============================================================
# Quick Revision
# ============================================================

# Dependency Injection
#     -> dependency khud mat banao, bahar se lo (constructor / setter / method)
#
# Participants
#     -> Client, Service (interface), Injector (composition root / container)
#
# Python
#     -> constructor args + ABC/Protocol, default args, callables, functools.partial;
#        bada app: container (dependency-injector), FastAPI Depends, pytest fixtures
#
# Composition root
#     -> ek jagah saari wiring (main); baaki code me koi `X()` nahi
#
# Testing
#     -> fake / stub / mock constructor se; patch ki zarurat nahi
#
# Dhyan
#     -> Service Locator mat banao, bahut saare args = SRP todo, circular dependency, scopes
#
# Relation
#     -> DIP principle; DI technique; IoC bada idea; Container tool
#
# Creational se rishta
#     -> Singleton ki jagah ek instance inject, Factory ko inject, config bhi inject


# ============================================================
# Easy Memory Trick
# ============================================================

# DI               -> "BAHAR SE DO, ANDAR SE BANAO MAT"
# Constructor      -> "ZARURI = INIT ME"
# Setter / Method  -> "OPTIONAL / PER CALL"
# Composition root -> "WIRING EK JAGAH (main)"
# Test             -> "FAKE PASS KARO, PATCH NAHI"
# Locator          -> "ANDAR SE MAANGNA = CHHUPI DEPENDENCY"
# Container        -> "AUTO-WIRING, BADE APP ME"
# DIP vs DI        -> "PRINCIPLE vs TECHNIQUE"
