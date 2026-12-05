# Behavioral Pattern: Strategy

# Intent (maqsad):
#   Define a FAMILY of algorithms, encapsulate each one, and make them INTERCHANGEABLE.
#   Strategy lets the algorithm vary independently from the clients that use it.
#   Matlab: Ek kaam karne ke kai tareeke (algorithms) hain. Har tareeke ko alag object/function me rakho,
#   aur jis class ko wo kaam chahiye (Context) use bahar se de do. Runtime pe tareeka badal sakte ho.
#
# Real life: Ghar se office jane ke raaste. Car, metro, bike, cab: manzil wahi (kaam wahi), par TAREEKA alag.
# Aaj traffic hai to metro, kal jaldi hai to cab. "Kaise jana hai" tum chunte ho, office wahi rehta hai.
# Ya: payment (card / UPI / wallet), shipping (standard / express), file compress (zip / gzip / bz2).
#
# Strategy = ek behaviour (algorithm) ko bahar se swap. State = object ka behaviour apni state ke hisaab se
# KHUD badalta hai. Template Method = algorithm ka skeleton inheritance se, steps subclass me.

'''
  1. Intent aur Problem (if-elif ka jungle)
  2. Structure (Strategy, ConcreteStrategy, Context, Client)
  3. Classic Strategy (interface + concrete strategies + context)
     3.1 Shipping cost example
     3.2 Runtime pe strategy badalna
     3.3 Naya strategy add karna (OCP)
  4. Pythonic: functions as strategies
     4.1 Function / lambda ko strategy banana
     4.2 Parameter wali strategies: closure aur functools.partial
     4.3 Kab class (state / config wali strategy)
  5. Strategy via dict / registry / Callable / Protocol
     5.1 Dict of strategies
     5.2 Registry + decorator
     5.3 Callable aur Protocol se type hints
  6. Eliminating if-elif-else chains
     6.1 Before / After
     6.2 Default strategy aur unknown key
     6.3 Rule-based selection (predicate -> strategy)
     6.4 match-case se farak
  7. Real-world examples
     7.1 sorted(key=...), max/min key
     7.2 Payment methods
     7.3 Compression algorithms (asli: zlib, bz2, lzma, gzip)
     7.4 Pricing / discount rules
     7.5 Validation rules
     7.6 Aur jagah
  8. Strategy vs State vs Template Method vs Command vs Bridge
  9. UML diagram
  10. Fayde-Nuksan, kab use karein / kab nahi
  11. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: algorithm ke har variant ke liye if-elif ---
class ShippingBad:
    def cost(self, method, weight):
        if method == "standard":
            return weight * 5
        elif method == "express":
            return weight * 12 + 50
        elif method == "overnight":
            return weight * 20 + 100
        else:
            raise ValueError(f"unknown method: {method}")

print(ShippingBad().cost("express", 2))             # Output: 74

# NUKSAN:
# 1. Naya method (drone delivery) = ye class modify karo (OCP toota), purane code ke tootne ka darr
# 2. Saare algorithms ek hi function me thunse hue: lamba, padhna aur test karna mushkil
# 3. Har jagah jahan shipping cost chahiye wahi if-elif dobara (duplicate)
# 4. Algorithm alag se test/reuse nahi ho sakta (class se chipka)
# 5. Runtime pe/config se algorithm chunna: string compare ka jhamela
#
# Chahiye: har algorithm alag object/function, aur use karne wala class sirf "ek strategy" jaane,
#          kaunsi hai ye bahar se aaye.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Strategy          : sab algorithms ka common interface (calculate(weight))
#   ConcreteStrategy  : ek-ek algorithm ka asli implementation (Standard, Express, Overnight)
#   Context           : jo strategy ko USE karta hai; uska reference rakhta hai, kaam us par delegate karta hai
#   Client            : strategy chunta hai aur Context ko deta hai
#
# Flow:  Client -> Context(strategy) -> context.shipping() -> strategy.calculate(weight)
#
# Kuncha: Context ko pata nahi kaunsa algorithm hai (sirf interface), Strategy ko Context ka pata nahi.
#         Algorithm badalna = naya strategy object dena.


# ============================================================
# 3. Classic Strategy
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Shipping cost example
# ------------------------------------------------------------
class ShippingStrategy(ABC):                        # Strategy
    @abstractmethod
    def calculate(self, weight: float) -> float: ...

class Standard(ShippingStrategy):                   # ConcreteStrategies
    def calculate(self, weight): return weight * 5

class Express(ShippingStrategy):
    def calculate(self, weight): return weight * 12 + 50

class Overnight(ShippingStrategy):
    def calculate(self, weight): return weight * 20 + 100

class Order:                                        # Context
    def __init__(self, weight, strategy: ShippingStrategy):
        self.weight = weight
        self.strategy = strategy

    def shipping(self):
        return self.strategy.calculate(self.weight)     # delegate

print(Order(2, Standard()).shipping())              # Output: 10
print(Order(2, Express()).shipping())               # Output: 74
print(Order(2, Overnight()).shipping())             # Output: 140

# Order ko pata hi nahi kaunsa algorithm: sirf calculate() ka contract. ShippingBad.cost ka if-elif gaya.

# ------------------------------------------------------------
# 3.2 Runtime pe strategy badalna
# ------------------------------------------------------------
order = Order(3, Standard())
print(order.shipping())                             # Output: 15
order.strategy = Express()                          # customer ne express chuna
print(order.shipping())                             # Output: 86
order.strategy = Overnight()
print(order.shipping())                             # Output: 160
# Same Order object, runtime pe algorithm badla (inheritance se ye nahi ho sakta tha).

# ------------------------------------------------------------
# 3.3 Naya strategy add karna (OCP)
# ------------------------------------------------------------
class Drone(ShippingStrategy):                      # sirf nayi class
    def calculate(self, weight):
        if weight > 5:
            raise ValueError("drone 5kg se zyada nahi le jata")
        return weight * 8 + 30

print(Order(2, Drone()).shipping())                 # Output: 46
try:
    Order(9, Drone()).shipping()
except ValueError as e:
    print(e)                                        # Output: drone 5kg se zyada nahi le jata
# Order, Standard, Express: kuch nahi badla. Naya algorithm ek nayi class (Open/Closed).


# ============================================================
# 4. Pythonic: functions as strategies (first-class functions)
# ============================================================

# Python me functions objects hain: strategy interface ke liye alag class (ABC) ki zarurat aksar nahi.
# "calculate(weight)" ek callable hai: function/lambda/partial/callable class sab chalega.

# ------------------------------------------------------------
# 4.1 Function / lambda ko strategy banana
# ------------------------------------------------------------
from typing import Callable

def standard(weight): return weight * 5
def express(weight): return weight * 12 + 50
def overnight(weight): return weight * 20 + 100

class OrderFn:                                      # Context (strategy = koi bhi callable)
    def __init__(self, weight, strategy: Callable[[float], float]):
        self.weight, self.strategy = weight, strategy
    def shipping(self):
        return self.strategy(self.weight)

print(OrderFn(2, standard).shipping())              # Output: 10
print(OrderFn(2, express).shipping())               # Output: 74
print(OrderFn(2, lambda w: 0).shipping())           # Output: 0        (free shipping: ek line ki strategy)
# Class hierarchy ki jagah chhote functions. Kam code, wahi fayda.

# ------------------------------------------------------------
# 4.2 Parameter wali strategies: closure aur functools.partial
# ------------------------------------------------------------
# Strategy ko config (rate, base) chahiye to factory function (closure) ya partial.
def per_kg(rate, base=0):                           # closure: ek strategy banane wala function
    def strategy(weight):
        return weight * rate + base
    return strategy

cheap = per_kg(5)
fast = per_kg(12, base=50)
print(cheap(2), fast(2))                            # Output: 10 74

from functools import partial

def weighted_cost(weight, rate, base):
    return weight * rate + base

premium = partial(weighted_cost, rate=20, base=100)  # partial: rate/base pehle se bandh
print(premium(2))                                    # Output: 140
print(OrderFn(2, premium).shipping())                # Output: 140

# Config se strategy banana:
config = {"rate": 7, "base": 15}
custom = per_kg(**config)
print(custom(3))                                     # Output: 36

# ------------------------------------------------------------
# 4.3 Kab class (state / config wali strategy)
# ------------------------------------------------------------
# Function kaafi hai jab strategy stateless/chhoti ho. Class tab jab:
#   - strategy ko apna STATE yaad rakhna hai (counter, cache, history)
#   - kai methods/attributes chahiye (calculate + describe + validate)
#   - isinstance/type-check, inheritance se reuse chahiye
class LoyaltyShipping:                              # callable class: state ke saath
    def __init__(self, free_after=2):
        self.free_after, self.orders = free_after, 0

    def __call__(self, weight):                     # callable: strategy ki tarah use hoga
        self.orders += 1
        return 0 if self.orders > self.free_after else weight * 5

loyal = LoyaltyShipping(free_after=2)
print([OrderFn(2, loyal).shipping() for _ in range(4)])      # Output: [10, 10, 0, 0]
print(loyal.orders)                                  # Output: 4
# Pehle 2 orders paid, uske baad free: strategy ne state (orders) yaad rakha. Dhyan: stateful strategy ko
# kai Contexts ke beech share mat karo (state mix ho jayegi).


# ============================================================
# 5. Strategy via dict / registry / Callable / Protocol
# ============================================================

# ------------------------------------------------------------
# 5.1 Dict of strategies
# ------------------------------------------------------------
SHIPPING = {
    "standard": standard,
    "express": express,
    "overnight": overnight,
}

def shipping_cost(method, weight):
    try:
        strategy = SHIPPING[method]                  # string -> function
    except KeyError:
        raise ValueError(f"unknown method '{method}'. Available: {sorted(SHIPPING)}") from None
    return strategy(weight)

print(shipping_cost("express", 2))                   # Output: 74
try:
    shipping_cost("teleport", 2)
except ValueError as e:
    print(e)                                         # Output: unknown method 'teleport'. Available: ['express', 'overnight', 'standard']

SHIPPING["drone"] = lambda w: w * 8 + 30             # naya strategy: ek line
print(shipping_cost("drone", 2))                     # Output: 46
# String (config/user input/API param) se seedha strategy: "if method == ..." ki zarurat nahi.

# ------------------------------------------------------------
# 5.2 Registry + decorator
# ------------------------------------------------------------
# Naya strategy likho aur @register lagao: registry apne aap bhar jati (file 32).
DISCOUNTS = {}

def discount(name):
    def deco(fn):
        DISCOUNTS[name] = fn
        return fn
    return deco

@discount("none")
def no_discount(price): return price

@discount("member")
def member_discount(price): return price * 0.90

@discount("festival")
def festival_discount(price): return price * 0.75

print({k: f(1000) for k, f in DISCOUNTS.items()})    # Output: {'none': 1000, 'member': 900.0, 'festival': 750.0}

# ------------------------------------------------------------
# 5.3 Callable aur Protocol se type hints
# ------------------------------------------------------------
# Type hints me strategy ka contract likhna:
#   Callable[[float], float]     : "float lo, float do" wala koi bhi callable
#   Protocol with __call__       : naam wale arguments / zyada precise contract
from typing import Protocol

class PricingStrategy(Protocol):
    def __call__(self, price: float, quantity: int) -> float: ...

def bulk(price, quantity):                           # kisi se inherit nahi; signature match hai
    return price * quantity * (0.9 if quantity >= 10 else 1.0)

def regular(price, quantity):
    return price * quantity

def checkout(strategy: PricingStrategy, price, quantity):
    return strategy(price, quantity)

print(checkout(regular, 100, 5), checkout(bulk, 100, 5), checkout(bulk, 100, 10))
# Output: 500 500.0 900.0
# Type checker (mypy/pyright) signature check karta hai; runtime pe sirf callable hona kaafi.

# ABC vs Protocol vs Callable (kab kaunsa):
#   Callable[...]  : chhota, ek function wali strategy
#   Protocol       : structural contract, inheritance nahi, library me achha
#   ABC            : explicit hierarchy, shared helper methods, isinstance, abstract method enforcement


# ============================================================
# 6. Eliminating if-elif-else chains
# ============================================================

# ------------------------------------------------------------
# 6.1 Before / After
# ------------------------------------------------------------
def final_price_bad(price, customer):                # Before: if-elif
    if customer == "regular":
        return price
    elif customer == "member":
        return price * 0.90
    elif customer == "vip":
        return price * 0.80
    elif customer == "employee":
        return price * 0.70
    raise ValueError(customer)

PRICING = {                                          # After: dict of strategies
    "regular":  lambda p: p,
    "member":   lambda p: p * 0.90,
    "vip":      lambda p: p * 0.80,
    "employee": lambda p: p * 0.70,
}

def final_price(price, customer):
    return PRICING[customer](price)

for c in ("regular", "member", "vip", "employee"):
    assert final_price_bad(1000, c) == final_price(1000, c)
print([round(final_price(1000, c), 2) for c in PRICING])     # Output: [1000, 900.0, 800.0, 700.0]
# Dono ka output same. Naya customer type: dict me ek entry, function badla hi nahi.

# ------------------------------------------------------------
# 6.2 Default strategy aur unknown key
# ------------------------------------------------------------
def final_price_safe(price, customer):
    strategy = PRICING.get(customer, PRICING["regular"])        # unknown to regular
    return strategy(price)

print(final_price_safe(1000, "tourist"))             # Output: 1000     (default: koi discount nahi)
# Kab default, kab error? Business rule: galat input ko chupchap default dena (bug chhupa sakta hai) vs error.
# Aam rule: user input ke liye error + message; internal fallback ke liye default.

# ------------------------------------------------------------
# 6.3 Rule-based selection (predicate -> strategy)
# ------------------------------------------------------------
# Strategy ka chunav string se nahi, condition se: pehli matching rule ki strategy.
RULES = [
    (lambda ctx: ctx["qty"] >= 100, lambda p: p * 0.70),
    (lambda ctx: ctx["qty"] >= 10,  lambda p: p * 0.85),
    (lambda ctx: True,              lambda p: p),                # default (hamesha match)
]

def pick_strategy(ctx):
    for predicate, strategy in RULES:
        if predicate(ctx):
            return strategy

print(pick_strategy({"qty": 150})(100))              # Output: 70.0
print(pick_strategy({"qty": 20})(100))               # Output: 85.0
print(pick_strategy({"qty": 2})(100))                # Output: 100
# Rules ki list badal do (database/config se load bhi kar sakte): code nahi badalta.

# ------------------------------------------------------------
# 6.4 match-case se farak
# ------------------------------------------------------------
# Python 3.10+ ka `match` bhi if-elif ko saaf karta hai, par woh phir bhi ek JAGAH par saare cases rakhta hai.
def price_match(price, customer):
    match customer:
        case "regular":  return price
        case "member":   return price * 0.90
        case "vip":      return price * 0.80
        case _:          raise ValueError(customer)

print(price_match(1000, "vip"))                      # Output: 800.0
# match: saaf, par naya case = function badlo (OCP nahi). Dict/registry/Strategy: naya case = bahar se add.
# Chhote, fixed cases: match theek. Badhne wale/plugin/runtime-configurable cases: Strategy.


# ============================================================
# 7. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 7.1 sorted(key=...), max/min key
# ------------------------------------------------------------
# sorted(key=...) Strategy ka sabse aam udaharan: sorting algorithm wahi, "kisse compare karna hai" strategy.
words = ["banana", "Apple", "fig", "cherry"]
print(sorted(words))                                 # Output: ['Apple', 'banana', 'cherry', 'fig']
print(sorted(words, key=len))                        # Output: ['fig', 'Apple', 'banana', 'cherry']
print(sorted(words, key=str.lower))                  # Output: ['Apple', 'banana', 'cherry', 'fig']
print(sorted(words, key=lambda w: w[-1]))            # Output: ['banana', 'Apple', 'fig', 'cherry']   (aakhri letter se: a, e, g, y)
print(max(words, key=len), min(words, key=len))      # Output: banana fig
print(sorted(words, key=len, reverse=True))          # Output: ['banana', 'cherry', 'Apple', 'fig']
# Same sorted() (Context), alag key (Strategy). Aur: list.sort(key=), heapq.nlargest(key=), itertools.groupby(key=).

# ------------------------------------------------------------
# 7.2 Payment methods
# ------------------------------------------------------------
class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: float) -> str: ...

class CardPayment(PaymentMethod):
    def __init__(self, number): self.number = number
    def pay(self, amount):
        return f"Rs{amount} paid by card ****{self.number[-4:]}"

class UpiPayment(PaymentMethod):
    def __init__(self, vpa): self.vpa = vpa
    def pay(self, amount):
        return f"Rs{amount} paid via UPI {self.vpa}"

class WalletPayment(PaymentMethod):
    def __init__(self, balance): self.balance = balance
    def pay(self, amount):
        if amount > self.balance:
            raise ValueError("wallet balance kam hai")
        self.balance -= amount
        return f"Rs{amount} paid from wallet (balance Rs{self.balance})"

class Cart:                                          # Context
    def __init__(self): self.items = {}
    def add(self, name, price): self.items[name] = price
    def total(self): return sum(self.items.values())
    def checkout(self, method: PaymentMethod):
        return method.pay(self.total())

cart = Cart()
cart.add("book", 300); cart.add("pen", 50)
print(cart.checkout(CardPayment("4111111111111234")))   # Output: Rs350 paid by card ****1234
print(cart.checkout(UpiPayment("amit@upi")))            # Output: Rs350 paid via UPI amit@upi
wallet = WalletPayment(1000)
print(cart.checkout(wallet))                            # Output: Rs350 paid from wallet (balance Rs650)
try:
    cart.checkout(WalletPayment(100))
except ValueError as e:
    print(e)                                            # Output: wallet balance kam hai
# Cart.checkout me if card / elif upi nahi. Naya method (NetBanking) = nayi class.

# ------------------------------------------------------------
# 7.3 Compression algorithms (ASLI: zlib, bz2, lzma, gzip)
# ------------------------------------------------------------
import zlib, bz2, lzma, gzip

COMPRESSORS = {                                      # naam -> (compress, decompress)
    "zlib": (zlib.compress, zlib.decompress),
    "bz2":  (bz2.compress,  bz2.decompress),
    "lzma": (lzma.compress, lzma.decompress),
    "gzip": (gzip.compress, gzip.decompress),
}

class Archiver:                                      # Context
    def __init__(self, algo="zlib"):
        self.compress, self.decompress = COMPRESSORS[algo]

    def pack(self, data: bytes) -> bytes:
        return self.compress(data)

    def unpack(self, blob: bytes) -> bytes:
        return self.decompress(blob)

data = b"hello world " * 500
results = {}
for algo in COMPRESSORS:
    arch = Archiver(algo)
    blob = arch.pack(data)
    assert arch.unpack(blob) == data                 # sab ka roundtrip sahi
    results[algo] = len(blob)

print(all(size < len(data) for size in results.values()))    # Output: True     (sab ne chhota kiya)
print(len(data), sorted(results) == sorted(COMPRESSORS))     # Output: 6000 True
# Archiver ko algorithm ka naam nahi pata. Ratio/speed trade-off ke hisaab se runtime pe chuno.
# (Real: shutil.make_archive(format="zip"/"tar"/"gztar"/"bztar"), zipfile compression=ZIP_DEFLATED/BZIP2/LZMA.)

# ------------------------------------------------------------
# 7.4 Pricing / discount rules
# ------------------------------------------------------------
# Kai discount rules, har cart ke liye sabse achha (best) lagao.
def percent_off(pct):
    return lambda cart: cart["total"] * pct / 100

def flat_off(amount, min_total):
    return lambda cart: amount if cart["total"] >= min_total else 0

def bulk_item_off(per_item, min_items):
    return lambda cart: per_item * cart["items"] if cart["items"] >= min_items else 0

RULES_PRICING = {
    "10% off":        percent_off(10),
    "Rs150 off 1000+": flat_off(150, 1000),
    "Rs60/item (5+)":  bulk_item_off(60, 5),
}

def best_discount(cart):
    name, rule = max(RULES_PRICING.items(), key=lambda kv: kv[1](cart))    # max(key=) bhi Strategy
    return name, rule(cart)

print(best_discount({"total": 2000, "items": 5}))    # Output: ('Rs60/item (5+)', 300)
print(best_discount({"total": 2000, "items": 2}))    # Output: ('10% off', 200.0)
print(best_discount({"total": 500, "items": 1}))     # Output: ('10% off', 50.0)
# Naya rule = dict me ek entry. best_discount() nahi badla.

# ------------------------------------------------------------
# 7.5 Validation rules
# ------------------------------------------------------------
# Har validation rule ek strategy: (value) -> error ya None. Rules ki list password par lagao.
def min_length(n):
    return lambda v: None if len(v) >= n else f"kam se kam {n} characters chahiye"

def has_digit(v):
    return None if any(c.isdigit() for c in v) else "ek digit chahiye"

def has_upper(v):
    return None if any(c.isupper() for c in v) else "ek capital letter chahiye"

PASSWORD_RULES = [min_length(8), has_digit, has_upper]

def validate(value, rules):
    return [err for rule in rules if (err := rule(value))]

print(validate("abc", PASSWORD_RULES))
# Output: ['kam se kam 8 characters chahiye', 'ek digit chahiye', 'ek capital letter chahiye']
print(validate("Abcdefg1", PASSWORD_RULES))          # Output: []
print(validate("abcdefgh1", PASSWORD_RULES))         # Output: ['ek capital letter chahiye']
# Rules list badal ke (admin ke liye strict, user ke liye halka) alag policy: code same.

# ------------------------------------------------------------
# 7.6 Aur jagah jahan Strategy dikhta hai
# ------------------------------------------------------------
#   - Python std lib: sorted/min/max/heapq key=, json.dumps(default=...), logging.Formatter,
#                     re.sub(repl=function), functools.reduce(function), map/filter, threading.Thread(target=...),
#                     shutil archive formats, hashlib algorithms, locale/collation
#   - ML: scikit-learn (estimator/solver/loss/scoring/cross-validation splitter strategies)
#   - Frameworks: Django authentication backends / password hashers / cache backends / storage backends,
#                 Flask JSON provider, Django REST authentication/permission/throttle classes
#   - Games: AI behaviour (aggressive/defensive/random movement strategy)
#   - Routing/maps: shortest path (fastest/shortest/avoid-tolls)
#   - Finance: tax calculation, interest calculation, pricing, shipping, surge pricing
#   - Java: Comparator, LayoutManager (AWT), Collections.sort(list, comparator)
#
# json.dumps(default=): jo type serialize nahi hoti uske liye strategy
import json, datetime
print(json.dumps({"when": datetime.date(2026, 1, 2)}, default=lambda o: o.isoformat()))
# Output: {"when": "2026-01-02"}

# re.sub me function strategy: replacement ka algorithm
import re
print(re.sub(r"\d+", lambda m: str(int(m.group()) * 2), "a1 b22 c3"))    # Output: a2 b44 c6


# ============================================================
# 8. Strategy vs State vs Template Method vs Command vs Bridge
# ============================================================

# | Point            | Strategy                          | State                              | Template Method                 | Command                        | Bridge                       |
# |------------------|-----------------------------------|------------------------------------|---------------------------------|--------------------------------|------------------------------|
# | Maqsad           | Algorithm SWAP (bahar se)         | Behaviour state ke hisaab se       | Skeleton fixed, steps alag      | Request ko object banana       | Abstraction+Impl alag        |
# | Kaun badalta     | CLIENT strategy chunta            | Object KHUD state badalta          | Subclass steps override         | Invoker command chalata        | Client implementor chunta    |
# | Awareness        | Strategies ek-doosre ko nahi jaante| States ek-doosre ko jaanti (transition)| Subclass base ko jaanti    | Command receiver ko jaanta     | Implementor abstraction se alag|
# | Mechanism        | Composition (HAS-A)               | Composition (HAS-A)                | Inheritance (IS-A)              | Object (encapsulated request)  | Composition                  |
# | Runtime badlav   | Haan                              | Haan (transitions)                 | Nahi (class-time)               | Haan                           | Haan                         |
# | Example          | sorted(key=), payment method      | Order lifecycle, traffic light     | unittest setUp/tearDown         | Undo/redo, job queue           | Shape + Renderer             |
#
# Ek line: Strategy = "tareeka CHUNO". State = "halat ke hisaab se KHUD badlo". Template Method = "dhaancha
#          fix, steps subclass". Command = "request ko object". Bridge = "do dimensions alag".
#
# Strategy vs State (sabse aam confusion): structure lagbhag same (Context + interface + concrete classes).
#   Strategy: client bahar se strategy chunta, strategies ek-doosre ko nahi jaanti, aksar ek baar set.
#   State   : Context khud state badalta (transitions), states ek-doosre ko jaanti (next state), baar-baar badalti.

# Template Method (inheritance) vs Strategy (composition): same kaam do tareeke se
class ReportTM(ABC):                                 # Template Method: skeleton base me
    def build(self): return f"{self.header()} | {self.body()}"
    def header(self): return "REPORT"
    @abstractmethod
    def body(self): ...
class SalesReportTM(ReportTM):
    def body(self): return "sales data"

class ReportS:                                       # Strategy: body ek callable bahar se
    def __init__(self, body_fn): self.body_fn = body_fn
    def build(self): return f"REPORT | {self.body_fn()}"

print(SalesReportTM().build())                       # Output: REPORT | sales data
print(ReportS(lambda: "sales data").build())         # Output: REPORT | sales data
# TM: subclass banani padti, class-time par tay. Strategy: runtime pe function swap, subclass nahi.


# ============================================================
# 9. UML diagram
# ============================================================

#      +----------+       +--------------------+  strategy   +---------------------+
#      |  Client  |------>|      Context       |------------>|  <<interface>>      |
#      +----------+       +--------------------+             |  Strategy           |
#                         | - strategy         |             +---------------------+
#                         | + doWork()         |             | + execute(data)     |
#                         |   strategy.execute()|            +---------------------+
#                         +--------------------+                      ^
#                                                          +----------+----------+
#                                                  +-----------------+   +-----------------+
#                                                  | ConcreteStrategyA|  | ConcreteStrategyB|
#                                                  +-----------------+   +-----------------+
#                                                  | + execute(data) |   | + execute(data) |
#                                                  +-----------------+   +-----------------+
#
# Mermaid:
mermaid_strategy = """
classDiagram
    class Context {
        -strategy: Strategy
        +setStrategy(s)
        +doWork()
    }
    class Strategy {
        <<interface>>
        +execute(data)
    }
    class ConcreteStrategyA {
        +execute(data)
    }
    class ConcreteStrategyB {
        +execute(data)
    }
    Context o--> Strategy : uses
    Strategy <|.. ConcreteStrategyA
    Strategy <|.. ConcreteStrategyB
"""
print(mermaid_strategy.strip().splitlines()[0])      # Output: classDiagram

# Flow:  client -> Context(strategyA) -> context.doWork() -> strategyA.execute()
#        client -> context.setStrategy(strategyB) -> context.doWork() -> strategyB.execute()  (runtime swap)


# ============================================================
# 10. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. if-elif ka jungle khatam: har algorithm alag, saaf
#   2. Open/Closed: naya algorithm = nayi class/function, purana code safe
#   3. Runtime pe algorithm badalna (config, user choice, A/B test)
#   4. Algorithm ko alag se test/reuse kar sakte ho (Context ke bina)
#   5. Inheritance ki jagah composition (Context ko subclass nahi karna)
#   6. Context simple: sirf delegate, algorithm ki details nahi
#   7. Python me bahut halka: function/lambda/dict
#
# --- Nuksan ---
#   1. Classes/functions ka ginti badhti hai (chhote problem me over-engineering)
#   2. Client ko strategies ka farak pata hona chahiye (sahi wali chunni padti)
#   3. Context aur Strategy ke beech data pass karna (interface bada ya Context ka reference dena)
#   4. Sab strategies ko ek hi interface follow karna padta (kuch ko extra args chahiye to dikkat)
#   5. Stateful strategy ko share karne par state mix
#   6. Sirf 2-3 fixed algorithms ho jo kabhi nahi badlenge: simple if kaafi
#   7. Debug: "kaunsi strategy chali?" (logging/repr se)
#
# --- Kab USE karein ---
#   [ok] Ek kaam ke kai tareeke (algorithms) hain aur runtime/config pe badalne hain
#   [ok] Lambi if-elif/switch chain jo algorithm chunti hai
#   [ok] Algorithm ko Context se alag rakhna, test aur reuse karna hai
#   [ok] Naye variants aate rehne wale hain (payment, shipping, pricing, validation)
#   [ok] Python me: key=function jaisa customization point dena
#
# --- Kab NAHI karein ---
#   [x] Sirf do-teen fixed variants jo nahi badlenge -> seedha if/else
#   [x] Behaviour object ki state ke hisaab se KHUD badalna chahiye -> State
#   [x] Algorithm ka skeleton fix aur sirf kuch steps alag -> Template Method
#   [x] Request ko queue/undo karna -> Command
#   [x] Do dimensions ka M x N explosion -> Bridge
#   [x] Sirf ek function ka chhota parameter -> seedha argument (strategy overkill)


# ============================================================
# 11. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Strategy aur State ko ek samajhna (client chunta vs object khud badalta)
#   2. Strategy ke andar Context par niyantran/reference (tight coupling): data argument se do
#   3. Stateful strategy ko kai Contexts me share karna (state mix)
#   4. Interface alag-alag signature wali strategies (ek ko extra args): contract common rakho / closure se bandho
#   5. Chhote problem ke liye ABC + 5 classes (Python me function kaafi)
#   6. Context me hi if-elif rakh ke strategy chunna (pattern ka point khatam): chunav bahar (client/registry)
#   7. Unknown strategy par chupchap default (bug chhup jata hai): clear error do
#   8. Strategy ko mutable global dict me bina control ke badalna (thread-safety, test)
#   9. Lambda me complex logic (padhna mushkil): naam wala function banao
#   10. Strategy aur Template Method ko ek samajhna (composition vs inheritance)
#   11. functools.partial/closure me late-binding galti (loop me lambda: i capture ho jata)
#   12. Strategy ko Command samajhna (Strategy "kaise", Command "kya + kab + undo")
#
# Interview Q&A:
#   Q1. Strategy pattern kya hai?
#       A: Algorithms ki family ko alag-alag encapsulate karke interchangeable banana, taaki Context bina badle
#          runtime pe algorithm badal sake.
#
#   Q2. Strategy kab use karte hain?
#       A: Jab ek kaam ke kai tareeke hon, if-elif chain ho, ya algorithm runtime/config pe badalna ho
#          (payment, shipping, pricing, validation, sorting key).
#
#   Q3. Strategy aur State me farak?
#       A: Structure same. Strategy me client bahar se algorithm chunta, strategies ek-doosre ko nahi jaanti.
#          State me object apni state ke hisaab se khud behaviour badalta (transitions), states ek-doosre ko jaanti.
#
#   Q4. Strategy aur Template Method me farak?
#       A: Template Method inheritance se (skeleton base me, steps subclass). Strategy composition se
#          (pura algorithm bahar se, runtime swap).
#
#   Q5. Python me Strategy ka sabse chhota roop?
#       A: Function ya lambda (first-class functions): `sorted(key=len)`. Dict of functions se string se chunav.
#
#   Q6. if-elif chain ko Strategy se kaise hatate hain?
#       A: Har branch ko alag function/class banao, dict/registry me naam se map karo, aur dict lookup karo.
#
#   Q7. Class-based strategy kab, function kab?
#       A: Function: stateless, chhoti. Class: state/config chahiye, kai methods, ya inheritance/isinstance.
#
#   Q8. Strategy ke liye Callable vs Protocol vs ABC?
#       A: Callable chhote function-type contract ke liye, Protocol structural contract, ABC explicit hierarchy.
#
#   Q9. Strategy SOLID ka kaun sa principle follow karta hai?
#       A: OCP (naya algorithm bina Context badle), SRP (har algorithm alag), DIP (Context abstraction par).
#
#   Q10. Strategy aur Command me farak?
#        A: Strategy "kaise karna hai" (algorithm), Context ke andar use. Command "kya karna hai" request ko
#           object (queue/log/undo), Invoker/Receiver ke saath.
#
#   Q11. Strategy aur Bridge me farak?
#        A: Structure similar. Strategy ek behaviour swap (chhota); Bridge abstraction aur implementation ki
#           do hierarchies (file 40).
#
#   Q12. Real-world examples?
#        A: sorted(key=), json.dumps(default=), Django auth/cache/storage backends, scikit-learn solvers,
#           payment/shipping/pricing, compression algorithms, Java Comparator.


# ============================================================
# Quick Comparison
# ============================================================

# Strategy        -> algorithm bahar se SWAP (client chunta)
# State           -> object KHUD state se behaviour badalta
# Template Method -> skeleton base me, steps subclass me (inheritance)
# Command         -> request ko OBJECT (queue/undo)
# Bridge          -> abstraction + implementation ALAG hierarchies
# Decorator       -> same interface wrap, behaviour jodo
#
# Strategy = "tareeka CHUNO"


# ============================================================
# Quick Revision
# ============================================================

# Strategy
#     -> algorithms ki family, interchangeable, runtime swap
#
# Participants
#     -> Strategy, ConcreteStrategy, Context, Client
#
# Python
#     -> functions/lambdas/partial/closures; dict ya registry (@register); Callable / Protocol type hints;
#        class tab jab state/config chahiye
#
# if-elif hatana
#     -> har branch ek function, dict lookup; default/error sochkar; rule list (predicate -> strategy)
#
# Real-world
#     -> sorted(key=), json default=, payment/shipping/pricing, compression, validation rules
#
# vs State
#     -> client chunta vs object khud badalta
#
# Principles
#     -> OCP, SRP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Strategy       -> "TAREEKA CHUNO (office jane ke raaste)"
# Context        -> "JO USE KARTA HAI, ALGORITHM NAHI JAANTA"
# Python         -> "FUNCTION HI STRATEGY HAI"
# dict           -> "NAAM -> FUNCTION (if-elif khatam)"
# State vs Strat -> "STATE KHUD BADLE, STRATEGY CLIENT CHUNE"
# Template vs Strat -> "INHERITANCE vs COMPOSITION"
# Stateful       -> "SHARE MAT KARO"
# sorted(key=)   -> "ROZ KA STRATEGY"
