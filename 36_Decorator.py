# Structural Pattern: Decorator

# Intent (maqsad):
#   Attach additional responsibilities to an object DYNAMICALLY. Decorators provide a flexible
#   alternative to subclassing for extending functionality.
#   Matlab: Object ko ek "wrapper" me lapet do jo SAME interface rakhta hai aur kaam se pehle/baad
#   kuch extra karta hai. Wrapper ke upar wrapper, upar wrapper (stack) lagate ja sakte ho.
#
# Real life: Coffee me toppings. Simple coffee + milk + sugar + whipped cream. Har topping coffee ko
# "wrap" karti hai: cost badhti hai, description badhti hai, par wo hai ab bhi coffee.
# Ya: phone ka cover, tempered glass, ring holder (phone wahi, upar se layers).
#
# Adapter = interface BADALTA hai. Decorator = interface SAME, behaviour JODTA hai.
# Proxy = interface SAME, access CONTROL karta hai.
#
# Dhyan: Python me "decorator" ke DO matlab hain:
#   (a) GoF Decorator pattern (object wrapper, classes)
#   (b) Python ka @decorator syntax (function ko wrap karna)
# Dono ka idea ek hai (wrap karke behaviour jodo), par alag cheezein hain. Section 7 me farak.

'''
  1. Intent aur Problem (subclass explosion, har jagah logging)
  2. Structure (Component, ConcreteComponent, Decorator, ConcreteDecorator)
  3. Classic object Decorator
     3.1 Coffee example (same interface, wrapped component)
     3.2 Data stream example (compress + encode, order matters)
     3.3 Runtime pe stack banana
  4. Python function decorators (@decorator)
     4.1 Basic decorator aur @ syntax
     4.2 functools.wraps (kyun zaruri)
     4.3 Arguments wale function ko decorate karna (*args, **kwargs)
  5. Decorators with arguments, class decorators
     5.1 Decorator factory (@retry(times=3))
     5.2 Class-based decorator (state ke saath)
     5.3 Class decorators (class ko modify)
     5.4 Methods par decorator
  6. Stacking decorators (order matters)
  7. GoF Decorator vs Python @decorator (farak)
  8. Real-world examples
     8.1 logging, timing
     8.2 auth
     8.3 caching (functools.lru_cache)
     8.4 retry
     8.5 Flask routes (registration decorator)
     8.6 Streams wrapping (gzip, buffered, text)
  9. UML diagram
  10. Fayde-Nuksan, kab use karein / kab nahi
  11. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem 1: subclass explosion ---
# Coffee: simple. Toppings: milk, sugar, whip. Har combination ke liye alag class?
#   Coffee, CoffeeWithMilk, CoffeeWithSugar, CoffeeWithMilkAndSugar, CoffeeWithMilkSugarWhip, ...
# 3 toppings = 2^3 = 8 combinations. 10 toppings = 1024 classes! Aur inheritance compile time par tay hai
# (runtime pe "is customer ko milk + whip" nahi bana sakte).

# --- Problem 2: har function me wahi extra code ---
import time

def fetch_user_bad(uid):
    start = time.perf_counter()                    # timing ka code
    print(f"   [log] fetch_user({uid}) shuru")      # logging ka code
    result = {"id": uid, "name": "Amit"}           # asli kaam sirf ye
    print(f"   [log] fetch_user done in {time.perf_counter() - start < 1}")
    return result

def fetch_order_bad(oid):
    start = time.perf_counter()                    # wahi copy-paste
    print(f"   [log] fetch_order({oid}) shuru")
    result = {"id": oid, "item": "book"}
    print(f"   [log] fetch_order done in {time.perf_counter() - start < 1}")
    return result

fetch_user_bad(1)
# Output:    [log] fetch_user(1) shuru
#    [log] fetch_user done in True

# NUKSAN:
# 1. Subclass explosion: combinations ke liye classes ka dher (inheritance static hai)
# 2. Cross-cutting kaam (logging, timing, auth, cache) har function me copy-paste
# 3. Asli kaam extra code ke neeche chhup jata hai (padhna mushkil)
# 4. Ek jagah logging format badalna = 50 jagah badlav
# 5. Runtime pe feature on/off nahi (kisi ek call ke liye hi extra behaviour)
#
# Chahiye: asli object/function ko wrap karo; extra behaviour alag wrapper me; jitne chaho utne stack karo.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Component          : common interface (Coffee: cost(), description())
#   ConcreteComponent  : asli object jisme responsibility jodni hai (SimpleCoffee)
#   Decorator          : Component implement karta hai AUR ek Component ko HOLD karta hai (wrapped)
#   ConcreteDecorator  : wrapped ko call karke apna extra kaam jodta hai (Milk, Sugar)
#   Client             : Component ke interface se kaam karta hai (pata nahi kitne wrappers hain)
#
# Flow:  Client -> MilkDecorator.cost() -> SugarDecorator.cost() -> SimpleCoffee.cost()
#                    (+ milk price)          (+ sugar price)           (base price)
#
# Kuncha: Decorator IS-A Component (same interface) aur HAS-A Component (wrapped).
#         Isi liye decorator ke upar decorator laga sakte ho.


# ============================================================
# 3. Classic object Decorator
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Coffee example (same interface, wrapped component)
# ------------------------------------------------------------

class Coffee(ABC):                                  # Component
    @abstractmethod
    def cost(self) -> int: ...
    @abstractmethod
    def description(self) -> str: ...

class SimpleCoffee(Coffee):                         # ConcreteComponent
    def cost(self): return 50
    def description(self): return "Coffee"

class CoffeeDecorator(Coffee):                      # Decorator (base)
    def __init__(self, coffee: Coffee):
        self._coffee = coffee                       # wrapped component

    def cost(self): return self._coffee.cost()                  # default: seedha forward
    def description(self): return self._coffee.description()

class Milk(CoffeeDecorator):                        # ConcreteDecorators
    def cost(self): return self._coffee.cost() + 10
    def description(self): return self._coffee.description() + ", Milk"

class Sugar(CoffeeDecorator):
    def cost(self): return self._coffee.cost() + 5
    def description(self): return self._coffee.description() + ", Sugar"

class Whip(CoffeeDecorator):
    def cost(self): return self._coffee.cost() + 20
    def description(self): return self._coffee.description() + ", Whip"

c = SimpleCoffee()
print(c.description(), c.cost())                    # Output: Coffee 50

c = Milk(c)
c = Sugar(c)
c = Whip(c)
print(c.description(), c.cost())                    # Output: Coffee, Milk, Sugar, Whip 85

# Alag combination: sirf milk + whip, runtime pe, koi nayi class nahi
order = Whip(Milk(SimpleCoffee()))
print(order.description(), order.cost())            # Output: Coffee, Milk, Whip 80

# Double sugar bhi (same decorator do baar):
print(Sugar(Sugar(SimpleCoffee())).description())   # Output: Coffee, Sugar, Sugar

# Dekho: 3 toppings ke liye 3 chhoti classes, combinations unlimited (8 nahi, jitne chaho). Client
# (order.cost()) ko pata nahi kitne wrappers hain: sab Coffee hain.
print(isinstance(order, Coffee))                    # Output: True

# ------------------------------------------------------------
# 3.2 Data stream example (compress + encode, order matters)
# ------------------------------------------------------------
import zlib
import base64

class DataSource(ABC):                              # Component
    @abstractmethod
    def write(self, data: bytes) -> None: ...
    @abstractmethod
    def read(self) -> bytes: ...

class MemorySource(DataSource):                     # ConcreteComponent: bytes memory me rakhta hai
    def __init__(self):
        self.stored = b""
    def write(self, data): self.stored = data
    def read(self): return self.stored

class SourceDecorator(DataSource):
    def __init__(self, source: DataSource):
        self._source = source
    def write(self, data): self._source.write(data)
    def read(self): return self._source.read()

class Compression(SourceDecorator):
    def write(self, data):
        super().write(zlib.compress(data))          # likhne se pehle compress
    def read(self):
        return zlib.decompress(super().read())      # padhne ke baad decompress

class Base64Encoding(SourceDecorator):
    def write(self, data):
        super().write(base64.b64encode(data))       # (naqli "encryption": asli me cryptography.Fernet)
    def read(self):
        return base64.b64decode(super().read())

raw = MemorySource()
pipeline = Base64Encoding(Compression(raw))         # likhna: pehle compress, phir base64
pipeline.write(b"hello hello hello hello hello")
print(raw.stored[:12], len(raw.stored) < 45)        # Output: b'eJzLSM3JyVfI' True
print(pipeline.read())                              # Output: b'hello hello hello hello hello'

# Order matters: Compression(Base64Encoding(raw)): pehle base64, phir compress
raw2 = MemorySource()
other = Compression(Base64Encoding(raw2))
other.write(b"hello hello hello hello hello")
print(raw2.stored[:2])                              # Output: b'x\x9c'    (zlib header, base64 text nahi)
print(other.read())                                 # Output: b'hello hello hello hello hello'
# Dono se data wapas milta hai, par stored bytes alag. Order ka matlab hota hai (section 6).

# ------------------------------------------------------------
# 3.3 Runtime pe stack banana
# ------------------------------------------------------------
# Config/user choice se runtime me decorators chuno (subclass se ye nahi hota):
def build_source(compress: bool, encode: bool) -> DataSource:
    src: DataSource = MemorySource()
    if compress:
        src = Compression(src)
    if encode:
        src = Base64Encoding(src)
    return src

for flags in [(False, False), (True, False), (True, True)]:
    s = build_source(*flags)
    s.write(b"abcabcabcabc")
    print(flags, s.read() == b"abcabcabcabc")
# Output:
# (False, False) True
# (True, False) True
# (True, True) True


# ============================================================
# 4. Python function decorators (@decorator)
# ============================================================

# Python ka @ syntax function ko wrap karne ka short tareeka:
#     @deco
#     def f(): ...        ===      def f(): ...;  f = deco(f)

# ------------------------------------------------------------
# 4.1 Basic decorator aur @ syntax
# ------------------------------------------------------------
def shout(fn):                                      # decorator: function leta hai, function deta hai
    def wrapper(*args, **kwargs):
        result = fn(*args, **kwargs)                # asli function
        return result.upper()                       # extra kaam
    return wrapper

@shout
def greet(name):
    return f"hello {name}"

print(greet("amit"))                                # Output: HELLO AMIT

# @ ke bina wahi cheez:
def greet2(name):
    return f"hello {name}"
greet2 = shout(greet2)
print(greet2("riya"))                               # Output: HELLO RIYA

# ------------------------------------------------------------
# 4.2 functools.wraps (kyun zaruri)
# ------------------------------------------------------------
# Bina wraps ke wrapper function asli function ki pehchan (naam, docstring) khaa jata hai.
print(greet.__name__)                               # Output: wrapper     (greet ka naam kho gaya!)

from functools import wraps

def shout_ok(fn):
    @wraps(fn)                                      # fn ka __name__, __doc__, __wrapped__ copy
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs).upper()
    return wrapper

@shout_ok
def greet3(name):
    """naam se namaste."""
    return f"hello {name}"

print(greet3.__name__, "|", greet3.__doc__)         # Output: greet3 | naam se namaste.
print(greet3.__wrapped__("x"))                      # Output: hello x     (asli function tak seedha)
# wraps se debugging, help(), pickling, introspection, aur stacked decorators sahi chalte hain.

# ------------------------------------------------------------
# 4.3 Arguments wale function ko decorate karna (*args, **kwargs)
# ------------------------------------------------------------
# Wrapper ko *args, **kwargs lena chahiye taaki koi bhi signature wala function decorate ho sake.
def log_calls(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        print(f"   calling {fn.__name__} args={args} kwargs={kwargs}")
        result = fn(*args, **kwargs)
        print(f"   {fn.__name__} returned {result!r}")
        return result
    return wrapper

@log_calls
def add(a, b=0):
    return a + b

add(2, b=3)
# Output:    calling add args=(2,) kwargs={'b': 3}
#    add returned 5
add(10)
# Output:    calling add args=(10,) kwargs={}
#    add returned 10


# ============================================================
# 5. Decorators with arguments, class decorators
# ============================================================

# ------------------------------------------------------------
# 5.1 Decorator factory (@retry(times=3))
# ------------------------------------------------------------
# Arguments chahiye to ek aur layer: factory(args) -> decorator(fn) -> wrapper(*a)
def retry(times=3, exceptions=(Exception,)):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            last = None
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except exceptions as e:
                    last = e
                    print(f"   attempt {attempt} fail: {e}")
            raise last
        return wrapper
    return decorator

calls = {"n": 0}

@retry(times=3, exceptions=(ConnectionError,))
def flaky():
    calls["n"] += 1
    if calls["n"] < 3:
        raise ConnectionError(f"net down #{calls['n']}")
    return "ok"

print(flaky())
# Output:    attempt 1 fail: net down #1
#    attempt 2 fail: net down #2
# ok
print(calls["n"])                                   # Output: 3

@retry(times=2)
def always_fails():
    raise ValueError("bad")

try:
    always_fails()
except ValueError as e:
    print("aakhir me bhi fail:", e)
# Output:    attempt 1 fail: bad
#    attempt 2 fail: bad
# aakhir me bhi fail: bad

# @retry bina bracket ke lagaya to galti: retry(fn) -> times=fn. Optional-arguments decorator ka pattern:
def smart(fn=None, *, prefix=">>"):
    def decorator(f):
        @wraps(f)
        def wrapper(*a, **k):
            return f"{prefix} {f(*a, **k)}"
        return wrapper
    return decorator(fn) if fn is not None else decorator    # @smart ya @smart(prefix=..) dono

@smart
def a(): return "A"

@smart(prefix="##")
def b(): return "B"

print(a(), b())                                     # Output: >> A ## B

# ------------------------------------------------------------
# 5.2 Class-based decorator (state ke saath)
# ------------------------------------------------------------
# __call__ wali class bhi decorator ho sakti hai. Fayda: state (counter) saaf rakhna.
class CountCalls:
    def __init__(self, fn):
        self.fn = fn
        self.count = 0
        wraps(fn)(self)                             # naam/doc copy

    def __call__(self, *args, **kwargs):
        self.count += 1
        return self.fn(*args, **kwargs)

@CountCalls
def hello():
    return "hi"

hello(); hello(); hello()
print(hello.count, hello.__name__)                  # Output: 3 hello

# ------------------------------------------------------------
# 5.3 Class decorators (class ko modify)
# ------------------------------------------------------------
# Decorator class par bhi lag sakta hai: class leta hai, (badli hui/ wahi) class deta hai.
def add_repr(cls):
    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in vars(self).items())
        return f"{cls.__name__}({fields})"
    cls.__repr__ = __repr__
    return cls

@add_repr
class Person:
    def __init__(self, name, age):
        self.name, self.age = name, age

print(Person("Amit", 25))                           # Output: Person(name='Amit', age=25)

# Registration decorator (class registry, file 32)
PLUGINS = {}
def register(cls):
    PLUGINS[cls.__name__.lower()] = cls
    return cls

@register
class Csv: pass

@register
class Json: pass

print(sorted(PLUGINS))                              # Output: ['csv', 'json']
# Real: @dataclass, @functools.total_ordering, @enum.unique class decorators hain.

# ------------------------------------------------------------
# 5.4 Methods par decorator
# ------------------------------------------------------------
# Method me pehla argument self hai: *args me aa jata hai, to wahi wrapper chalta hai.
def audit(fn):
    @wraps(fn)
    def wrapper(self, *args, **kwargs):
        self.history.append(fn.__name__)
        return fn(self, *args, **kwargs)
    return wrapper

class Account:
    def __init__(self):
        self.balance, self.history = 0, []

    @audit
    def deposit(self, amt): self.balance += amt

    @audit
    def withdraw(self, amt): self.balance -= amt

acc = Account()
acc.deposit(100); acc.withdraw(30)
print(acc.balance, acc.history)                     # Output: 70 ['deposit', 'withdraw']

# Built-in method decorators bhi Decorator hi hain: @property, @staticmethod, @classmethod, @cached_property.


# ============================================================
# 6. Stacking decorators (order matters)
# ============================================================

# @A  @B  def f  ===  f = A(B(f)).  Neeche wala (B) pehle lagta hai (andar), upar wala (A) baad me (bahar).
# Call karte waqt bahar wala (A) pehle chalta hai, phir andar (B), phir asli f.

def bold(fn):
    @wraps(fn)
    def w(*a, **k): return f"<b>{fn(*a, **k)}</b>"
    return w

def italic(fn):
    @wraps(fn)
    def w(*a, **k): return f"<i>{fn(*a, **k)}</i>"
    return w

@bold
@italic
def text():
    return "hi"

print(text())                                       # Output: <b><i>hi</i></b>

@italic
@bold
def text2():
    return "hi"

print(text2())                                      # Output: <i><b>hi</b></i>

# Order ka asli asar: auth + cache
def trace(name):
    def deco(fn):
        @wraps(fn)
        def w(*a, **k):
            print(f"   enter {name}")
            r = fn(*a, **k)
            print(f"   exit {name}")
            return r
        return w
    return deco

@trace("A")
@trace("B")
def core():
    print("   core chala")

core()
# Output:    enter A
#    enter B
#    core chala
#    exit B
#    exit A

# Practical order: sabse bahar wala pehle check hona chahiye.
#   @require_login        <- pehle auth (bina login ke cache/DB tak jaana hi nahi)
#   @cache_result         <- phir cache
#   def get_report(): ...
# Ulta (cache bahar, auth andar) karne par cache hit par auth skip ho jata hai (security bug!).

users = {"logged_in": False}
store = {}

def require_login(fn):
    @wraps(fn)
    def w(*a, **k):
        if not users["logged_in"]:
            raise PermissionError("login karo")
        return fn(*a, **k)
    return w

def cache_result(fn):
    @wraps(fn)
    def w(*a):
        if a not in store:
            store[a] = fn(*a)
        return store[a]
    return w

@require_login
@cache_result
def report_ok(x): return f"secret report {x}"

@cache_result
@require_login
def report_bad(x): return f"secret report {x}"

users["logged_in"] = True
report_ok(1); report_bad(1)                         # dono ne cache bhar liya
users["logged_in"] = False                          # logout

try:
    report_ok(1)
except PermissionError:
    print("report_ok: login ke bina roka")          # Output: report_ok: login ke bina roka
print(report_bad(1))                                # Output: secret report 1     (BUG: logout ke baad bhi mila!)


# ============================================================
# 7. GoF Decorator vs Python @decorator (farak)
# ============================================================

# Idea same: "wrap karke behaviour jodo". Par:
#
# | Point               | GoF Decorator (object)                    | Python @decorator                          |
# |---------------------|-------------------------------------------|--------------------------------------------|
# | Kya wrap karta hai  | OBJECT (instance)                         | FUNCTION / class (definition time par)     |
# | Kab lagta hai       | Runtime pe, instance par                  | Definition time par (@ line), function par|
# | Interface           | Component ka poora interface (kai methods)| Function ka signature (ek callable)        |
# | Hataana             | Wrapped object wapas nikal sakte hain     | Aam taur par permanent (original __wrapped__) |
# | Per-instance        | Haan (ek coffee ko milk, doosri ko nahi)  | Function sabke liye wrapped (global)       |
# | Implementation      | Classes + composition                     | Higher-order function + closure            |
# | Python me zarurat   | Kam (jab kai methods ka object wrap karna)| Bahut aam (cross-cutting concerns)         |
#
# @decorator GoF Decorator ka ek Python-specific, function-level roop maana ja sakta hai.
# Python @ GoF ka implementation nahi, par usi intent ko serve karta hai.
# (Python decorator class aur instance par bhi lag sakta hai, par intent wahi: wrap + behaviour jodo.)

# Same cheez dono tarah: "print before/after"
# (1) @decorator
def timed_func(fn):
    @wraps(fn)
    def w(*a, **k):
        return f"timed({fn(*a, **k)})"
    return w

@timed_func
def work(): return "done"

print(work())                                       # Output: timed(done)

# (2) GoF object decorator (kisi bhi object ke kai methods wrap)
class Worker:
    def run(self): return "ran"
    def stop(self): return "stopped"

class TimedWorker:                                  # same interface (run, stop)
    def __init__(self, worker): self._w = worker
    def run(self): return f"timed({self._w.run()})"
    def stop(self): return f"timed({self._w.stop()})"

print(TimedWorker(Worker()).run(), TimedWorker(Worker()).stop())     # Output: timed(ran) timed(stopped)
# Jab ek hi function wrap karna ho -> @decorator. Jab kai methods wala OBJECT, runtime pe,
# per-instance -> object Decorator. Aur dono ko milana bhi chalta hai.

# Per-instance wrapping: ek hi class ke do objects, ek wrapped doosra nahi (@decorator me ye natural nahi)
w1, w2 = Worker(), TimedWorker(Worker())
print(w1.run(), w2.run())                           # Output: ran timed(ran)

# Dynamic proxy-jaise object decorator __getattr__ ke saath (saare methods wrap)
class LogEverything:
    def __init__(self, obj): self._obj = obj
    def __getattr__(self, name):
        attr = getattr(self._obj, name)
        if callable(attr):
            @wraps(attr)
            def call(*a, **k):
                print(f"   -> {name}{a}")
                return attr(*a, **k)
            return call
        return attr

lw = LogEverything(Worker())
print(lw.run())
# Output:    -> run()
# ran
print(lw.stop())
# Output:    -> stop()
# stopped


# ============================================================
# 8. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 8.1 logging, timing
# ------------------------------------------------------------
import logging
import io

stream = io.StringIO()
log = logging.getLogger("deco-demo")
log.setLevel(logging.INFO)
log.addHandler(logging.StreamHandler(stream))
log.propagate = False

def timed(fn):
    @wraps(fn)
    def wrapper(*a, **k):
        start = time.perf_counter()
        try:
            return fn(*a, **k)
        finally:
            elapsed = time.perf_counter() - start
            log.info("%s took %s", fn.__name__, "fast" if elapsed < 0.5 else "slow")
    return wrapper

@timed
def compute():
    return sum(range(1000))

print(compute())                                    # Output: 499500
print(stream.getvalue().strip())                    # Output: compute took fast
# finally me log: function exception phenke tab bhi timing log hota hai.

# ------------------------------------------------------------
# 8.2 auth
# ------------------------------------------------------------
current_user = {"name": "guest", "roles": set()}

def requires_role(role):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **k):
            if role not in current_user["roles"]:
                raise PermissionError(f"{current_user['name']} ko '{role}' role chahiye")
            return fn(*a, **k)
        return wrapper
    return deco

@requires_role("admin")
def delete_all():
    return "sab delete"

try:
    delete_all()
except PermissionError as e:
    print(e)                                        # Output: guest ko 'admin' role chahiye

current_user.update(name="riya", roles={"admin"})
print(delete_all())                                 # Output: sab delete

# ------------------------------------------------------------
# 8.3 caching (functools.lru_cache)
# ------------------------------------------------------------
from functools import lru_cache

@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(50))                                      # Output: 12586269025
print(fib.cache_info().misses)                      # Output: 51       (har n ek hi baar compute hua)
# lru_cache ek asli Decorator hai (stdlib me). Bina cache ke fib(50) bahut der lagata (2^50 calls).

# ------------------------------------------------------------
# 8.4 retry
# ------------------------------------------------------------
# Upar 5.1 me retry banaya. Real libraries: tenacity (@retry(stop=..., wait=...)), backoff.
#   Retry + timeout + circuit breaker = resilience decorators (microservices me aam).

# ------------------------------------------------------------
# 8.5 Flask routes (registration decorator)
# ------------------------------------------------------------
# Flask: @app.route("/hello") function ko URL map me register karta hai (wrap nahi, register + return same).
#   from flask import Flask
#   app = Flask(__name__)
#   @app.route("/hello")
#   def hello(): return "Hello"
# Mini version:
class MiniApp:
    def __init__(self):
        self.routes = {}

    def route(self, path):
        def decorator(fn):
            self.routes[path] = fn                  # sirf register (registry, file 32)
            return fn                               # function ko jaisa tha waisa
        return decorator

    def handle(self, path):
        fn = self.routes.get(path)
        return fn() if fn else "404"

app = MiniApp()

@app.route("/hello")
def hello_view():
    return "Hello!"

@app.route("/bye")
def bye_view():
    return "Bye!"

print(app.handle("/hello"), app.handle("/bye"), app.handle("/x"))    # Output: Hello! Bye! 404
# Python decorator ka ek aur use: register karna (wrap nahi). pytest.fixture, click.command, atexit.register.

# ------------------------------------------------------------
# 8.6 Streams wrapping (gzip, buffered, text)
# ------------------------------------------------------------
# Python ke io streams ASLI GoF Decorator hain: har wrapper same file-like interface (read/write)
# rakhta hai aur ek aur stream ko wrap karta hai.
#   BytesIO / FileIO (asli)  ->  GzipFile (compress)  ->  BufferedReader  ->  TextIOWrapper (str)
import gzip

disk = io.BytesIO()                                 # asli "file" (memory me)
with gzip.GzipFile(fileobj=disk, mode="wb") as gz:  # GzipFile ne disk ko wrap kiya
    gz.write(b"hello hello hello hello hello hello")
print(len(disk.getvalue()) < 36)                    # Output: True      (compress hua, chhota)

disk.seek(0)
stack = io.TextIOWrapper(io.BufferedReader(gzip.GzipFile(fileobj=disk, mode="rb")), encoding="utf-8")
print(stack.read())                                 # Output: hello hello hello hello hello hello
print(type(stack).__name__, type(stack.buffer).__name__, type(stack.buffer.raw).__name__)
# Output: TextIOWrapper BufferedReader GzipFile
# TextIOWrapper -> BufferedReader -> GzipFile -> BytesIO: teen decorators ka stack, har ek ek kaam.
# Java: new BufferedReader(new InputStreamReader(new GZIPInputStream(new FileInputStream(f)))) (classic example)

# Aur jagah:
#   - Python: @property/@staticmethod, functools (lru_cache, wraps, singledispatch, total_ordering),
#             contextlib.contextmanager, @dataclass, @atexit.register, unittest.mock.patch
#   - Web: Flask/FastAPI routes, Django @login_required / @permission_required / @cache_page,
#          middleware (request/response wrapping chain)
#   - Resilience: tenacity retry, circuit breakers, rate limiting, timeout decorators
#   - Observability: tracing/metrics decorators (OpenTelemetry), logging
#   - Java: Collections.synchronizedList, BufferedReader, Spring AOP (@Transactional)
#   - UI: scrollbars/borders jodna widget par (classic GoF example)


# ============================================================
# 9. UML diagram
# ============================================================

#      +----------------------+          +-----------+
#      |      Client          |--------->| <<interface>>
#      +----------------------+          | Component |
#                                        +-----------+
#                                        | operation()|
#                                        +-----------+
#                                           ^      ^
#                          +----------------+      +----------------------+
#                          |                                               |
#                +--------------------+                      +----------------------+
#                | ConcreteComponent  |                      |     Decorator        |<>------+
#                +--------------------+                      +----------------------+        | component
#                | operation()        |                      | - component          |--------+
#                +--------------------+                      | operation(): component.operation()
#                                                            +----------------------+
#                                                                      ^
#                                                          +-----------+-----------+
#                                                  +----------------+     +----------------+
#                                                  | DecoratorA     |     | DecoratorB     |
#                                                  +----------------+     +----------------+
#                                                  | operation()    |     | operation()    |
#                                                  +----------------+     +----------------+
#
# Mermaid:
mermaid_decorator = """
classDiagram
    class Component {
        <<interface>>
        +operation()
    }
    class ConcreteComponent {
        +operation()
    }
    class Decorator {
        -component: Component
        +operation()
    }
    class DecoratorA {
        +operation()
    }
    class DecoratorB {
        +operation()
    }
    Component <|.. ConcreteComponent
    Component <|.. Decorator
    Decorator o--> Component : wraps
    Decorator <|-- DecoratorA
    Decorator <|-- DecoratorB
"""
print(mermaid_decorator.strip().splitlines()[0])    # Output: classDiagram

# Flow:  client -> DecoratorB.operation() -> DecoratorA.operation() -> ConcreteComponent.operation()
#        (har decorator apna extra kaam karke wrapped ko call karta hai)


# ============================================================
# 10. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Subclass explosion nahi: n decorators se 2^n combinations
#   2. Runtime pe behaviour jodna/hataana (config/user choice se), per-object
#   3. Single Responsibility: har decorator ek hi kaam (logging, cache, auth)
#   4. Open/Closed: purani class badle bina nayi behaviour
#   5. Cross-cutting concerns ek jagah (Python @decorator se copy-paste khatam)
#   6. Same interface: client ko pata nahi kitne wrappers hain
#
# --- Nuksan ---
#   1. Bahut chhote wrappers: debug karna mushkil (stack trace me kai layers)
#   2. Order matter karta hai (galat order = bug, jaise auth/cache)
#   3. Identity badal jati hai (wrapped object `is` check, isinstance concrete type ka fail)
#   4. Bahut saare chhote objects/closures (thoda overhead)
#   5. functools.wraps bhoole to metadata/introspection tutti hai
#   6. Wrapper me interface ke saare methods dohrana padta hai (boilerplate); __getattr__ se kam hota hai
#   7. Decorator hatana mushkil ho sakta hai (beech wale ko nikalna)
#
# --- Kab USE karein ---
#   [ok] Behaviour jodna hai bina class badle / subclass ke (logging, caching, auth, retry, compression)
#   [ok] Combinations runtime pe chahiye (toppings, filters, stream layers)
#   [ok] Cross-cutting concern kai functions pe (Python @decorator)
#   [ok] Jab inheritance se extend karna impractical (final class, combinations explosion)
#
# --- Kab NAHI karein ---
#   [x] Interface badalna hai -> Adapter
#   [x] Access control / lazy creation (object ka lifecycle sambhalna) -> Proxy
#   [x] Sirf ek fixed extension hai -> simple inheritance / composition
#   [x] Decorators ka order ya count bahut bada (readability gir jati hai) -> Pipeline/Chain of Responsibility
#   [x] Wrapped object ke concrete type par depend karna padta hai


# ============================================================
# 11. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. functools.wraps bhoolna (naam/doc kho jata hai, debug mushkil)
#   2. Wrapper me *args, **kwargs nahi lena (alag signature par tut jata hai)
#   3. Decorator ka order galat (auth/cache ulta: security bug, section 6)
#   4. Wrapper ke andar result return karna bhool jana (None milta hai)
#   5. @retry bina bracket ke lagana jab factory hai (retry(fn) ho jata hai)
#   6. Mutable state decorator me share (do functions ek hi counter): factory/closure me alag rakho
#   7. Method decorator me self ko galat handle karna
#   8. GoF Decorator me interface ke kuch methods forward na karna (wrapper adhura)
#   9. Decorator aur Proxy ko ek samajhna (Proxy lifecycle/access control karta hai)
#   10. Bahut saare decorators stack karke "magic" bana dena (padhna mushkil)
#   11. isinstance(obj, ConcreteType) check jo wrapper ke baad fail ho jaye
#   12. Decorator me exception ko nigal jana (swallow): re-raise karo ya explicit handle
#
# Interview Q&A:
#   Q1. Decorator pattern kya hai?
#       A: Object ko wrap karke runtime pe nayi responsibility jodna, same interface rakhte hue,
#          subclassing ka flexible alternative.
#
#   Q2. GoF Decorator aur Python @decorator me farak?
#       A: GoF: object (instance) wrap karta hai, runtime pe, per-instance, classes se. Python @: function
#          (ya class) ko definition time par wrap karta hai, higher-order function se. Intent same.
#
#   Q3. functools.wraps kyun?
#       A: Wrapper me asli function ka __name__, __doc__, __wrapped__ copy karta hai (introspection/debugging).
#
#   Q4. Decorators stack karne par order kaise kaam karta hai?
#       A: @A @B def f == A(B(f)). B andar (pehle lagta), A bahar. Call me A pehle chalta hai, phir B, phir f.
#
#   Q5. Arguments wala decorator kaise banate hain?
#       A: Teen layer: factory(args) -> decorator(fn) -> wrapper(*a, **k).
#
#   Q6. Decorator aur Adapter/Proxy me farak?
#       A: Adapter interface badalta. Decorator same interface + extra behaviour. Proxy same interface +
#          access control/lazy/remote (aksar khud lifecycle sambhalta).
#
#   Q7. Decorator aur Inheritance me farak?
#       A: Inheritance compile-time, static, subclass explosion. Decorator runtime, composition, combinations.
#
#   Q8. Decorator aur Mixin me farak?
#       A: Mixin class-level (inheritance se behavior jodna, file 43). Decorator object ya function ko
#          wrap karta hai (composition), per-instance, runtime.
#
#   Q9. Real-world examples?
#       A: io streams (BufferedReader, GzipFile, TextIOWrapper), functools.lru_cache, Flask routes,
#          Django login_required, Java BufferedReader/Collections.synchronizedX, Spring AOP.
#
#   Q10. Class-based decorator kab?
#        A: Jab state chahiye (call count, cache) ya decorator ka config complex ho; __call__ implement karo.
#
#   Q11. Decorator ke nuksan?
#        A: Debug mushkil (layers), order dependency, identity/isinstance, boilerplate.
#
#   Q12. Decorator kaun se SOLID follow karta hai?
#        A: OCP (extend bina modify), SRP (har decorator ek kaam), LSP (same interface, substitutable).


# ============================================================
# Quick Comparison
# ============================================================

# Decorator   -> interface SAME, behaviour JODO (wrap, stack)
# Adapter     -> interface BADLO
# Proxy       -> interface SAME, access CONTROL / lazy / remote
# Facade      -> kai classes ke upar simple interface
# Composite   -> tree, single aur group same
# Inheritance -> compile-time extend; Decorator -> runtime extend
#
# GoF Decorator -> object wrapper | Python @ -> function wrapper (intent same)


# ============================================================
# Quick Revision
# ============================================================

# Decorator
#     -> object ko wrap karke runtime pe responsibility jodo, same interface
#
# Participants
#     -> Component, ConcreteComponent, Decorator, ConcreteDecorator, Client
#
# Python @
#     -> f = deco(f); *args/**kwargs lo; functools.wraps lagao; arguments ke liye factory (3 layers)
#
# Order
#     -> @A @B f == A(B(f)): neeche wala andar, upar wala bahar; auth pehle, cache baad me
#
# Class-based / class decorators
#     -> __call__ se state; class ko modify (@dataclass, register)
#
# Real-world
#     -> io streams, lru_cache, Flask routes, login_required, tenacity retry, middleware
#
# vs Adapter / Proxy
#     -> interface badalna vs same+behaviour vs same+access control
#
# Principles
#     -> OCP, SRP, LSP


# ============================================================
# Easy Memory Trick
# ============================================================

# Decorator       -> "WRAP KARO, SAME INTERFACE, EXTRA KAAM"
# Coffee          -> "COFFEE + MILK + SUGAR = PARAT PE PARAT"
# @deco           -> "f = deco(f)"
# wraps           -> "NAAM-DOC BACHAO"
# Args            -> "FACTORY -> DECORATOR -> WRAPPER (3 LAYER)"
# Order           -> "NEECHE WALA ANDAR, UPAR WALA BAHAR"
# Auth vs cache   -> "AUTH BAHAR, CACHE ANDAR"
# vs Adapter      -> "ADAPTER INTERFACE BADLE, DECORATOR NAHI"
