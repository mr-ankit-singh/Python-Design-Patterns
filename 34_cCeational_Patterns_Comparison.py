# Creational Patterns Comparison: Factory Method vs Abstract Factory vs Builder vs Prototype vs Singleton
# (+ Simple Factory, Object Pool, Lazy Init, Registry/Multiton, Dependency Injection)

# Intent (maqsad):
#   Saare creational patterns "object KAISE BANE" ke alag-alag sawaalon ka jawab hain.
#   Is file me SAME problem ko har pattern se solve karke dekhenge, side by side farak samjhenge,
#   aur seekhenge ki KAB KAUNSA pattern chunna hai.
#
# Real life: Khana milne ke alag tareeke.
#   Simple Factory   : counter par "veg/non-veg" bolo, wahi counter wala jo banata hai de deta hai
#   Factory Method   : har restaurant (subclass) apni "main dish" khud decide karta hai
#   Abstract Factory : combo meal (burger + fries + drink): poora MATCHING set ek brand ka
#   Builder          : Subway: bread, sauce, veggies ek ek karke chuno, aakhir me sandwich ready
#   Prototype        : photocopy: ready thali ki copy, thoda badlav
#   Singleton        : ghar ka ek hi pressure cooker, sab usi ko use karte hain
#   Object Pool      : office ki cabs: udhaar lo, wapas karo
#   Lazy Init        : order aane par hi banana (pehle se nahi)
#   Registry         : menu card: naam se dish dhoondho
#   DI               : thali me chutney tum khud bahar se rakh do (plate khud nahi banati)

'''
  1. Intent aur Problem (creation ke 6 sawaal)
  2. Ek hi problem, har pattern se (side by side code)
     2.1 Simple Factory
     2.2 Factory Method
     2.3 Abstract Factory
     2.4 Builder
     2.5 Prototype
     2.6 Singleton
  3. Poori comparison table
  4. Kab kaunsa? (decision guide + chaalu chooser function)
  5. Patterns ek doosre ke saath (combinations)
     5.1 Abstract Factory andar Factory Methods
     5.2 Factory + Registry (naam se object)
     5.3 Builder + Director + Prototype (preset clone)
     5.4 Singleton ki jagah DI
  6. Extra patterns: Pool, Lazy Init, Registry/Multiton, DI
  7. Python me kaun kitna lagta hai
  8. Aksar hone wale confusions (A vs B)
  9. Scenario practice (problem -> pattern)
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# Object banane ke samay 6 alag sawaal uth sakte hain. Har pattern kisi ek (ya do) ka jawab hai:
#
#   Sawaal                                              Pattern
#   ------------------------------------------------   -----------------------------------
#   1. Kaunsi CLASS banegi, ye input se decide ho?      Simple Factory
#   2. Kaunsi class banegi, ye SUBCLASS decide kare?    Factory Method
#   3. Related objects ki poori FAMILY (match karti)?   Abstract Factory
#   4. Object bahut complex, STEP BY STEP banana hai?   Builder
#   5. Existing object ko CLONE karke naya banana hai?  Prototype
#   6. Poore program me sirf EK instance chahiye?       Singleton
#   (extra)
#   7. Mehenga object REUSE karna hai?                  Object Pool
#   8. Banana LATE (jab zarurat pade)?                  Lazy Initialization
#   9. NAAM se object/class dhoondhna hai?              Registry / Multiton
#  10. Object ko dependency khud na banani pade?        Dependency Injection
#
# Galti: sab kuch ek hi pattern (ya Factory) se karna, ya pattern ka naam sunke zabardasti lagana.
# Pehle sawaal pehchano, phir pattern chuno.


# ============================================================
# 2. Ek hi problem, har pattern se
# ============================================================

# Domain: UI ke Button banane hain. Har pattern ko usi context me dekhenge.

import copy
from abc import ABC, abstractmethod
from dataclasses import dataclass

# ------------------------------------------------------------
# 2.1 Simple Factory: input (string) se class chuno
# ------------------------------------------------------------
class PrimaryButton:
    def __init__(self, label): self.label = label
    def render(self): return f"[ PRIMARY: {self.label} ]"

class DangerButton:
    def __init__(self, label): self.label = label
    def render(self): return f"[ DANGER: {self.label} ]"

def make_button(kind, label):                    # EK function, if-elif / dict
    kinds = {"primary": PrimaryButton, "danger": DangerButton}
    return kinds[kind](label)

print(make_button("primary", "Save").render())   # Output: [ PRIMARY: Save ]
print(make_button("danger", "Delete").render())  # Output: [ DANGER: Delete ]
# Sabse simple. Client "kya chahiye" string me batata hai. Naya kind = function badlo.
# (GoF ka pattern nahi, idiom hai. Python me dict of classes.)

# ------------------------------------------------------------
# 2.2 Factory Method: SUBCLASS decide kare (inheritance)
# ------------------------------------------------------------
class Dialog(ABC):
    @abstractmethod
    def create_button(self): ...                 # <- factory method

    def show(self):                              # common logic, button ka concrete naam nahi pata
        return f"Dialog -> {self.create_button().render()}"

class ConfirmDialog(Dialog):
    def create_button(self): return PrimaryButton("Confirm")

class DeleteDialog(Dialog):
    def create_button(self): return DangerButton("Delete")

print(ConfirmDialog().show())                    # Output: Dialog -> [ PRIMARY: Confirm ]
print(DeleteDialog().show())                     # Output: Dialog -> [ DANGER: Delete ]
# Kaunsa button banega ye SUBCLASS ne decide kiya. Dialog.show() ek hi, wo concrete class nahi jaanta.
# Naya dialog = nayi subclass (purana code safe).

# ------------------------------------------------------------
# 2.3 Abstract Factory: FAMILY (Button + Checkbox, match karti)
# ------------------------------------------------------------
class WinButton:
    def render(self): return "[Win Button]"
class WinCheckbox:
    def render(self): return "[Win Checkbox]"
class MacButton:
    def render(self): return "(Mac Button)"
class MacCheckbox:
    def render(self): return "(Mac Checkbox)"

class GUIFactory(ABC):
    @abstractmethod
    def create_button(self): ...
    @abstractmethod
    def create_checkbox(self): ...

class WinFactory(GUIFactory):
    def create_button(self): return WinButton()
    def create_checkbox(self): return WinCheckbox()

class MacFactory(GUIFactory):
    def create_button(self): return MacButton()
    def create_checkbox(self): return MacCheckbox()

def build_form(factory: GUIFactory):
    return f"{factory.create_button().render()} {factory.create_checkbox().render()}"

print(build_form(WinFactory()))                  # Output: [Win Button] [Win Checkbox]
print(build_form(MacFactory()))                  # Output: (Mac Button) (Mac Checkbox)
# Ek factory chuni, poora MATCHING set mila. Mix (Win button + Mac checkbox) mumkin nahi.

# ------------------------------------------------------------
# 2.4 Builder: complex object STEP BY STEP
# ------------------------------------------------------------
@dataclass(frozen=True)
class StyledButton:
    label: str
    width: int
    rounded: bool
    icon: str | None
    theme: str

    def render(self):
        icon = f"{self.icon} " if self.icon else ""
        shape = "round" if self.rounded else "square"
        return f"<{shape} {self.theme} w={self.width}> {icon}{self.label}"

class ButtonBuilder:
    def __init__(self, label):
        self._label, self._width, self._rounded, self._icon, self._theme = label, 100, False, None, "light"
    def width(self, w):      self._width = w; return self
    def rounded(self):       self._rounded = True; return self
    def icon(self, i):       self._icon = i; return self
    def theme(self, t):      self._theme = t; return self
    def build(self):
        if self._width <= 0:
            raise ValueError("width positive honi chahiye")
        return StyledButton(self._label, self._width, self._rounded, self._icon, self._theme)

btn = ButtonBuilder("Save").width(150).rounded().icon("disk").theme("dark").build()
print(btn.render())                              # Output: <round dark w=150> disk Save
print(ButtonBuilder("Cancel").build().render())  # Output: <square light w=100> Cancel
# Bahut options, naam se, step by step, build() me validation.

# ------------------------------------------------------------
# 2.5 Prototype: existing object CLONE
# ------------------------------------------------------------
template = ButtonBuilder("Template").width(200).rounded().theme("dark").build()   # ek baar tayyar
from dataclasses import replace
clone1 = replace(template, label="Yes")          # clone + label badla
clone2 = replace(template, label="No", rounded=False)
print(clone1.render())                           # Output: <round dark w=200> Yes
print(clone2.render())                           # Output: <square dark w=200> No
print(clone1 is not template)                    # Output: True
# Scratch se nahi, ready object ki copy + thoda badlav. (Mutable ho to copy.deepcopy, file 29.)

# ------------------------------------------------------------
# 2.6 Singleton: poore program me EK instance
# ------------------------------------------------------------
class ThemeManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.theme = "light"
        return cls._instance

t1, t2 = ThemeManager(), ThemeManager()
t1.theme = "dark"
print(t1 is t2, t2.theme)                        # Output: True dark
# Sab jagah wahi ek instance (global state). Python me aksar module-level object bhi kaafi (file 23).


# ============================================================
# 3. Poori comparison table
# ============================================================

# | Pattern          | Kya banata hai        | Kaise (mechanism)             | Kaun decide karta        | Naya type add karna          |
# |------------------|-----------------------|-------------------------------|--------------------------|------------------------------|
# | Simple Factory   | EK object             | if-elif / dict ek function me | Input (string/enum)      | Function badlo (OCP toota)   |
# | Factory Method   | EK object             | Inheritance (subclass override)| Subclass                | Nayi subclass (aasan)        |
# | Abstract Factory | Related objects ki FAMILY | Composition (factory object) | Factory chunne wala     | Nayi family aasan; naya product type mushkil |
# | Builder          | EK complex object     | Step by step, build()         | Client (ya Director)     | Naya step = builder me method|
# | Prototype        | Existing ka CLONE     | clone() / copy.deepcopy       | Prototype object khud    | Naya prototype register      |
# | Singleton        | EK hi instance        | Class khud control karti      | Class khud               | n/a (ek hi)                  |
#
# Extra:
# | Object Pool      | Reuse hone wale objects| acquire() / release()        | Pool                     | Pool ka size/factory badlo   |
# | Lazy Init        | Late, ek baar         | cached_property / cache       | Pehli access             | n/a                          |
# | Registry/Multiton| Naam se object/class  | dict + register               | Bahar wala register karta| Ek register line             |
# | DI               | (banata nahi) deta hai| Constructor se inject         | Composition root         | Wiring badlo                 |
#
# Ek-ek line me:
#   Simple Factory   -> "string do, object lo"
#   Factory Method   -> "subclass chune, ek cheez"
#   Abstract Factory -> "factory chuno, poora matching set"
#   Builder          -> "step by step, aakhir me build()"
#   Prototype        -> "photocopy + thoda badlav"
#   Singleton        -> "ek hi, sab share"
#   Object Pool      -> "udhaar lo, wapas do"
#   Lazy Init        -> "jab zarurat, tab banao"
#   Registry         -> "naam batao, cheez lo"
#   DI               -> "bahar se do, andar se banao mat"


# ============================================================
# 4. Kab kaunsa? (decision guide + chaalu chooser function)
# ============================================================

# Decision guide (upar se neeche sawaal puchho, pehla "haan" jo laga wahi pattern):
#
#   1. Ek hi instance poore app me zaruri hai?                       -> Singleton (par pehle module/DI socho)
#   2. Object bahut complex / bahut optional parameters / steps?     -> Builder (ya kwargs/dataclass)
#   3. Existing configured object ki copy chahiye / banana mehenga?  -> Prototype
#   4. Related objects ki FAMILY jo MATCH karni chahiye?             -> Abstract Factory
#   5. Subclass ko decide karna hai ki kaunsa ek object banega?      -> Factory Method
#   6. Bas string/config se ek class chunni hai?                     -> Simple Factory (dict)
#   7. Mehenga object baar baar reuse?                               -> Object Pool
#   8. Banana mehenga aur shayad kabhi chahiye hi nahi?              -> Lazy Init
#   9. Naam se plugins/handlers dhoondhne hain?                      -> Registry
#  10. Testing/flexibility, dependency khud na banani pade?          -> DI (zyadatar sab ke saath)

def suggest_pattern(*,
                    one_instance=False,
                    many_options_or_steps=False,
                    clone_existing=False,
                    related_family=False,
                    subclass_decides=False,
                    choose_by_name=False,
                    reuse_costly=False,
                    create_late=False,
                    register_plugins=False,
                    need_testability=False):
    picks = []
    if one_instance:           picks.append("Singleton (pehle module/DI socho)")
    if many_options_or_steps:  picks.append("Builder (ya kwargs/dataclass)")
    if clone_existing:         picks.append("Prototype")
    if related_family:         picks.append("Abstract Factory")
    if subclass_decides:       picks.append("Factory Method")
    if choose_by_name:         picks.append("Simple Factory (dict)")
    if reuse_costly:           picks.append("Object Pool")
    if create_late:            picks.append("Lazy Init (cached_property)")
    if register_plugins:       picks.append("Registry")
    if need_testability:       picks.append("Dependency Injection")
    return picks or ["Seedha constructor (koi pattern nahi chahiye)"]

print(suggest_pattern())
# Output: ['Seedha constructor (koi pattern nahi chahiye)']
print(suggest_pattern(related_family=True))
# Output: ['Abstract Factory']
print(suggest_pattern(many_options_or_steps=True, need_testability=True))
# Output: ['Builder (ya kwargs/dataclass)', 'Dependency Injection']
print(suggest_pattern(choose_by_name=True, register_plugins=True))
# Output: ['Simple Factory (dict)', 'Registry']

# Pehle sabse simple: constructor / kwargs. Jab dard aaye (if-elif badh gaye, test mushkil, copy lambi),
# tab pattern. Pattern ek dawai hai, vitamin nahi.


# ============================================================
# 5. Patterns ek doosre ke saath (combinations)
# ============================================================

# ------------------------------------------------------------
# 5.1 Abstract Factory andar Factory Methods
# ------------------------------------------------------------
# GUIFactory.create_button() = ek factory method. Kai factory methods + family = Abstract Factory.
# (section 2.3 me WinFactory.create_button() khud Factory Method hai.)
f = WinFactory()
b = f.create_button()                            # <- ye Factory Method
print(type(b).__name__)                          # Output: WinButton
print(isinstance(f, GUIFactory))                 # Output: True     (aur ye Abstract Factory)

# ------------------------------------------------------------
# 5.2 Factory + Registry (naam se object, naya type bina code badle)
# ------------------------------------------------------------
BUTTONS = {}

def register_button(name):
    def deco(cls):
        BUTTONS[name] = cls
        return cls
    return deco

@register_button("primary")
class PrimaryBtn:
    def __init__(self, label): self.label = label
    def render(self): return f"[P:{self.label}]"

@register_button("ghost")
class GhostBtn:
    def __init__(self, label): self.label = label
    def render(self): return f"[G:{self.label}]"

def create(name, label):
    return BUTTONS[name](label)                  # Simple Factory, andar Registry

print(create("ghost", "Skip").render())          # Output: [G:Skip]
print(sorted(BUTTONS))                           # Output: ['ghost', 'primary']
# if-elif nahi, naya button = ek class + @register_button. (file 32)

# ------------------------------------------------------------
# 5.3 Builder + Director + Prototype (preset clone)
# ------------------------------------------------------------
# Director/builder se ek preset ek baar banao, phir Prototype ki tarah clone karke variation:
def dark_preset():
    return ButtonBuilder("Base").theme("dark").rounded().width(180).build()

preset = dark_preset()                           # Builder se ek baar
variants = [replace(preset, label=n) for n in ("OK", "Cancel", "Retry")]    # Prototype se clone
print([v.render() for v in variants])
# Output: ['<round dark w=180> OK', '<round dark w=180> Cancel', '<round dark w=180> Retry']

# ------------------------------------------------------------
# 5.4 Singleton ki jagah DI
# ------------------------------------------------------------
class Theme:
    def __init__(self, name): self.name = name

class Page:
    def __init__(self, theme: Theme):            # inject (global nahi)
        self.theme = theme
    def render(self): return f"page in {self.theme.name}"

theme = Theme("dark")                            # composition root me EK baar
print(Page(theme).render(), Page(theme).theme is theme)      # Output: page in dark True
print(Page(Theme("light")).render())             # Output: page in light      (test me alag theme, global reset nahi)
# Ek hi instance bhi mila, global state bhi nahi. (file 33)


# ============================================================
# 6. Extra patterns: Pool, Lazy Init, Registry/Multiton, DI
# ============================================================

# Ye GoF ke 5 se alag, par roz kaam aate hain. Kis sawaal ka jawab:
#
#   Object Pool (file 30):      "banana mehenga, baar baar chahiye" -> udhaar lo/wapas do
#   Lazy Init (file 31):        "shayad chahiye hi na ho" -> pehli access par banao, cache
#   Registry/Multiton (file 32): "naam se dhoondhna" / "har key ka ek instance"
#   DI (file 33):               "dependency bahar se" -> test aasan, global nahi
#
# Chhota demo ek jagah:
from functools import cached_property
import queue

class Heavy:
    made = 0
    def __init__(self): Heavy.made += 1

class Service:
    @cached_property                              # Lazy Init
    def client(self): return Heavy()

svc = Service()
print(Heavy.made)                                 # Output: 0      (abhi banaya nahi)
svc.client; svc.client
print(Heavy.made)                                 # Output: 1      (ek baar, cache)

pool = queue.LifoQueue()                          # Object Pool (chhota; LIFO: abhi wapas kiya wahi pehle milega)
for _ in range(2): pool.put(Heavy())
a = pool.get(); pool.put(a); b = pool.get()
print(Heavy.made, a is b)                         # Output: 3 True    (pool me 2 bane; reuse hua)

import logging
print(logging.getLogger("x") is logging.getLogger("x"))   # Output: True    (Multiton / Registry)


# ============================================================
# 7. Python me kaun kitna lagta hai
# ============================================================

# Python ki khaasiyat se kai patterns chhote ho jate hain:
#
# | Pattern          | Python me kaisa dikhta hai                                      | Zarurat kitni? |
# |------------------|------------------------------------------------------------------|----------------|
# | Simple Factory   | dict of classes (class first-class object hai)                   | Bahut aam      |
# | Factory Method   | @classmethod (alternative constructor), subclass override        | Aam            |
# | Abstract Factory | dataclass kit / module namespace / ABC (family)                  | Kabhi kabhi    |
# | Builder          | keyword args + defaults + dataclass; fluent builder jab step ho  | Kam (kwargs kaafi) |
# | Prototype        | copy.copy / copy.deepcopy / dataclasses.replace (built-in)       | Built-in       |
# | Singleton        | module-level object (module ek baar import hota hai)             | Kam (module kaafi) |
# | Object Pool      | queue.Queue + contextmanager; ThreadPoolExecutor, DB pools       | Library me     |
# | Lazy Init        | @cached_property, functools.cache, generators                    | Bahut aam      |
# | Registry         | module dict + decorator / __init_subclass__                      | Aam (plugins)  |
# | DI               | constructor args + default args; container sirf bade app me      | Bahut aam      |
#
# Tarika: pehle kwargs/dataclass/dict/module jaisi Python ki apni cheezein, phir pattern ka poora code.

# Alternative constructor = Factory Method ka Pythonic roop (@classmethod):
class Temperature:
    def __init__(self, kelvin): self.kelvin = kelvin

    @classmethod
    def from_celsius(cls, c): return cls(c + 273.15)

    @classmethod
    def from_fahrenheit(cls, f): return cls((f - 32) * 5 / 9 + 273.15)

print(round(Temperature.from_celsius(25).kelvin, 2))         # Output: 298.15
print(round(Temperature.from_fahrenheit(212).kelvin, 2))     # Output: 373.15
# (dict.fromkeys, datetime.fromtimestamp, int.from_bytes, Path.home() sab isi tarah ke hain.)

# Module = Singleton: config.py me `settings = Settings()`, har jagah `from config import settings`.
import sys
print(sys.modules["copy"] is copy)                # Output: True    (module ek baar load, sab share)


# ============================================================
# 8. Aksar hone wale confusions (A vs B)
# ============================================================

# ------------------------------------------------------------
# 8.1 Factory Method vs Abstract Factory
# ------------------------------------------------------------
#   Factory Method  : EK product, INHERITANCE (subclass decide kare), ek method
#   Abstract Factory: product ki FAMILY, COMPOSITION (factory object), kai methods
#   Test: "kitne alag product types banane hain jo MATCH karne chahiye?"  ek -> FM, kai -> AF
#   Mix: AF ka har create_xxx() aksar FM hota hai.

# ------------------------------------------------------------
# 8.2 Builder vs Abstract Factory
# ------------------------------------------------------------
#   Builder         : EK complex object, KAI STEPS me, aakhir me build() se
#   Abstract Factory: KAI related objects, har ek ek call me, turant
#   Test: "ek bada object step by step?" -> Builder. "alag alag objects ka matching set?" -> AF.

# ------------------------------------------------------------
# 8.3 Prototype vs Factory
# ------------------------------------------------------------
#   Factory  : CLASS se naya object (constructor chalta hai)
#   Prototype: existing INSTANCE ko clone (constructor aksar nahi chalta, state saath aati hai)
#   Test: "configured object ki copy chahiye jise constructor se dobara banana mushkil?" -> Prototype.

# ------------------------------------------------------------
# 8.4 Singleton vs Multiton vs Static class vs Module
# ------------------------------------------------------------
#   Singleton : ek instance, lazily ban sakta hai, interface/inheritance mil sakti hai
#   Multiton  : har key ka ek instance (getLogger(name))
#   Static class / sirf classmethods : instance hi nahi, state class me
#   Module    : Python me sabse simple Singleton (import ek baar)
#   Singleton ka khatra: global state -> test mushkil, hidden dependency => DI behtar (file 33).

# ------------------------------------------------------------
# 8.5 Object Pool vs Singleton vs Flyweight vs Prototype
# ------------------------------------------------------------
#   Pool      : N objects, ek time par ek client ke paas (exclusive), phir wapas
#   Singleton : 1 object, sab SAATH share karte hain
#   Flyweight : bahut chhote immutable objects SHARE (memory bachane ke liye)
#   Prototype : naye clone banate hain (reuse nahi, copy)

# ------------------------------------------------------------
# 8.6 Lazy Init vs Object Pool
# ------------------------------------------------------------
#   Lazy Init : ek baar, late, phir cache. (value/object ek hi, kabhi wapas nahi karte)
#   Pool      : kai, udhaar/wapas ke saath, concurrency limit.

# ------------------------------------------------------------
# 8.7 Registry vs Service Locator vs DI
# ------------------------------------------------------------
#   Registry        : naam -> cheez ka store (plugins, handlers); factory ke saath "string se object"
#   Service Locator : class global registry se khud maangti hai (chhupi dependency, anti-pattern)
#   DI              : dependency constructor se aati hai (dikhti hai, test aasan)

# ------------------------------------------------------------
# 8.8 Builder vs Fluent interface vs kwargs
# ------------------------------------------------------------
#   Fluent interface : style (method chaining), sirf `return self`. Builder ke alawa bhi hota hai (pandas).
#   Builder          : pattern (steps + build() + validation + alag representation)
#   kwargs/dataclass : Python me aksar Builder ki zarurat ko khatam kar dete hain (file 28 section 5).


# ============================================================
# 9. Scenario practice (problem -> pattern)
# ============================================================

# Har scenario ka jawab, aur kyun. (assert se verify.)

scenarios = [
    ("PDF/CSV/JSON export, format string se aata hai",                         "Simple Factory (dict) + Registry"),
    ("Framework me user ki class decide kare ki kaunsa Parser bane",           "Factory Method"),
    ("Windows/Mac/Linux ke widgets match karne chahiye",                       "Abstract Factory"),
    ("HTTP request: headers, params, body, timeout, retries (kai optional)",   "Builder"),
    ("Game me 1000 similar enemies, setup mehenga",                            "Prototype"),
    ("App-wide config, ek hi, sab padhein",                                    "Singleton (module) / DI"),
    ("DB connections, limit 10, baar baar use",                                "Object Pool"),
    ("ML model, startup tez chahiye, shayad use na ho",                        "Lazy Init"),
    ("Plugins pip install karte hi mil jayein, naam se chalayein",             "Registry (entry points)"),
    ("Service ko test me fake email sender dena hai",                          "Dependency Injection"),
    ("getLogger(name): har naam ka ek hi logger",                              "Multiton"),
]
answers = {s: a for s, a in scenarios}
for s, a in scenarios:
    print(f"{s}\n    -> {a}")
# Output: (har scenario ke neeche uska jawab)
assert answers["Windows/Mac/Linux ke widgets match karne chahiye"] == "Abstract Factory"
assert len(scenarios) == 11
print(len(scenarios), "scenarios")                # Output: 11 scenarios

# Trick wale scenarios (pattern ki zarurat NAHI):
#   - Ek class ke 3 fields hain, sab required                       -> seedha __init__ / dataclass
#   - Bas ek function me Python dict se class chun leni hai         -> Simple Factory kaafi, Abstract Factory overkill
#   - Config ek hi file, sirf padhni hai                            -> module-level constant
#   - Chhota script, dependency 1-2                                 -> constructor args, container nahi


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Factory Method aur Abstract Factory ko ek samajhna (ek product vs family)
#   2. Builder ko Abstract Factory samajhna (step by step vs ek call me family)
#   3. Singleton ko "global variable" ki tarah har jagah thoos dena (DI/module se behtar)
#   4. Prototype me shallow copy karke mutable fields share kar dena (deepcopy, file 29)
#   5. Chhote object ke liye Builder/Abstract Factory (kwargs/dict kaafi tha)
#   6. Pool me reset/release bhool jana (leak, stale state, file 30)
#   7. Lazy init ko thread-safe na banana, ya fail-fast ki jagah late error (file 31)
#   8. Registry me duplicate key par chupchap overwrite (file 32)
#   9. Service Locator ko DI samajhna (chhupi dependency)
#   10. Patterns ka naam rattna par SAWAAL na pehchanna (pehle problem, phir pattern)
#   11. Kai patterns ek saath bina zarurat ke (over-engineering)
#   12. Factory ke andar business logic daalna (factory sirf banaye)
#
# Interview Q&A:
#   Q1. Creational patterns kya hain? Kaun kaun se?
#       A: Object creation ka tareeka alag/flexible karne wale patterns. GoF ke 5: Singleton, Factory Method,
#          Abstract Factory, Builder, Prototype. Extra: Simple Factory, Object Pool, Lazy Init, Registry, DI.
#
#   Q2. Factory Method vs Abstract Factory?
#       A: Factory Method ek product, inheritance se (subclass decide). Abstract Factory related products ki
#          family, composition se (factory object), match ki guarantee ke saath.
#
#   Q3. Builder vs Factory?
#       A: Factory ek call me object deta hai. Builder complex object step by step banata hai aur build() par
#          validated result deta hai.
#
#   Q4. Prototype kab, Factory kab?
#       A: Factory: class se naya. Prototype: existing configured object ki copy (banana mehenga / setup lamba).
#
#   Q5. Singleton ke nuksan? Alternative?
#       A: Global state, test mushkil, hidden dependency, thread-safety. Alternative: module-level object ya
#          DI se ek instance inject karna.
#
#   Q6. Kaunsa pattern kab? (short)
#       A: Family match -> Abstract Factory; step by step -> Builder; clone -> Prototype; ek instance ->
#          Singleton; subclass decide -> Factory Method; string se class -> Simple Factory.
#
#   Q7. Python me kaun se patterns ki zarurat kam padti hai, kyun?
#       A: Singleton (module), Builder (kwargs/dataclass), Prototype (copy module), Simple/Factory (dict,
#          classmethod), kyunki Python me first-class classes/functions, defaults aur modules hain.
#
#   Q8. Abstract Factory aur Factory Method me kya common hai?
#       A: Dono creation ko client se alag karte hain. Abstract Factory ke andar aksar Factory Methods hote hain.
#
#   Q9. Dependency Injection creational pattern hai?
#       A: Technically nahi, par creation ka alternative: dependency khud banane ki jagah bahar se milti hai,
#          jisse Singleton/Factory ki jagah ya unke saath use hota hai.
#
#   Q10. Kai patterns ek saath kab?
#        A: Abstract Factory + Factory Methods, Factory + Registry (plugins), Builder + Director,
#           Prototype Registry + Builder (preset), DI + Factory (factory inject).
#
#   Q11. Pehla qadam kya ho jab "pattern chahiye" lage?
#        A: Pehle simple constructor/kwargs. Jab dard (if-elif, test mushkil, lambi copy) aaye tab pattern.
#
#   Q12. Singleton aur Object Pool me farak?
#        A: Singleton 1 instance sab share; Pool me N instances, ek time par ek client ke paas, phir wapas.


# ============================================================
# Quick Comparison
# ============================================================

# Simple Factory   -> string/config se EK class chuno (function)
# Factory Method   -> SUBCLASS decide kare, EK product
# Abstract Factory -> FACTORY object, product ki FAMILY, sab match
# Builder          -> EK complex object STEP BY STEP, build()
# Prototype        -> existing CLONE
# Singleton        -> EK hi instance
# Object Pool      -> N udhaar/wapas
# Lazy Init        -> late + cache
# Registry         -> naam -> cheez
# DI               -> bahar se do


# ============================================================
# Quick Revision
# ============================================================

# Pehchano sawaal:
#     ek class chuno (input)        -> Simple Factory
#     subclass decide kare          -> Factory Method
#     poori matching family         -> Abstract Factory
#     complex, step by step         -> Builder
#     existing ki copy              -> Prototype
#     ek hi instance                -> Singleton (module/DI behtar)
#     mehenga reuse                 -> Pool
#     late banao                    -> Lazy
#     naam se dhoondho              -> Registry
#     dependency bahar se           -> DI
#
# Python: kwargs/dataclass (Builder), copy (Prototype), module (Singleton), dict/classmethod (Factory)
# Rule: pehle simple, pattern tab jab dard ho


# ============================================================
# Easy Memory Trick
# ============================================================

# Simple Factory   -> "STRING DO, OBJECT LO"
# Factory Method   -> "SUBCLASS CHUNE, EK CHEEZ"
# Abstract Factory -> "POORA SET, MATCHING"
# Builder          -> "STEP BY STEP, build() PE READY"
# Prototype        -> "PHOTOCOPY + THODA BADLAV"
# Singleton        -> "EK HI, SAB SHARE"
# Pool             -> "UDHAAR LO, WAPAS DO"
# Lazy             -> "JAB ZARURAT, TAB BANAO"
# Registry         -> "NAAM BATAO, CHEEZ LO"
# DI               -> "BAHAR SE DO"
# Aakhri rule      -> "PEHLE SAWAAL, PHIR PATTERN"
