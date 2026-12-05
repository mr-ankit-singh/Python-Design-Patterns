# Creational Pattern: Builder

# Intent (maqsad):
#   Separate the CONSTRUCTION of a complex object from its REPRESENTATION, so the same
#   construction process can create different representations.
#   Matlab: Bade/complex object ko EK SAATH constructor me banane ke bajaye STEP BY STEP banao.
#   Aur banane ka process (steps ka order) object ki representation se alag rakho.
#
# Real life: Subway sandwich. Pehle bread chuno, phir sauce, phir veggies, phir cheese.
# Har step optional ya customizable hai. Aakhir me "sandwich ready" (build). Wahi steps se
# veg sandwich bhi ban sakta hai, non-veg bhi. Aur Director (counter wala) jaanta hai
# "combo" ke steps ka order kya hai.
#
# Abstract Factory = poori FAMILY turant deta hai.
# Builder = EK complex object STEP BY STEP banata hai, aakhir me build() se result deta hai.

'''
  1. Intent aur Problem (telescoping constructor ka dard)
  2. Structure (Product, Builder, ConcreteBuilder, Director, Client)
  3. Classic Builder + Director
     3.1 Computer example (Gaming / Office)
     3.2 Same steps, alag representation (HTML / Text report)
  4. Fluent Builder (method chaining, return self)
     4.1 HTTP Request builder
     4.2 build() me validation
     4.3 Director ke saath fluent builder
  5. Python alternatives (keyword args, default args, dataclass, __init__)
     5.1 Default + keyword-only arguments
     5.2 dataclass + __post_init__ validation
     5.3 dataclasses.replace (immutable "builder")
     5.4 Kab Builder, kab alternatives
  6. Telescoping constructor problem (poori detail)
  7. Real-world examples
     7.1 SQL Query Builder (SQLAlchemy jaisa, sqlite pe asli chalega)
     7.2 Method chaining (pandas jaisa pipeline)
     7.3 Test data builder
     7.4 Aur jagah
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: telescoping constructor ---
# Pizza banana hai: size zaruri, baaki sab optional (cheese, pepperoni, mushroom, olives, sauce).

class PizzaBad:
    def __init__(self, size, cheese=False, pepperoni=False, mushroom=False, olives=False, sauce="tomato"):
        self.size = size
        self.cheese = cheese
        self.pepperoni = pepperoni
        self.mushroom = mushroom
        self.olives = olives
        self.sauce = sauce

    def __repr__(self):
        return (f"Pizza(size={self.size}, cheese={self.cheese}, pepperoni={self.pepperoni}, "
                f"mushroom={self.mushroom}, olives={self.olives}, sauce={self.sauce})")

# Client code: ye kya hai? True kis ke liye hai? Padhna mushkil.
p = PizzaBad(12, True, False, True, False, "bbq")
print(p)    # Output: Pizza(size=12, cheese=True, pepperoni=False, mushroom=True, olives=False, sauce=bbq)

# Sirf olives chahiye to bhi beech ke saare arguments dene padte hain:
p2 = PizzaBad(12, False, False, False, True)
print(p2.olives)        # Output: True

# Argument ka order galat ho gaya to chupchap galat pizza (koi error nahi):
p3 = PizzaBad(12, False, True, False, False)    # socha tha mushroom, mila pepperoni
print(p3.pepperoni, p3.mushroom)   # Output: True False

# NUKSAN:
# 1. Padhna mushkil: PizzaBad(12, True, False, True, False, "bbq")  (kaun sa True kya hai?)
# 2. Positional arguments ka order galat hone ka darr (bool bool bool... type check bhi nahi pakadta)
# 3. Parameters badhe to constructor lamba hota jata hai ("telescoping constructor")
# 4. Validation ("pepperoni aur veg saath nahi") constructor me thoos do to wo bhari ho jata hai
# 5. Object adhura bhi ban sakta hai (half-initialized), koi "ab ready hai" ka signal nahi
#
# Chahiye: step by step banao (naam ke saath), aakhir me build() se VALIDATED, READY object lo.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Product         : jo complex object banana hai (Computer, HttpRequest, Pizza)
#   Builder         : steps ka interface (add_cpu(), add_ram(), ...)
#   ConcreteBuilder : steps ka asli implementation, product ko jodta jata hai, get_result() deta hai
#   Director        : (OPTIONAL) steps ka ORDER/recipe jaanta hai ("gaming PC = ye steps is order me")
#   Client          : builder chunta hai, director ya khud steps chalata hai, result leta hai
#
# Flow:
#   Client -> Director.construct(builder) -> builder.step1(), step2(), step3() -> builder.get_result()
#
# Director optional kyun? Python me fluent builder me client khud chain kar leta hai.
# Director tab kaam ka jab same recipe BAAR BAAR use hoti ho (presets).
#
# Abstract Factory se farak:
#   Abstract Factory: ek call me ek product (family ka). Builder: kai calls, ek complex product.


# ============================================================
# 3. Classic Builder + Director
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Computer example (Gaming / Office)
# ------------------------------------------------------------

# --- Product ---
class Computer:
    def __init__(self):
        self.cpu = self.ram = self.storage = self.gpu = None

    def __repr__(self):
        return f"Computer({self.cpu}, {self.ram}, {self.storage}, {self.gpu})"

# --- Builder interface ---
class ComputerBuilder(ABC):
    def __init__(self):
        self.reset()

    def reset(self):
        self._pc = Computer()

    @abstractmethod
    def add_cpu(self): ...

    @abstractmethod
    def add_ram(self): ...

    @abstractmethod
    def add_storage(self): ...

    @abstractmethod
    def add_gpu(self): ...

    def get_result(self) -> Computer:
        pc, self._pc = self._pc, Computer()     # product dekar builder ko reset (dobara use ke liye)
        return pc

# --- Concrete Builders ---
class GamingBuilder(ComputerBuilder):
    def add_cpu(self): self._pc.cpu = "i9"
    def add_ram(self): self._pc.ram = "32GB"
    def add_storage(self): self._pc.storage = "2TB NVMe"
    def add_gpu(self): self._pc.gpu = "RTX 4080"

class OfficeBuilder(ComputerBuilder):
    def add_cpu(self): self._pc.cpu = "i3"
    def add_ram(self): self._pc.ram = "8GB"
    def add_storage(self): self._pc.storage = "256GB SSD"
    def add_gpu(self): pass                      # integrated graphics, step skip

# --- Director: recipes (steps ka order) ---
class Director:
    def __init__(self, builder: ComputerBuilder):
        self.builder = builder

    def construct_full(self):
        self.builder.add_cpu()
        self.builder.add_ram()
        self.builder.add_storage()
        self.builder.add_gpu()
        return self.builder.get_result()

    def construct_minimal(self):                 # sirf cpu + ram
        self.builder.add_cpu()
        self.builder.add_ram()
        return self.builder.get_result()

gaming = Director(GamingBuilder())
office = Director(OfficeBuilder())

print(gaming.construct_full())      # Output: Computer(i9, 32GB, 2TB NVMe, RTX 4080)
print(office.construct_full())      # Output: Computer(i3, 8GB, 256GB SSD, None)
print(gaming.construct_minimal())   # Output: Computer(i9, 32GB, None, None)

# Dekho: ek hi Director, builder badla to alag product. Aur Director ke recipes (full / minimal)
# alag. Builder ke steps ka order Director ne decide kiya, concrete class ne nahi.

# Client chahe to Director ke bina khud steps chala sakta hai (custom order):
b = GamingBuilder()
b.add_ram()
b.add_cpu()
print(b.get_result())               # Output: Computer(i9, 32GB, None, None)

# Abstract class se builder nahi banta:
try:
    ComputerBuilder()
except TypeError:
    print("Abstract builder ka seedha object nahi")   # Output: Abstract builder ka seedha object nahi

# ------------------------------------------------------------
# 3.2 Same steps, ALAG representation (HTML / Text report)
# ------------------------------------------------------------
# Builder pattern ka asli power: same construction process, alag-alag type ke product.
# (Computer example me dono product same type the; yahan product type hi alag hai.)

class ReportBuilder(ABC):
    @abstractmethod
    def add_title(self, text): ...
    @abstractmethod
    def add_paragraph(self, text): ...
    @abstractmethod
    def add_bullet(self, text): ...
    @abstractmethod
    def get_result(self): ...

class TextReportBuilder(ReportBuilder):
    def __init__(self):
        self.lines = []
    def add_title(self, text):
        self.lines.append(text.upper())
        self.lines.append("=" * len(text))
    def add_paragraph(self, text):
        self.lines.append(text)
    def add_bullet(self, text):
        self.lines.append(f"  - {text}")
    def get_result(self):
        return "\n".join(self.lines)

class HTMLReportBuilder(ReportBuilder):
    def __init__(self):
        self.parts = []
    def add_title(self, text):
        self.parts.append(f"<h1>{text}</h1>")
    def add_paragraph(self, text):
        self.parts.append(f"<p>{text}</p>")
    def add_bullet(self, text):
        self.parts.append(f"<li>{text}</li>")
    def get_result(self):
        return "\n".join(self.parts)

class ReportDirector:
    def __init__(self, builder: ReportBuilder):
        self.builder = builder

    def monthly_report(self):
        self.builder.add_title("Monthly Report")
        self.builder.add_paragraph("Sales are up.")
        self.builder.add_bullet("Revenue: 10L")
        self.builder.add_bullet("Customers: 250")
        return self.builder.get_result()

print(ReportDirector(TextReportBuilder()).monthly_report())
# Output:
# MONTHLY REPORT
# ==============
# Sales are up.
#   - Revenue: 10L
#   - Customers: 250

print(ReportDirector(HTMLReportBuilder()).monthly_report())
# Output:
# <h1>Monthly Report</h1>
# <p>Sales are up.</p>
# <li>Revenue: 10L</li>
# <li>Customers: 250</li>

# Director ka code ek line nahi badla. Builder badla -> str (text) ya HTML str. Naya format (Markdown)
# = sirf nayi MarkdownReportBuilder class. Director + client safe (OCP).


# ============================================================
# 4. Fluent Builder (method chaining, return self)
# ============================================================

# Python me sabse popular style: har step method `return self` karta hai, to client chain kar sakta hai:
#     RequestBuilder().method("POST").url(...).header(...).build()
# Padhne me English jaisa, order flexible, aur Director ki zarurat aksar nahi padti.

from dataclasses import dataclass, field

# ------------------------------------------------------------
# 4.1 HTTP Request builder
# ------------------------------------------------------------

@dataclass(frozen=True)
class HttpRequest:                                  # Product (immutable)
    method: str
    url: str
    headers: dict = field(default_factory=dict)
    params: dict = field(default_factory=dict)
    body: dict | None = None
    timeout: int = 30

    def describe(self):
        parts = [f"{self.method} {self.url}"]
        if self.params:
            parts.append(f"params={self.params}")
        if self.headers:
            parts.append(f"headers={self.headers}")
        if self.body is not None:
            parts.append(f"body={self.body}")
        parts.append(f"timeout={self.timeout}s")
        return " | ".join(parts)

class RequestBuilder:
    def __init__(self):
        self._method = "GET"
        self._url = None
        self._headers = {}
        self._params = {}
        self._body = None
        self._timeout = 30

    def method(self, m):
        self._method = m.upper()
        return self                                 # <-- chaining ka raaz

    def url(self, u):
        self._url = u
        return self

    def header(self, key, value):
        self._headers[key] = value
        return self

    def param(self, key, value):
        self._params[key] = value
        return self

    def json_body(self, data: dict):
        self._body = data
        self._headers["Content-Type"] = "application/json"
        return self

    def timeout(self, seconds):
        self._timeout = seconds
        return self

    def build(self) -> HttpRequest:
        # ------------------------------------------------------------
        # 4.2 build() me validation: adhura/galat object kabhi bahar nahi aata
        # ------------------------------------------------------------
        if not self._url:
            raise ValueError("url is required")
        if self._method == "GET" and self._body is not None:
            raise ValueError("GET request me body nahi ho sakti")
        if self._timeout <= 0:
            raise ValueError("timeout positive hona chahiye")
        return HttpRequest(self._method, self._url, dict(self._headers),
                           dict(self._params), self._body, self._timeout)

req = (RequestBuilder()
       .method("post")
       .url("https://api.example.com/users")
       .header("Authorization", "Bearer abc123")
       .json_body({"name": "Amit"})
       .timeout(10)
       .build())
print(req.describe())
# Output: POST https://api.example.com/users | headers={'Authorization': 'Bearer abc123', 'Content-Type': 'application/json'} | body={'name': 'Amit'} | timeout=10s

simple = RequestBuilder().url("https://example.com").param("q", "python").build()
print(simple.describe())            # Output: GET https://example.com | params={'q': 'python'} | timeout=30s

# Padhne me saaf: har cheez ka naam hai. Order flexible (timeout pehle, header baad me, sab chalega).

# Validation: galat object build hi nahi hota
try:
    RequestBuilder().method("GET").build()
except ValueError as e:
    print(e)                        # Output: url is required

try:
    RequestBuilder().url("https://x.com").method("GET").json_body({"a": 1}).build()
except ValueError as e:
    print(e)                        # Output: GET request me body nahi ho sakti

# Product frozen hai: build ke baad badal nahi sakta
try:
    req.timeout = 99
except Exception as e:
    print(type(e).__name__)         # Output: FrozenInstanceError

# build() ne headers ki COPY di (dict(self._headers)): builder baad me badle to bana hua product nahi badlta
b = RequestBuilder().url("https://x.com").header("A", "1")
r1 = b.build()
b.header("B", "2")
r2 = b.build()
print(r1.headers, r2.headers)       # Output: {'A': '1'} {'A': '1', 'B': '2'}

# ------------------------------------------------------------
# 4.3 Director ke saath fluent builder (presets)
# ------------------------------------------------------------
# Jab same recipe baar baar chahiye to Director (ya simple function) preset deta hai.

class RequestPresets:
    @staticmethod
    def json_post(builder: RequestBuilder, url, data):
        return builder.method("POST").url(url).json_body(data).timeout(15)

    @staticmethod
    def authed_get(builder: RequestBuilder, url, token):
        return builder.method("GET").url(url).header("Authorization", f"Bearer {token}")

r = RequestPresets.authed_get(RequestBuilder(), "https://api.example.com/me", "tok").build()
print(r.describe())
# Output: GET https://api.example.com/me | headers={'Authorization': 'Bearer tok'} | timeout=30s

# Preset ne builder wapas diya (chain jari). Client upar se aur step jod sakta hai:
r = RequestPresets.authed_get(RequestBuilder(), "https://api.example.com/me", "tok").param("fields", "name").build()
print(r.params)                     # Output: {'fields': 'name'}


# ============================================================
# 5. Python alternatives (keyword args, default args, dataclass, __init__)
# ============================================================

# Java me Builder zaroori hai kyunki named/default arguments nahi hote. Python me hote hain!
# Isliye kai baar Builder ki zarurat hi nahi.

# ------------------------------------------------------------
# 5.1 Default + keyword-only arguments
# ------------------------------------------------------------
class Pizza:
    def __init__(self, size, *, cheese=False, pepperoni=False, mushroom=False, olives=False, sauce="tomato"):
        # `*` ke baad ke arguments SIRF naam se de sakte ho (positional nahi)
        self.size = size
        self.cheese = cheese
        self.pepperoni = pepperoni
        self.mushroom = mushroom
        self.olives = olives
        self.sauce = sauce

    def __repr__(self):
        toppings = [n for n in ("cheese", "pepperoni", "mushroom", "olives") if getattr(self, n)]
        return f"Pizza({self.size}in, {self.sauce}, toppings={toppings})"

print(Pizza(12, olives=True))                           # Output: Pizza(12in, tomato, toppings=['olives'])
print(Pizza(12, cheese=True, mushroom=True, sauce="bbq"))   # Output: Pizza(12in, bbq, toppings=['cheese', 'mushroom'])

# Telescoping constructor ka dard khatam: naam se likho, sirf jo chahiye wahi do.
try:
    Pizza(12, True, False)                              # positional galti
except TypeError:
    print("keyword-only: positional se bool bool nahi de sakte")
    # Output: keyword-only: positional se bool bool nahi de sakte

# ------------------------------------------------------------
# 5.2 dataclass + __post_init__ validation
# ------------------------------------------------------------
@dataclass
class ServerConfig:
    host: str
    port: int = 8080
    debug: bool = False
    workers: int = 4
    tags: list = field(default_factory=list)

    def __post_init__(self):                            # build() wali validation yahin
        if not (1 <= self.port <= 65535):
            raise ValueError(f"invalid port {self.port}")
        if self.workers < 1:
            raise ValueError("workers >= 1 hona chahiye")

print(ServerConfig("localhost"))
# Output: ServerConfig(host='localhost', port=8080, debug=False, workers=4, tags=[])
print(ServerConfig("prod.example.com", port=443, workers=16))
# Output: ServerConfig(host='prod.example.com', port=443, debug=False, workers=16, tags=[])

try:
    ServerConfig("x", port=99999)
except ValueError as e:
    print(e)                                            # Output: invalid port 99999

# ------------------------------------------------------------
# 5.3 dataclasses.replace: immutable object ka "builder"
# ------------------------------------------------------------
from dataclasses import replace

@dataclass(frozen=True)
class Settings:
    theme: str = "light"
    font_size: int = 12
    notifications: bool = True

base = Settings()
dark_big = replace(base, theme="dark", font_size=16)    # naya object, base nahi badla
print(base)                                             # Output: Settings(theme='light', font_size=12, notifications=True)
print(dark_big)                                         # Output: Settings(theme='dark', font_size=16, notifications=True)
# "Thoda badal ke naya banao" = Builder jaisa feel, bina builder class ke. (Prototype se milta, file 29)

# ------------------------------------------------------------
# 5.4 Kab Builder, kab alternatives?
# ------------------------------------------------------------
#   Keyword/default args / dataclass kaafi hai jab:
#     - Sab fields ek hi baar me pata hain, steps ke beech koi logic nahi
#     - Object simple hai (flat data)
#   Builder tab jab:
#     - Object STEP BY STEP banta hai aur beech me logic/state hai (query: where() baar baar judta hai)
#     - Steps ka ORDER ya recipe (Director) matter karta hai
#     - Same process se ALAG type ke products (HTML / Text) chahiye
#     - build() me complex validation / cross-field checks chahiye
#     - Nested/list cheezein jodte jana hai (add_item, add_item, ...)


# ============================================================
# 6. Telescoping constructor problem (poori detail)
# ============================================================

# "Telescoping constructor" = ek ke andar ek lambe constructors (Java me overloads):
#   Pizza(size)
#   Pizza(size, cheese)
#   Pizza(size, cheese, pepperoni)
#   Pizza(size, cheese, pepperoni, mushroom) ...
# Python me overloading nahi, to ek lamba __init__ with defaults banta hai (section 1).
#
# Teen tareeke se solve:
#   1. keyword-only args       (5.1)  -> simple cases
#   2. dataclass + validation  (5.2)  -> data objects
#   3. Builder                 (4.x)  -> complex, step by step, validated

# Side by side: SAME pizza teeno tareeke se
bad = PizzaBad(12, True, False, True, False, "bbq")                     # kaun sa True kya?
kw = Pizza(12, cheese=True, mushroom=True, sauce="bbq")                 # naam se, saaf

class PizzaBuilder:
    def __init__(self, size):
        self._size = size
        self._toppings = set()
        self._sauce = "tomato"

    def cheese(self):
        self._toppings.add("cheese"); return self
    def pepperoni(self):
        self._toppings.add("pepperoni"); return self
    def mushroom(self):
        self._toppings.add("mushroom"); return self
    def sauce(self, s):
        self._sauce = s; return self

    def build(self):
        if "pepperoni" in self._toppings and self._sauce == "pesto":
            raise ValueError("pepperoni + pesto nahi chalta")      # cross-field rule
        return Pizza(self._size, sauce=self._sauce, **{t: True for t in self._toppings})

built = PizzaBuilder(12).cheese().mushroom().sauce("bbq").build()
print(kw)                           # Output: Pizza(12in, bbq, toppings=['cheese', 'mushroom'])
print(built)                        # Output: Pizza(12in, bbq, toppings=['cheese', 'mushroom'])

try:
    PizzaBuilder(12).pepperoni().sauce("pesto").build()
except ValueError as e:
    print(e)                        # Output: pepperoni + pesto nahi chalta

# Yaad rakho: simple me kwargs/dataclass, complex rules ya steps me Builder.


# ============================================================
# 7. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 7.1 SQL Query Builder (SQLAlchemy jaisa, sqlite pe ASLI chalega)
# ------------------------------------------------------------
# Query step by step banti hai: select, from, where (kai baar), order, limit. Parameters (?)
# alag rakhte hain (SQL injection se bachne ke liye). build() SQL + params dono deta hai.

import sqlite3

class QueryBuilder:
    def __init__(self, table):
        self._table = table
        self._columns = ["*"]
        self._wheres = []
        self._params = []
        self._order = None
        self._limit = None

    def select(self, *columns):
        self._columns = list(columns)
        return self

    def where(self, condition, *params):            # condition me ? placeholder
        self._wheres.append(condition)
        self._params.extend(params)
        return self

    def order_by(self, column, desc=False):
        self._order = f"{column} {'DESC' if desc else 'ASC'}"
        return self

    def limit(self, n):
        self._limit = int(n)
        return self

    def build(self):
        sql = f"SELECT {', '.join(self._columns)} FROM {self._table}"
        if self._wheres:
            sql += " WHERE " + " AND ".join(self._wheres)
        if self._order:
            sql += f" ORDER BY {self._order}"
        if self._limit is not None:
            sql += f" LIMIT {self._limit}"
        return sql, tuple(self._params)

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (name TEXT, age INTEGER, city TEXT)")
conn.executemany("INSERT INTO users VALUES (?, ?, ?)", [
    ("Amit", 25, "Delhi"), ("Riya", 22, "Mumbai"), ("Karan", 31, "Delhi"), ("Sana", 28, "Pune"),
])

sql, params = (QueryBuilder("users")
               .select("name", "age")
               .where("age > ?", 23)
               .where("city = ?", "Delhi")
               .order_by("age", desc=True)
               .limit(5)
               .build())
print(sql)      # Output: SELECT name, age FROM users WHERE age > ? AND city = ? ORDER BY age DESC LIMIT 5
print(params)   # Output: (23, 'Delhi')
print(conn.execute(sql, params).fetchall())     # Output: [('Karan', 31), ('Amit', 25)]

# Conditions optional hain, jitni chaho lagao (user ne filter diya to hi where judega):
def search_users(min_age=None, city=None):
    q = QueryBuilder("users").select("name")
    if min_age is not None:
        q.where("age >= ?", min_age)
    if city:
        q.where("city = ?", city)
    return q.build()

print(search_users())                           # Output: ('SELECT name FROM users', ())
print(search_users(min_age=25, city="Pune"))    # Output: ('SELECT name FROM users WHERE age >= ? AND city = ?', (25, 'Pune'))

# Ye wahi idea hai jo SQLAlchemy me hai:
#     select(User).where(User.age > 23).order_by(User.age.desc()).limit(5)
# Django ORM: User.objects.filter(age__gt=23).order_by("-age")[:5]  (QuerySet chaining)

# ------------------------------------------------------------
# 7.2 Method chaining (pandas jaisa pipeline)
# ------------------------------------------------------------
# pandas ka df.query(...).assign(...).sort_values(...).head(...) bhi chaining style hai
# (har step naya DataFrame deta hai, fluent interface). Mini version, bina pandas ke:

class Pipeline:
    def __init__(self, data):
        self._data = list(data)

    def filter(self, fn):
        return Pipeline(x for x in self._data if fn(x))     # naya Pipeline (immutable style)

    def map(self, fn):
        return Pipeline(fn(x) for x in self._data)

    def sort(self, key=None, reverse=False):
        return Pipeline(sorted(self._data, key=key, reverse=reverse))

    def head(self, n):
        return Pipeline(self._data[:n])

    def to_list(self):
        return self._data

result = (Pipeline(range(1, 11))
          .filter(lambda x: x % 2 == 0)
          .map(lambda x: x * x)
          .sort(reverse=True)
          .head(3)
          .to_list())
print(result)       # Output: [100, 64, 36]

# Farak: query builder me chaining ke baad build() se final result; pandas/Pipeline me har step
# ek valid object deta hai. Dono "fluent interface" hain, par pandas strict "Builder" nahi hai.
# Real pandas:
#   df.query("age > 23").assign(age2=lambda d: d.age * 2).sort_values("age").head(3)

# ------------------------------------------------------------
# 7.3 Test data builder
# ------------------------------------------------------------
# Tests me bahut baar User chahiye hota hai. Har test me saari fields likhna bekar.
# Builder: sensible defaults, test me sirf wahi badlo jo us test ke liye important hai.

@dataclass
class User:
    name: str
    email: str
    age: int
    is_admin: bool
    country: str

class UserBuilder:
    def __init__(self):
        self._name = "Test User"                  # defaults
        self._email = "test@example.com"
        self._age = 30
        self._admin = False
        self._country = "IN"

    def named(self, name):
        self._name = name
        self._email = f"{name.lower()}@example.com"
        return self

    def aged(self, age):
        self._age = age
        return self

    def as_admin(self):
        self._admin = True
        return self

    def from_country(self, c):
        self._country = c
        return self

    def build(self):
        return User(self._name, self._email, self._age, self._admin, self._country)

default_user = UserBuilder().build()
admin = UserBuilder().named("Riya").as_admin().build()
minor = UserBuilder().aged(15).from_country("US").build()
print(default_user)
# Output: User(name='Test User', email='test@example.com', age=30, is_admin=False, country='IN')
print(admin)
# Output: User(name='Riya', email='riya@example.com', age=30, is_admin=True, country='IN')
print(minor.age, minor.country)     # Output: 15 US

# Test padhne me saaf: "minor user from US". Libraries: factory_boy (Python), Faker.

# ------------------------------------------------------------
# 7.4 Aur jagah jahan Builder dikhta hai
# ------------------------------------------------------------
#   - Query builders: SQLAlchemy select(), Django QuerySet, Peewee, jOOQ
#   - HTTP: requests.Request(...).prepare(), httpx.Request, aiohttp ClientSession config
#   - argparse: parser.add_argument(...) baar baar (ek tarah ka step by step builder)
#   - logging config: dictConfig / handler + formatter jodna
#   - Document builders: reportlab, python-docx (add_heading, add_paragraph, ...)
#   - Java: StringBuilder, Lombok @Builder, Retrofit.Builder, OkHttpClient.Builder
#   - Test data: factory_boy, Faker, object mothers
#   - UI: layout builders, Flutter widget trees (config objects)
#   - Pandas / Spark: fluent method chaining (df.select().where().groupBy())


# ============================================================
# 8. UML diagram
# ============================================================

#      +-------------+            +-----------------------+
#      |  Director   |----------->|  <<interface>>        |
#      +-------------+  builder   |  Builder              |
#      | construct() |            +-----------------------+
#      +-------------+            | + reset()             |
#                                 | + buildPartA()        |
#                                 | + buildPartB()        |
#                                 | + getResult()         |
#                                 +-----------------------+
#                                          ^
#                              +-----------+------------+
#                              |                        |
#                     +------------------+    +------------------+
#                     | ConcreteBuilder1 |    | ConcreteBuilder2 |
#                     +------------------+    +------------------+
#                     | + buildPartA()   |    | + buildPartA()   |
#                     | + buildPartB()   |    | + buildPartB()   |
#                     | + getResult()    |    | + getResult()    |
#                     +------------------+    +------------------+
#                              |                        |
#                              v creates                v creates
#                          +----------+            +----------+
#                          | Product1 |            | Product2 |
#                          +----------+            +----------+
#
# Mermaid:
mermaid_builder = """
classDiagram
    class Builder {
        <<interface>>
        +reset()
        +buildPartA()
        +buildPartB()
        +getResult()
    }
    class ConcreteBuilder1
    class ConcreteBuilder2
    class Director {
        -builder: Builder
        +construct()
    }
    class Product1
    class Product2
    Builder <|.. ConcreteBuilder1
    Builder <|.. ConcreteBuilder2
    Director o--> Builder : uses
    ConcreteBuilder1 ..> Product1 : creates
    ConcreteBuilder2 ..> Product2 : creates
"""
print(mermaid_builder.strip().splitlines()[0])      # Output: classDiagram

# Flow:  Client -> builder chuno -> Director(builder).construct()
#          Director -> builder.buildPartA(), buildPartB()   (recipe ka order)
#          Client   -> builder.getResult()                   (final product)
#
# Fluent version (Director ke bina):
#          Client -> Builder().a().b().c().build()           (chain ke aakhir me build)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Readable: har step ka naam, telescoping constructor khatam
#   2. Step by step + flexible order, optional parts ko skip kar sakte ho
#   3. Same process se alag representations (HTML / Text, Gaming / Office)
#   4. Validation ek jagah (build() me), adhura object bahar nahi aata
#   5. Immutable product bana sakte ho (frozen dataclass) aur builder reuse kar sakte ho
#   6. Single Responsibility: construction logic product se alag
#   7. Director se recipes/presets reuse
#
# --- Nuksan ---
#   1. Extra classes/code (Builder + ConcreteBuilders + Director)
#   2. Chhote object ke liye over-engineering (Python me kwargs kaafi)
#   3. Product me naya field aaya to builder me bhi method jodna padta hai (do jagah badlav)
#   4. Fluent builder me build() bhool gaye to builder milta hai, product nahi (runtime pe pata chalta hai)
#   5. Builder mutable hota hai; thread-safe nahi (ek builder ek thread me)
#
# --- Kab USE karein ---
#   [ok] Object ke bahut saare optional parts / 5+ parameters
#   [ok] Object step by step banta hai (query, request, document)
#   [ok] Same process se alag representations
#   [ok] build() me complex validation / cross-field rules
#   [ok] Immutable object chahiye jo kai steps me tayyar ho
#   [ok] Test data me sensible defaults + thoda override
#
# --- Kab NAHI karein ---
#   [x] 2-3 simple fields -> seedha __init__ / dataclass
#   [x] Keyword + default args se kaam chal jata hai (section 5)
#   [x] Object bina steps ke ek baar me ban jata hai
#   [x] Sirf alag CLASS chunni hai (Factory Method / Simple Factory)
#   [x] Family of objects chahiye -> Abstract Factory


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Builder aur Abstract Factory me confuse (step by step ek object vs family ek saath)
#   2. build() me validation na karna (adhura object bahar aa jata hai)
#   3. build() ke baad builder ki internal list/dict product ko de dena (share ho jati hai; COPY do)
#   4. Fluent method me `return self` bhool jana (chain tut jati hai, None milta hai)
#   5. Ek hi builder ko kai threads me share karna (mutable state)
#   6. Chhote object ke liye Builder (kwargs/dataclass kaafi tha)
#   7. Builder ko reset kiye bina dobara use karna (purana state chipka rehta hai)
#   8. Director me business logic daal dena (Director sirf steps ka ORDER jaane)
#   9. Product ko mutable chhod dena (build ke baad badal jaye to builder ka fayda kam)
#
# Interview Q&A:
#   Q1. Builder pattern kya hai?
#       A: Complex object ko step by step banane ka pattern, jisme construction process object ki
#          representation se alag hota hai.
#
#   Q2. Builder kab use karte hain?
#       A: Bahut saare optional parameters (telescoping constructor), step by step banne wale objects,
#          ya same process se alag representations chahiye ho.
#
#   Q3. Director ka kya kaam hai? Kya zaruri hai?
#       A: Steps ka order/recipe define karta hai. Zaruri nahi; fluent builder me client khud chain karta hai.
#
#   Q4. Fluent interface / method chaining kya hai?
#       A: Har method `return self` karta hai, to calls chain ho sakte hain (a().b().c()).
#
#   Q5. Builder aur Abstract Factory me farak?
#       A: Builder ek complex object STEP BY STEP banata hai (build() pe result). Abstract Factory
#          related objects ki FAMILY ek call me deta hai.
#
#   Q6. Telescoping constructor problem kya hai?
#       A: Parameters badhne par constructor lamba ho jata hai aur positional arguments padhna/galti
#          pakadna mushkil hota hai. Builder (ya Python me keyword args) iska solution hai.
#
#   Q7. Python me Builder ki zarurat kam kyun padti hai?
#       A: Python me default + keyword arguments, dataclass, aur dataclasses.replace hain.
#
#   Q8. Builder me build() ka kya role hai?
#       A: Validation karke final, ready (aksar immutable) product return karna.
#
#   Q9. Kya Builder thread-safe hota hai?
#       A: Nahi, mutable state hota hai. Har thread ke liye alag builder, ya sirf product share karo.
#
#   Q10. Real-world example?
#        A: SQLAlchemy select() chain, requests.Request().prepare(), Java StringBuilder / Lombok @Builder,
#           factory_boy (test data), pandas method chaining.
#
#   Q11. Builder SOLID ka kaun sa principle follow karta hai?
#        A: SRP (construction alag), OCP (nayi representation = naya ConcreteBuilder).
#
#   Q12. Builder aur Prototype me farak?
#        A: Builder scratch se step by step banata hai. Prototype existing object ko clone karta hai (file 29).


# ============================================================
# Quick Comparison
# ============================================================

# Simple Factory   -> ek function, input se ek object
# Factory Method   -> subclass decide kare, EK product
# Abstract Factory -> factory object, product ki FAMILY, sab match
# Builder          -> ek complex object STEP BY STEP, build() pe validated result
# Prototype        -> existing object CLONE karke naya
# Singleton        -> ek hi instance
#
# Bahut optional params, step by step   -> Builder
# Simple, naam se de do                 -> kwargs / dataclass


# ============================================================
# Quick Revision
# ============================================================

# Builder
#     -> complex object step by step banao, construction ko representation se alag rakho
#
# Participants
#     -> Product, Builder, ConcreteBuilder, Director (optional), Client
#
# Fluent
#     -> har step `return self`, aakhir me build() (validation + copy + immutable product)
#
# Python
#     -> chhote case: keyword-only args / dataclass / replace; complex: Builder
#
# Problem solve karta hai
#     -> telescoping constructor, adhura object, padhne me mushkil code
#
# vs Abstract Factory
#     -> ek complex object step by step vs related objects ki family ek saath
#
# Real-world
#     -> SQLAlchemy query, HTTP request builders, pandas chaining, test data builders
#
# Principles
#     -> SRP, OCP


# ============================================================
# Easy Memory Trick
# ============================================================

# Builder           -> "STEP BY STEP, AAKHIR ME build()"
# Abstract Factory  -> "POORA SET, MATCHING"
# Director          -> "RECIPE KA ORDER"
# Fluent            -> "return self = CHAIN"
# Telescoping       -> "LAMBA CONSTRUCTOR, KAUN SA True KYA?"
# Python            -> "KWARGS / DATACLASS PEHLE, PHIR BUILDER"
# build()           -> "VALIDATE + COPY + FREEZE"
