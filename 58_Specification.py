# Behavioral Pattern (extra): Specification

# Intent (maqsad):
#   Business RULES ko chhote, naam wale, COMBINABLE objects (specifications) me encapsulate karo, jinhe and / or / not
#   se jodkar bade rules bana sako. Har specification ek hi sawaal ka jawab deti hai: is_satisfied_by(candidate) -> True/False.
#   Matlab: "ye product sasta hai", "stock me hai", "electronics hai" jaise rules alag-alag classes/functions me. Phir
#   `affordable & in_stock & electronics` jaise jodkar use karo: filtering, validation, database query, sab me wahi rule.
#   (Eric Evans / Martin Fowler ka Domain-Driven Design pattern.)
#
# Real life: Naukri ki shartein (eligibility): "age 21-60 AND income >= 40k AND (credit score >= 750 OR ...)". Har shart
# ek alag specification, HR unhe combine karke alag-alag post ke liye alag eligibility banata. Ya: restaurant filter
# (veg AND rating >= 4 AND NOT expensive), airport security rules, bank loan checklist.
#
# Specification = rule ek OBJECT (combinable, reusable, testable). Strategy = algorithm swap. Interpreter = text rule ko
# tree me (file 56). Composite = tree structure (Specification ka And/Or/Not Composite hai). Predicate functions
# ka object-oriented, naming/DDD wala roop.

'''
  1. Intent aur Problem (rules bikhre, combinations ka dher)
  2. Structure (Specification, Leaf specs, Composite specs: And / Or / Not)
  3. Business rules ko combinable objects banana
     3.1 Product filter (operator overloading: & | ~)
     3.2 Parameterized specs, named specs
     3.3 Functional version (predicates, combinators)
     3.4 "Kyun fail hua?" (reasons / explain)
  4. Ek rule, kai jagah: filtering, validation, query (DB)
     4.1 In-memory filtering
     4.2 Validation (password)
     4.3 SQL query me translate (asli sqlite) + Repository
     4.4 Elasticsearch bool query (dict)
     4.5 Rules ko data (config/JSON) se banana
  5. Real-world examples
     5.1 Loan eligibility
     5.2 Access policy
     5.3 Aur jagah (Django Q, SQLAlchemy and_/or_, pandas mask, filter())
  6. Specification vs Strategy vs Interpreter vs Composite vs Chain of Responsibility
  7. Pitfalls (`and`/`or` overload nahi hote, performance, explosion)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

from dataclasses import dataclass

@dataclass(frozen=True)
class Product:
    name: str
    price: int
    category: str
    stock: int
    rating: float
    brand: str

PRODUCTS = [
    Product("phone-a", 15000, "electronics", 5, 4.5, "acme"),
    Product("phone-b", 30000, "electronics", 0, 4.8, "zeta"),
    Product("novel", 300, "books", 20, 4.2, "pub"),
    Product("laptop", 55000, "electronics", 3, 4.6, "acme"),
    Product("pen", 20, "stationery", 100, 3.9, "ink"),
]

# --- Problem: rules ki conditions har jagah copy-paste, aur har combination ka alag function ---
def affordable_electronics_bad(products):
    return [p.name for p in products if p.category == "electronics" and p.price < 40000 and p.stock > 0]

def affordable_electronics_rated_bad(products):          # combo + 1 shart: pura function copy
    return [p.name for p in products if p.category == "electronics" and p.price < 40000 and p.stock > 0 and p.rating >= 4.5]

def cheap_or_book_in_stock_bad(products):                # phir naya combo
    return [p.name for p in products if (p.price < 500 or p.category == "books") and p.stock > 0]

print(affordable_electronics_bad(PRODUCTS))              # Output: ['phone-a']
# Wahi shart `p.stock > 0` teen jagah. Stock ka rule badla ("stock > 2 hona chahiye") = teen jagah badlo.

# NUKSAN:
# 1. Same rule (stock > 0, price < 40000) alag-alag jagah duplicate: ek badlav = kai jagah
# 2. Combinations ka explosion: har naye combo ke liye naya function
# 3. Rule ka koi NAAM/identity nahi (condition inline): business ki bhasha me padh nahi sakte
# 4. Rule ko alag se test/reuse nahi kar sakte; "kyun fail hua" batana mushkil
# 5. Wahi rule kahin database query (SQL) me, kahin Python filter me, kahin validation me: alag-alag likha (inconsistent)
# 6. Rules runtime pe (user/admin ke choose karne par) jodna mushkil
#
# Chahiye: har rule ek naam wala object; and/or/not se jodne ki suvidha; wahi rule filtering, validation aur query sab me.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Specification (interface) : is_satisfied_by(candidate) -> bool   (aur and_/or_/not_ combinators)
#   Leaf/Concrete spec        : ek chhota rule (PriceBelow, InStock, InCategory)
#   Composite spec            : And / Or / Not: doosri specs ko jodkar nayi spec (Composite pattern, file 39)
#   Candidate                 : jis object par rule lagta (Product, Applicant, User)
#   Client / Repository       : spec ko filter/validate/query me use karta
#
# Flow:  spec = InCategory("books") & PriceBelow(500)   ->   [p for p in items if spec.is_satisfied_by(p)]
#
# Kuncha: har spec same interface => spec ke andar spec (And(Or(a, b), Not(c))) bana sakte. Rule = ek value (object).


# ============================================================
# 3. Business rules ko combinable objects banana
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Product filter (operator overloading: & | ~)
# ------------------------------------------------------------
class Spec(ABC):                                      # Specification interface
    @abstractmethod
    def is_satisfied_by(self, candidate) -> bool: ...

    # combinators: Python ke `&`, `|`, `~` operators (kyunki `and`/`or`/`not` overload nahi hote, section 7)
    def __and__(self, other): return AndSpec(self, other)
    def __or__(self, other): return OrSpec(self, other)
    def __invert__(self): return NotSpec(self)

class AndSpec(Spec):                                  # Composite specs
    def __init__(self, left, right): self.left, self.right = left, right
    def is_satisfied_by(self, c): return self.left.is_satisfied_by(c) and self.right.is_satisfied_by(c)
    def __repr__(self): return f"({self.left!r} AND {self.right!r})"

class OrSpec(Spec):
    def __init__(self, left, right): self.left, self.right = left, right
    def is_satisfied_by(self, c): return self.left.is_satisfied_by(c) or self.right.is_satisfied_by(c)
    def __repr__(self): return f"({self.left!r} OR {self.right!r})"

class NotSpec(Spec):
    def __init__(self, spec): self.spec = spec
    def is_satisfied_by(self, c): return not self.spec.is_satisfied_by(c)
    def __repr__(self): return f"NOT {self.spec!r}"

class PriceBelow(Spec):                               # Leaf specs
    def __init__(self, limit): self.limit = limit
    def is_satisfied_by(self, p): return p.price < self.limit
    def __repr__(self): return f"PriceBelow({self.limit})"

class InCategory(Spec):
    def __init__(self, category): self.category = category
    def is_satisfied_by(self, p): return p.category == self.category
    def __repr__(self): return f"InCategory({self.category!r})"

class InStock(Spec):
    def is_satisfied_by(self, p): return p.stock > 0
    def __repr__(self): return "InStock"

class RatingAtLeast(Spec):
    def __init__(self, r): self.r = r
    def is_satisfied_by(self, p): return p.rating >= self.r
    def __repr__(self): return f"RatingAtLeast({self.r})"

def select(items, spec):
    return [i.name for i in items if spec.is_satisfied_by(i)]

affordable_electronics = InCategory("electronics") & PriceBelow(40000) & InStock()
print(affordable_electronics)                         # Output: ((InCategory('electronics') AND PriceBelow(40000)) AND InStock)
print(select(PRODUCTS, affordable_electronics))       # Output: ['phone-a']

# Naya combo: sirf ek aur spec jodo (purane spec reuse)
print(select(PRODUCTS, affordable_electronics & RatingAtLeast(4.5)))                  # Output: ['phone-a']
print(select(PRODUCTS, (PriceBelow(500) | InCategory("books")) & InStock()))          # Output: ['novel', 'pen']
print(select(PRODUCTS, ~InStock()))                                                   # Output: ['phone-b']
print(select(PRODUCTS, InCategory("electronics") & ~PriceBelow(40000)))               # Output: ['laptop']
print(select(PRODUCTS, InStock() & ~(InCategory("electronics") | InCategory("books"))))    # Output: ['pen']
# Rule "InStock" ek hi jagah. Badla (stock > 2): sirf InStock me. Saare combos apne aap naye rule ke saath.

# ------------------------------------------------------------
# 3.2 Parameterized specs, named specs
# ------------------------------------------------------------
# Parameterized: PriceBelow(40000) (value constructor se). Named: business ki bhasha ke naam wale, reusable specs.
class BrandIn(Spec):
    def __init__(self, *brands): self.brands = set(brands)
    def is_satisfied_by(self, p): return p.brand in self.brands
    def __repr__(self): return f"BrandIn({', '.join(sorted(self.brands))})"

# Naam wale specs (domain language): code padhna business ki tarah
IS_PREMIUM = PriceBelow(10**9) & ~PriceBelow(30000)           # >= 30000
IS_BUDGET = PriceBelow(1000)
IS_TRUSTED_BRAND = BrandIn("acme", "zeta")
RECOMMENDED = RatingAtLeast(4.5) & InStock()
HOMEPAGE_DEALS = (IS_BUDGET | RECOMMENDED) & ~IS_PREMIUM

print(select(PRODUCTS, IS_PREMIUM))                   # Output: ['phone-b', 'laptop']
print(select(PRODUCTS, RECOMMENDED))                  # Output: ['phone-a', 'laptop']
print(select(PRODUCTS, HOMEPAGE_DEALS))               # Output: ['phone-a', 'novel', 'pen']
print(select(PRODUCTS, IS_TRUSTED_BRAND & RECOMMENDED))     # Output: ['phone-a', 'laptop']
# HOMEPAGE_DEALS = "(budget ya recommended) aur premium nahi": rule business ki bhasha me, chhote naam wale tukdon se.

# Specs ko alag se test karna aasan: ek spec, ek candidate
sample = Product("t", 500, "books", 1, 4.0, "x")
assert IS_BUDGET.is_satisfied_by(sample) and not RECOMMENDED.is_satisfied_by(sample)

# ------------------------------------------------------------
# 3.3 Functional version (predicates, combinators)
# ------------------------------------------------------------
# Python me function hi rule ho sakta (predicate: candidate -> bool). Spec class ki zarurat kam jab naam/explain/SQL
# translation nahi chahiye. Combinators: and_/or_/not_ higher-order functions.
def and_(*preds): return lambda x: all(p(x) for p in preds)
def or_(*preds):  return lambda x: any(p(x) for p in preds)
def not_(pred):   return lambda x: not pred(x)

def price_below(n):   return lambda p: p.price < n
def in_category(c):   return lambda p: p.category == c
in_stock = lambda p: p.stock > 0

rule = and_(in_category("electronics"), price_below(40000), in_stock)
print([p.name for p in filter(rule, PRODUCTS)])       # Output: ['phone-a']
print([p.name for p in filter(not_(in_stock), PRODUCTS)])     # Output: ['phone-b']
print([p.name for p in PRODUCTS if or_(price_below(100), in_category("books"))(p)])     # Output: ['novel', 'pen']

# Spec class + function: FnSpec (function ko Spec banao: operators (&, |, ~) mil jate)
class FnSpec(Spec):
    def __init__(self, fn, label="fn"): self.fn, self.label = fn, label
    def is_satisfied_by(self, c): return bool(self.fn(c))
    def __repr__(self): return self.label

LONG_NAME = FnSpec(lambda p: len(p.name) > 5, "LongName")
print(select(PRODUCTS, LONG_NAME & InStock()))        # Output: ['phone-a', 'laptop']
# Chhote ad-hoc rule ke liye lambda + FnSpec (operators free); naam/reuse wale rule ke liye class.

# ------------------------------------------------------------
# 3.4 "Kyun fail hua?" (reasons / explain)
# ------------------------------------------------------------
# Sirf True/False nahi, user ko BATANA: "product kyun nahi mila / kyun reject hua". Spec me failures() jodo.
class ExplainSpec(ABC):
    @abstractmethod
    def failures(self, c) -> list: ...                 # khali list = satisfied; warna kaaran strings
    def is_satisfied_by(self, c): return not self.failures(c)
    def __and__(self, o): return ExAnd(self, o)
    def __or__(self, o): return ExOr(self, o)
    def __invert__(self): return ExNot(self)

class ExAnd(ExplainSpec):
    def __init__(self, a, b): self.a, self.b = a, b
    def failures(self, c): return self.a.failures(c) + self.b.failures(c)      # dono ke kaaran (saare)
class ExOr(ExplainSpec):
    def __init__(self, a, b): self.a, self.b = a, b
    def failures(self, c):
        fa, fb = self.a.failures(c), self.b.failures(c)
        return [] if (not fa or not fb) else [f"koi bhi shart nahi: ({' / '.join(fa)}) ya ({' / '.join(fb)})"]
class ExNot(ExplainSpec):
    def __init__(self, a): self.a = a
    def failures(self, c): return ["NOT shart tooti: " + self.a.__class__.__name__] if not self.a.failures(c) else []

class Leaf(ExplainSpec):
    def __init__(self, test, reason): self.test, self.reason = test, reason
    def failures(self, c): return [] if self.test(c) else [self.reason(c)]

ex_in_stock = Leaf(lambda p: p.stock > 0, lambda p: f"{p.name} stock me nahi")
ex_cheap = Leaf(lambda p: p.price < 40000, lambda p: f"{p.name} mehenga hai (Rs{p.price})")
ex_elec = Leaf(lambda p: p.category == "electronics", lambda p: f"{p.name} electronics nahi ({p.category})")
ex_rule = ex_elec & ex_cheap & ex_in_stock

for p in PRODUCTS:
    print(p.name, "OK" if ex_rule.is_satisfied_by(p) else ex_rule.failures(p))
# Output:
# phone-a OK
# phone-b ['phone-b stock me nahi']
# novel ['novel electronics nahi (books)']
# laptop ['laptop mehenga hai (Rs55000)']
# pen ['pen electronics nahi (stationery)']
print(ex_rule.failures(Product("x", 99000, "books", 0, 1.0, "z")))
# Output: ['x electronics nahi (books)', 'x mehenga hai (Rs99000)', 'x stock me nahi']
# AND ke saare failures ek saath (user ko ek baar me sab batao). Form validation, eligibility checks me yehi chahiye.


# ============================================================
# 4. Ek rule, kai jagah: filtering, validation, query (DB)
# ============================================================

# ------------------------------------------------------------
# 4.1 In-memory filtering
# ------------------------------------------------------------
# (3.1 me dekha: select(items, spec)). Spec ek value hai: function me pass karo, list me rakho, config me save karo.
def count_matching(items, spec): return sum(1 for i in items if spec.is_satisfied_by(i))
print(count_matching(PRODUCTS, RECOMMENDED), count_matching(PRODUCTS, ~RECOMMENDED))     # Output: 2 3

# ------------------------------------------------------------
# 4.2 Validation (password)
# ------------------------------------------------------------
class PwSpec(ExplainSpec):
    pass

class MinLength(PwSpec):
    def __init__(self, n): self.n = n
    def failures(self, pw): return [] if len(pw) >= self.n else [f"kam se kam {self.n} characters chahiye"]
class HasDigit(PwSpec):
    def failures(self, pw): return [] if any(c.isdigit() for c in pw) else ["ek digit chahiye"]
class HasUpper(PwSpec):
    def failures(self, pw): return [] if any(c.isupper() for c in pw) else ["ek capital letter chahiye"]
class NotCommon(PwSpec):
    COMMON = {"password", "12345678", "qwerty123"}
    def failures(self, pw): return ["bahut common password"] if pw.lower() in self.COMMON else []

PASSWORD_OK = MinLength(8) & HasDigit() & HasUpper() & NotCommon()
for pw in ["abc", "Abcdefg1", "password", "Password1"]:
    print(f"{pw!r}: {PASSWORD_OK.failures(pw) or 'OK'}")
# Output:
# 'abc': ['kam se kam 8 characters chahiye', 'ek digit chahiye', 'ek capital letter chahiye']
# 'Abcdefg1': OK
# 'password': ['ek digit chahiye', 'ek capital letter chahiye', 'bahut common password']
# 'Password1': OK
# Alag-alag policy (admin ke liye strict): MinLength(12) & ... : naya combination, code same. (Strategy file 46 ka validation jaisa,
# par combinable rules.)

# ------------------------------------------------------------
# 4.3 SQL query me translate (asli sqlite) + Repository
# ------------------------------------------------------------
# Wahi business rule database me chalana ho to (lakhon rows Python me load nahi karni): spec ko SQL WHERE me badlo.
# Isse rule EK jagah (spec), do jagah execute: in-memory aur SQL. (DDD Repository + Specification.)
import sqlite3

class SqlSpec(Spec):
    @abstractmethod
    def to_sql(self): ...                              # (sql_fragment, params)
    def __and__(self, other): return SqlAnd(self, other)
    def __or__(self, other): return SqlOr(self, other)
    def __invert__(self): return SqlNot(self)

class SqlAnd(SqlSpec):
    def __init__(self, a, b): self.a, self.b = a, b
    def is_satisfied_by(self, c): return self.a.is_satisfied_by(c) and self.b.is_satisfied_by(c)
    def to_sql(self):
        (s1, p1), (s2, p2) = self.a.to_sql(), self.b.to_sql()
        return f"({s1} AND {s2})", p1 + p2
class SqlOr(SqlSpec):
    def __init__(self, a, b): self.a, self.b = a, b
    def is_satisfied_by(self, c): return self.a.is_satisfied_by(c) or self.b.is_satisfied_by(c)
    def to_sql(self):
        (s1, p1), (s2, p2) = self.a.to_sql(), self.b.to_sql()
        return f"({s1} OR {s2})", p1 + p2
class SqlNot(SqlSpec):
    def __init__(self, a): self.a = a
    def is_satisfied_by(self, c): return not self.a.is_satisfied_by(c)
    def to_sql(self):
        s, p = self.a.to_sql()
        return f"NOT ({s})", p

class SPriceBelow(SqlSpec):
    def __init__(self, n): self.n = n
    def is_satisfied_by(self, p): return p.price < self.n
    def to_sql(self): return "price < ?", [self.n]
class SInCategory(SqlSpec):
    def __init__(self, c): self.c = c
    def is_satisfied_by(self, p): return p.category == self.c
    def to_sql(self): return "category = ?", [self.c]
class SInStock(SqlSpec):
    def is_satisfied_by(self, p): return p.stock > 0
    def to_sql(self): return "stock > 0", []
class SRatingAtLeast(SqlSpec):
    def __init__(self, r): self.r = r
    def is_satisfied_by(self, p): return p.rating >= self.r
    def to_sql(self): return "rating >= ?", [self.r]

class InMemoryRepo:                                    # Repository 1
    def __init__(self, items): self.items = items
    def find(self, spec): return sorted(i.name for i in self.items if spec.is_satisfied_by(i))

class SqliteRepo:                                      # Repository 2: wahi spec, SQL WHERE me
    def __init__(self, items):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("CREATE TABLE products (name TEXT, price INT, category TEXT, stock INT, rating REAL, brand TEXT)")
        self.conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)",
                              [(i.name, i.price, i.category, i.stock, i.rating, i.brand) for i in items])
        self.last_sql = None
    def find(self, spec):
        where, params = spec.to_sql()
        self.last_sql = f"SELECT name FROM products WHERE {where}"
        return sorted(r[0] for r in self.conn.execute(self.last_sql, params))

spec = (SInCategory("electronics") & SPriceBelow(40000) & SInStock()) | (SInCategory("books") & ~SPriceBelow(100))
memory_repo, sql_repo = InMemoryRepo(PRODUCTS), SqliteRepo(PRODUCTS)

print(memory_repo.find(spec))                          # Output: ['novel', 'phone-a']
print(sql_repo.find(spec))                             # Output: ['novel', 'phone-a']
print(sql_repo.last_sql)
# Output: SELECT name FROM products WHERE (((category = ? AND price < ?) AND stock > 0) OR (category = ? AND NOT (price < ?)))
print(spec.to_sql()[1])                                # Output: ['electronics', 40000, 'books', 100]
assert memory_repo.find(spec) == sql_repo.find(spec)   # ek rule, do execution, same jawab
# Rule ek jagah (spec). Chhota data: in-memory. Lakhon rows: SQL (database filter karta, Python me load nahi).
# Parameters `?` se (SQL injection safe): spec values kabhi SQL string me seedha jodi nahi gayi.

# Aur tarah ka translate: ORM me. SQLAlchemy: `select(Product).where(and_(Product.price < 40000, Product.stock > 0))`;
# Django: Product.objects.filter(Q(price__lt=40000) & Q(stock__gt=0)): Q objects khud ek Specification hain (5.3).

# ------------------------------------------------------------
# 4.4 Elasticsearch bool query (dict)
# ------------------------------------------------------------
# Search engines me query ek JSON tree: bool { must (AND), should (OR), must_not (NOT) }. Spec -> wo dict.
class EsSpec(Spec):
    @abstractmethod
    def to_es(self): ...
    def __and__(self, o): return EsAnd(self, o)
    def __or__(self, o): return EsOr(self, o)
    def __invert__(self): return EsNot(self)
class EsAnd(EsSpec):
    def __init__(self, a, b): self.a, self.b = a, b
    def is_satisfied_by(self, c): return self.a.is_satisfied_by(c) and self.b.is_satisfied_by(c)
    def to_es(self): return {"bool": {"must": [self.a.to_es(), self.b.to_es()]}}
class EsOr(EsSpec):
    def __init__(self, a, b): self.a, self.b = a, b
    def is_satisfied_by(self, c): return self.a.is_satisfied_by(c) or self.b.is_satisfied_by(c)
    def to_es(self): return {"bool": {"should": [self.a.to_es(), self.b.to_es()], "minimum_should_match": 1}}
class EsNot(EsSpec):
    def __init__(self, a): self.a = a
    def is_satisfied_by(self, c): return not self.a.is_satisfied_by(c)
    def to_es(self): return {"bool": {"must_not": [self.a.to_es()]}}
class EsTerm(EsSpec):
    def __init__(self, field, value): self.field, self.value = field, value
    def is_satisfied_by(self, c): return getattr(c, self.field) == self.value
    def to_es(self): return {"term": {self.field: self.value}}
class EsLess(EsSpec):
    def __init__(self, field, value): self.field, self.value = field, value
    def is_satisfied_by(self, c): return getattr(c, self.field) < self.value
    def to_es(self): return {"range": {self.field: {"lt": self.value}}}

es_spec = EsTerm("category", "books") & ~EsLess("price", 100)
print(es_spec.to_es())
# Output: {'bool': {'must': [{'term': {'category': 'books'}}, {'bool': {'must_not': [{'range': {'price': {'lt': 100}}}]}}]}}
print([p.name for p in PRODUCTS if es_spec.is_satisfied_by(p)])      # Output: ['novel']
# Wahi rule: Python me evaluate, SQL me, Elasticsearch me. (Visitor se ye translations alag kar sakte: file 55.)

# ------------------------------------------------------------
# 4.5 Rules ko data (config/JSON) se banana
# ------------------------------------------------------------
# Specs ek tree hain => dict/JSON se build ho sakte (admin UI/DB se rules): rules DATA.
import json

LEAF_BUILDERS = {
    "price_below": lambda v: PriceBelow(v),
    "category": lambda v: InCategory(v),
    "in_stock": lambda v: InStock(),
    "rating_at_least": lambda v: RatingAtLeast(v),
}

def build_spec(node):
    if "and" in node:
        specs = [build_spec(n) for n in node["and"]]
        out = specs[0]
        for s in specs[1:]: out = out & s
        return out
    if "or" in node:
        specs = [build_spec(n) for n in node["or"]]
        out = specs[0]
        for s in specs[1:]: out = out | s
        return out
    if "not" in node:
        return ~build_spec(node["not"])
    (name, value), = node.items()
    return LEAF_BUILDERS[name](value)

config_text = '''
{"and": [
    {"or": [{"category": "electronics"}, {"category": "books"}]},
    {"price_below": 40000},
    {"in_stock": true},
    {"not": {"rating_at_least": 4.5}}
]}
'''
dynamic_spec = build_spec(json.loads(config_text))
print(dynamic_spec)
# Output: ((((InCategory('electronics') OR InCategory('books')) AND PriceBelow(40000)) AND InStock) AND NOT RatingAtLeast(4.5))
print(select(PRODUCTS, dynamic_spec))                 # Output: ['novel']
# Business user ne JSON/UI me rule banaya; code deploy nahi. (Text rule "price < 500 and in_stock" ke liye parser: file 56.)


# ============================================================
# 5. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 5.1 Loan eligibility
# ------------------------------------------------------------
@dataclass
class Applicant:
    name: str
    age: int
    income: int
    credit_score: int
    defaults: int

class LoanSpec(ExplainSpec):
    pass

def L(test, reason):                                   # chhota helper: leaf spec banane ka
    return Leaf(test, reason)

age_ok = L(lambda a: 21 <= a.age <= 60, lambda a: f"age {a.age} range (21-60) se bahar")
income_ok = L(lambda a: a.income >= 40000, lambda a: f"income {a.income} < 40000")
no_defaults = L(lambda a: a.defaults == 0, lambda a: f"{a.defaults} default maujood")
excellent_credit = L(lambda a: a.credit_score >= 750, lambda a: f"credit {a.credit_score} < 750")
good_credit = L(lambda a: a.credit_score >= 700, lambda a: f"credit {a.credit_score} < 700")
high_income = L(lambda a: a.income >= 100000, lambda a: f"income {a.income} < 100000")

ELIGIBLE = age_ok & income_ok & no_defaults & (excellent_credit | (good_credit & high_income))

applicants = [
    Applicant("amit", 30, 60000, 780, 0),
    Applicant("riya", 28, 150000, 710, 0),
    Applicant("karan", 19, 90000, 800, 0),
    Applicant("sana", 45, 30000, 690, 1),
]
for a in applicants:
    print(a.name, "ELIGIBLE" if ELIGIBLE.is_satisfied_by(a) else ELIGIBLE.failures(a))
# Output:
# amit ELIGIBLE
# riya ELIGIBLE
# karan ['age 19 range (21-60) se bahar']
# sana ['income 30000 < 40000', '1 default maujood', 'koi bhi shart nahi: (credit 690 < 750) ya (credit 690 < 700 / income 30000 < 100000)']
# Rule HR/risk team ki bhasha me; reject hone ka poora kaaran customer ko bhej sakte (compliance/explainability).

# ------------------------------------------------------------
# 5.2 Access policy
# ------------------------------------------------------------
@dataclass
class Ctx:
    user: str
    roles: set
    owner: str
    hour: int

is_owner = L(lambda c: c.user == c.owner, lambda c: f"{c.user} owner nahi")
is_admin = L(lambda c: "admin" in c.roles, lambda c: f"{c.user} admin nahi")
office_hours = L(lambda c: 9 <= c.hour < 18, lambda c: f"abhi {c.hour}:00 (office hours nahi)")

CAN_EDIT = (is_owner | is_admin) & office_hours
print(CAN_EDIT.is_satisfied_by(Ctx("amit", set(), "amit", 10)))       # Output: True
print(CAN_EDIT.failures(Ctx("riya", set(), "amit", 10)))
# Output: ['koi bhi shart nahi: (riya owner nahi) ya (riya admin nahi)']
print(CAN_EDIT.failures(Ctx("amit", set(), "amit", 22)))              # Output: ['abhi 22:00 (office hours nahi)']
print(CAN_EDIT.is_satisfied_by(Ctx("root", {"admin"}, "amit", 12)))   # Output: True
# (AWS IAM policies, OPA/Rego, Casbin: policy = combinable conditions; Spring Security expressions
#  hasRole('ADMIN') or #user == #owner.)

# ------------------------------------------------------------
# 5.3 Aur jagah (Django Q, SQLAlchemy and_/or_, pandas mask, filter())
# ------------------------------------------------------------
#   - Django ORM: Q(price__lt=40000) & Q(stock__gt=0) | ~Q(...): Q objects &, |, ~ se combine hote: Specification
#     (SQL me translate): `Product.objects.filter(Q(...) & Q(...))`
#   - SQLAlchemy: and_(), or_(), not_(), column expressions: `(Product.price < 40000) & (Product.stock > 0)`
#   - pandas: boolean masks: df[(df.price < 40000) & (df.stock > 0)]  (& | ~ se; parentheses zaruri: precedence)
#   - Python: filter(predicate, items), any()/all(), functools.partial(predicate), itertools.filterfalse
#   - Search: Elasticsearch bool query (must/should/must_not), Lucene, Solr filters
#   - Rules engines / policy: Drools, OPA Rego, Casbin; feature flag targeting rules (LaunchDarkly), eligibility
#   - DDD: Repository.find(specification) (Eric Evans), Java Spring Data JPA Specification<T> (and/or/not)
#   - Validation: Pydantic validators, Cerberus/jsonschema (rules combine), form validators
#   - UI: filter panels (brand AND price AND rating), saved searches
#
# Python ka built-in Specification-jaisa: re module? (nahi). Par sets me `&`, `|`, `-` operators hi hai (set algebra):
a, b = {1, 2, 3}, {2, 3, 4}
print(a & b, a | b, a - b)                              # Output: {2, 3} {1, 2, 3, 4} {1}
# Wahi idea: rule/set combine karne ke liye operators. Spec = "functions ka set algebra".


# ============================================================
# 6. Specification vs Strategy vs Interpreter vs Composite vs Chain of Responsibility
# ============================================================

# | Point          | Specification                           | Strategy                      | Interpreter                      | Composite                | Chain of Responsibility           |
# |----------------|-----------------------------------------|-------------------------------|----------------------------------|--------------------------|-----------------------------------|
# | Maqsad         | Business RULE combinable object (T/F)   | Algorithm swap                | Bhasha (text) ka matlab nikalna  | Tree (part-whole)        | Request kaun handle kare          |
# | Output         | bool (aur reasons)                      | Koi bhi result                | Koi bhi value                    | Operation result         | Handled/result                    |
# | Combine        | and / or / not (boolean algebra)        | Nahi (ek chunte)              | Grammar rules                    | Delegate + combine       | Sequence (pehla jo handle kare)   |
# | Structure      | Composite tree (And/Or/Not + leaves)    | Context + strategy            | AST (Composite)                  | Tree                     | Linked handlers                   |
# | Use            | Filter, validate, query, eligibility    | sorted(key=), payment         | Rule text, calculator            | File system, UI          | Middleware, approval              |
# | Reuse          | Rule har jagah (memory, SQL, validation)| Algorithm reuse               | Language reuse                   | Structure reuse          | Handler reuse                     |
#
# Ek line: Specification = "rule ek object jo and/or/not se judta (True/False)". Strategy = "algorithm swap".
# Interpreter = "text bhasha ko tree me evaluate" (Specification aksar Interpreter ka sabse chhota, boolean roop).
# Specification ka tree Composite hai (And/Or/Not = composite, leaf specs = leaf).
#
# Specification vs Chain of Responsibility: CoR me pehla handler jo "mera hai" bole use karta. Specification me SAARE
# conditions boolean logic se jud ke ek hi haan/na deti. Validation me dono dikhte: CoR (pehla error par ruko) vs
# Specification (saare failures ek saath, 3.4).


# ============================================================
# 7. Pitfalls (`and`/`or` overload nahi hote, performance, explosion)
# ============================================================

# --- 7.1 `and`/`or`/`not` overload nahi ho sakte: `spec1 and spec2` chupchap galat ---
# Python ke `and`/`or`/`not` ko operator overloading se badal nahi sakte. Isliye `&`, `|`, `~`. Galti se `and` likha to
# error nahi aata, par sirf doosra spec milta (galat rule, silent).
wrong = PriceBelow(10) and InStock()                   # `and` ne seedha InStock object diya (PriceBelow gayab)
print(type(wrong).__name__)                            # Output: InStock       (PriceBelow(10) ka asar hi nahi!)
print(select(PRODUCTS, wrong))                         # Output: ['phone-a', 'novel', 'laptop', 'pen']       (sirf stock>0; price shart ghayab)
right = PriceBelow(10) & InStock()
print(select(PRODUCTS, right))                         # Output: []
# Lint/test se pakdo; ya explicit methods: spec.and_(other), spec.or_(other), spec.not_().

# --- 7.2 Operator precedence: ~ > & > | ---
# Python me `&` `|` ki precedence comparison se bhi alag: `a & b | c` = (a & b) | c. Bracket lagao jab shak ho.
A, B, C = InCategory("books"), InStock(), PriceBelow(100)
print(A | B & C)                                       # Output: (InCategory('books') OR (InStock AND PriceBelow(100)))
print((A | B) & C)                                     # Output: ((InCategory('books') OR InStock) AND PriceBelow(100))
# pandas me bhi: df[(df.a > 1) & (df.b < 3)] (bracket zaroori, nahi to galat precedence/error).

# --- 7.3 Performance: in-memory vs DB ---
# Bahut data ho to spec ko DB/search engine me translate karo (4.3, 4.4), sab rows Python me load mat karo.
# Spec tree me repeated evaluation (same leaf kai baar): memoize / short-circuit order (sasta pehle).
evals = []
class Cheap(Spec):
    def is_satisfied_by(self, c): evals.append("cheap"); return c > 5
class Costly(Spec):
    def is_satisfied_by(self, c): evals.append("costly"); return c % 2 == 0
list(filter((Cheap() & Costly()).is_satisfied_by, range(10)))
print(evals.count("cheap"), evals.count("costly"))     # Output: 10 4        (cheap pehle: costly sirf 4 baar chala (6,7,8,9))
evals.clear()
list(filter((Costly() & Cheap()).is_satisfied_by, range(10)))
print(evals.count("cheap"), evals.count("costly"))     # Output: 5 10        (costly pehle: 10 baar)
# AND me sasta/selective rule pehle rakho (short-circuit).

# --- 7.4 Class explosion (har chhote rule ke liye class) ---
# 50 rules = 50 classes. Chhote ad-hoc rule: lambda + FnSpec (3.3), ya field/op/value generic spec:
class FieldSpec(Spec):
    OPS = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, "==": lambda a, b: a == b,
           ">=": lambda a, b: a >= b, ">": lambda a, b: a > b, "!=": lambda a, b: a != b}
    def __init__(self, field, op, value): self.field, self.op, self.value = field, op, value
    def is_satisfied_by(self, c): return self.OPS[self.op](getattr(c, self.field), self.value)
    def __repr__(self): return f"{self.field} {self.op} {self.value!r}"

generic = FieldSpec("price", "<", 40000) & FieldSpec("category", "==", "electronics") & FieldSpec("stock", ">", 0)
print(generic, "->", select(PRODUCTS, generic))        # Output: ((price < 40000 AND category == 'electronics') AND stock > 0) -> ['phone-a']

# --- 7.5 Spec me state/side-effect mat rakho ---
# Spec "pure": candidate dekhke True/False, koi badlav nahi, same input same output. (Cache/test/parallel safe.)

# --- 7.6 Over-engineering ---
# 2-3 rules, ek hi jagah use: seedha `if`/lambda. Specification tab jab rules badhte/combine hote/kai jagah (filter+DB+validation) lagte.

# --- 7.7 Not-spec ka matlab ---
# `~InStock()` = "stock nahi" (stock == 0), par "kuch aur nahi" (jaise null) alag. NULL values (SQL me NOT (price < 100) NULL par
# UNKNOWN) ke saath dhyan: to_sql me three-valued logic: `NOT (price < ?)` ek NULL price ko match nahi karta.


# ============================================================
# 8. UML diagram
# ============================================================

#      +----------+       +--------------------------+
#      |  Client  |------>|  <<interface>>           |
#      +----------+       |  Specification           |
#                         +--------------------------+
#                         | + isSatisfiedBy(c): bool |
#                         | + and(s) or(s) not()     |
#                         +--------------------------+
#                                    ^
#                    +---------------+-----------------+
#          +------------------+            +---------------------+
#          |  LeafSpecs       |            |  CompositeSpecs     |<>----+ specs
#          |  PriceBelow      |            |  And / Or / Not     |------+
#          |  InStock ...     |            +---------------------+
#          +------------------+            | + isSatisfiedBy: combine children
#
#      Spec tree (Composite): And(Or(a, b), Not(c))  =>  tree.isSatisfiedBy(candidate)
#      Same tree: Python filter, SQL WHERE (toSql), Elasticsearch (toEs): translation.
#
# Mermaid:
mermaid_spec = """
classDiagram
    class Specification {
        <<interface>>
        +isSatisfiedBy(candidate) bool
        +and(other) Specification
        +or(other) Specification
        +not() Specification
    }
    class LeafSpecification {
        +isSatisfiedBy(candidate)
    }
    class AndSpecification
    class OrSpecification
    class NotSpecification
    class Repository {
        +find(spec)
    }
    Specification <|.. LeafSpecification
    Specification <|.. AndSpecification
    Specification <|.. OrSpecification
    Specification <|.. NotSpecification
    AndSpecification o--> "2" Specification
    OrSpecification o--> "2" Specification
    NotSpecification o--> "1" Specification
    Repository ..> Specification : uses
"""
print(mermaid_spec.strip().splitlines()[0])            # Output: classDiagram

# Flow:  spec = A & (B | ~C)  ->  spec.isSatisfiedBy(x)  ->  A.isSatisfiedBy(x) and (B... or not C...)
#        repository.find(spec) -> memory filter | spec.to_sql() | spec.to_es()


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Rule ek naam wala, reusable object: duplicate conditions khatam (DRY), business ki bhasha me
#   2. Combinable (and/or/not): naye rules purane tukdon se (combinations ka explosion nahi)
#   3. Ek rule kai jagah: filtering, validation, DB query, search, authorization (consistent)
#   4. Alag se test: har chhota rule ek unit test
#   5. Explain/reasons ("kyun fail hua") aasan (compliance, UX)
#   6. Rules runtime/config/data se (admin UI, JSON)
#   7. Domain logic domain layer me (repository/service me nahi bikhra) (DDD)
#
# --- Nuksan ---
#   1. Boilerplate: har rule ke liye class (chhote project me over-engineering)
#   2. Performance: in-memory evaluation bade data par dheema; DB translation ke liye extra kaam (to_sql) aur leaky abstraction
#   3. `and`/`or`/`not` overload nahi hote: galti se silent galat rule
#   4. Operator precedence/brackets ka dhyan (& | ~)
#   5. Spec tree gehra ho to debug/print mushkil (repr zaruri)
#   6. DB/ES translation me semantics ka farak (NULL logic, case sensitivity, collation)
#   7. Rules ka explosion (naming/organization) bina discipline ke
#
# --- Kab USE karein ---
#   [ok] Business rules/conditions kai jagah repeat ho rahe aur combine hote hain (filter, validate, query)
#   [ok] Rules runtime pe user/admin/config se jude jaate
#   [ok] "Kyun nahi mila / reject hua" batana zaroori (eligibility, validation)
#   [ok] DDD: repository.find(spec), domain rules ko object banana
#   [ok] Ek hi rule Python filter aur database/search dono me chahiye
#
# --- Kab NAHI karein ---
#   [x] 2-3 simple conditions, ek hi jagah -> seedha if / lambda / list comprehension
#   [x] Sirf ek algorithm chunna hai (haan/na nahi) -> Strategy
#   [x] Rule text me aata aur arbitrary grammar hai -> Interpreter / parser (file 56)
#   [x] Rule ko DB me hi evaluate karna hai aur ORM kaafi (Django Q, SQLAlchemy and_/or_) -> wahi use karo
#   [x] Bahut bade data par sirf Python-side filter -> database query / vectorized (pandas/numpy)
#   [x] Rule ka behaviour True/False nahi (result/transform) -> Strategy/Visitor


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. `spec1 and spec2` likhna (silent galat): `&`/`|`/`~` ya explicit and_()/or_()/not_()
#   2. Precedence bhool jana (`a | b & c`): bracket lagao
#   3. Spec me state/side-effect (pure nahi): same input alag output, test/parallel dikkat
#   4. Bade data par in-memory filter (slow): DB/search me translate
#   5. SQL translation me values string-concat karna (SQL injection): parameters (`?`)
#   6. Chhote rule ke liye bhaari class hierarchy (lambda/FnSpec/FieldSpec kaafi)
#   7. Spec ko True/False ke alawa kaam dena (transform/IO): pure boolean rakho
#   8. Rule ka naam business ki bhasha me na rakhna (Spec1, Spec2): IS_PREMIUM, ELIGIBLE jaise naam
#   9. AND me mehenga rule pehle rakhna (short-circuit ka fayda gaya)
#  10. NOT ke saath NULL/None semantics bhoolna (DB me NOT (x < 5) NULL ko match nahi karta)
#  11. Rules ka explain/reasons na rakhna jab user ko batana zaroori (generic "invalid")
#  12. Specification aur Strategy/Interpreter ko ek samajhna
#
# Interview Q&A:
#   Q1. Specification pattern kya hai?
#       A: Business rule ko ek naam wale, combinable (and/or/not) object me encapsulate karna jo is_satisfied_by(candidate)
#          se True/False deta; filtering, validation, query me reuse.
#
#   Q2. Kab use karte hain?
#       A: Jab same business rules kai jagah duplicate hon aur combine hon, ya runtime/config se rules judne hon:
#          eligibility, product filters, access policy, repository queries.
#
#   Q3. Specification aur Strategy me farak?
#       A: Strategy ek algorithm swap karta (koi bhi result). Specification boolean rule hai jo and/or/not se combine
#          hota; candidate ko haan/na.
#
#   Q4. Specification aur Composite me rishta?
#       A: And/Or/Not composite specs, leaf specs; spec tree Composite hai.
#
#   Q5. Specification aur Interpreter me rishta?
#       A: Specification Interpreter ka boolean, chhota roop (And/Or/Not = non-terminal, leaf rule = terminal).
#          Text rule ke liye parser + Interpreter.
#
#   Q6. Python me `and`/`or` se combine kyun nahi karte?
#       A: Python ke and/or/not overload nahi hote (aur short-circuit se object de dete). `&`, `|`, `~`
#          (__and__, __or__, __invert__) overload karte.
#
#   Q7. Specification ko database query me kaise use karein?
#       A: Spec me to_sql() (fragment + params) ya ORM expression (Django Q, SQLAlchemy and_/or_) me translate;
#          Repository.find(spec). Lakhon rows Python me load nahi.
#
#   Q8. "Kyun fail hua?" kaise batate hain?
#       A: Specs failures()/reasons return karein; And me saare child failures, Or me dono ke kaaran.
#
#   Q9. Real-world examples?
#       A: Django Q objects, SQLAlchemy and_/or_, pandas boolean masks, Elasticsearch bool query, Spring Data
#          Specification, loan eligibility, access policies (IAM/OPA), feature-flag rules.
#
#   Q10. Specification ke nuksan?
#        A: Boilerplate, `and`/`or` ka silent bug, precedence, bade data par slow in-memory, DB translation semantics.
#
#   Q11. Specification SOLID ka kaun sa principle follow karta hai?
#        A: SRP (ek rule ek class), OCP (naya rule/combo bina purana badle), DIP (client Specification abstraction par).
#
#   Q12. Python me lightweight version?
#        A: Predicate functions + and_/or_/not_ combinators, ya Spec class jo lambda wrap kare (FnSpec) operators ke saath.


# ============================================================
# Quick Comparison
# ============================================================

# Specification -> business rule combinable object (and/or/not), is_satisfied_by -> bool
# Strategy      -> algorithm swap (koi bhi result)
# Interpreter   -> text/grammar ka matlab (Specification ka bada roop)
# Composite     -> spec tree ka structure
# Chain of Resp.-> request handler chain (pehla jo handle kare)
# Predicate fn  -> Specification ka halka (function) roop
# Q objects (Django) / and_ or_ (SQLAlchemy) -> ORM me Specification
#
# Specification = "naukri ki shartein: age AND income AND (credit OR ...)"


# ============================================================
# Quick Revision
# ============================================================

# Specification
#     -> rule ek object: is_satisfied_by(candidate) -> bool; and / or / not se combinable
#
# Participants
#     -> Specification (interface), Leaf specs, Composite specs (And/Or/Not), Candidate, Repository/Client
#
# Python
#     -> operator overloading (__and__ &, __or__ |, __invert__ ~), predicate functions + and_/or_/not_, FnSpec(lambda),
#        FieldSpec(field, op, value), failures() for reasons, to_sql()/to_es() translation, JSON se build
#
# Ek rule, kai jagah
#     -> in-memory filter, validation, SQL WHERE (Repository), Elasticsearch bool
#
# Dhyan
#     -> `and`/`or` overload nahi (silent bug), precedence, short-circuit order, SQL params, NULL semantics, pure rakho
#
# Real-world
#     -> Django Q, SQLAlchemy and_/or_, pandas mask, eligibility, access policy, Spring Data Specification
#
# vs Strategy / Interpreter
#     -> boolean combinable rule vs algorithm swap vs text grammar
#
# Principles
#     -> SRP, OCP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Specification  -> "NAUKRI KI SHARTEIN: AGE AND INCOME AND (CREDIT OR ...)"
# Combine        -> "& | ~  (and/or/not nahi)"
# Rule           -> "EK NAAM WALA OBJECT, KAI JAGAH"
# Explain        -> "KYUN FAIL: failures() LIST"
# Translate      -> "PYTHON FILTER = SQL WHERE = ES BOOL"
# Precedence     -> "BRACKET LAGAO"
# Order          -> "SASTA/SELECTIVE RULE PEHLE (short-circuit)"
# Chhota         -> "LAMBDA / FnSpec KAAFI"
