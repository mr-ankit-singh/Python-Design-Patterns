# Package / Module Level Principles

# SOLID class level ke principles hain. Jab project bada hota hai (kai modules/packages),
# to unko kaise organize karein? Uske liye Robert C. Martin ke "Package Principles" hain.
# Ye 6 hain, do groups me:
#
#   Package COHESION (kaunsi classes ek package me rakhein):
#     1. REP - Reuse/Release Equivalence Principle
#     2. CCP - Common Closure Principle
#     3. CRP - Common Reuse Principle
#
#   Package COUPLING (packages ek doosre se kaise jude):
#     4. ADP - Acyclic Dependencies Principle
#     5. SDP - Stable Dependencies Principle
#     6. SAP - Stable Abstractions Principle
#
# Roadmap me 3 diye hain: SDP+SAP, ADP, CCP/CRP. Hum REP bhi dekhenge (poora picture).

'''
  1. Package / Module kya hai, kyun in principles ki zarurat
  2. ADP  - Acyclic Dependencies Principle (circular import)
  3. SDP  - Stable Dependencies Principle
  4. SAP  - Stable Abstractions Principle
  5. Stability / Abstractness ka formula (Instability metric) code me
  6. Main Sequence (Distance)
  7. CCP  - Common Closure Principle
  8. CRP  - Common Reuse Principle
  9. REP  - Reuse/Release Equivalence Principle
  10. Cohesion principles ka aapas me tension
  11. Practical Python project structure
'''


# ============================================================
# 1. Kyun zarurat
# ============================================================

# Chhote project me sab kuch ek file me chal jata hai. Bade project me (100 files):
#   - Kaunsa code kahan rakhein?
#   - Kaunsa package kis par depend kare?
#   - Ek package me badlav se kitne doosre toot'te hain?
#   - Circular imports se kaise bachein?
#
# Ye principles in sawalon ke jawab dete hain.
#
# Python me: module = .py file, package = folder (__init__.py ke saath).
# (Detail file 10 me.)


# ============================================================
# 2. ADP - Acyclic Dependencies Principle
# ============================================================

# "Packages ke dependency graph me CYCLE (chakkar) nahi hona chahiye."
#
#   Cycle (bura):   A -> B -> C -> A
#   DAG (achha):    A -> B -> C       (directed acyclic graph)
#
# Cycle ke nuksan:
#   1. Circular import error (Python me ImportError / adhoora module)
#   2. Alag alag test/release nahi kar sakte (A ko test karne ko B, C bhi chahiye)
#   3. Ek me badlav, poori cycle pe asar
#   4. Samajhna mushkil

# --- 2.1 Circular import ka demo (fake modules banake) ---
import sys
import types

def make_module(name, code):
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod

# Maan lo 2 files hain: orders.py aur customers.py, jo ek doosre ko import karti hain.
#
#   # orders.py
#   from customers import Customer      (customers ko chahiye)
#   class Order: ...
#
#   # customers.py
#   from orders import Order            (orders ko chahiye)
#   class Customer: ...
#
# Python jab orders import karta hai -> customers import hota hai -> wo wapas orders maangta hai
# (jo abhi adhoora hai) -> ImportError: cannot import name

sys.modules.pop("orders_c", None)
sys.modules.pop("customers_c", None)

try:
    # customers_c ko pehle define karne ki koshish (orders_c abhi nahi hai)
    orders_code = """
from customers_c import Customer
class Order:
    def __init__(self):
        self.customer = Customer()
"""
    customers_code = """
from orders_c import Order
class Customer:
    def make_order(self):
        return Order()
"""
    # Simulate: dono ek doosre ko import karte hain, but pehle wala adhoora hai
    stub = types.ModuleType("orders_c")
    sys.modules["orders_c"] = stub              # adhoora module (class abhi bani nahi)
    make_module("customers_c", customers_code)  # yahan 'from orders_c import Order' fail hoga
except ImportError as e:
    print("ImportError aaya (circular)")        # Output: ImportError aaya (circular)
finally:
    sys.modules.pop("orders_c", None)
    sys.modules.pop("customers_c", None)

# --- 2.2 Cycle todne ke 4 tareeke ---

# Tareeka 1: Dependency Inversion (interface/abstraction beech me, DIP, file 18)
#   orders  ->  <<interface>> CustomerLike  <-  customers
from abc import ABC, abstractmethod

class CustomerLike(ABC):                         # neutral jagah (alag module)
    @abstractmethod
    def name(self): ...

class Customer(CustomerLike):                    # customers module
    def name(self): return "Amit"

class Order:                                     # orders module (sirf interface jaanta hai)
    def __init__(self, customer: CustomerLike):
        self.customer = customer
    def describe(self):
        return f"Order of {self.customer.name()}"

print(Order(Customer()).describe())              # Output: Order of Amit

# Tareeka 2: Common code teesre module me nikalo
#   orders -> common <- customers      (common me dono ke shared types)

# Tareeka 3: Late (function ke andar) import
def get_order_class():
    from collections import OrderedDict           # import call hone par hota hai, module load pe nahi
    return OrderedDict

print(get_order_class().__name__)                # Output: OrderedDict
# Ye quick fix hai, design ki samasya nahi hatata.

# Tareeka 4: Dono ko ek module me merge karo (agar sach me itne judi hain to wo ek hi concept hain)

# --- 2.3 Cycle detect karne ka code (dependency graph) ---
def find_cycle(graph):
    """graph: {package: [dependencies]}. Cycle mile to path de, warna None."""
    visiting, visited = set(), set()
    path = []

    def dfs(node):
        if node in visiting:
            return path[path.index(node):] + [node]
        if node in visited:
            return None
        visiting.add(node)
        path.append(node)
        for dep in graph.get(node, []):
            cycle = dfs(dep)
            if cycle:
                return cycle
        visiting.remove(node)
        visited.add(node)
        path.pop()
        return None

    for n in graph:
        cycle = dfs(n)
        if cycle:
            return cycle
    return None

good = {"ui": ["services"], "services": ["models"], "models": []}
bad = {"ui": ["services"], "services": ["models"], "models": ["ui"]}

print(find_cycle(good))                          # Output: None
print(find_cycle(bad))                           # Output: ['ui', 'services', 'models', 'ui']

# Real tools: pydeps, import-linter (rules enforce karta hai), pylint (cyclic-import warning).

# --- 2.4 Layered structure jo cycle roke ---
#   api  ->  services  ->  domain  ->  (kuch nahi)
#   Rule: dependency sirf neeche ki taraf. domain koi aur layer import nahi karta.


# ============================================================
# 3. SDP - Stable Dependencies Principle
# ============================================================

# "Apne se zyada STABLE package par depend karo."
#
# Stable = jisko badalna MUSHKIL hai (kyunki bahut saare log us par depend karte hain).
#   Jis package par bahut sare packages depend karte hain -> stable (badla to sab tootenge)
#   Jo kisi par depend nahi, aur sirf doosre use par depend -> unstable (aasani se badal sakte)
#
# Real life: Ghar ki neev (foundation) stable hai (sab kuch us par tika hai, usko nahi badal sakte).
# Painting/furniture unstable hai (aasani se badal sakte ho).
# Neev painting par depend nahi karti. Painting neev par depend karti hai.
# Rule: Dependency ka arrow unstable se STABLE ki taraf.
#
#   [unstable: UI] ---> [stable: Core/Domain]       (sahi)
#   [stable: Core] ---> [unstable: UI]              (galat: stable package ko badalna padega jab UI badle)

# --- 3.1 Fan-in aur Fan-out ---
#   Fan-in  (Ca, Afferent coupling) : mere upar KITNE depend karte hain       (zyada = stable)
#   Fan-out (Ce, Efferent coupling) : main KITNE par depend karta hoon         (zyada = unstable)

# --- 3.2 Instability formula ---
#   I = Ce / (Ca + Ce)
#   I = 0  -> poori tarah STABLE   (sab mujh par depend, main kisi par nahi)
#   I = 1  -> poori tarah UNSTABLE (main sab par depend, mujh par koi nahi)
#
# SDP ka matlab: dependency A -> B tabhi sahi jab I(B) < I(A)  (B zyada stable ho)

# Code me measure karo:
def instability_report(deps):
    """deps: {package: [packages jin par ye depend karta hai]}"""
    ce = {p: len(set(d)) for p, d in deps.items()}              # Efferent: main kitno par
    ca = {p: 0 for p in deps}                                    # Afferent: mujh par kitne
    for p, targets in deps.items():
        for t in set(targets):
            ca[t] = ca.get(t, 0) + 1
    report = {}
    for p in deps:
        total = ca[p] + ce[p]
        report[p] = round(ce[p] / total, 2) if total else 0.0
    return ca, ce, report

deps = {
    "ui":       ["services", "domain"],
    "api":      ["services", "domain"],
    "services": ["domain"],
    "domain":   [],
}
ca, ce, inst = instability_report(deps)
print("Ca:", ca)             # Output: Ca: {'ui': 0, 'api': 0, 'services': 2, 'domain': 3}
print("Ce:", ce)             # Output: Ce: {'ui': 2, 'api': 2, 'services': 1, 'domain': 0}
print("I :", inst)           # Output: I : {'ui': 1.0, 'api': 1.0, 'services': 0.33, 'domain': 0.0}

# Padho:
#   domain: I=0.0  -> sabse stable (sab us par depend). Sahi: ye kisi par depend nahi karta.
#   ui, api: I=1.0 -> unstable (koi us par depend nahi, wo aasani se badal sakte hain). Sahi.
#   services: 0.33 -> beech me.
# Saare arrows unstable -> stable ki taraf (ui -> services -> domain). SDP follow ho raha hai.

# SDP check function: koi violation (stable package unstable par depend kare)?
def sdp_violations(deps):
    _, _, inst = instability_report(deps)
    bad = []
    for p, targets in deps.items():
        for t in targets:
            if inst[t] > inst[p]:                  # jis par depend kar rahe, wo zyada unstable
                bad.append((p, t, inst[p], inst[t]))
    return bad

print(sdp_violations(deps))                        # Output: []

# Galat design: domain ne ui ko import kar liya
deps_bad = {
    "ui":       ["services", "domain"],
    "services": ["domain"],
    "domain":   ["ui"],                            # stable ne unstable par depend kiya!
}
print(sdp_violations(deps_bad))
# Output: [('domain', 'ui', 0.33, 0.67)]
# Matlab: domain (I=0.33, zyada stable) ne ui (I=0.67, zyada unstable) par depend kiya -> SDP violation.
# (Saath me ye cycle bhi hai: ui -> services -> domain -> ui, yani ADP bhi toota.)

# --- 3.3 SDP ko theek karne ka tareeka: DIP ---
# Agar stable package ko unstable ki sunni padti hai, beech me interface rakho (domain me),
# unstable (ui) us interface ko implement kare.


# ============================================================
# 4. SAP - Stable Abstractions Principle
# ============================================================

# "Ek package utna ABSTRACT hona chahiye jitna wo STABLE hai."
#
# Matlab:
#   - Stable package (jis par sab depend karte hain) me zyada tar INTERFACES / abstract classes hone chahiye.
#     (Warna stable + concrete = badalna mushkil + badalne ki zarurat = problem.)
#   - Unstable package me CONCRETE code (implementation) rakhna theek hai, kyunki wo aasani se badal sakta hai.
#
# Kyun? Stable package ko badalna mushkil hai. Agar wo concrete hai to uska behaviour badalna
# (jab zarurat pade) mushkil. Agar wo abstract hai, to bina badle naye implementations extend ho sakte hain
# (OCP).
#
# Real life: Socket ka standard (abstract, stable) kabhi nahi badalta. Charger (concrete, unstable) badalte rehte hain.
#
# SAP, SDP ka partner hai:
#   SDP: dependency stable ki taraf.
#   SAP: jo stable hai wo abstract bhi ho.
# Dono milke: dependency ABSTRACT cheezon ki taraf jaye (jo DIP bhi kehta hai).

# --- 4.1 Abstractness formula ---
#   A = (abstract classes + interfaces) / (total classes)
#   A = 0 -> sab concrete
#   A = 1 -> sab abstract

import inspect
from abc import ABC, abstractmethod

def abstractness(classes):
    abstract_count = sum(1 for c in classes if inspect.isabstract(c))
    return round(abstract_count / len(classes), 2) if classes else 0.0

class Repo(ABC):
    @abstractmethod
    def save(self): ...

class Notifier(ABC):
    @abstractmethod
    def send(self): ...

class SqlRepo(Repo):
    def save(self): return "saved"

class EmailNotifier(Notifier):
    def send(self): return "sent"

print(abstractness([Repo, Notifier]))                       # Output: 1.0   (domain jaisa: sab interface)
print(abstractness([SqlRepo, EmailNotifier]))               # Output: 0.0   (infra jaisa: sab concrete)
print(abstractness([Repo, Notifier, SqlRepo, EmailNotifier]))  # Output: 0.5

# --- 4.2 Design example ---
#   domain package:       I=0 (stable)   A=1 (abstract interfaces)    -> sahi (SAP follow)
#   infrastructure:       I=1 (unstable) A=0 (concrete implementation) -> sahi
#
#   Galat: domain I=0 par A=0 (concrete aur sab us par depend) -> "Zone of Pain" (niche dekho)


# ============================================================
# 5. Main Sequence (Stability + Abstractness ka balance)
# ============================================================

# Graph: x-axis = Instability (I), y-axis = Abstractness (A).
# "Main Sequence" wo line hai jo (I=0, A=1) se (I=1, A=0) tak jati hai:  A + I = 1
#
#   A (abstract)
#   1 |  *Zone of                      
#     |   Uselessness   \              (stable + abstract: achha, par agar KOI use nahi karta to bekaar)
#     |                   \  Main Sequence (ideal)
#     |                     \
#     |  Zone of Pain         \
#   0 |________________________*________ I (unstable)
#     0                          1
#
# Zone of Pain:       I=0, A=0 -> Stable + Concrete. Badalna mushkil par badalna padta hai. (Jaise ek bada concrete utility jo sab use karte hain)
# Zone of Uselessness: I=1, A=1 -> Unstable + Abstract. Koi interface jo koi implement/use nahi karta (YAGNI).
# Achha: Main Sequence ke paas ho.
#
# Distance from main sequence:  D = |A + I - 1|    (0 ke paas = achha)

def distance(a, i):
    return round(abs(a + i - 1), 2)

print(distance(1.0, 0.0))                        # Output: 0.0    domain: ideal (stable + abstract)
print(distance(0.0, 1.0))                        # Output: 0.0    ui: ideal (unstable + concrete)
print(distance(0.0, 0.0))                        # Output: 1.0    Zone of Pain (stable + concrete)
print(distance(1.0, 1.0))                        # Output: 1.0    Zone of Uselessness

# Python me concrete stable cheezein (jaise `utils` me sab kuch) aksar Zone of Pain me hoti hain.
# Chaahe SAP ko strictly lagu karna zaruri nahi, par idea yaad rakho:
# "Jis par sab depend karte hain, use abstract aur chhota rakho."


# ============================================================
# 6. CCP - Common Closure Principle
# ============================================================

# "Jo classes EK SAATH BADALTI hain, unko EK package me rakho."
# (Package level ka SRP: ek package ka ek reason to change.)
#
# Agar ek feature change me 5 alag packages badalne pade -> galat grouping.
# Agar ek feature change me sirf ek package badle -> sahi.
#
# Bura grouping (technical layer ke hisaab se, feature kai jagah bikhra):
#   models/ (User, Order, Payment)
#   views/  (UserView, OrderView, PaymentView)
#   utils/  (...)
#   "Payment me naya field" -> models, views, utils teeno badlo.
#
# Achha grouping (feature ke hisaab se):
#   payments/ (model, view, service, tests sab saath)
#   users/
#   orders/
#   "Payment me naya field" -> sirf payments/ badla.
#
# Dono approach ke fayde-nuksan hain (layer vs feature). Chhote project me layer theek hai,
# bade project me feature-based (package by feature) behtar (CCP follow).

# Chhota demo: closure (jo saath badalti hain unko saath rakho)
project_by_layer = {
    "models": ["User", "Order", "Payment"],
    "views":  ["UserView", "OrderView", "PaymentView"],
}
project_by_feature = {
    "payments": ["Payment", "PaymentView", "PaymentService"],
    "orders":   ["Order", "OrderView", "OrderService"],
}

def packages_touched(project, feature_word):
    return [pkg for pkg, items in project.items() if any(feature_word in i for i in items)]

print(packages_touched(project_by_layer, "Payment"))        # Output: ['models', 'views']
print(packages_touched(project_by_feature, "Payment"))      # Output: ['payments']
# "Payment" badalne par layer-wise me 2 package badle, feature-wise me sirf 1. CCP feature-wise me behtar.


# ============================================================
# 7. CRP - Common Reuse Principle
# ============================================================

# "Jo classes EK SAATH REUSE hoti hain, unko ek package me rakho.
#  Aur jo classes saath reuse nahi hoti, unhe alag packages me rakho."
# (Package level ka ISP.)
#
# Matlab: Agar tumne package ki ek class use ki, to us package ki saari classes tumhare kaam ki honi chahiye.
# Warna tum faltu cheezon par depend ho jate ho (aur unke badlav se tumhe bhi release/test karna padta hai).
#
# Bura: `utils` package me email, pdf, image, date, string sab. Tumhe sirf date helper chahiye,
#       par poora utils (aur uski saari dependencies: Pillow, reportlab, smtplib) import hota hai.
#
# Achha: alag chhote packages: `dateutils`, `pdftools`, `mailtools`.

utils_big = {"utils": ["send_email", "make_pdf", "resize_image", "format_date"]}
utils_split = {
    "mailtools": ["send_email"],
    "pdftools":  ["make_pdf"],
    "imgtools":  ["resize_image"],
    "dateutils": ["format_date"],
}

def dependencies_pulled(package_map, needed):
    """needed function ke liye kitne faltu functions saath aaye."""
    for pkg, funcs in package_map.items():
        if needed in funcs:
            return [f for f in funcs if f != needed]

print(dependencies_pulled(utils_big, "format_date"))
# Output: ['send_email', 'make_pdf', 'resize_image']
print(dependencies_pulled(utils_split, "format_date"))      # Output: []

# CRP vs CCP ka tension: CCP "saath badalne wale ek package me" (package bade, kam packages),
# CRP "saath use hone wale ek package me" (package chhote, zyada packages). Balance karo.


# ============================================================
# 8. REP - Reuse/Release Equivalence Principle
# ============================================================

# "Reuse ki unit = Release ki unit."
# Jo cheez reuse hoti hai wo version, release notes, documentation ke saath ek proper package
# (release) ke roop me ho. Matlab: reusable code ko alag package bana ke version do.
#
# Python me:
#   - pyproject.toml / setup.py ke saath proper package
#   - Semantic versioning (MAJOR.MINOR.PATCH)  ->  2.1.4
#       MAJOR: breaking change | MINOR: naya feature (backward compatible) | PATCH: bug fix
#   - CHANGELOG.md
#   - Jo classes saath release hoti hain, wo saath reuse hone layak (cohesive) honi chahiye.
#
# Kyun? Agar tum internal copy-paste ya "shared folder" se reuse karte ho to koi nahi jaanta ki
# kaunsa version kahan chal raha hai.

def parse_version(v):
    major, minor, patch = (int(x) for x in v.split("."))
    return major, minor, patch

def is_breaking_upgrade(old, new):
    return parse_version(new)[0] > parse_version(old)[0]

print(parse_version("2.1.4"))                      # Output: (2, 1, 4)
print(is_breaking_upgrade("1.9.0", "2.0.0"))       # Output: True
print(is_breaking_upgrade("2.0.0", "2.3.1"))       # Output: False


# ============================================================
# 9. Cohesion principles ka aapas me tension
# ============================================================

#         REP + CCP: package bada (inclusive)
#          /\
#         /  \
#        /    \
#   CRP ------ (REP + CCP ka khinchav)
#
# - REP + CCP: "saath badalne/release hone wali cheezein ek me" -> packages bade
# - CRP: "jo saath use nahi hoti unhe alag karo" -> packages chhote
# Project ke start me CCP (develop aasani) prefer karo. Jab code reuse badhe, tab CRP/REP ki taraf.
#
# Coupling principles (ADP, SDP, SAP) hamesha follow karo.
# Cohesion principles (REP, CCP, CRP) context ke hisaab se balance karo.


# ============================================================
# 10. Practical Python project structure
# ============================================================

# Feature-based + layered, dependency neeche ki taraf:
#
#   myshop/
#   |-- pyproject.toml
#   |-- src/
#   |   `-- myshop/
#   |       |-- __init__.py
#   |       |-- domain/              <- stable, abstract (entities + interfaces)
#   |       |   |-- models.py
#   |       |   `-- ports.py         <- Protocol/ABC (OrderRepository, Notifier)
#   |       |-- services/            <- business logic (domain par depend)
#   |       |   `-- order_service.py
#   |       |-- infrastructure/      <- unstable, concrete (DB, email) ports implement karta
#   |       |   |-- sql_repo.py
#   |       |   `-- smtp_notifier.py
#   |       |-- api/                 <- unstable (FastAPI/Flask routes)
#   |       |   `-- routes.py
#   |       `-- main.py              <- composition root (sab ko jodta hai)
#   `-- tests/
#
# Dependency rules (import-linter se enforce kar sakte ho):
#   api            -> services, domain
#   services       -> domain
#   infrastructure -> domain  (ports implement karta hai)
#   domain         -> kuch nahi (na ui, na db, na framework)
#   main           -> sabko jodta hai
#
# Is structure me:
#   ADP: koi cycle nahi
#   SDP: unstable (api, infra) -> stable (domain)
#   SAP: domain me interfaces (abstract + stable)
#   CCP/CRP: features / chhote packages jab zarurat

arch = {
    "api": ["services", "domain"],
    "services": ["domain"],
    "infrastructure": ["domain"],
    "main": ["api", "services", "infrastructure", "domain"],
    "domain": [],
}
print(find_cycle(arch))                          # Output: None
_, _, ins = instability_report(arch)
print(ins["domain"], ins["main"])                # Output: 0.0 1.0
print(sdp_violations(arch))                      # Output: []


# ============================================================
# Quick Comparison
# ============================================================

# ADP  -> cycle nahi (DAG)                    -> circular import se bachao
# SDP  -> stable ki taraf depend              -> I = Ce / (Ca + Ce)
# SAP  -> stable ho to abstract bhi           -> A = abstract / total
# CCP  -> saath badalne wale ek package me    -> (package ka SRP)
# CRP  -> saath use hone wale ek package me   -> (package ka ISP)
# REP  -> reuse = release (version, changelog)
#
# Main Sequence: A + I = 1. Zone of Pain: stable + concrete. Zone of Uselessness: unstable + abstract.


# ============================================================
# Quick Revision
# ============================================================

# ADP  -> dependency graph me chakkar nahi; todo: DIP, common module, late import, merge
# SDP  -> unstable -> stable; Instability I = Ce / (Ca + Ce)
# SAP  -> abstractness = stability; domain me interfaces
# CCP  -> saath badalte hain to saath rakho (feature-wise grouping)
# CRP  -> saath reuse nahi hote to alag rakho (faltu dependency nahi)
# REP  -> reusable = versioned release


# ============================================================
# Easy Memory Trick
# ============================================================

# ADP  -> "CHAKKAR NAHI"
# SDP  -> "NEEV PAKKI, PAINT BADALTA"
# SAP  -> "PAKKA HAI TO ABSTRACT HO"
# CCP  -> "SAATH BADLE, SAATH RAKHO"
# CRP  -> "SAATH USE, SAATH RAKHO (warna alag)"
# REP  -> "REUSE = RELEASE"
# Zone of Pain -> "PAKKA PAR PATHAR"
