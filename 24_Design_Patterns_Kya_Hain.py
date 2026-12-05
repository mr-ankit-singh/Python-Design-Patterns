# Design Patterns Kya Hain (Introduction)

# Is file me design patterns ki neev (foundation) hai. Asli patterns (Singleton, Factory, Observer...)
# aage ki files me detail me aayenge. Yahan hum samjhenge:
#   - Pattern kya hota hai, kyun bana
#   - Pattern ke parts
#   - 23 GoF patterns ki list (3 categories)
#   - Pattern vs Idiom vs Architecture
#   - Kab pattern lagayein, kab nahi (over-engineering)
#   - Python me kaunse GoF patterns ki zarurat kam hai (function/module/decorator)

'''
  1. Design Pattern ki definition (reusable solution to a common problem)
  2. Pattern ka itihaas (Alexander -> GoF)
  3. Pattern ke parts (Name, Problem, Solution, Consequences)
  4. Pattern categories (Creational, Structural, Behavioral) + 23 GoF patterns
  5. Patterns vs Idioms vs Architecture (+ Algorithm, Principles)
  6. Pattern kyun seekhein (fayde)
  7. Kab pattern use karein, kab nahi (over-engineering se bachna)
  8. Pattern ko galat use karne ke examples (anti-patterns)
  9. Python me kaun se GoF patterns ki zarurat kam hai
  10. Pattern kaise choose karein (process)
  11. Roadmap aage ka (kaunsa pattern kab padhna)
'''


# ============================================================
# 1. Design Pattern ki definition
# ============================================================

# DESIGN PATTERN = software design me baar baar aane wali ek COMMON PROBLEM ka
# REUSABLE, TESTED SOLUTION (template/blueprint). Ye ready code nahi, ek "soch ka nuskha" hai.
#
# Real life: Ghar banane wale architect ke paas ready-made "design patterns" hote hain:
#   "Ghar me hawa ke liye cross-ventilation (do kheedkiyan aamne-saamne)".
# Har ghar alag hai, par ye idea har jagah kaam karta hai.
#
# Pattern ready-made library (jaise `import requests`) nahi hai.
# Library = code jo import karke use karte ho.
# Pattern = tareeka/structure jo tum APNE code me khud implement karte ho.
#
# Example problem: "Poore program me sirf ek hi database connection object hona chahiye."
# Ye problem bahut jagah aati hai. Iska common solution = Singleton pattern.
# Pehle logon ne alag alag tareeke se kiya, phir ek achha tareeka naam ke saath likh diya gaya.

# Pattern ek "shared vocabulary" bhi hai. Team me:
#   "Yahan Observer laga do"   (10 line samjhane ki jagah 3 shabd)
# Dono developers turant samajh jate hain.


# ============================================================
# 2. Itihaas (history)
# ============================================================

# 1977: Christopher Alexander (architect) ne building/town design ke liye "pattern language" likhi.
# 1987: Kent Beck & Ward Cunningham ne usko software me use karna shuru kiya.
# 1994: "Design Patterns: Elements of Reusable Object-Oriented Software" book aayi.
#       Authors: Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides.
#       Ye 4 log "Gang of Four" (GoF) kehlaye. Unhone 23 patterns document kiye.
# Aaj bhi "Design Patterns" ka matlab aksar yehi GoF ke 23 patterns hote hain.
# Baad me aur patterns bane: Dependency Injection, Repository, MVC, Circuit Breaker, CQRS,
# Event Sourcing, etc. (enterprise/architectural patterns).
#
# Dhyan: GoF patterns C++/Smalltalk ke zamane (OOP language ki limits) ke hisaab se bane the.
# Python me kai patterns language ke features me hi built-in hain (topic 9).


# ============================================================
# 3. Pattern ke parts (Name, Problem, Solution, Consequences)
# ============================================================

# Har pattern ko 4 hisson me describe kiya jata hai (GoF book me aur bhi detail hai):
#
#  1. NAME (naam)
#     Ek chhota, yaad rakhne layak naam. Team ki bhasha ban jata hai. e.g. "Observer".
#
#  2. PROBLEM (samasya)
#     Kab lagana hai? Kis situation me? Kaunsa dard (pain) hai?
#     e.g. "Ek object badle to uspar nirbhar kai objects ko apne aap pata chalna chahiye,
#           bina unhe ek doosre se tight jode."
#
#  3. SOLUTION (hal)
#     Classes/objects ka structure, unke rishte, zimmedariyan, aur unka baat karne ka tareeka.
#     Ye ABSTRACT hota hai (tumhari language/situation ke hisaab se implement karna padta hai).
#
#  4. CONSEQUENCES (nateeje / trade-offs)
#     Fayde AUR nuksan. Flexibility badhi par complexity badhi? Memory/speed pe asar?
#     (Ye hissa sabse zyada ignore hota hai, par sabse zaruri hai.)
#
# GoF book me ye bhi hote hain: Intent, Also Known As, Motivation, Applicability,
# Structure (UML), Participants, Collaborations, Implementation, Sample Code, Known Uses, Related Patterns.
#
# Is course me hum har pattern ko is format me padhenge:
#   Intent -> Problem -> Bina pattern ka code -> Pattern ke saath code -> UML -> Fayde/Nuksan -> Python me alternative

# --- Chhota demo: Pattern ko code me bata dete hain (Observer ke example se) ---
pattern_card = {
    "name": "Observer",
    "problem": "Ek object ki state badle to dusre objects ko automatically khabar milni chahiye, tight coupling ke bina",
    "solution": "Subject apne observers ki list rakhta hai, badlav par sabko notify() karta hai",
    "consequences": {
        "pros": ["Loose coupling", "Naye observers runtime pe add/remove"],
        "cons": ["Notification ka order guaranteed nahi", "Memory leak (observer remove na kiya to)"],
    },
}
print(pattern_card["name"], "->", pattern_card["consequences"]["pros"][0])
# Output: Observer -> Loose coupling


# ============================================================
# 4. Pattern categories (Creational, Structural, Behavioral)
# ============================================================

# GoF ke 23 patterns 3 categories me bante hain, unke MAQSAD ke hisaab se:
#
#   CREATIONAL (5)  -> Object BANANE ka tareeka       ("kaise banau?")
#   STRUCTURAL (7)  -> Objects/Classes ko JODNE ka tareeka ("kaise judein?")
#   BEHAVIORAL (11) -> Objects ke BEECH baat-cheet aur zimmedari ("kaise baat karein?")

patterns = {
    "Creational": {
        "Singleton":        "Poore program me sirf ek hi object",
        "Factory Method":   "Object banane ka kaam subclass ko do",
        "Abstract Factory": "Related objects ke poore family ek saath banao",
        "Builder":          "Complex object step by step banao",
        "Prototype":        "Existing object ki copy (clone) se naya banao",
    },
    "Structural": {
        "Adapter":   "Incompatible interface ko compatible banao",
        "Bridge":    "Abstraction aur implementation ko alag karo",
        "Composite": "Tree jaisa structure (part-whole), single aur group ek jaise",
        "Decorator": "Object me runtime pe naya behaviour joro",
        "Facade":    "Complex system ke saamne ek simple darwaza",
        "Flyweight": "Bahut saare objects ka common data share karke memory bachao",
        "Proxy":     "Kisi object ka representative (control access, lazy, cache)",
    },
    "Behavioral": {
        "Chain of Responsibility": "Request ek ke baad ek handlers se guzre",
        "Command":                 "Request ko object bana do (undo, queue, log)",
        "Interpreter":             "Language/grammar ka interpreter banao",
        "Iterator":                "Collection ke elements ek ek karke bina andar dikhaye",
        "Mediator":                "Objects ke beech baat-cheet ek beech wale se",
        "Memento":                 "Object ki state save/restore (undo)",
        "Observer":                "Ek badle to sabko khabar (publish-subscribe)",
        "State":                   "State badle to behaviour badle",
        "Strategy":                "Algorithm ko runtime pe badal sako",
        "Template Method":         "Algorithm ka skeleton fixed, steps subclass ke",
        "Visitor":                 "Classes badle bina naye operations jodo",
    },
}

total = 0
for category, items in patterns.items():
    print(f"{category}: {len(items)}")
    total += len(items)
print("Total:", total)
# Output:
# Creational: 5
# Structural: 7
# Behavioral: 11
# Total: 23

# --- Category ko kaise yaad rakhein ---
#   Creational  -> "C" for Create (banao)
#   Structural  -> "S" for Structure/Shape (jodo)
#   Behavioral  -> "B" for Behave/Communicate (baat karo)

# --- Scope ke hisaab se bhi 2 tarah (Class vs Object) ---
#   Class patterns  : inheritance par based, compile-time (Factory Method, Template Method, Adapter(class))
#   Object patterns : composition par based, runtime (Strategy, Observer, Decorator, ...)
# Zyada tar patterns Object patterns hain (Composition over Inheritance).

# --- Patterns ka rishta principles se ---
#   Strategy, State          -> OCP, Encapsulate what varies
#   Decorator                -> OCP, Composition over inheritance
#   Factory, Abstract Factory-> DIP, Program to interface
#   Observer                 -> Low coupling, Hollywood principle
#   Template Method          -> Hollywood principle
#   Adapter, Facade, Proxy   -> Indirection, Protected variations
#   Command                  -> SRP, Tell Don't Ask
# Matlab: Principles "KYUN", patterns "KAISE".


# ============================================================
# 5. Patterns vs Idioms vs Architecture (aur Algorithm, Principles)
# ============================================================

# Alag alag LEVEL ke concepts hain (chhote se bade tak):
#
#   IDIOM  <  DESIGN PATTERN  <  ARCHITECTURAL PATTERN
#   (ek line / language level)  (class/object level)   (poore system level)
#
# --- IDIOM (language-specific chhota tareeka) ---
#   Ek particular language ka "lokal muhavra". Chhota, ek-do line.
#   Python idioms:
#     for i, x in enumerate(items)       # index + value
#     a, b = b, a                        # swap
#     with open(...) as f:               # resource safai
#     [x*x for x in nums]                # comprehension
#   Ye kisi aur language me kaam nahi karte (ya alag dikhte hain).

nums = [1, 2, 3]
print([n * n for n in nums])                   # Output: [1, 4, 9]   (Python idiom)

# --- DESIGN PATTERN (design level, language-independent idea) ---
#   Kuch classes/objects ka structure jo ek design problem solve kare.
#   Language-independent (Java, C#, Python sab me lagu), par implement alag dikhta hai.
#   Chhote se medium level: kuch classes ke beech.

# --- ARCHITECTURAL PATTERN (poore system ka structure) ---
#   Application kaise banega, major components kaise jude.
#   Layered (3-tier), MVC, MVVM, Microservices, Event-driven, Hexagonal/Clean, Pub-Sub, CQRS, Monolith.
#   Bada scale: poora system ya subsystem.

# Comparison table:
#
# | Level           | Scope          | Example                     |
# |-----------------|----------------|-----------------------------|
# | Principle       | soch/rule      | SOLID, DRY                  |
# | Idiom           | 1-2 line       | enumerate, comprehension    |
# | Design Pattern  | kuch classes   | Strategy, Observer          |
# | Architecture    | poora system   | MVC, Microservices          |
#
# --- PATTERN vs ALGORITHM ---
#   Algorithm: steps ki exact list ("sorting ka kadam-dar tareeka": quicksort)
#              -> input se output, kya karna hai, step by step, nishchit.
#   Pattern  : structure ka naksha, high-level; code har baar alag ban sakta hai.
#   (Cooking recipe = algorithm. Ghar ka naksha = pattern.)
#
# --- PATTERN vs PRINCIPLE ---
#   Principle: "Kya karna chahiye" (guideline). Jaise "Loose coupling rakho".
#   Pattern  : "Is problem me kaise karein" (concrete structure). Jaise "Observer lagao".
#
# --- PATTERN vs FRAMEWORK vs LIBRARY ---
#   Library  : tum call karte ho (code reuse)
#   Framework: wo tumhe call karta hai (Hollywood Principle), flow control uske paas
#   Pattern  : sirf idea, code nahi

# --- Ek hi problem ko 3 levels pe dekho ---
# Problem: "Item ki list pe loop chalana"
#   Idiom   : for x in items:            (Python ka loop)
#   Pattern : Iterator pattern           (collection ke andar dikhaye bina traversal)
#   Arch    : Streaming pipeline / MapReduce (bade data pe)


# ============================================================
# 6. Pattern kyun seekhein (fayde)
# ============================================================

#  1. Tested solution: kisi aur ne problem pe sir khapaya, tumhe seekhne ko mil gaya.
#  2. Common vocabulary: team me chhote shabdo me design baat-cheet ("yahan Strategy lagao").
#  3. Code ka design pehchanna: bade libraries (Django, Flask, requests) ke code me patterns dikhte hain
#     (Django ORM -> Active Record, middleware -> Chain of Responsibility, signals -> Observer).
#  4. Interviews me (LLD / machine coding round) bahut poochhe jate hain.
#  5. Principles (SOLID) ko practical roop me dekhne ko milta hai.
#  6. Reuse hone layak, extend karne layak, test karne layak code.
#
# Seekhne ka sahi tareeka:
#   Pehle problem samjho (bina pattern ka code likho, dard feel karo) -> phir pattern dekho -> phir maza aata hai.
#   Pattern ko ratna nahi, "kyun bana" samjho.


# ============================================================
# 7. Kab pattern use karein, kab nahi (over-engineering se bachna)
# ============================================================

# SABSE ZARURI HISSA. Pattern ek hathiyaar hai, har kaam ke liye nahi.
#
# --- Kab USE karein ---
#   [ok] Ek hi problem baar baar aa rahi hai (if-elif ka jungle, copy-paste)
#   [ok] Code badal raha hai aur har change me kai jagah haath lagana pad raha hai
#   [ok] Naye variants aane wale hain (naya payment type, naya export format)
#   [ok] Testing mushkil hai (dependencies tight)
#   [ok] Team ko common structure chahiye
#   [ok] Pattern ka problem statement TUMHARI problem se SACH ME match karta hai
#
# --- Kab NAHI karein (over-engineering) ---
#   [x] "Shayad aage kaam aaye" (YAGNI)
#   [x] Chhota script / prototype / ek baar chalane wala code
#   [x] Problem simple hai, pattern se code 5 guna bada ho raha hai
#   [x] Pattern ko "dikhane ke liye" lagana (resume driven development)
#   [x] Team ko pattern pata hi nahi, samajhna mushkil hoga
#   [x] Python ka built-in feature (function/module/decorator) already kaam kar raha hai
#
# --- Over-engineering ka example ---
# Zarurat: "Hello <naam>" print karna.

# Over-engineered (3 pattern ek saath: Factory + Strategy + Singleton):
class GreetingStrategy:
    def greet(self, name):
        return f"Hello {name}"

class GreetingFactory:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    def create(self):
        return GreetingStrategy()

print(GreetingFactory().create().greet("Amit"))        # Output: Hello Amit

# Simple (kaafi hai):
def greet(name):
    return f"Hello {name}"

print(greet("Amit"))                                    # Output: Hello Amit

# Dono ka output same. Pehle me 12 line aur 3 concepts, doosre me 2 line.
#
# --- Golden rule ---
#   1. Pehle simple code likho.
#   2. Jab dard ho (duplication, tight coupling, naye variants) tab refactor karo, pattern lagao.
#   3. "Patterns ko code me DHUNDHO (refactor to patterns), pehle se THOPO mat."
#      (Refactoring to Patterns - Joshua Kerievsky)
#
# --- Pattern lagane se pehle 5 sawal ---
#   1. Meri asli problem kya hai?
#   2. Kya simple function/class se hal ho jayega?
#   3. Is pattern ke fayde mere case me sach me milenge?
#   4. Complexity (extra classes, indirection) ka kharcha kitna hai?
#   5. Mere teammates samajh payenge?


# ============================================================
# 8. Pattern ko galat use karne ke examples (Anti-patterns)
# ============================================================

# Anti-pattern = common "bura hal" jo achha dikhta hai par nuksan karta hai.
# (Pattern ka ulta.) Kuch famous:
#
#   God Object        : ek class sab kuch kare (SRP todta hai)           -> file 14
#   Spaghetti Code    : bina structure, sab jagah jude goto-jaisa code
#   Copy-Paste        : DRY todna
#   Golden Hammer     : "Mere paas ek hathoda hai, har cheez keel lagti hai" (ek hi pattern/tech har jagah)
#   Premature Optim.  : bina naape optimize                              -> file 20
#   Magic Numbers     : 86400 bina naam ke
#   Singleton Overuse : har cheez singleton (global state, test mushkil)
#   Over-engineering  : zarurat se zyada abstraction
#   Lava Flow         : purana mara hua code jo koi hata nahi raha (darr se)
#   Cargo Cult        : bina samjhe pattern copy kar dena ("sab karte hain")

# --- Singleton overuse ka example ---
class Config:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.debug = False
        return cls._instance

def run_a():
    Config().debug = True                  # global state chupke se badli

def run_b():
    return Config().debug

run_a()
print(run_b())                             # Output: True
# run_b ne kuch nahi badla par uska result "kahin aur" ke kaaran badal gaya. Test me ek test dusre ko bigaadta hai.
# Python me aksar module-level object ya parameter pass karna behtar hai.

# --- Golden Hammer ---
# "Mujhe Strategy aata hai, to har if-else Strategy bana dunga" (2 case wale simple if ko bhi).
def sign(n):
    if n < 0:
        return "negative"
    return "non-negative"
# Isko Strategy banane ki zarurat nahi.


# ============================================================
# 9. Python me kaun se GoF patterns ki zarurat kam hai
# ============================================================

# GoF patterns static-typed (Java/C++) languages ki limits ke hisaab se bane. Python me:
#   - Functions first-class hain (variable, argument, return)
#   - Modules khud singleton jaisa kaam karte hain
#   - Decorators, generators, duck typing, context managers built-in hain
# Isliye kai patterns ya to bahut chhote ho jate hain ya language me hi mil jate hain.
# (Peter Norvig ne dikhaya tha ki 23 me se 16 patterns dynamic languages me "invisible" ho jate hain.)

# --- 9.1 Strategy -> bas function pass karo ---
# Java: interface Strategy + kai classes.  Python:
def apply_discount(price, strategy):
    return strategy(price)

print(apply_discount(100, lambda p: p * 0.9))          # Output: 90.0
print(apply_discount(100, lambda p: p - 20))           # Output: 80

# --- 9.2 Singleton -> module ---
# config.py me variable rakho, jahan import karo wahi ek object. (Detail file 10.)
import types, sys
cfg_module = types.ModuleType("config")
cfg_module.DB_URL = "postgres://localhost"
sys.modules["config"] = cfg_module

import config as c1
import config as c2
print(c1 is c2, c1.DB_URL)                             # Output: True postgres://localhost

# --- 9.3 Iterator -> generator ---
# Java: Iterator interface, hasNext(), next() class.  Python:
def countdown(n):
    while n > 0:
        yield n
        n -= 1

print(list(countdown(3)))                              # Output: [3, 2, 1]

# --- 9.4 Decorator pattern -> @decorator syntax ---
import functools

def shout(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs).upper()
    return wrapper

@shout
def hello(name):
    return f"hello {name}"

print(hello("amit"))                                   # Output: HELLO AMIT
# (GoF Decorator pattern object wrapping hai, par Python ka @ function wrapping me kaam aa jata hai.)

# --- 9.5 Command -> callable / function ---
# Command pattern (request ko object bana do) -> Python me function ya functools.partial.
from functools import partial

def send_email(to, body):
    return f"Mail to {to}: {body}"

command = partial(send_email, "amit@x.com", "Hello")   # command object jaisa, baad me chalao
queue = [command]
print(queue[0]())                                      # Output: Mail to amit@x.com: Hello

# --- 9.6 Observer -> callbacks ki list ---
class Event:
    def __init__(self):
        self.handlers = []
    def subscribe(self, fn):
        self.handlers.append(fn)
    def emit(self, *args):
        return [h(*args) for h in self.handlers]

on_signup = Event()
on_signup.subscribe(lambda user: f"Welcome {user}")
on_signup.subscribe(lambda user: f"CRM add {user}")
print(on_signup.emit("Riya"))                          # Output: ['Welcome Riya', 'CRM add Riya']

# --- 9.7 Factory Method -> function ya class khud ---
# Python me class khud callable hai (factory ki tarah), aur dict me store kar sakte ho.
class Dog:
    def speak(self): return "Woof"
class Cat:
    def speak(self): return "Meow"

ANIMALS = {"dog": Dog, "cat": Cat}                     # factory = dict of classes

def make_animal(kind):
    return ANIMALS[kind]()

print(make_animal("cat").speak())                      # Output: Meow

# --- 9.8 Prototype -> copy module ---
import copy
original = {"items": [1, 2]}
clone = copy.deepcopy(original)
clone["items"].append(3)
print(original, clone)                                 # Output: {'items': [1, 2]} {'items': [1, 2, 3]}

# --- 9.9 Template Method -> higher-order function bhi chalega ---
def run_pipeline(setup, process, teardown):
    setup()
    result = process()
    teardown()
    return result

print(run_pipeline(lambda: None, lambda: "done", lambda: None))   # Output: done

# --- 9.10 Flyweight -> functools.cache / string interning ---
from functools import cache

@cache
def get_color(name):
    return object()                                    # ek hi object har naam ke liye share

print(get_color("red") is get_color("red"))            # Output: True

# --- 9.11 Builder -> keyword arguments / dataclass defaults ---
from dataclasses import dataclass

@dataclass
class Pizza:
    size: str = "medium"
    cheese: bool = True
    toppings: tuple = ()

print(Pizza(size="large", toppings=("olives",)))
# Output: Pizza(size='large', cheese=True, toppings=('olives',))
# Chhote cases me builder ki jagah named/default arguments kaafi hain.

# --- 9.12 Kaunse patterns Python me ABHI BHI kaam aate hain? ---
#   Adapter, Facade, Proxy, Composite, State, Mediator, Chain of Responsibility, Visitor (kam),
#   Abstract Factory (bade plugin systems), Memento, Bridge.
#   Aur har jagah jahan SOLID/DIP ke saath ABC/Protocol, Dependency Injection, Repository (architectural).

# Summary table:
python_replacement = {
    "Strategy":        "function / lambda pass karo",
    "Singleton":       "module-level object",
    "Iterator":        "generator / __iter__",
    "Decorator":       "@decorator (function wrapping)",
    "Command":         "callable / functools.partial",
    "Observer":        "callbacks ki list / signals",
    "Factory Method":  "function / dict of classes",
    "Prototype":       "copy.copy / copy.deepcopy",
    "Template Method": "higher-order function / hooks",
    "Flyweight":       "functools.cache / interning",
    "Builder":         "keyword args / dataclass defaults",
}
print(len(python_replacement))                         # Output: 11

# Dhyan: Ye matlab ye nahi ki patterns ka concept bekaar hai. Concept (problem + soch) wahi hai.
# Bas implementation Python me chhota/simple ho jata hai. Concept samajhna zaruri hai.


# ============================================================
# 10. Pattern kaise choose karein (process)
# ============================================================

# Step 1: Problem pehchano (code smell dekho)
#   - if-elif jungle (type ke hisaab se)         -> Strategy / State / Polymorphism
#   - object banana complex                      -> Factory / Builder
#   - ek object badle, kai ko khabar do          -> Observer
#   - naya behaviour bina class badle            -> Decorator
#   - purane/incompatible API se kaam            -> Adapter
#   - complex subsystem ko simple dikhana        -> Facade
#   - sirf ek instance chahiye                   -> Singleton (ya module)
#   - undo/redo, queue, log requests             -> Command / Memento
#   - tree jaisa structure                       -> Composite
#   - request kai handlers se guzre              -> Chain of Responsibility
#   - algorithm ka skeleton fixed                -> Template Method
#
# Step 2: Pattern ka Problem statement padho: "kya ye mere case se match karta hai?"
# Step 3: Simplest implementation se shuru karo.
# Step 4: Consequences dekho: fayde > nuksan?
# Step 5: Team ko batao (naam, comment).

# Chhota "smell -> pattern" lookup:
smell_to_pattern = {
    "type ke hisaab se lamba if-elif":  ["Strategy", "State", "Polymorphism"],
    "object banana complex":            ["Factory Method", "Abstract Factory", "Builder"],
    "ek badle, kai ko khabar":          ["Observer"],
    "behaviour joro bina subclass":     ["Decorator"],
    "interface match nahi":             ["Adapter"],
    "complex subsystem":                ["Facade"],
    "ek hi instance":                   ["Singleton"],
    "undo / redo":                      ["Command", "Memento"],
}
print(smell_to_pattern["ek badle, kai ko khabar"])     # Output: ['Observer']


# ============================================================
# 11. Roadmap aage ka (kaunsa pattern kab padhna)
# ============================================================

# Importance ke hisaab se (Python developer ke liye):
#
#   Pehle (sabse zyada kaam aate hain):
#     Creational : Factory Method, Singleton, Builder
#     Structural : Adapter, Decorator, Facade
#     Behavioral : Strategy, Observer, Command, Template Method, State, Iterator
#
#   Baad me:
#     Abstract Factory, Prototype, Composite, Proxy, Chain of Responsibility, Mediator, Memento
#
#   Last (kam use):
#     Bridge, Flyweight, Interpreter, Visitor
#
# Har pattern me hum ye dekhenge:
#   1. Problem (bina pattern ka code, usme dard)
#   2. Pattern ka solution (UML + code)
#   3. Python-style (function/decorator/module se)
#   4. Fayde-Nuksan
#   5. Kab lagayein / kab nahi
#   6. Real-life use (Django, Flask, stdlib me kahan hai)


# ============================================================
# Quick Comparison
# ============================================================

# Pattern       -> design problem ka reusable solution (kuch classes ka structure)
# Idiom         -> language ka chhota tareeka (enumerate, comprehension)
# Architecture  -> poore system ka structure (MVC, Microservices)
# Algorithm     -> step by step exact procedure (sorting)
# Principle     -> guideline (SOLID, DRY)
# Library       -> tum call karte ho | Framework -> wo tumhe call karta hai
#
# Creational -> banana | Structural -> jodna | Behavioral -> baat karna
# GoF = 23 patterns = 5 + 7 + 11


# ============================================================
# Quick Revision
# ============================================================

# Pattern       -> common problem ka reusable, tested solution (blueprint, code nahi)
# Parts         -> Name, Problem, Solution, Consequences
# GoF           -> 4 authors, 1994, 23 patterns (Creational 5, Structural 7, Behavioral 11)
# Pattern vs Idiom vs Architecture -> design level vs language level vs system level
# Use kab       -> problem baar baar, change mushkil, variants aane wale, testing mushkil
# Mat use kab   -> simple problem, YAGNI, prototype, built-in feature kaafi
# Python        -> function/module/decorator/generator se kai patterns chhote ho jate hain
# Golden rule   -> pehle simple, dard ho to refactor to pattern


# ============================================================
# Easy Memory Trick
# ============================================================

# Pattern        -> "PURANA TESTED NUSKHA"
# GoF            -> "CHAAR GURU, 23 NUSKHE"
# Creational     -> "BANAO"
# Structural     -> "JODO"
# Behavioral     -> "BAAT KARO"
# Idiom          -> "CHHOTA MUHAVRA"
# Architecture   -> "POORA NAKSHA"
# Over-engineer  -> "HATHODA MILA, SAB KEEL"
# Golden rule    -> "PEHLE SIMPLE, DARD HO TAB PATTERN"
