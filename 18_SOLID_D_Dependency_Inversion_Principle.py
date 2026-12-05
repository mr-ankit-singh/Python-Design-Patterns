# SOLID - D: Dependency Inversion Principle (DIP)

# Do rules:
#   1. High-level module, low-level module par depend na kare. Dono ABSTRACTION par depend karein.
#   2. Abstraction, details par depend na kare. Details, abstraction par depend karein.
#
# Aasan bhasha: Apna important business logic seedha kisi specific cheez
# (MySQL, Gmail, Razorpay) se mat jodo. Beech me ek "interface" rakho.
#
# Real life: Laptop charger. Laptop (high-level) ko specific power plant (low-level)
# se nahi jodte. Beech me "socket" (abstraction) hai. Power plant badle, laptop ko fark nahi.
# Aur laptop ke liye bhi socket ka standard hai, kisi ek charger ke andar ki wiring nahi.
#
#   BINA DIP:   Business Logic  ---->  MySQL (concrete)
#   DIP:        Business Logic  ---->  Database (abstraction)  <----  MySQL
#                                        ^ arrow ulta ho gaya (INVERSION)

'''
  1. DIP kya hai (High-level vs Low-level, inversion ka matlab)
  2. Bina DIP: tight coupling (Order + MySQL + Email)
  3. DIP ke saath: ABC se
  4. DIP ke saath: Protocol se (Pythonic)
  5. Dependency Injection (DI) vs DIP vs IoC (teeno ka farak)
  6. DI ke tareeke (constructor, setter, method, default)
  7. Testing: Fake / Mock aasani se
  8. Example 2: Notification service
  9. Example 3: Functions bhi dependency (callable inject)
  10. Composition Root (sab ko jodne ki ek jagah)
  11. Chhota DI container
  12. Layered architecture me DIP
  13. DIP ki limits (sab kuch inject mat karo)
  14. Common galtiyan
'''


# ============================================================
# 1. DIP kya hai
# ============================================================

# High-level module = business rules (kya karna hai): "Order place karo"
# Low-level module  = technical details (kaise karna hai): MySQL, SMTP, HTTP, File
#
# Normal soch: High-level, low-level ko seedha bulaye (import kare, object banaye).
# Problem: Low-level badla (MySQL -> Postgres) to high-level ko bhi badalna padta hai.
#
# DIP: High-level ek abstraction (interface) define kare ("mujhe aisa kuch chahiye jo save kar sake").
# Low-level us interface ko implement kare. Ab dependency ka arrow ulta ho gaya
# (low-level, high-level ke interface par depend karta hai). Isiliye "Inversion".


# ============================================================
# 2. Bina DIP: Tight coupling
# ============================================================

class MySQLDatabase:
    def save(self, order):
        return f"[MySQL] saved {order}"

class SmtpEmail:
    def send(self, to, msg):
        return f"[SMTP] mail to {to}: {msg}"

class OrderServiceBad:
    def __init__(self):
        self.db = MySQLDatabase()          # seedha concrete class bana li
        self.mailer = SmtpEmail()          # seedha concrete

    def place_order(self, order, customer):
        saved = self.db.save(order)
        sent = self.mailer.send(customer, "Order placed")
        return saved, sent

print(OrderServiceBad().place_order("Laptop", "amit@x.com"))
# Output: ('[MySQL] saved Laptop', '[SMTP] mail to amit@x.com: Order placed')

# NUKSAN:
# 1. Postgres chahiye -> OrderServiceBad ko kholna padega (OCP bhi tuta)
# 2. SMS bhejna ho -> OrderServiceBad badlo
# 3. Test: asli MySQL aur email ke bina test nahi ho sakta (slow, risky, mail chala jayega!)
# 4. OrderServiceBad "kaise save hota hai" ki detail jaanta hai (tight coupling)
# 5. Reuse: ye class sirf MySQL+SMTP ke saath chalegi


# ============================================================
# 3. DIP ke saath: ABC
# ============================================================

from abc import ABC, abstractmethod

# Abstractions (high-level inhe define karta hai, apni zarurat ke hisaab se)
class OrderRepository(ABC):
    @abstractmethod
    def save(self, order): ...

class Notifier(ABC):
    @abstractmethod
    def notify(self, to, msg): ...

# High-level module: sirf abstractions jaanta hai
class OrderService:
    def __init__(self, repo: OrderRepository, notifier: Notifier):
        self.repo = repo                   # bahar se aaya (inject hua)
        self.notifier = notifier

    def place_order(self, order, customer):
        saved = self.repo.save(order)
        sent = self.notifier.notify(customer, "Order placed")
        return saved, sent

# Low-level modules: abstraction ko implement karte hain
class MySQLRepo(OrderRepository):
    def save(self, order): return f"[MySQL] saved {order}"

class PostgresRepo(OrderRepository):
    def save(self, order): return f"[Postgres] saved {order}"

class EmailNotifier(Notifier):
    def notify(self, to, msg): return f"[Email] to {to}: {msg}"

class SMSNotifier(Notifier):
    def notify(self, to, msg): return f"[SMS] to {to}: {msg}"

svc1 = OrderService(MySQLRepo(), EmailNotifier())
print(svc1.place_order("Laptop", "amit@x.com"))
# Output: ('[MySQL] saved Laptop', '[Email] to amit@x.com: Order placed')

svc2 = OrderService(PostgresRepo(), SMSNotifier())     # OrderService ka code bilkul nahi badla
print(svc2.place_order("Phone", "9999999999"))
# Output: ('[Postgres] saved Phone', '[SMS] to 9999999999: Order placed')

# Dekho: DB aur notifier badal gaye, OrderService ek line bhi nahi badli.


# ============================================================
# 4. DIP ke saath: Protocol (Pythonic)
# ============================================================

from typing import Protocol

class Storage(Protocol):
    def save(self, data: str) -> str: ...

class Logger(Protocol):
    def log(self, msg: str) -> None: ...

class ReportService:
    def __init__(self, storage: Storage, logger: Logger):
        self.storage = storage
        self.logger = logger

    def generate(self, text):
        result = self.storage.save(text)
        self.logger.log(f"Saved: {result}")
        return result

class FileStorage:                          # kisi se inherit nahi, bas save() hai
    def save(self, data):
        return f"file:{data}"

class ConsoleLogger:
    def log(self, msg):
        print("LOG:", msg)

rs = ReportService(FileStorage(), ConsoleLogger())
print(rs.generate("sales"))
# Output:
# LOG: Saved: file:sales
# file:sales


# ============================================================
# 5. DI vs DIP vs IoC (teeno alag cheezein hain)
# ============================================================

# DIP (Principle / soch):
#     "Abstraction par depend karo, concrete par nahi."  -> DESIGN rule
#
# DI (Dependency Injection - Technique):
#     Dependency ko class ke andar BANANE ki jagah, BAHAR se DENA.
#     DIP ko lagu karne ka sabse aam tareeka.
#
# IoC (Inversion of Control - bada concept):
#     Control ulta: pehle tum framework ko call karte the, ab framework tumhe call karta hai.
#     DI, IoC ka ek roop hai. (Django/Flask hooks, callbacks, event handlers bhi IoC hain.)
#
# IoC Container / DI Framework:
#     Tool jo automatically dependencies bana ke inject kare (Python me: dependency-injector, FastAPI Depends)
#
# Farak ek line me:
#   DIP -> kya karna chahiye ("abstraction par depend")
#   DI  -> kaise karein ("bahar se do")
#
# Dhyan: DI karke bhi DIP tut sakta hai agar tum concrete class hi inject karo aur
# class ko uski type pata ho.

class BadDI:
    def __init__(self, db: MySQLDatabase):    # inject to hua, par concrete type pe depend
        self.db = db
# Ye DI hai, par DIP nahi (kyunki MySQLDatabase concrete hai).


# ============================================================
# 6. DI ke tareeke
# ============================================================

# --- 6.1 Constructor injection (sabse achha) ---
class A1:
    def __init__(self, repo: OrderRepository):
        self.repo = repo

# --- 6.2 Setter / property injection ---
class A2:
    def __init__(self):
        self.repo = None
    def set_repo(self, repo: OrderRepository):
        self.repo = repo
# Dhyan: set karna bhool gaye to None error. Constructor injection behtar.

# --- 6.3 Method (parameter) injection: sirf ek method ko chahiye ---
class A3:
    def process(self, order, repo: OrderRepository):
        return repo.save(order)

print(A3().process("Book", MySQLRepo()))      # Output: [MySQL] saved Book

# --- 6.4 Default dependency (production default, test me override) ---
class A4:
    def __init__(self, repo: OrderRepository | None = None):
        self.repo = repo or MySQLRepo()       # default asli, par bahar se badal sakte ho

print(A4().repo.save("x"))                    # Output: [MySQL] saved x
print(A4(PostgresRepo()).repo.save("x"))      # Output: [Postgres] saved x

# --- Anti-pattern: Service Locator / global (chhupi dependency) ---
_registry = {}
class BadLocator:
    def run(self):
        return _registry["repo"].save("x")    # dependency kahan se aayi? Chhupi hui hai.
# Constructor dekh ke pata nahi chalta ki class ko kya chahiye. Explicit is better than implicit.


# ============================================================
# 7. Testing: Fake / Mock aasani se
# ============================================================

# DIP ka sabse bada practical fayda: test ke liye fake chhote object daal do.

class FakeRepo(OrderRepository):
    def __init__(self):
        self.saved = []
    def save(self, order):
        self.saved.append(order)
        return f"fake saved {order}"

class FakeNotifier(Notifier):
    def __init__(self):
        self.sent = []
    def notify(self, to, msg):
        self.sent.append((to, msg))
        return "fake sent"

def test_place_order():
    repo, notifier = FakeRepo(), FakeNotifier()
    service = OrderService(repo, notifier)
    service.place_order("Pen", "a@x.com")
    assert repo.saved == ["Pen"]
    assert notifier.sent == [("a@x.com", "Order placed")]

test_place_order()
print("Test pass (na DB chala, na email gaya)")    # Output: Test pass (na DB chala, na email gaya)

# unittest.mock bhi use kar sakte ho:
from unittest.mock import Mock

repo = Mock()
repo.save.return_value = "mocked"
notifier = Mock()
svc = OrderService(repo, notifier)
svc.place_order("Pen", "a@x.com")
repo.save.assert_called_once_with("Pen")
notifier.notify.assert_called_once_with("a@x.com", "Order placed")
print("Mock test pass")                            # Output: Mock test pass


# ============================================================
# 8. Example 2: Notification service (Payment gateway)
# ============================================================

class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, amount): ...

class Razorpay(PaymentGateway):
    def charge(self, amount): return f"Razorpay charged Rs.{amount}"

class Stripe(PaymentGateway):
    def charge(self, amount): return f"Stripe charged ${amount}"

class FakeGateway(PaymentGateway):
    def charge(self, amount): return f"FAKE charged {amount}"

class CheckoutService:
    def __init__(self, gateway: PaymentGateway):
        self.gateway = gateway
    def pay(self, amount):
        if amount <= 0:
            raise ValueError("Amount galat")
        return self.gateway.charge(amount)

print(CheckoutService(Razorpay()).pay(500))        # Output: Razorpay charged Rs.500
print(CheckoutService(Stripe()).pay(20))           # Output: Stripe charged $20
print(CheckoutService(FakeGateway()).pay(1))       # Output: FAKE charged 1

# Business rule (amount > 0) ek jagah, gateway kuch bhi ho sakta hai.


# ============================================================
# 9. Example 3: Function bhi dependency ho sakta hai
# ============================================================

# Python me chhote kaam ke liye poori class/ABC ki zarurat nahi, function (callable) hi inject kar do.

import datetime

def create_report(get_time):                       # time ek dependency hai
    return f"Report at {get_time().strftime('%H:%M')}"

print(create_report(lambda: datetime.datetime(2026, 1, 1, 9, 30)))   # Output: Report at 09:30
# Test me time fix kar sakte ho. datetime.now() andar likhte to test kabhi stable nahi hota.

def send_alert(message, sender):                   # sender = koi bhi function
    return sender(message)

print(send_alert("Disk full", lambda m: f"EMAIL: {m}"))   # Output: EMAIL: Disk full
print(send_alert("Disk full", lambda m: f"SMS: {m}"))     # Output: SMS: Disk full

# Random, time, file, network, DB: ye sab "duniya se baat" karte hain. Inhe inject karo, test aasan.


# ============================================================
# 10. Composition Root
# ============================================================

# Sab objects ko jodne wali EK jagah (aksar main()).
# Baaki poore code me koi "new MySQL()" nahi, sirf abstraction.

def build_app(env):
    if env == "prod":
        repo, notifier = PostgresRepo(), EmailNotifier()
    else:
        repo, notifier = FakeRepo(), FakeNotifier()
    return OrderService(repo, notifier)

app = build_app("prod")
print(app.place_order("TV", "t@x.com"))
# Output: ('[Postgres] saved TV', '[Email] to t@x.com: Order placed')

app = build_app("test")
print(app.place_order("TV", "t@x.com"))
# Output: ('fake saved TV', 'fake sent')

# Rule: Concrete classes sirf composition root me banao. Baaki jagah sirf interface.


# ============================================================
# 11. Chhota DI Container (concept samajhne ke liye)
# ============================================================

class Container:
    def __init__(self):
        self._providers = {}

    def register(self, name, factory):
        self._providers[name] = factory

    def resolve(self, name):
        return self._providers[name](self)      # factory ko container deta hai

c = Container()
c.register("repo", lambda c: PostgresRepo())
c.register("notifier", lambda c: SMSNotifier())
c.register("order_service", lambda c: OrderService(c.resolve("repo"), c.resolve("notifier")))

service = c.resolve("order_service")
print(service.place_order("Shoes", "98"))
# Output: ('[Postgres] saved Shoes', '[SMS] to 98: Order placed')

# Real container libraries: dependency-injector, injector, FastAPI ka Depends.
# Chhote project me manual DI (composition root) kaafi hai, container ki zarurat nahi.


# ============================================================
# 12. Layered architecture me DIP
# ============================================================

# Pehle (bina DIP):
#   Controller -> Service -> Repository(MySQL)       (upar se neeche dependency)
#
# DIP ke baad:
#   Controller -> Service -> <<interface>> Repository <- MySQLRepository
#                     (domain layer interface define karti hai)
#
# Domain/business layer center me, framework/DB bahar. Isi ko Clean / Hexagonal / Onion Architecture bolte hain.
# Interface (port) domain me, implementation (adapter) bahar.

class UserRepositoryPort(ABC):                  # PORT (domain layer)
    @abstractmethod
    def find(self, uid): ...

class UserServiceDomain:                        # DOMAIN
    def __init__(self, repo: UserRepositoryPort):
        self.repo = repo
    def get_name(self, uid):
        user = self.repo.find(uid)
        return user["name"].title() if user else "Unknown"

class InMemoryUserAdapter(UserRepositoryPort):  # ADAPTER (bahar)
    def __init__(self):
        self.data = {1: {"name": "amit"}}
    def find(self, uid):
        return self.data.get(uid)

print(UserServiceDomain(InMemoryUserAdapter()).get_name(1))    # Output: Amit
print(UserServiceDomain(InMemoryUserAdapter()).get_name(9))    # Output: Unknown

# Fayda: Domain logic framework (Django/Flask) aur DB se bilkul independent.


# ============================================================
# 13. DIP ki limits
# ============================================================

# 1. Har class ke liye interface banana zaruri nahi.
#    Stable, kabhi na badalne wali cheezein (str, list, math, datetime) ko abstraction ki zarurat nahi.
# 2. Interface tab banao jab: kai implementations hon, ya testing me fake chahiye, ya badlav ki sambhavna ho.
# 3. Chhote script ya prototype me simple concrete use theek hai.
# 4. Bahut zyada abstraction = code samajhna mushkil, "interface ka jungle".
# 5. Python me kai baar function ya duck typing hi kaafi hai (ABC ki zarurat nahi).

class SimpleScript:
    def total(self, items):
        return sum(items)            # sum() ke liye interface banane ki zarurat nahi

print(SimpleScript().total([1, 2, 3]))      # Output: 6


# ============================================================
# 14. Common galtiyan
# ============================================================

# Galti 1: Class ke andar `self.db = MySQL()` (hidden dependency)
# Galti 2: Interface ko low-level module me rakhna (high-level ko us par depend karna padta hai)
#          Interface high-level ke paas honi chahiye (uski zarurat ke hisaab se).
# Galti 3: DI karna par interface concrete class hi rakhna (BadDI upar)
# Galti 4: Service Locator / global variable se dependency lena
# Galti 5: Har cheez ka interface banana (over-engineering)
# Galti 6: Constructor me 10 dependencies (class bahut zyada kaam kar rahi hai -> SRP dekho)


# ============================================================
# Quick Comparison
# ============================================================

# Bina DIP                         | DIP ke saath
# ---------------------------------|----------------------------------
# self.db = MySQL() andar          | db bahar se aaya (inject)
# Concrete par depend              | Abstraction par depend
# Test ke liye asli DB/email       | Fake/Mock aasani se
# DB badlo = service badlo         | DB badlo = sirf composition root
#
# DIP = principle | DI = technique | IoC = bada concept | Container = tool


# ============================================================
# Quick Revision
# ============================================================

# DIP
#     -> high aur low level dono abstraction par depend karein
#
# DI
#     -> dependency bahar se do (constructor injection best)
#
# Composition root
#     -> sab objects ek jagah banao (main/build_app)
#
# Testing
#     -> Fake / Mock inject karo
#
# Python
#     -> ABC / Protocol / callable inject; chhote project me container zaruri nahi
#
# Limit
#     -> stable cheezon ke liye interface mat banao


# ============================================================
# Easy Memory Trick
# ============================================================

# DIP       -> "ABSTRACTION SE JUDO, ASLI CHEEZ SE NAHI"
# Socket    -> "LAPTOP, SOCKET SE JUDA, POWER PLANT SE NAHI"
# DI        -> "BAHAR SE DO, ANDAR MAT BANAO"
# Inversion -> "ARROW ULTA"
# Composition root -> "SAB KO JODNE KI EK JAGAH"
# Testing   -> "FAKE LAGAO, FAST CHALAO"
