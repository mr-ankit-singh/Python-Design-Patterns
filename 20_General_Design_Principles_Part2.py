# General Design Principles - Part 2
# (Law of Demeter, Tell Don't Ask, Hollywood Principle, Principle of Least Astonishment,
#  Favor Immutability, Fail Fast, Command-Query Separation, Rule of Three,
#  Premature Optimization, Boy Scout Rule)

'''
  1. Law of Demeter (Principle of Least Knowledge)
  2. Tell, Don't Ask
  3. Hollywood Principle ("Don't call us, we'll call you")
  4. Principle of Least Astonishment (POLA)
  5. Favor Immutability
  6. Fail Fast
  7. Command-Query Separation (CQS)
  8. Rule of Three
  9. Premature Optimization is the root of all evil
  10. Boy Scout Rule
'''


# ============================================================
# 1. Law of Demeter (Principle of Least Knowledge)
# ============================================================

# "Sirf apne dost se baat karo, ajnabi se nahi."  ("Don't talk to strangers")
# Ek method ko sirf in objects ke methods call karne chahiye:
#   1. self (khud)
#   2. Apne parameters
#   3. Apne banaye hue objects
#   4. Apne direct attributes (components)
# Kisi ke "andar ke andar" jaake (a.b.c.d) kaam nahi karna.
#
# Aasan trick: "Ek dot rule" - obj.method() theek, obj.a.b.c.method() train wreck.
#
# Real life: Tum shopkeeper ko paise do, wo apna wallet khud khole. Tum uska wallet nikal ke
# paise mat gino. (Paperboy and wallet example.)

# --- 1.1 Bura: Train wreck (chain) ---
class Engine:
    def __init__(self):
        self.horsepower = 150

class Car:
    def __init__(self):
        self.engine = Engine()

class Driver:
    def __init__(self):
        self.car = Car()

class Trip:
    def __init__(self, driver):
        self.driver = driver

    def power_bad(self):
        return self.driver.car.engine.horsepower      # driver -> car -> engine -> hp

print(Trip(Driver()).power_bad())         # Output: 150

# Problem: Trip ko Driver, Car, Engine, horsepower sab ki andar ki banawat pata hai.
# Koi bhi badla (jaise Car ka engine ka naam badla) to Trip toot'ti hai (tight coupling).

# --- 1.2 Achha: har level apne dost se baat kare (delegation) ---
class Engine2:
    def __init__(self):
        self._hp = 150
    def power(self):
        return self._hp

class Car2:
    def __init__(self):
        self._engine = Engine2()
    def power(self):                       # Car engine ki baat khud sambhalta hai
        return self._engine.power()

class Driver2:
    def __init__(self):
        self._car = Car2()
    def car_power(self):
        return self._car.power()

class Trip2:
    def __init__(self, driver):
        self.driver = driver
    def power(self):
        return self.driver.car_power()     # sirf driver se baat

print(Trip2(Driver2()).power())           # Output: 150

# --- 1.3 Paperboy / Wallet example ---
class Wallet:
    def __init__(self, money):
        self._money = money
    def pay(self, amount):
        if amount > self._money:
            raise ValueError("Paise nahi")
        self._money -= amount
        return amount

class Customer:
    def __init__(self, wallet):
        self._wallet = wallet
    def pay(self, amount):                 # customer khud apna wallet sambhalta hai
        return self._wallet.pay(amount)

class Shopkeeper:
    def collect(self, customer, amount):
        return customer.pay(amount)        # sirf customer se baat

# Bura version: shopkeeper.collect() me customer.wallet.money -= amount (wallet me haath dala)

print(Shopkeeper().collect(Customer(Wallet(100)), 40))    # Output: 40

# --- 1.4 Dhyan: LoD sirf "behaviour" chain pe, data chain pe nahi ---
# Fluent interface (builder, pandas chain) LoD ka violation nahi, kyunki har call same type wapas deta hai.
text = "  Hello World  "
print(text.strip().lower().replace(" ", "_"))     # Output: hello_world   (sab str ke methods)
# Ye theek hai: hum ek hi object type (str) se baat kar rahe hain.

# --- 1.5 LoD ka nuksan ---
# Bahut zyada wrapper methods (har cheez ke liye delegate) se class me kai chhote methods ho jate hain.
# Balance rakho. Core idea: bahar wala andar ki banawat na jaane.


# ============================================================
# 2. Tell, Don't Ask
# ============================================================

# "Object se data MAANG ke khud decision mat lo. Object ko BATAO ki kya karna hai."
# Behaviour data ke saath rehna chahiye (OOP ka asli matlab).

# --- 2.1 Bura: Ask (data maango, bahar decision lo) ---
class AccountAsk:
    def __init__(self, balance):
        self.balance = balance

def withdraw_ask(account, amount):
    if account.balance >= amount:           # data poochha
        account.balance -= amount           # bahar se badla
        return True
    return False

acc = AccountAsk(100)
print(withdraw_ask(acc, 30), acc.balance)   # Output: True 70

# Problem: Ye if-check har us jagah copy hoga jahan withdraw hota hai.
# Koi ek jagah bhool gaya to negative balance. Rule class ke andar nahi hai.

# --- 2.2 Achha: Tell (object ko batao) ---
class AccountTell:
    def __init__(self, balance):
        self._balance = balance

    def withdraw(self, amount):
        if amount > self._balance:
            raise ValueError("Balance kam hai")
        self._balance -= amount

    @property
    def balance(self):
        return self._balance

acc = AccountTell(100)
acc.withdraw(30)                            # bas bol diya "nikaalo", baaki wo jaane
print(acc.balance)                          # Output: 70
try:
    acc.withdraw(500)
except ValueError as e:
    print(e)                                # Output: Balance kam hai

# --- 2.3 Example: Discount ---
# Bura (ask):
class OrderAsk:
    def __init__(self, total, is_vip):
        self.total = total
        self.is_vip = is_vip

def final_price_ask(order):
    if order.is_vip:                         # bahar se decision
        return order.total * 0.9
    return order.total

# Achha (tell):
class Order:
    def __init__(self, total, is_vip):
        self._total = total
        self._is_vip = is_vip
    def final_price(self):                   # order khud jaanta hai
        return self._total * 0.9 if self._is_vip else self._total

print(Order(1000, True).final_price())       # Output: 900.0
print(Order(1000, False).final_price())      # Output: 1000

# --- 2.4 Tell Don't Ask + Polymorphism: if-isinstance hatao ---
class Dog:
    def speak(self): return "Woof"
class Cat:
    def speak(self): return "Meow"

def speak_ask(animal):
    if isinstance(animal, Dog):              # ask: type poochh ke decide
        return "Woof"
    if isinstance(animal, Cat):
        return "Meow"

# Tell: bas bolo "speak karo"
for a in (Dog(), Cat()):
    print(a.speak())                         # Output: Woof  phir  Meow

# Dhyan: Simple data class / DTO (sirf data ke liye) me getters theek hain.
# Tell Don't Ask business behaviour wali classes ke liye hai.


# ============================================================
# 3. Hollywood Principle ("Don't call us, we'll call you")
# ============================================================

# "Tum humein call mat karo, hum tumhe call karenge."
# Low-level code, high-level code ko call na kare. High-level (framework) decide kare
# ki low-level ko kab bulana hai. Ye "Inversion of Control (IoC)" ka hi ek roop hai.
#
# Real life: Audition ke baad producer kehta hai: "Hume phone mat karna, humein zarurat hui to hum call karenge."
#
# Ye principle in patterns me dikhta hai: Template Method, Observer, Strategy,
# callbacks, event handlers, framework hooks, dependency injection.

# --- 3.1 Library vs Framework ---
# LIBRARY  : tum us ko call karte ho         -> math.sqrt(4)
# FRAMEWORK: wo tumhara code call karta hai  -> Flask ke @app.route ya Django view

# --- 3.2 Callback (sabse simple Hollywood) ---
def download(url, on_complete):              # download khatam hone par "wo" call karega
    result = f"data from {url}"
    on_complete(result)

def my_handler(data):
    print("Mila:", data)

download("site.com", my_handler)             # Output: Mila: data from site.com

# --- 3.3 Template Method (framework flow control karta hai) ---
class Framework:
    def run(self):                           # framework ka flow fixed
        self.setup()
        self.process()                       # tumhara code YAHAN bulaya jata hai
        self.teardown()

    def setup(self):    print("Framework setup")
    def teardown(self): print("Framework teardown")
    def process(self):  raise NotImplementedError

class MyApp(Framework):
    def process(self):                       # tum sirf apna hissa likhte ho
        print("My app logic")

MyApp().run()
# Output:
# Framework setup
# My app logic
# Framework teardown

# --- 3.4 Event handler registry (decorator) ---
handlers = {}

def on(event):
    def deco(func):
        handlers.setdefault(event, []).append(func)
        return func
    return deco

def emit(event, data):                       # framework event aane par handler bulata hai
    return [h(data) for h in handlers.get(event, [])]

@on("user_created")
def send_welcome(user):
    return f"Welcome {user}"

@on("user_created")
def add_to_crm(user):
    return f"CRM added {user}"

print(emit("user_created", "Amit"))          # Output: ['Welcome Amit', 'CRM added Amit']

# --- 3.5 Sorting key (function pass karna) ---
words = ["banana", "kiwi", "apple"]
print(sorted(words, key=len))                # Output: ['kiwi', 'apple', 'banana']
# sorted() key function ko "khud" bulata hai.

# Fayda: Low coupling (tumhara code framework ko nahi jaanta), cyclic dependency nahi.


# ============================================================
# 4. Principle of Least Astonishment (POLA)
# ============================================================

# "Code wahi kare jo user/developer ko expect ho. Koi surprise nahi."
# Naam se behaviour ka andaza lagna chahiye.

# --- 4.1 Naam jhoot bole (bura) ---
class Cart:
    def __init__(self):
        self.items = []

    def get_total(self):
        self.items.clear()                   # "get" ne cart khaali kar diya?!
        return 0

# Naam "get_total" hai, par side effect (clear) hai. Ye astonishing hai.

# --- 4.2 Achha ---
class Cart2:
    def __init__(self):
        self.items = []
    def total(self):                         # sirf padhta hai
        return sum(self.items)
    def clear(self):                         # naam saaf
        self.items.clear()

# --- 4.3 Python me famous surprise: mutable default ---
def add_item(item, items=[]):                # surprise!
    items.append(item)
    return items

print(add_item(1))                           # Output: [1]
print(add_item(2))                           # Output: [1, 2]   (surprise)

# --- 4.4 Function input ko chupke se badal dena ---
def double_all_bad(nums):
    for i in range(len(nums)):
        nums[i] *= 2                         # caller ki list badal di (surprise)
    return nums

def double_all(nums):
    return [n * 2 for n in nums]             # nayi list, original safe

data = [1, 2, 3]
print(double_all(data), data)                # Output: [2, 4, 6] [1, 2, 3]

# --- 4.5 Python ka built-in consistency ---
# list.sort() in-place hai aur None deta hai, sorted() nayi list deta hai.
# Naming se pata chalta hai: sort (kaam karo), sorted (sorted version do).
nums = [3, 1, 2]
print(sorted(nums), nums)                    # Output: [1, 2, 3] [3, 1, 2]
print(nums.sort(), nums)                     # Output: None [1, 2, 3]

# --- 4.6 Other POLA rules ---
#   - __eq__ likho to __hash__ bhi (warna set/dict me surprise)
#   - __repr__ debug friendly
#   - Operator overload sirf jab matlab saaf ho (Vector + Vector theek, User + User ajeeb)
#   - Function ka naam jo kare wahi (save_user save kare, validate bhi na kare)
#   - Consistent naming (get_x/set_x ya x property, dono mat mix karo)
#   - Error silently ignore mat karo


# ============================================================
# 5. Favor Immutability
# ============================================================

# "Jahan tak ho sake, objects ko badalne layak mat banao."
# Immutable = ek baar bana to badal nahi sakta. Naya chahiye to naya banao.
#
# Fayde:
#   - Bug kam (koi chupke se badal nahi sakta)
#   - Thread-safe (kai threads ek saath padhein to koi issue nahi)
#   - Dict key / set me use ho sakta hai (hashable)
#   - Samajhna aasan (state kabhi nahi badli)
#   - Caching/memoization safe

# --- 5.1 Python ke immutable types ---
# int, float, str, tuple, frozenset, bytes, bool, None

# --- 5.2 Mutable ke bugs ---
class PointMut:
    def __init__(self, x, y):
        self.x, self.y = x, y

p1 = PointMut(1, 2)
p2 = p1                                      # alias
p2.x = 100                                   # p1 bhi badal gaya
print(p1.x)                                  # Output: 100

# --- 5.3 Frozen dataclass ---
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Point:
    x: int
    y: int

p1 = Point(1, 2)
try:
    p1.x = 100
except Exception as e:
    print(type(e).__name__)                  # Output: FrozenInstanceError

p2 = replace(p1, x=100)                      # naya object, purana safe
print(p1, p2)                                # Output: Point(x=1, y=2) Point(x=100, y=2)
print({p1: "A"}[Point(1, 2)])                # Output: A   (dict key ban sakta hai)

# --- 5.4 NamedTuple / tuple ---
from typing import NamedTuple

class Coord(NamedTuple):
    lat: float
    lon: float

c = Coord(28.6, 77.2)
print(c._replace(lat=0.0))                   # Output: Coord(lat=0.0, lon=77.2)

# --- 5.5 Function me immutable return ---
def add_tag(tags, new_tag):
    return tags + (new_tag,)                 # naya tuple

t1 = ("a", "b")
t2 = add_tag(t1, "c")
print(t1, t2)                                # Output: ('a', 'b') ('a', 'b', 'c')

# --- 5.6 Immutable collection return karna ---
class Team:
    def __init__(self):
        self._members = []
    def add(self, m):
        self._members.append(m)
    def members(self):
        return tuple(self._members)          # bahar se badal nahi sakte

tm = Team()
tm.add("Ravi")
print(tm.members())                          # Output: ('Ravi',)

# --- 5.7 Thread safety ka chhota idea ---
# Mutable counter ko kai threads badlein to race condition. Immutable value share karna safe hai.
FROZEN = frozenset({1, 2, 3})
print(2 in FROZEN)                           # Output: True

# Kab mutable theek hai? Performance critical loops, bade buffers, jahan baar baar badlav ho.
# Rule: Default immutable rakho, zarurat par mutable.


# ============================================================
# 6. Fail Fast
# ============================================================

# "Problem pehchante hi turant fail karo (clear error ke saath), chupchaap aage mat badho."
# Bug jitna jaldi pakda jaye, utna aasan fix hota hai.
# Galat data ko aage chalne dene se baad me door jagah par ajeeb error aata hai,
# jiska source dhundna mushkil hota hai.

# --- 6.1 Bura: galti chhupa ke aage badhna ---
def calc_discount_bad(price, percent):
    if percent < 0 or percent > 100:
        percent = 0                          # chupchap ignore (bug chhup gaya)
    return price - price * percent / 100

print(calc_discount_bad(100, 500))           # Output: 100.0   (user ko pata hi nahi galti hui)

# --- 6.2 Achha: turant batao ---
def calc_discount(price, percent):
    if not 0 <= percent <= 100:
        raise ValueError(f"percent 0-100 hona chahiye, mila {percent}")
    return price - price * percent / 100

try:
    calc_discount(100, 500)
except ValueError as e:
    print(e)                                 # Output: percent 0-100 hona chahiye, mila 500

# --- 6.3 Constructor me validate (galat object bane hi nahi) ---
class Age:
    def __init__(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Age valid integer ho")
        self.value = value

try:
    Age(-5)
except ValueError as e:
    print(e)                                 # Output: Age valid integer ho

# --- 6.4 Silent failure ka bura example ---
def read_number_bad(text):
    try:
        return int(text)
    except Exception:
        return 0                             # galat input ko 0 maan liya, aage chalke "0" ka mystery

def read_number(text):
    try:
        return int(text)
    except ValueError as e:
        raise ValueError(f"'{text}' number nahi hai") from e

print(read_number_bad("abc"))                # Output: 0
try:
    read_number("abc")
except ValueError as e:
    print(e)                                 # Output: 'abc' number nahi hai

# --- 6.5 assert aur guard clauses ---
def process(items):
    assert items, "items khaali nahi hone chahiye"     # developer ke liye (debug)
    return items[0]

try:
    process([])
except AssertionError as e:
    print(e)                                 # Output: items khaali nahi hone chahiye

# Dhyan: assert user input validate karne ke liye nahi (python -O se hat jata hai). User input ke liye raise use karo.

# --- 6.6 Config / startup check ---
def start_app(config):
    for key in ("db_url", "secret"):
        if key not in config:
            raise RuntimeError(f"Config me '{key}' nahi hai")      # app start hote hi fail
    return "App started"

try:
    start_app({"db_url": "x"})
except RuntimeError as e:
    print(e)                                 # Output: Config me 'secret' nahi hai
# Kaam ke beech me 2 ghante baad crash hone se achha, start me hi band ho jana.

# Fail fast ke saath: clear error message, sahi exception type, kuch swallow nahi karna.
# (Python me "Errors should never pass silently" - Zen of Python.)


# ============================================================
# 7. Command-Query Separation (CQS)
# ============================================================

# "Har method ya to COMMAND ho (kuch badalta hai, kuch return nahi karta)
#  ya QUERY ho (kuch return karta hai, kuch badalta nahi). Dono nahi."  - Bertrand Meyer
#
#   Command: state badalta hai, None return karta hai.     -> "karo"
#   Query  : value deta hai, state nahi badalta.           -> "batao"
# Sawal poochhne se jawab nahi badalna chahiye.

# --- 7.1 Bura: query jo state badalti hai ---
class CounterBad:
    def __init__(self):
        self.count = 0

    def next(self):
        self.count += 1                      # state badli
        return self.count                    # aur value bhi de di

c = CounterBad()
print(c.next(), c.next())                    # Output: 1 2   (har baar poochhne par alag jawab)

# --- 7.2 Achha: CQS ---
class Counter:
    def __init__(self):
        self._count = 0

    def increment(self):                     # COMMAND
        self._count += 1

    @property
    def value(self):                         # QUERY (kitni baar bhi poochho, wahi)
        return self._count

c = Counter()
c.increment()
c.increment()
print(c.value, c.value)                      # Output: 2 2

# --- 7.3 Python me CQS ke example ---
nums = [3, 1, 2]
nums.sort()               # command (None return)
print(nums)               # Output: [1, 2, 3]
print(sorted(nums))       # query (nayi list, original safe)  Output: [1, 2, 3]

# --- 7.4 CQS ka exception: pop() ---
stack = [1, 2, 3]
print(stack.pop())                           # Output: 3   (command + query dono, par ye atomic zaruri hai)
# Kuch operations (stack.pop, queue.get, atomic increment, database insert-returning-id)
# me dono ek saath hona practical hai (race condition se bachne ke liye).
# CQS ek guideline hai, strict law nahi.

# --- 7.5 CQS ka bada roop: CQRS ---
# Architecture level pe alag alag models: write (command) model aur read (query) model.
# Bade systems me use hota hai.

class UserWriteService:                      # commands
    def __init__(self, store):
        self.store = store
    def register(self, uid, name):
        self.store[uid] = name

class UserReadService:                       # queries
    def __init__(self, store):
        self.store = store
    def name_of(self, uid):
        return self.store.get(uid)

store = {}
UserWriteService(store).register(1, "Amit")
print(UserReadService(store).name_of(1))     # Output: Amit


# ============================================================
# 8. Rule of Three
# ============================================================

# "Pehli baar likho. Doosri baar copy chalega (par khatka rakho).
#  Teesri baar copy karne ki zarurat pade to REFACTOR karo."
#
# Kyun? Pehli baar me pattern samajh nahi aata. Do baar me kuch kuch. Teen baar me
# pata chalta hai ki sach me kya common hai aur kya alag. Jaldi abstraction = galat abstraction.

# --- 8.1 Pehli baar: seedha likho ---
def report_sales(rows):
    return f"Sales total: {sum(rows)}"

# --- 8.2 Doosri baar: copy kar liya (theek) ---
def report_expenses(rows):
    return f"Expenses total: {sum(rows)}"

# --- 8.3 Teesri baar: ab refactor (pattern clear hai) ---
def report(title, rows):
    return f"{title} total: {sum(rows)}"

print(report("Sales", [100, 200]))           # Output: Sales total: 300
print(report("Expenses", [50, 25]))          # Output: Expenses total: 75
print(report("Profit", [250]))               # Output: Profit total: 250

# Fayda: tab tak tumhe pata chal gaya ki kaunsa hissa fixed hai (sum + format), kaunsa varying (title).
# DRY ke saath balance: Rule of Three DRY ko jaldbaazi se bachata hai.
# Dhyan: "teen" ek guideline hai. Agar logic bahut critical ho (security, paisa) to 2nd time bhi refactor ok.


# ============================================================
# 9. Premature Optimization is the root of all evil
# ============================================================

# "Premature optimization is the root of all evil." - Donald Knuth
# Matlab: Pehle code SAHI aur SAAF likho. Optimize tab karo jab MEASURE karke pata chale ki
# kaunsi jagah slow hai (profile). Andaza se optimize mat karo.
#
# Kyun galat?
#   - Code complex ho jata hai, bug badhte hain
#   - Aksar galat jagah optimize karte hain (90% time 10% code me jata hai)
#   - Readability kharab, maintain karna mushkil
# Knuth ka poora quote: "about 97% of the time, premature optimization is evil, but don't pass up
# the 3% critical opportunities."  Yaani zarurat hone par optimize karna galat nahi hai.

# --- 9.1 Pehle simple, saaf ---
def sum_squares(n):
    return sum(i * i for i in range(n))

print(sum_squares(5))                        # Output: 30

# --- 9.2 Measure karo (timeit) ---
import timeit

t_listcomp = timeit.timeit("[i*i for i in range(1000)]", number=200)
t_loop = timeit.timeit(
    "r=[]\nfor i in range(1000):\n    r.append(i*i)", number=200
)
print(t_listcomp < t_loop * 2)               # Output: True   (andaza nahi, naapa)
# Timeit ke result machine pe depend karte hain, isliye yahan sirf comparison dikhaya.

# --- 9.3 Profile tool ---
# python -m cProfile -s cumtime myscript.py
# import cProfile; cProfile.run("main()")
# Tools: cProfile, timeit, line_profiler, py-spy, memory_profiler.

import cProfile
import pstats
import io

def slow_function():
    return sum(i * i for i in range(10000))

pr = cProfile.Profile()
pr.enable()
slow_function()
pr.disable()
stream = io.StringIO()
pstats.Stats(pr, stream=stream).sort_stats("cumtime").print_stats(1)
print("Profile report ban gayi")             # Output: Profile report ban gayi

# --- 9.4 Premature optimization ke examples ---
# Bura: bit tricks se "fast" banane ki koshish jo samajh na aaye
def is_even_clever(n):
    return not (n & 1)

def is_even(n):
    return n % 2 == 0                        # saaf, aur Python me farak na ke barabar

print(is_even(4), is_even_clever(4))         # Output: True True

# Pehle algorithm badlo (O(n^2) -> O(n)), phir micro-optimization.
def has_duplicate_slow(items):               # O(n^2)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j]:
                return True
    return False

def has_duplicate(items):                    # O(n), asli improvement
    return len(items) != len(set(items))

print(has_duplicate([1, 2, 3, 1]))           # Output: True

# Order: 1) Correct  2) Clear  3) Measure  4) Optimize bottleneck  5) Measure dobara


# ============================================================
# 10. Boy Scout Rule
# ============================================================

# "Jahan se guzro, jagah ko jitna mila usse thoda saaf chhodo."
# (Boy scouts campground ko aisa chhodte hain jaisa mila tha ya usse behtar.)
# Code me: Jab bhi kisi file/function ko chhuo, usme chhoti si safai kar do
# (naam sudharo, faltu code hatao, comment saaf karo, chhota function nikalo).
# Bade refactor ek saath nahi, chhoti chhoti safai har baar -> code dheere dheere behtar hota hai.

# --- 10.1 Pehle (jab mila) ---
def f(x, y, z):                              # naam bekaar
    # calculate
    a = x * y
    if z == True:                            # == True
        a = a + a * 0.1
    return a

# --- 10.2 Baad me (thodi safai ke saath) ---
def calculate_price(unit_price, quantity, is_member):
    total = unit_price * quantity
    if is_member:
        total += total * 0.1
    return total

print(calculate_price(100, 2, True))         # Output: 220.0

# Boy Scout kya karta hai:
#   - Naam saaf: f -> calculate_price, x/y/z -> unit_price/quantity/is_member
#   - "== True" hataya
#   - Faltu comment hataya (naam khud bata raha hai)
#   - Tests chalaye (kuch toota to nahi)
#
# Limits:
#   - Safai chhoti rakho, pura bada refactor alag commit/PR me
#   - Pehle tests hone chahiye, warna safai me bug aa sakta hai
#   - Dusron ke code me bina baat chheda-chhadi se bacho (team agreement)
#
# Related: "Technical debt" - kharab code jo baad me mehnga padta hai. Boy Scout Rule debt ko dheere dheere ghatata hai.


# ============================================================
# Quick Comparison
# ============================================================

# Law of Demeter       -> sirf dost se baat (a.b.c.d nahi)
# Tell Don't Ask       -> object ko batao, data maang ke decide mat karo
# Hollywood            -> hum tumhe call karenge (callbacks, framework)
# POLA                 -> surprise nahi
# Immutability         -> badalna band, naya banao
# Fail Fast            -> galti par turant rok do
# CQS                  -> command (badle) ya query (batao), dono nahi
# Rule of Three        -> teesri baar refactor
# Premature Optimization -> measure karo, phir optimize
# Boy Scout            -> jagah thodi saaf chhodo


# ============================================================
# Quick Revision
# ============================================================

# LoD        -> ek dot rule, delegation, train wreck se bacho
# Tell/Ask   -> behaviour data ke saath (account.withdraw(), balance check bahar nahi)
# Hollywood  -> callbacks, template method, event handlers (IoC)
# POLA       -> naam jaisa kaam, mutable default / input mutate ka surprise nahi
# Immutable  -> frozen dataclass, tuple, NamedTuple, tuple return
# Fail fast  -> validate early, raise clear error, silent except mat likho
# CQS        -> increment() aur value alag
# Rule of 3  -> 1st likho, 2nd copy, 3rd refactor
# Premature  -> profile (cProfile/timeit), bottleneck hi optimize
# Boy Scout  -> chhoti safai har baar


# ============================================================
# Easy Memory Trick
# ============================================================

# LoD        -> "AJNABI SE BAAT NAHI"
# Tell/Ask   -> "HUKM DO, SAWAL MAT KARO"
# Hollywood  -> "HUM CALL KARENGE"
# POLA       -> "SURPRISE NAHI"
# Immutable  -> "BADLO MAT, NAYA BANAO"
# Fail Fast  -> "JALDI GIRO, JALDI SUDHARO"
# CQS        -> "KARO YA BATAO, DONO NAHI"
# Rule of 3  -> "TEESRI BAAR, TAB SAFAI"
# Premature  -> "NAAPO, PHIR SUDHARO"
# Boy Scout  -> "JAGAH SAAF CHHODO"
