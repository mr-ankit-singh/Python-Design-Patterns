# Python Design Patterns & Principles Roadmap (Tree Structure)

> Ek-ek karke saare design patterns aur principles Python mein seekhne ka roadmap.
> **⭐ = Importance** (interview aur real kaam ke hisaab se): ⭐ = baad mein, ⭐⭐⭐ = zaroori, ⭐⭐⭐⭐⭐ = bilkul miss mat karna.
> **Level tags:** 🟢 Beginner, 🟡 Intermediate, 🟠 Advanced, 🔴 Expert
> **🐍 Pythonic note:** Kuch patterns Python mein language feature se hi mil jaate hain (jaise decorators, generators, modules). Unka alag tag diya hai.

---

# Overview (Bird's Eye View)

```bash
PYTHON DESIGN PATTERNS ROADMAP
│
├── PART A: FOUNDATION
│   ├── 1.  Prerequisites (Python OOP & Tools)
│   └── 2.  Design Principles (OOP, SOLID, DRY, KISS, YAGNI...)
│
├── PART B: GoF DESIGN PATTERNS (23)
│   ├── 3.  Creational Patterns (5 + extras)
│   ├── 4.  Structural Patterns (7 + extras)
│   └── 5.  Behavioral Patterns (11 + extras)
│
├── PART C: PYTHON-SPECIFIC & MODERN
│   ├── 6.  Pythonic Idioms (patterns jo language mein built-in hain)
│   ├── 7.  Functional Patterns in Python
│   └── 8.  Concurrency & Async Patterns
│
├── PART D: ARCHITECTURE & ENTERPRISE
│   ├── 9.  Architectural Patterns (MVC, Layered, Clean, Hexagonal...)
│   ├── 10. Domain-Driven Design (DDD)
│   ├── 11. Enterprise & Data Access Patterns
│   ├── 12. Distributed & Resilience Patterns
│   └── 13. Dependency Injection & IoC
│
├── PART E: QUALITY
│   ├── 14. Anti-Patterns & Code Smells
│   ├── 15. Refactoring to Patterns
│   └── 16. Testing Patterns & Testable Design
│
└── PART F: PRACTICE
    ├── 17. Pattern Comparisons (Confusing Pairs)
    ├── 18. Study Method (Har Pattern Kaise Seekhein)
    ├── 19. Projects Ladder
    ├── 20. Resources (Books, Sites, Repos)
    └── 21. Interview Prep & Must-Know List
```

---

# PART A: FOUNDATION

```bash
PART A
│
├── 1. Prerequisites (Python OOP & Tools) 🟢
│   ├── Python OOP Basics
│   │   ├── Classes & Objects, __init__, self ⭐⭐⭐⭐⭐
│   │   ├── Instance vs Class vs Static methods (@classmethod, @staticmethod) ⭐⭐⭐⭐⭐
│   │   ├── Class attributes vs Instance attributes ⭐⭐⭐⭐⭐
│   │   ├── Inheritance (single, multiple, MRO, super()) ⭐⭐⭐⭐⭐
│   │   ├── Polymorphism & Duck typing ⭐⭐⭐⭐⭐
│   │   ├── Encapsulation (_protected, __private, name mangling) ⭐⭐⭐⭐⭐
│   │   ├── Abstraction ⭐⭐⭐⭐⭐
│   │   └── Composition vs Inheritance ⭐⭐⭐⭐⭐
│   ├── Abstract Classes & Interfaces
│   │   ├── abc.ABC, @abstractmethod ⭐⭐⭐⭐⭐
│   │   ├── typing.Protocol (structural subtyping) ⭐⭐⭐⭐⭐
│   │   ├── ABC vs Protocol (nominal vs structural) ⭐⭐⭐⭐
│   │   └── collections.abc (Iterable, Mapping, Sequence...) ⭐⭐⭐⭐
│   ├── Dunder (Magic) Methods
│   │   ├── __str__, __repr__, __eq__, __hash__, __lt__ ⭐⭐⭐⭐⭐
│   │   ├── __call__ (callable objects) ⭐⭐⭐⭐⭐
│   │   ├── __iter__, __next__, __getitem__, __len__, __contains__ ⭐⭐⭐⭐⭐
│   │   ├── __enter__, __exit__ (context managers) ⭐⭐⭐⭐⭐
│   │   ├── __new__ vs __init__ ⭐⭐⭐⭐⭐
│   │   ├── __getattr__, __getattribute__, __setattr__ ⭐⭐⭐⭐
│   │   └── __slots__ ⭐⭐⭐⭐
│   ├── Properties & Descriptors
│   │   ├── @property (getter, setter, deleter) ⭐⭐⭐⭐⭐
│   │   └── Descriptor protocol (__get__, __set__) ⭐⭐⭐⭐
│   ├── Dataclasses & Modern Data Containers
│   │   ├── @dataclass (frozen, slots, field, post_init) ⭐⭐⭐⭐⭐
│   │   ├── NamedTuple, TypedDict ⭐⭐⭐⭐
│   │   ├── attrs, pydantic (validation) ⭐⭐⭐⭐
│   │   └── enum.Enum (aur Flag, auto) ⭐⭐⭐⭐⭐
│   ├── Functions as First-Class Objects
│   │   ├── Closures, nonlocal ⭐⭐⭐⭐⭐
│   │   ├── Decorators (function + class based, with arguments) ⭐⭐⭐⭐⭐
│   │   ├── functools (wraps, partial, lru_cache, cache, singledispatch, reduce) ⭐⭐⭐⭐⭐
│   │   └── Lambda, higher-order functions ⭐⭐⭐⭐⭐
│   ├── Iterators, Generators, Context Managers
│   │   ├── Iterator protocol ⭐⭐⭐⭐⭐
│   │   ├── Generators (yield, yield from) ⭐⭐⭐⭐⭐
│   │   ├── contextlib (contextmanager, ExitStack, nullcontext) ⭐⭐⭐⭐
│   │   └── itertools ⭐⭐⭐⭐
│   ├── Advanced OOP (baad mein)
│   │   ├── Metaclasses, type(), __init_subclass__ ⭐⭐⭐⭐
│   │   ├── Class decorators ⭐⭐⭐⭐
│   │   ├── Mixins & multiple inheritance ⭐⭐⭐⭐
│   │   └── Generics (TypeVar, Generic) ⭐⭐⭐⭐
│   ├── Type Hints & Static Analysis
│   │   ├── typing basics (Optional, Union, Callable, Literal) ⭐⭐⭐⭐⭐
│   │   ├── mypy / pyright ⭐⭐⭐⭐
│   │   └── ruff / black (code quality) ⭐⭐⭐⭐
│   ├── Modules & Packages (module = singleton jaisa) ⭐⭐⭐⭐⭐
│   ├── Memory Model (mutable vs immutable, shallow vs deep copy, references) ⭐⭐⭐⭐⭐
│   └── UML Basics (design samajhne ke liye)
│       ├── Class diagram ⭐⭐⭐⭐⭐
│       │   (association, aggregation, composition, inheritance, dependency) 
│       ├── Sequence diagram ⭐⭐⭐⭐
│       └── Tools: PlantUML, Mermaid, draw.io ⭐⭐⭐⭐
│
└── 2. Design Principles 🟢
    ├── Pillars of OOP
    │   ├── Encapsulation ⭐⭐⭐⭐⭐
    │   ├── Abstraction ⭐⭐⭐⭐⭐
    │   ├── Inheritance ⭐⭐⭐⭐⭐
    │   └── Polymorphism ⭐⭐⭐⭐⭐
    ├── SOLID Principles ⭐⭐⭐⭐⭐
    │   ├── S: Single Responsibility Principle (SRP) ⭐⭐⭐⭐⭐
    │   │   └── "Ek class ka ek hi badalne ka karan"
    │   ├── O: Open/Closed Principle (OCP) ⭐⭐⭐⭐⭐
    │   │   └── Extension ke liye open, modification ke liye closed
    │   ├── L: Liskov Substitution Principle (LSP) ⭐⭐⭐⭐⭐
    │   │   └── Subclass, parent ki jagah bina kuch tode chal sake
    │   ├── I: Interface Segregation Principle (ISP) ⭐⭐⭐⭐⭐
    │   │   └── Bade interface ki jagah chhote, focused interfaces (Protocols)
    │   └── D: Dependency Inversion Principle (DIP) ⭐⭐⭐⭐⭐
    │       └── High-level module abstraction par depend kare,concrete par nahi
    ├── General Design Principles
    │   ├── DRY (Don't Repeat Yourself) ⭐⭐⭐⭐⭐
    │   ├── KISS (Keep It Simple, Stupid) ⭐⭐⭐⭐⭐
    │   ├── YAGNI (You Aren't Gonna Need It) ⭐⭐⭐⭐⭐
    │   ├── Composition over Inheritance ⭐⭐⭐⭐⭐
    │   ├── Program to an Interface, not an Implementation ⭐⭐⭐⭐⭐
    │   ├── Encapsulate What Varies ⭐⭐⭐⭐⭐
    │   ├── Separation of Concerns ⭐⭐⭐⭐⭐
    │   ├── High Cohesion & Low (Loose) Coupling ⭐⭐⭐⭐⭐
    │   ├── Law of Demeter (Principle of Least Knowledge) ⭐⭐⭐⭐
    │   ├── Tell, Don't Ask ⭐⭐⭐⭐
    │   ├── Hollywood Principle ("Don't call us, we'll call you") ⭐⭐⭐⭐
    │   ├── Principle of Least Astonishment ⭐⭐⭐⭐
    │   ├── Favor Immutability ⭐⭐⭐⭐
    │   ├── Fail Fast ⭐⭐⭐⭐
    │   ├── Command-Query Separation (CQS) ⭐⭐⭐⭐
    │   ├── Rule of Three (refactor on 3rd duplication) ⭐⭐⭐
    │   ├── Premature Optimization is the root of all evil ⭐⭐⭐⭐
    │   └── Boy Scout Rule ⭐⭐⭐
    ├── Package / Module Level Principles
    │   ├── Stable Dependencies, Stable Abstractions ⭐⭐⭐
    │   ├── Acyclic Dependencies Principle ⭐⭐⭐⭐
    │   └── Common Closure / Common Reuse ⭐⭐⭐
    ├── GRASP Principles (overview)
    │   ├── Information Expert, Creator, Controller ⭐⭐⭐
    │   ├── Low Coupling, High Cohesion ⭐⭐⭐⭐
    │   ├── Polymorphism, Pure Fabrication, Indirection ⭐⭐⭐
    │   └── Protected Variations ⭐⭐⭐
    ├── Pythonic Principles
    │   ├── Zen of Python (import this) ⭐⭐⭐⭐⭐
    │   ├── Duck Typing ⭐⭐⭐⭐⭐
    │   ├── EAFP vs LBYL ⭐⭐⭐⭐⭐
    │   ├── "We are all consenting adults" (privacy by convention) ⭐⭐⭐⭐
    │   ├── Explicit is better than implicit ⭐⭐⭐⭐⭐
    │   ├── Flat is better than nested ⭐⭐⭐⭐
    │   └── PEP 8, PEP 20 ⭐⭐⭐⭐⭐
    └── Design Patterns Kya Hain
        ├── Pattern definition (reusable solution to a common problem) ⭐⭐⭐⭐⭐
        ├── Pattern ke parts (Name, Problem, Solution, Consequences) ⭐⭐⭐⭐
        ├── Pattern categories (Creational, Structural, Behavioral) ⭐⭐⭐⭐⭐
        ├── Patterns vs Idioms vs Architecture ⭐⭐⭐⭐
        ├── Kab pattern use karein, kab nahi (over-engineering se bachna) ⭐⭐⭐⭐⭐
        └── Python mein kaun se GoF patterns ki zaroorat kam hai (functions, modules) ⭐⭐⭐⭐⭐
```

---

# PART B: GoF DESIGN PATTERNS (23)

```bash
PART B
│
├── 3. Creational Patterns (Objects banane ke tareeke) 🟡
│   ├── Singleton ⭐⭐⭐⭐⭐
│   │   ├── Intent: class ka sirf ek instance, global access point
│   │   ├── Python tareeke
│   │   │   ├── Module-level object (sabse Pythonic) ⭐⭐⭐⭐⭐
│   │   │   ├── __new__ override ⭐⭐⭐⭐⭐
│   │   │   ├── Decorator based ⭐⭐⭐⭐
│   │   │   ├── Metaclass based ⭐⭐⭐⭐
│   │   │   └── Borg / Monostate (state share, instance alag) ⭐⭐⭐⭐
│   │   ├── Thread-safety (Lock, double-checked locking) ⭐⭐⭐⭐
│   │   ├── Problems (global state, testing mushkil, hidden dependencies) ⭐⭐⭐⭐⭐
│   │   ├── Alternatives (Dependency Injection, module) ⭐⭐⭐⭐⭐
│   │   └── Real-world: logging config, settings, DB connection pool, cache
│   ├── Factory Method ⭐⭐⭐⭐⭐
│   │   ├── Intent: object banane ka interface, subclass decide kare kaun si class
│   │   ├── Simple Factory (function / static method) ⭐⭐⭐⭐⭐
│   │   ├── Classic Factory Method (Creator + ConcreteCreator) ⭐⭐⭐⭐⭐
│   │   ├── @classmethod alternative constructors (from_json, from_dict) ⭐⭐⭐⭐⭐
│   │   ├── Registry / dict based factory ⭐⭐⭐⭐⭐
│   │   ├── Factory with decorator registration ⭐⭐⭐⭐
│   │   ├── Pythonic: classes first-class hain (factory = class / callable) ⭐⭐⭐⭐⭐
│   │   └── Real-world: datetime.fromtimestamp, dict.fromkeys, Django managers, parsers, payment gateways
│   ├── Abstract Factory ⭐⭐⭐⭐
│   │   ├── Intent: related objects ki family banana (bina concrete class bataye)
│   │   ├── Structure (AbstractFactory, ConcreteFactory, AbstractProduct, ConcreteProduct) ⭐⭐⭐⭐
│   │   ├── Python implementation (ABC / Protocol) ⭐⭐⭐⭐
│   │   ├── Factory Method vs Abstract Factory ⭐⭐⭐⭐⭐
│   │   └── Real-world: cross-platform UI themes, DB backends (Postgres / MySQL family), cloud providers
│   ├── Builder ⭐⭐⭐⭐⭐
│   │   ├── Intent: complex object step-by-step banana
│   │   ├── Classic Builder + Director ⭐⭐⭐⭐
│   │   ├── Fluent Builder (method chaining, return self) ⭐⭐⭐⭐⭐
│   │   ├── Python alternatives (keyword args, default args, dataclass, __init__) ⭐⭐⭐⭐⭐
│   │   ├── Telescoping constructor problem ⭐⭐⭐⭐
│   │   └── Real-world: query builders(SQLAlchemy), pandas method chaining, 
│   │                   HTTP request builders, test data builders
│   ├── Prototype ⭐⭐⭐⭐
│   │   ├── Intent: existing object ko clone karke naya object banana
│   │   ├── copy.copy vs copy.deepcopy ⭐⭐⭐⭐⭐
│   │   ├── __copy__ / __deepcopy__ customize ⭐⭐⭐⭐
│   │   ├── Prototype registry ⭐⭐⭐
│   │   └── Real-world: game objects, document templates, config presets
│   ├── Object Pool (extra) ⭐⭐⭐⭐
│   │   ├── Intent: mehenge objects reuse karna
│   │   ├── Implementation (queue, context manager) ⭐⭐⭐⭐
│   │   └── Real-world: DB connection pools, thread pools (ThreadPoolExecutor), HTTP session pools
│   ├── Lazy Initialization (extra) ⭐⭐⭐⭐
│   │   ├── @cached_property, functools.cache ⭐⭐⭐⭐⭐
│   │   ├── Lazy proxy ⭐⭐⭐
│   │   └── Real-world: heavy config, ML model loading, Django SimpleLazyObject
│   ├── Registry / Multiton (extra) ⭐⭐⭐⭐
│   │   └── Real-world: logging.getLogger(name), Django apps registry, plugin registration
│   ├── Dependency Injection (creation ka alternative; section 13 mein detail) ⭐⭐⭐⭐⭐
│   └── Creational Patterns Comparison ⭐⭐⭐⭐⭐
│       └── Factory Method vs Abstract Factory vs Builder vs Prototype vs Singleton
│
├── 4. Structural Patterns (Objects ko jodne ke tareeke) 🟡
│   ├── Adapter ⭐⭐⭐⭐⭐
│   │   ├── Intent: incompatible interface ko compatible banana (converter / plug adapter)
│   │   ├── Object Adapter (composition) ⭐⭐⭐⭐⭐
│   │   ├── Class Adapter (multiple inheritance) ⭐⭐⭐⭐
│   │   ├── Function-based adapter ⭐⭐⭐⭐
│   │   ├── Python: __getattr__ delegation ⭐⭐⭐⭐
│   │   └── Real-world: 3rd-party API wrappers, io.TextIOWrapper, DB drivers, payment SDKs, legacy code integration
│   ├── Decorator (pattern; Python decorators se alag concept bhi hai) ⭐⭐⭐⭐⭐
│   │   ├── Intent: object mein dynamically responsibilities add karna (wrap karke)
│   │   ├── Classic object Decorator (same interface, wrapped component) ⭐⭐⭐⭐⭐
│   │   ├── Python function decorators (@decorator) ⭐⭐⭐⭐⭐
│   │   ├── Decorators with arguments, class decorators, functools.wraps ⭐⭐⭐⭐⭐
│   │   ├── Stacking decorators (order matters) ⭐⭐⭐⭐⭐
│   │   ├── GoF Decorator vs Python @decorator (farak samajhna) ⭐⭐⭐⭐⭐
│   │   └── Real-world: logging, auth, caching, retry, timing, Flask routes, streams wrapping (gzip, buffered)
│   ├── Facade ⭐⭐⭐⭐⭐
│   │   ├── Intent: complex subsystem ke liye simple interface
│   │   ├── Implementation (ek class jo kai classes ko coordinate kare) ⭐⭐⭐⭐⭐
│   │   ├── Facade vs Adapter ⭐⭐⭐⭐
│   │   └── Real-world: requests library, subprocess.run, shutil, SDK wrappers, service layer
│   ├── Proxy ⭐⭐⭐⭐⭐
│   │   ├── Intent: kisi object ka placeholder / access controller
│   │   ├── Types
│   │   │   ├── Virtual Proxy (lazy loading) ⭐⭐⭐⭐⭐
│   │   │   ├── Protection Proxy (access control) ⭐⭐⭐⭐⭐
│   │   │   ├── Remote Proxy (network object) ⭐⭐⭐⭐
│   │   │   ├── Caching Proxy ⭐⭐⭐⭐⭐
│   │   │   └── Logging / Smart Reference Proxy ⭐⭐⭐⭐
│   │   ├── Python tools: __getattr__, __getattribute__, weakref.proxy, descriptors ⭐⭐⭐⭐
│   │   ├── Proxy vs Decorator vs Adapter ⭐⭐⭐⭐⭐
│   │   └── Real-world: unittest.mock, ORM lazy loading, multiprocessing proxies, API gateways, rate limiters
│   ├── Composite ⭐⭐⭐⭐
│   │   ├── Intent: tree structure, individual aur group ko same tarah treat karna
│   │   ├── Component, Leaf, Composite ⭐⭐⭐⭐
│   │   ├── Recursive operations ⭐⭐⭐⭐
│   │   └── Real-world: file system (folders / files), UI widgets, menus, org chart, AST nodes, HTML DOM
│   ├── Bridge ⭐⭐⭐
│   │   ├── Intent: abstraction ko implementation se alag karna (dono independently badal sakein)
│   │   ├── Abstraction + Implementor hierarchies ⭐⭐⭐
│   │   ├── Bridge vs Adapter vs Strategy ⭐⭐⭐⭐
│   │   └── Real-world: device + remote, shapes + renderers, notification type + channel, DB dialects
│   ├── Flyweight ⭐⭐⭐
│   │   ├── Intent: bahut saare similar objects ki memory bachana (shared state)
│   │   ├── Intrinsic vs Extrinsic state ⭐⭐⭐
│   │   ├── Flyweight factory / cache ⭐⭐⭐
│   │   ├── Python tools: __slots__, sys.intern, functools.lru_cache, small int / string interning ⭐⭐⭐⭐
│   │   └── Real-world: text editor characters, game particles / tiles, map markers
│   ├── Module Pattern (🐍 Python extra) ⭐⭐⭐⭐⭐
│   │   └── Module = namespace + singleton + facade
│   ├── Mixin Pattern (🐍 Python extra) ⭐⭐⭐⭐
│   │   ├── Mixin kya hai, kab (small reusable behavior) ⭐⭐⭐⭐
│   │   └── Real-world: Django class-based views mixins, serialization mixins, logging mixins
│   ├── Private Class Data, Front Controller, Extension Object (overview) ⭐⭐
│   └── Structural Patterns Comparison ⭐⭐⭐⭐⭐
│       └── Adapter vs Facade vs Proxy vs Decorator vs Bridge vs Composite
│
└── 5. Behavioral Patterns (Objects ke beech communication) 🟠
    ├── Strategy ⭐⭐⭐⭐⭐
    │   ├── Intent: algorithm ko family mein rakhna, runtime par badal sakna
    │   ├── Classic (Strategy interface + ConcreteStrategies + Context) ⭐⭐⭐⭐⭐
    │   ├── Pythonic: functions as strategies (first-class functions) ⭐⭐⭐⭐⭐
    │   ├── Strategy via dict / registry / Callable / Protocol ⭐⭐⭐⭐⭐
    │   ├── Eliminating if-elif-else chains ⭐⭐⭐⭐⭐
    │   └── Real-world: sorted(key=...), payment methods, compression algorithms, pricing / discount rules, validation rules
    ├── Observer (Publish-Subscribe) ⭐⭐⭐⭐⭐
    │   ├── Intent: ek object badle toh dependents ko automatically notify
    │   ├── Subject (Observable) + Observer ⭐⭐⭐⭐⭐
    │   ├── Pull vs Push model ⭐⭐⭐⭐
    │   ├── Callbacks / signals / event emitter ⭐⭐⭐⭐⭐
    │   ├── weakref ke saath (memory leaks se bachna) ⭐⭐⭐⭐
    │   ├── Async observers ⭐⭐⭐⭐
    │   └── Real-world: Django signals, blinker, GUI events (tkinter), event buses, notifications, reactive UIs
    ├── Command ⭐⭐⭐⭐⭐
    │   ├── Intent: request ko object bana dena (queue, log, undo)
    │   ├── Command, Invoker, Receiver, Client ⭐⭐⭐⭐⭐
    │   ├── Undo / Redo (command history stack) ⭐⭐⭐⭐⭐
    │   ├── Macro commands (composite of commands) ⭐⭐⭐⭐
    │   ├── Pythonic: callables, functools.partial, closures ⭐⭐⭐⭐⭐
    │   ├── Command Queue / Task Queue (Celery jaisa) ⭐⭐⭐⭐
    │   └── Real-world: text editor undo, CLI subcommands (argparse), job queues, transactions
    ├── Iterator ⭐⭐⭐⭐⭐ 🐍
    │   ├── Intent: collection ke elements sequentially access, bina internal structure dikhaye
    │   ├── Iterator protocol (__iter__, __next__) ⭐⭐⭐⭐⭐
    │   ├── Iterable vs Iterator ⭐⭐⭐⭐⭐
    │   ├── Generators (Python ka built-in iterator pattern) ⭐⭐⭐⭐⭐
    │   ├── itertools, lazy evaluation, infinite iterators ⭐⭐⭐⭐⭐
    │   └── Real-world: for loop, file reading, DB cursors, pagination, tree traversal
    ├── Template Method ⭐⭐⭐⭐⭐
    │   ├── Intent: algorithm ka skeleton base class mein, steps subclass mein
    │   ├── Abstract steps + hook methods ⭐⭐⭐⭐⭐
    │   ├── Hollywood Principle connection ⭐⭐⭐⭐
    │   ├── Template Method vs Strategy (inheritance vs composition) ⭐⭐⭐⭐⭐
    │   └── Real-world: unittest setUp / tearDown, Django class-based views, frameworks' lifecycle hooks, ETL pipelines
    ├── State ⭐⭐⭐⭐⭐
    │   ├── Intent: object ka behavior uski state ke hisaab se badalna
    │   ├── Context + State classes ⭐⭐⭐⭐⭐
    │   ├── State transitions, state machines ⭐⭐⭐⭐⭐
    │   ├── Python tools: Enum, dict dispatch, `transitions` library ⭐⭐⭐⭐
    │   ├── State vs Strategy ⭐⭐⭐⭐⭐
    │   └── Real-world: order lifecycle, TCP connection, traffic light, vending machine, document workflow
    ├── Chain of Responsibility ⭐⭐⭐⭐
    │   ├── Intent: request handlers ki chain se guzre, koi ek handle kare
    │   ├── Handler chain (next handler) ⭐⭐⭐⭐
    │   ├── Pipeline / Middleware style ⭐⭐⭐⭐⭐
    │   └── Real-world: logging handlers, WSGI / ASGI & Django middleware, request validation, approval workflows, event bubbling
    ├── Mediator ⭐⭐⭐⭐
    │   ├── Intent: objects ke beech direct communication ki jagah ek central mediator
    │   ├── Colleague objects + Mediator ⭐⭐⭐⭐
    │   ├── Mediator vs Observer ⭐⭐⭐⭐
    │   └── Real-world: chat room, air traffic control, UI dialog controllers, event bus
    ├── Memento ⭐⭐⭐⭐
    │   ├── Intent: object ki state save / restore (encapsulation todhe bina)
    │   ├── Originator, Memento, Caretaker ⭐⭐⭐⭐
    │   ├── Python tools: copy, pickle, dataclasses.replace ⭐⭐⭐⭐
    │   └── Real-world: undo / redo, game save points, transactions rollback, editor history
    ├── Visitor ⭐⭐⭐
    │   ├── Intent: object structure mein naye operations add karna, classes badle bina
    │   ├── Double dispatch ⭐⭐⭐⭐
    │   ├── Pythonic: functools.singledispatch, ast.NodeVisitor ⭐⭐⭐⭐⭐
    │   └── Real-world: AST processing, compilers, document exporters (PDF / HTML), tax calculators
    ├── Interpreter ⭐⭐⭐
    │   ├── Intent: language / grammar ke liye interpreter
    │   ├── Grammar → Expression classes (Terminal / NonTerminal) ⭐⭐⭐
    │   ├── Python tools: ast, re, shlex, string.Template, parsing libs ⭐⭐⭐
    │   └── Real-world: expression evaluators, rule engines, query DSLs, config languages
    ├── Null Object (extra) ⭐⭐⭐⭐
    │   ├── Intent: None checks hatane ke liye "kuch na karne wala" object
    │   └── Real-world: logging.NullHandler, contextlib.nullcontext
    ├── Specification (extra) ⭐⭐⭐⭐
    │   ├── Business rules ko combinable objects banana (and, or, not) ⭐⭐⭐⭐
    │   └── Real-world: filtering, validation, DDD queries
    ├── Event Bus / Pub-Sub / Event Emitter (extra) ⭐⭐⭐⭐⭐
    ├── Blackboard, Scheduler, Servant (overview) ⭐⭐
    └── Behavioral Patterns Comparison ⭐⭐⭐⭐⭐
        └── Strategy vs State vs Template Method, Observer vs Mediator, Command vs Strategy, CoR vs Decorator
```

---

# PART C: PYTHON-SPECIFIC & MODERN

```bash
PART C
│
├── 6. Pythonic Idioms (Patterns jo Language mein Built-in Hain) 🐍 🟡
│   ├── Patterns Python mein kaise "gayab" ho jaate hain
│   │   ├── Strategy        → first-class functions ⭐⭐⭐⭐⭐
│   │   ├── Command         → callables / partial / closures ⭐⭐⭐⭐⭐
│   │   ├── Iterator        → generators, for loop ⭐⭐⭐⭐⭐
│   │   ├── Singleton       → module-level objects ⭐⭐⭐⭐⭐
│   │   ├── Decorator       → @decorator syntax ⭐⭐⭐⭐⭐
│   │   ├── Factory         → classes are callables, classmethods ⭐⭐⭐⭐⭐
│   │   ├── Visitor         → singledispatch ⭐⭐⭐⭐
│   │   ├── Prototype       → copy module ⭐⭐⭐⭐
│   │   ├── Flyweight       → __slots__, interning ⭐⭐⭐
│   │   ├── Template Method → hooks, higher-order functions ⭐⭐⭐⭐
│   │   └── Observer        → callbacks, signals ⭐⭐⭐⭐
│   ├── Context Manager Pattern (resource management / RAII jaisa) ⭐⭐⭐⭐⭐
│   │   ├── with statement, __enter__ / __exit__ ⭐⭐⭐⭐⭐
│   │   ├── @contextmanager, ExitStack ⭐⭐⭐⭐⭐
│   │   └── Real-world: files, locks, DB transactions, temp state
│   ├── Descriptor Pattern (reusable attribute logic: validation, lazy, typed fields) ⭐⭐⭐⭐
│   ├── Metaclass Patterns (auto-registration, validation, singleton, ORM models) ⭐⭐⭐⭐
│   ├── __init_subclass__ based Plugin Registration ⭐⭐⭐⭐
│   ├── Plugin Architecture
│   │   ├── Registry via decorators / metaclass ⭐⭐⭐⭐⭐
│   │   ├── Entry points (importlib.metadata) ⭐⭐⭐⭐
│   │   ├── pluggy (pytest ka plugin system) ⭐⭐⭐⭐
│   │   └── Dynamic imports (importlib) ⭐⭐⭐⭐
│   ├── Dispatch Patterns
│   │   ├── dict dispatch (switch-case replacement) ⭐⭐⭐⭐⭐
│   │   ├── functools.singledispatch / singledispatchmethod ⭐⭐⭐⭐⭐
│   │   ├── match-case (Structural Pattern Matching, Python 3.10+) ⭐⭐⭐⭐⭐
│   │   └── Multiple dispatch (libraries) ⭐⭐⭐
│   ├── Value Object & Data Class Patterns (frozen dataclass, NamedTuple, pydantic) ⭐⭐⭐⭐⭐
│   ├── Enum as State / Constants / Strategy holder ⭐⭐⭐⭐⭐
│   ├── Protocol-based Design (duck typing with static checking) ⭐⭐⭐⭐⭐
│   ├── Caching Patterns (lru_cache, cache, cached_property, memoization) ⭐⭐⭐⭐⭐
│   ├── Property-based Encapsulation & Computed Attributes ⭐⭐⭐⭐⭐
│   ├── Sentinel Object Pattern (missing / default value markers) ⭐⭐⭐
│   ├── Mixins & Cooperative Multiple Inheritance (super() chain) ⭐⭐⭐⭐
│   ├── EAFP Error Handling Pattern & Custom Exception Hierarchies ⭐⭐⭐⭐⭐
│   ├── Generator Pipelines (lazy data processing) ⭐⭐⭐⭐⭐
│   └── Dunder-based Protocols (callable, container, numeric, context) ⭐⭐⭐⭐⭐
│
├── 7. Functional Patterns in Python 🟡
│   ├── Higher-Order Functions (map, filter, reduce, sorted key) ⭐⭐⭐⭐⭐
│   ├── Closures & Function Factories ⭐⭐⭐⭐⭐
│   ├── Partial Application & Currying (functools.partial) ⭐⭐⭐⭐
│   ├── Function Composition & Pipelines ⭐⭐⭐⭐
│   ├── Decorator Composition ⭐⭐⭐⭐
│   ├── Memoization ⭐⭐⭐⭐⭐
│   ├── Immutability & Pure Functions ⭐⭐⭐⭐⭐
│   ├── Lazy Evaluation (generators, itertools) ⭐⭐⭐⭐⭐
│   ├── Comprehensions & Generator Expressions ⭐⭐⭐⭐⭐
│   ├── Result / Either / Option (Maybe) Types ⭐⭐⭐⭐ (returns library)
│   ├── Railway-oriented Programming (overview) ⭐⭐⭐
│   ├── Monad ka idea (overview) ⭐⭐⭐
│   └── Functional vs OOP: kab kya ⭐⭐⭐⭐⭐
│
└── 8. Concurrency & Async Patterns 🟠
    ├── Basics
    │   ├── Threads vs Processes vs Asyncio (GIL ka asar) ⭐⭐⭐⭐⭐
    │   └── Race conditions, deadlocks, thread-safety ⭐⭐⭐⭐⭐
    ├── Patterns
    │   ├── Producer-Consumer (queue.Queue, asyncio.Queue) ⭐⭐⭐⭐⭐
    │   ├── Worker Pool / Thread Pool (concurrent.futures) ⭐⭐⭐⭐⭐
    │   ├── Future / Promise (concurrent.futures.Future, asyncio.Future) ⭐⭐⭐⭐⭐
    │   ├── Async / Await & Event Loop (Reactor pattern) ⭐⭐⭐⭐⭐
    │   ├── Fan-out / Fan-in, Pipeline ⭐⭐⭐⭐
    │   ├── Semaphore / Rate limiting / Throttling ⭐⭐⭐⭐
    │   ├── Read-Write Lock, Monitor Object ⭐⭐⭐
    │   ├── Double-Checked Locking ⭐⭐⭐
    │   ├── Active Object, Actor Model (overview) ⭐⭐⭐
    │   ├── Structured Concurrency (asyncio.TaskGroup) ⭐⭐⭐⭐
    │   ├── Async Context Managers & Async Iterators / Generators ⭐⭐⭐⭐
    │   └── Task Queues (Celery, RQ, Dramatiq) ⭐⭐⭐⭐⭐
    └── Thread-safe versions of patterns (Singleton, Observer, Object Pool, Lazy Init) ⭐⭐⭐⭐
```

---

# PART D: ARCHITECTURE & ENTERPRISE

```bash
PART D
│
├── 9. Architectural Patterns 🟠
│   ├── Layered Architecture (Presentation → Business → Data) ⭐⭐⭐⭐⭐
│   ├── MVC / MVT (Django) / MVP / MVVM ⭐⭐⭐⭐⭐
│   ├── Client-Server, 3-Tier ⭐⭐⭐⭐
│   ├── Hexagonal Architecture (Ports & Adapters) ⭐⭐⭐⭐⭐
│   ├── Clean Architecture (Entities, Use Cases, Interface Adapters, Frameworks) ⭐⭐⭐⭐⭐
│   ├── Onion Architecture ⭐⭐⭐⭐
│   ├── Event-Driven Architecture ⭐⭐⭐⭐⭐
│   ├── Pipes & Filters ⭐⭐⭐⭐
│   ├── Plugin / Microkernel Architecture ⭐⭐⭐⭐
│   ├── Modular Monolith ⭐⭐⭐⭐⭐
│   ├── Microservices Architecture ⭐⭐⭐⭐⭐
│   ├── Service-Oriented Architecture (SOA) ⭐⭐⭐
│   ├── Serverless Architecture ⭐⭐⭐⭐
│   ├── CQRS (Command Query Responsibility Segregation) ⭐⭐⭐⭐⭐
│   ├── Event Sourcing ⭐⭐⭐⭐
│   ├── Middleware Pattern (WSGI / ASGI, Django, FastAPI, Flask) ⭐⭐⭐⭐⭐
│   ├── Broker / Message Bus ⭐⭐⭐⭐
│   ├── Master-Slave / Leader-Follower ⭐⭐⭐
│   ├── Blackboard, Peer-to-Peer (overview) ⭐⭐
│   ├── Project / Folder Structure for Python Apps ⭐⭐⭐⭐⭐
│   └── Choosing an Architecture (size, team, complexity) ⭐⭐⭐⭐⭐
│
├── 10. Domain-Driven Design (DDD) 🔴
│   ├── Strategic Design
│   │   ├── Ubiquitous Language ⭐⭐⭐⭐⭐
│   │   ├── Bounded Context ⭐⭐⭐⭐⭐
│   │   ├── Context Map (Shared Kernel, Anti-Corruption Layer, Customer-Supplier) ⭐⭐⭐⭐
│   │   ├── Subdomains (Core, Supporting, Generic) ⭐⭐⭐⭐
│   │   └── Event Storming ⭐⭐⭐
│   ├── Tactical Design
│   │   ├── Entity (identity based) ⭐⭐⭐⭐⭐
│   │   ├── Value Object (immutable, equality by value) ⭐⭐⭐⭐⭐
│   │   ├── Aggregate & Aggregate Root (consistency boundary) ⭐⭐⭐⭐⭐
│   │   ├── Domain Service ⭐⭐⭐⭐⭐
│   │   ├── Domain Events ⭐⭐⭐⭐⭐
│   │   ├── Repository (aggregate ke liye) ⭐⭐⭐⭐⭐
│   │   ├── Factory (complex creation) ⭐⭐⭐⭐
│   │   ├── Application Service / Use Case ⭐⭐⭐⭐⭐
│   │   └── Specification ⭐⭐⭐⭐
│   ├── Rich Domain Model vs Anemic Domain Model ⭐⭐⭐⭐⭐
│   ├── Anti-Corruption Layer (legacy / 3rd-party se bachna) ⭐⭐⭐⭐
│   └── DDD in Python (dataclasses, Protocols, pydantic, SQLAlchemy imperative mapping) ⭐⭐⭐⭐
│
├── 11. Enterprise & Data Access Patterns 🟠
│   ├── Repository Pattern ⭐⭐⭐⭐⭐
│   │   ├── Abstract repository + concrete (SQLAlchemy, in-memory, fake) ⭐⭐⭐⭐⭐
│   │   ├── Repository vs DAO ⭐⭐⭐⭐
│   │   └── Testing benefits ⭐⭐⭐⭐⭐
│   ├── Unit of Work ⭐⭐⭐⭐⭐
│   │   ├── Transaction boundary, commit / rollback ⭐⭐⭐⭐⭐
│   │   ├── SQLAlchemy Session = Unit of Work + Identity Map ⭐⭐⭐⭐
│   │   └── Context manager based UoW ⭐⭐⭐⭐⭐
│   ├── Active Record vs Data Mapper ⭐⭐⭐⭐⭐
│   │   ├── Django ORM (Active Record) ⭐⭐⭐⭐⭐
│   │   └── SQLAlchemy (Data Mapper) ⭐⭐⭐⭐⭐
│   ├── Identity Map, Lazy Load ⭐⭐⭐⭐
│   ├── Service Layer ⭐⭐⭐⭐⭐
│   ├── DTO (Data Transfer Object) & Mapper ⭐⭐⭐⭐⭐
│   ├── Query Object, Specification ⭐⭐⭐⭐
│   ├── Gateway, Table Data Gateway, Row Data Gateway ⭐⭐⭐
│   ├── Registry, Service Locator (aur iske problems) ⭐⭐⭐
│   ├── Optimistic / Pessimistic Locking patterns ⭐⭐⭐⭐
│   ├── Soft Delete, Audit Log / Event Log ⭐⭐⭐⭐
│   ├── Pagination patterns (offset, cursor) ⭐⭐⭐⭐⭐
│   ├── Caching patterns (cache-aside, write-through, write-behind) ⭐⭐⭐⭐⭐
│   ├── Configuration patterns (settings objects, env vars, 12-factor) ⭐⭐⭐⭐⭐
│   └── Error Handling patterns (Result, custom exceptions, error boundaries) ⭐⭐⭐⭐⭐
│
├── 12. Distributed & Resilience Patterns 🔴
│   ├── Resilience
│   │   ├── Retry with Exponential Backoff + Jitter (tenacity) ⭐⭐⭐⭐⭐
│   │   ├── Timeout ⭐⭐⭐⭐⭐
│   │   ├── Circuit Breaker (pybreaker) ⭐⭐⭐⭐⭐
│   │   ├── Bulkhead ⭐⭐⭐⭐
│   │   ├── Rate Limiter (token bucket, leaky bucket) ⭐⭐⭐⭐⭐
│   │   ├── Fallback / Graceful Degradation ⭐⭐⭐⭐
│   │   └── Idempotency ⭐⭐⭐⭐⭐
│   ├── Microservice Patterns
│   │   ├── API Gateway ⭐⭐⭐⭐⭐
│   │   ├── Service Discovery ⭐⭐⭐⭐
│   │   ├── Backend for Frontend (BFF) ⭐⭐⭐⭐
│   │   ├── Saga (choreography, orchestration) ⭐⭐⭐⭐⭐
│   │   ├── Outbox Pattern ⭐⭐⭐⭐⭐
│   │   ├── Strangler Fig (legacy migration) ⭐⭐⭐⭐
│   │   ├── Sidecar, Ambassador ⭐⭐⭐
│   │   ├── Database per Service ⭐⭐⭐⭐⭐
│   │   └── CQRS + Event Sourcing in microservices ⭐⭐⭐⭐
│   ├── Messaging Patterns
│   │   ├── Publish-Subscribe, Message Queue ⭐⭐⭐⭐⭐
│   │   ├── Competing Consumers ⭐⭐⭐⭐
│   │   ├── Dead Letter Queue ⭐⭐⭐⭐
│   │   ├── Request-Reply, Correlation ID ⭐⭐⭐⭐
│   │   └── Event-Carried State Transfer ⭐⭐⭐
│   ├── Data & Consistency
│   │   ├── Eventual Consistency ⭐⭐⭐⭐⭐
│   │   ├── Two-Phase Commit (overview) ⭐⭐⭐
│   │   ├── Distributed Locks ⭐⭐⭐⭐
│   │   ├── Leader Election ⭐⭐⭐
│   │   └── Sharding / Partitioning, Replication ⭐⭐⭐⭐
│   └── Observability Patterns (Health Check, Structured Logging, Distributed Tracing, Metrics) ⭐⭐⭐⭐⭐
│
└── 13. Dependency Injection & Inversion of Control 🟡
    ├── IoC vs DIP vs DI (teeno ka farak) ⭐⭐⭐⭐⭐
    ├── DI Types
    │   ├── Constructor Injection ⭐⭐⭐⭐⭐
    │   ├── Setter / Property Injection ⭐⭐⭐⭐
    │   └── Method / Parameter Injection ⭐⭐⭐⭐
    ├── Manual DI (Composition Root) ⭐⭐⭐⭐⭐
    ├── DI via Protocols / ABCs ⭐⭐⭐⭐⭐
    ├── Functional DI (functions pass karna, partial) ⭐⭐⭐⭐
    ├── DI Containers (dependency-injector, punq, injector) ⭐⭐⭐⭐
    ├── Framework DI (FastAPI Depends, pytest fixtures) ⭐⭐⭐⭐⭐
    ├── Service Locator (anti-pattern ya nahi? tradeoffs) ⭐⭐⭐
    ├── Lifecycles (singleton, transient, scoped) ⭐⭐⭐⭐
    ├── Testing with DI (fakes, mocks, in-memory implementations) ⭐⭐⭐⭐⭐
    └── Pitfalls (over-engineering, circular dependencies) ⭐⭐⭐⭐
```

---

# PART E: QUALITY

```bash
PART E
│
├── 14. Anti-Patterns & Code Smells 🟡
│   ├── Design Anti-Patterns
│   │   ├── God Object / God Class ⭐⭐⭐⭐⭐
│   │   ├── Spaghetti Code ⭐⭐⭐⭐⭐
│   │   ├── Singleton Abuse / Global State ⭐⭐⭐⭐⭐
│   │   ├── Golden Hammer (har problem par ek hi pattern) ⭐⭐⭐⭐⭐
│   │   ├── Over-engineering / Pattern-itis ⭐⭐⭐⭐⭐
│   │   ├── Premature Optimization ⭐⭐⭐⭐⭐
│   │   ├── Anemic Domain Model ⭐⭐⭐⭐
│   │   ├── Service Locator abuse ⭐⭐⭐⭐
│   │   ├── Circular Dependencies ⭐⭐⭐⭐⭐
│   │   ├── Tight Coupling, Deep Inheritance Hierarchies ⭐⭐⭐⭐⭐
│   │   ├── Copy-Paste Programming ⭐⭐⭐⭐⭐
│   │   ├── Lava Flow (dead code), Boat Anchor ⭐⭐⭐⭐
│   │   ├── Big Ball of Mud ⭐⭐⭐⭐
│   │   └── Cargo Cult Programming ⭐⭐⭐⭐
│   ├── Code Smells (Fowler)
│   │   ├── Long Method, Large Class ⭐⭐⭐⭐⭐
│   │   ├── Long Parameter List ⭐⭐⭐⭐⭐
│   │   ├── Duplicated Code ⭐⭐⭐⭐⭐
│   │   ├── Primitive Obsession ⭐⭐⭐⭐⭐
│   │   ├── Feature Envy, Data Clumps ⭐⭐⭐⭐
│   │   ├── Shotgun Surgery, Divergent Change ⭐⭐⭐⭐
│   │   ├── Switch / if-elif chains (Strategy / polymorphism se hatao) ⭐⭐⭐⭐⭐
│   │   ├── Refused Bequest, Speculative Generality ⭐⭐⭐
│   │   ├── Magic Numbers / Strings ⭐⭐⭐⭐⭐
│   │   ├── Comments as deodorant, Dead Code ⭐⭐⭐⭐
│   │   └── Message Chains (Law of Demeter violation) ⭐⭐⭐⭐
│   ├── Python-Specific Pitfalls
│   │   ├── Mutable default arguments ⭐⭐⭐⭐⭐
│   │   ├── Late-binding closures in loops ⭐⭐⭐⭐⭐
│   │   ├── Bare except / swallowing exceptions ⭐⭐⭐⭐⭐
│   │   ├── Overusing inheritance / metaclasses / monkey patching ⭐⭐⭐⭐
│   │   ├── isinstance chains instead of polymorphism ⭐⭐⭐⭐
│   │   ├── Import-time side effects, circular imports ⭐⭐⭐⭐⭐
│   │   ├── Global mutable state, module-level singletons with state ⭐⭐⭐⭐
│   │   └── Java-style Python (getters / setters, Factory classes bina zaroorat) ⭐⭐⭐⭐⭐
│   └── Tools: ruff, pylint, flake8, radon (complexity), mypy, SonarQube ⭐⭐⭐⭐
│
├── 15. Refactoring to Patterns 🟠
│   ├── Refactoring Basics
│   │   ├── Refactoring kya hai (behavior same, structure better) ⭐⭐⭐⭐⭐
│   │   ├── Tests pehle (safety net) ⭐⭐⭐⭐⭐
│   │   └── Small steps, commit often ⭐⭐⭐⭐⭐
│   ├── Common Refactorings
│   │   ├── Extract Method / Function, Extract Class ⭐⭐⭐⭐⭐
│   │   ├── Rename, Move Method / Field ⭐⭐⭐⭐⭐
│   │   ├── Replace Conditional with Polymorphism ⭐⭐⭐⭐⭐
│   │   ├── Replace Type Code with Strategy / State ⭐⭐⭐⭐
│   │   ├── Introduce Parameter Object ⭐⭐⭐⭐
│   │   ├── Replace Constructor with Factory Method ⭐⭐⭐⭐
│   │   ├── Replace Inheritance with Delegation ⭐⭐⭐⭐⭐
│   │   ├── Introduce Null Object ⭐⭐⭐⭐
│   │   ├── Encapsulate Field / Collection ⭐⭐⭐⭐
│   │   └── Replace Magic Number with Constant / Enum ⭐⭐⭐⭐⭐
│   ├── Refactoring to Specific Patterns
│   │   ├── if-elif chain → Strategy / dict dispatch ⭐⭐⭐⭐⭐
│   │   ├── State flags → State pattern ⭐⭐⭐⭐
│   │   ├── Duplicate algorithm → Template Method ⭐⭐⭐⭐
│   │   ├── Direct object creation → Factory ⭐⭐⭐⭐
│   │   ├── Telescoping constructors → Builder / dataclass ⭐⭐⭐⭐
│   │   ├── Scattered notifications → Observer ⭐⭐⭐⭐
│   │   └── Third-party coupling → Adapter / Facade ⭐⭐⭐⭐⭐
│   └── Legacy Code (characterization tests, seams, strangler) ⭐⭐⭐⭐
│
└── 16. Testing Patterns & Testable Design 🟡
    ├── Design for Testability (DI, small functions, no hidden globals) ⭐⭐⭐⭐⭐
    ├── Test Doubles
    │   ├── Dummy, Stub, Fake, Mock, Spy ⭐⭐⭐⭐⭐
    │   ├── unittest.mock (Mock, MagicMock, patch) ⭐⭐⭐⭐⭐
    │   └── In-memory fake repositories ⭐⭐⭐⭐⭐
    ├── pytest Patterns
    │   ├── Fixtures (DI jaisa), parametrize ⭐⭐⭐⭐⭐
    │   ├── conftest.py, scopes ⭐⭐⭐⭐
    │   └── monkeypatch ⭐⭐⭐⭐
    ├── Test Structure (Arrange-Act-Assert, Given-When-Then) ⭐⭐⭐⭐⭐
    ├── Test Data Patterns (Object Mother, Test Data Builder, factory_boy) ⭐⭐⭐⭐
    ├── Page Object (UI testing) ⭐⭐⭐
    ├── Contract Tests, Property-based Testing (hypothesis) ⭐⭐⭐⭐
    └── Test Pyramid (unit / integration / e2e) ⭐⭐⭐⭐⭐
```

---

# PART F: PRACTICE

```bash
PART F
│
├── 17. Pattern Comparisons (Jo Patterns Confuse Karte Hain) 🟡
│   ├── Creational
│   │   ├── Factory Method vs Abstract Factory ⭐⭐⭐⭐⭐
│   │   ├── Builder vs Factory ⭐⭐⭐⭐⭐
│   │   └── Singleton vs Borg vs Module ⭐⭐⭐⭐⭐
│   ├── Structural (sab "wrap" karte hain, intent alag hai)
│   │   ├── Adapter     → interface BADALTA hai ⭐⭐⭐⭐⭐
│   │   ├── Decorator   → interface same, behavior ADD karta hai ⭐⭐⭐⭐⭐
│   │   ├── Proxy       → interface same, ACCESS control karta hai ⭐⭐⭐⭐⭐
│   │   ├── Facade      → interface SIMPLE banata hai ⭐⭐⭐⭐⭐
│   │   └── Bridge vs Adapter (design-time vs fix-after) ⭐⭐⭐⭐
│   ├── Behavioral
│   │   ├── Strategy vs State ⭐⭐⭐⭐⭐
│   │   ├── Strategy vs Template Method ⭐⭐⭐⭐⭐
│   │   ├── Strategy vs Command ⭐⭐⭐⭐
│   │   ├── Observer vs Mediator ⭐⭐⭐⭐⭐
│   │   ├── Observer vs Pub-Sub ⭐⭐⭐⭐
│   │   └── Chain of Responsibility vs Decorator ⭐⭐⭐⭐
│   ├── Architectural
│   │   ├── Repository vs DAO ⭐⭐⭐⭐
│   │   ├── Active Record vs Data Mapper ⭐⭐⭐⭐⭐
│   │   ├── Layered vs Hexagonal vs Clean ⭐⭐⭐⭐⭐
│   │   └── Monolith vs Modular Monolith vs Microservices ⭐⭐⭐⭐⭐
│   └── Principles
│       ├── DIP vs DI vs IoC ⭐⭐⭐⭐⭐
│       └── Composition vs Inheritance, Inheritance vs Mixins ⭐⭐⭐⭐⭐
│
├── 18. Study Method (Har Pattern Kaise Seekhein)
│   ├── Har pattern ke liye ye 10 steps follow karo
│   │   ├── 1. Problem: kaunsi dikkat hai jo pattern solve karta hai? ⭐⭐⭐⭐⭐
│   │   ├── 2. Intent: ek line mein pattern ka maksad ⭐⭐⭐⭐⭐
│   │   ├── 3. Bina pattern ke "kharab" code likho (problem feel karo) ⭐⭐⭐⭐⭐
│   │   ├── 4. Structure: UML diagram banao (classes + relations) ⭐⭐⭐⭐
│   │   ├── 5. Classic implementation (ABC + classes) ⭐⭐⭐⭐⭐
│   │   ├── 6. Pythonic implementation (functions / protocols / decorators) ⭐⭐⭐⭐⭐
│   │   ├── 7. Kab use karein / kab NAHI (trade-offs, over-engineering) ⭐⭐⭐⭐⭐
│   │   ├── 8. Real-world / stdlib / framework example dhundho ⭐⭐⭐⭐
│   │   ├── 9. Related patterns & comparison ⭐⭐⭐⭐
│   │   └── 10. Ek chhota exercise + test likho + notes ⭐⭐⭐⭐⭐
│   ├── Pace: 1 pattern = 2-3 din (ek din theory + code, doosre din exercise + review)
│   ├── Practice: refactor ek purana code kisi pattern se
│   ├── Open source code padho (Django, Flask, requests, pytest, SQLAlchemy)
│   └── Pattern spotting: roz kisi library mein ek pattern pehchano
│
├── 19. Projects Ladder
│   ├── Beginner 🟢
│   │   ├── Pizza / Coffee order system (Decorator + Builder + Factory) ⭐⭐⭐⭐⭐
│   │   ├── Notification service (Strategy + Factory + Observer) ⭐⭐⭐⭐⭐
│   │   ├── Calculator with undo / redo (Command + Memento) ⭐⭐⭐⭐⭐
│   │   └── Shapes / Drawing (Composite + Prototype + Visitor) ⭐⭐⭐⭐
│   ├── Intermediate 🟡
│   │   ├── Text editor (Command, Memento, Observer, State, Flyweight) ⭐⭐⭐⭐⭐
│   │   ├── Logging library (Singleton / Registry, Chain of Responsibility, Strategy, Observer) ⭐⭐⭐⭐⭐
│   │   ├── File converter with plugins (Strategy, Factory, Adapter, Registry) ⭐⭐⭐⭐⭐
│   │   ├── Vending machine / Order workflow (State machine) ⭐⭐⭐⭐⭐
│   │   ├── Mini web framework (Middleware / CoR, Template Method, Registry, Facade) ⭐⭐⭐⭐⭐
│   │   ├── Payment gateway integration (Adapter, Strategy, Facade, Retry, Circuit Breaker) ⭐⭐⭐⭐⭐
│   │   └── Rule engine / Discount engine (Specification, Strategy, Interpreter, Composite) ⭐⭐⭐⭐
│   ├── Advanced 🟠
│   │   ├── Mini ORM (Active Record, Metaclass, Builder, Unit of Work, Identity Map) ⭐⭐⭐⭐⭐
│   │   ├── Event-driven app (Observer, Event Bus, Pub-Sub, Command, Outbox) ⭐⭐⭐⭐⭐
│   │   ├── Task queue (Producer-Consumer, Worker Pool, Retry, Dead Letter) ⭐⭐⭐⭐
│   │   ├── Plugin-based CLI tool (Command, Registry, Entry points, Template Method) ⭐⭐⭐⭐
│   │   └── Dependency injection container (DIP, Factory, Registry, Lifecycles) ⭐⭐⭐⭐
│   ├── Expert 🔴
│   │   ├── E-commerce backend with Clean / Hexagonal Architecture ⭐⭐⭐⭐⭐
│   │   │   (FastAPI + SQLAlchemy + Repository + UoW + Service Layer + DI + Domain Events)
│   │   ├── CQRS + Event Sourcing mini system ⭐⭐⭐⭐
│   │   ├── Saga-based order processing across 2-3 services ⭐⭐⭐⭐
│   │   └── Domain-Driven Design project (aggregates, value objects, bounded contexts) ⭐⭐⭐⭐
│   └── Capstone
│       └── Ek real app ko patterns se refactor + documentation (kaunsa pattern kyun lagaya) ⭐⭐⭐⭐⭐
│
├── 20. Resources
│   ├── Books
│   │   ├── Design Patterns: Elements of Reusable Object-Oriented Software (GoF) ⭐⭐⭐⭐⭐
│   │   ├── Architecture Patterns with Python (Percival & Gregory) ⭐⭐⭐⭐⭐  (cosmicpython.com pe free)
│   │   ├── Fluent Python (Luciano Ramalho) ⭐⭐⭐⭐⭐
│   │   ├── Head First Design Patterns (Freeman & Robson) ⭐⭐⭐⭐⭐  (Java, concepts ke liye)
│   │   ├── Dive Into Design Patterns (Alexander Shvets) ⭐⭐⭐⭐⭐
│   │   ├── Clean Code & Clean Architecture (Robert C. Martin) ⭐⭐⭐⭐⭐
│   │   ├── Refactoring (Martin Fowler) ⭐⭐⭐⭐⭐
│   │   ├── Patterns of Enterprise Application Architecture (Martin Fowler) ⭐⭐⭐⭐
│   │   ├── Domain-Driven Design (Eric Evans) ⭐⭐⭐⭐
│   │   ├── Effective Python (Brett Slatkin) ⭐⭐⭐⭐
│   │   └── Mastering Python Design Patterns (Kamon Ayeva, Sakis Kasampalis) ⭐⭐⭐⭐
│   ├── Websites
│   │   ├── refactoring.guru/design-patterns (Python examples ke saath) ⭐⭐⭐⭐⭐
│   │   ├── python-patterns.guide (Brandon Rhodes: GoF patterns in Python) ⭐⭐⭐⭐⭐
│   │   ├── github.com/faif/python-patterns (code examples) ⭐⭐⭐⭐⭐
│   │   ├── sourcemaking.com (patterns, anti-patterns, refactoring) ⭐⭐⭐⭐
│   │   ├── cosmicpython.com ⭐⭐⭐⭐⭐
│   │   ├── Real Python (design patterns articles) ⭐⭐⭐⭐
│   │   └── Python docs (data model, typing, functools, contextlib, abc) ⭐⭐⭐⭐⭐
│   ├── Libraries / Tools
│   │   ├── abc, typing, dataclasses, functools, contextlib, enum, weakref, copy, itertools ⭐⭐⭐⭐⭐
│   │   ├── pydantic, attrs ⭐⭐⭐⭐
│   │   ├── dependency-injector, punq ⭐⭐⭐⭐
│   │   ├── transitions (state machines), blinker (signals), pluggy (plugins) ⭐⭐⭐⭐
│   │   ├── tenacity (retry), pybreaker (circuit breaker) ⭐⭐⭐⭐
│   │   ├── returns (functional types) ⭐⭐⭐
│   │   └── pytest, hypothesis, factory_boy, mypy, ruff ⭐⭐⭐⭐⭐
│   └── Practice Ideas
│       ├── Open source mein pattern spotting (Django, Flask, requests, pytest, SQLAlchemy)
│       ├── Koi bhi purana project pattern se refactor karo
│       └── Har pattern ka blog / notes likho (teaching = best learning)
│
└── 21. Interview Prep & Must-Know List
    ├── Top 15 Must-Know Patterns (Pehle yahi seekho) ⭐⭐⭐⭐⭐
    │   ├── 1.  Strategy
    │   ├── 2.  Factory Method (+ Simple Factory)
    │   ├── 3.  Observer
    │   ├── 4.  Decorator
    │   ├── 5.  Singleton (+ uski problems)
    │   ├── 6.  Adapter
    │   ├── 7.  Facade
    │   ├── 8.  Builder
    │   ├── 9.  Command
    │   ├── 10. State
    │   ├── 11. Template Method
    │   ├── 12. Iterator
    │   ├── 13. Proxy
    │   ├── 14. Repository (+ Unit of Work)
    │   └── 15. Dependency Injection
    ├── Next 10 (Intermediate importance) ⭐⭐⭐⭐
    │   ├── Abstract Factory, Composite, Chain of Responsibility, Mediator, Memento
    │   ├── Prototype, Null Object, Specification, Object Pool, Service Layer
    ├── Rare but jaanna chahiye ⭐⭐⭐
    │   └── Bridge, Flyweight, Visitor, Interpreter
    ├── Common Interview Questions
    │   ├── SOLID principles explain karo with Python example ⭐⭐⭐⭐⭐
    │   ├── Singleton Python mein kitne tareeke se banate hain? Problems? ⭐⭐⭐⭐⭐
    │   ├── Factory vs Abstract Factory vs Builder ⭐⭐⭐⭐⭐
    │   ├── Adapter vs Decorator vs Proxy vs Facade ⭐⭐⭐⭐⭐
    │   ├── Strategy vs State vs Template Method ⭐⭐⭐⭐⭐
    │   ├── Python decorator aur Decorator pattern mein farak ⭐⭐⭐⭐⭐
    │   ├── Composition vs Inheritance kab kya ⭐⭐⭐⭐⭐
    │   ├── Observer pattern kaise implement karoge? Memory leak kaise bachayen? ⭐⭐⭐⭐⭐
    │   ├── Dependency Injection kya hai, benefits, testing mein kaise madad? ⭐⭐⭐⭐⭐
    │   ├── Repository pattern kyun? Testing mein fayda? ⭐⭐⭐⭐⭐
    │   ├── Python mein kaun se patterns ki zaroorat nahi padti aur kyun? ⭐⭐⭐⭐⭐
    │   ├── Liskov Substitution violation ka example do ⭐⭐⭐⭐⭐
    │   ├── Anti-patterns jo aapne dekhe / avoid kiye ⭐⭐⭐⭐
    │   └── "Is problem ke liye kaun sa pattern use karoge aur kyun?" (scenario) ⭐⭐⭐⭐⭐
    ├── Low-Level Design (LLD) Interview Problems (patterns ke saath) ⭐⭐⭐⭐⭐
    │   ├── Parking lot (Strategy, Factory, Singleton) ⭐⭐⭐⭐⭐
    │   ├── Elevator system (State, Strategy, Observer) ⭐⭐⭐⭐⭐
    │   ├── Vending machine (State) ⭐⭐⭐⭐⭐
    │   ├── ATM (State, Chain of Responsibility, Command) ⭐⭐⭐⭐⭐
    │   ├── Logger framework (Singleton, CoR, Strategy) ⭐⭐⭐⭐⭐
    │   ├── Library management (Repository, Observer, Strategy) ⭐⭐⭐⭐
    │   ├── Chess / Tic-tac-toe (State, Strategy, Command, Factory) ⭐⭐⭐⭐
    │   ├── Notification system (Observer, Strategy, Factory) ⭐⭐⭐⭐⭐
    │   ├── Rate limiter (Strategy, Decorator) ⭐⭐⭐⭐⭐
    │   ├── Cache (LRU) (Strategy for eviction, Decorator) ⭐⭐⭐⭐⭐
    │   ├── BookMyShow / Ticket booking (State, Observer, Lock) ⭐⭐⭐⭐
    │   └── Splitwise / Payment system (Strategy, Observer, Factory) ⭐⭐⭐⭐
    └── Cheat Sheets
        ├── "Problem → Pattern" mapping (neeche)
        └── Pattern one-liners (intent yaad rakhne ke liye)
```

---

# Learning Order (Kya Pehle, Kya Baad Mein)

```bash
LEARNING ORDER (24 hafte, roz 1.5-2 ghante)
│
├── Phase 0 (Hafta 1-2)     → Section 1        Prerequisites (OOP, ABC / Protocol, dunder, decorators, dataclasses)
├── Phase 1 (Hafta 3-4)     → Section 2        Principles (OOP pillars, SOLID, DRY / KISS / YAGNI, Pythonic principles)
│
├── Phase 2 (Hafta 5-8)     → EASY / MOST USED patterns
│   ├── Strategy
│   ├── Factory Method (+ Simple Factory)
│   ├── Observer
│   ├── Decorator
│   ├── Singleton (+ Borg + module)
│   ├── Adapter
│   ├── Facade
│   ├── Template Method
│   ├── Command
│   └── Iterator (+ Generators)
│
├── Phase 3 (Hafta 9-12)    → MEDIUM patterns
│   ├── Builder
│   ├── State
│   ├── Proxy
│   ├── Composite
│   ├── Chain of Responsibility
│   ├── Abstract Factory
│   ├── Prototype
│   ├── Memento
│   ├── Mediator
│   └── Null Object, Specification, Object Pool, Lazy Init
│
├── Phase 4 (Hafta 13-14)   → ADVANCED / RARE patterns + Python idioms
│   ├── Visitor (+ singledispatch)
│   ├── Bridge
│   ├── Flyweight
│   ├── Interpreter
│   └── Section 6: Pythonic Idioms (context managers, descriptors, metaclasses, plugin registry)
│
├── Phase 5 (Hafta 15-16)   → Section 7, 8     Functional patterns + Concurrency / Async patterns
├── Phase 6 (Hafta 17-19)   → Section 9, 11, 13 Architecture, Repository / UoW / Service Layer, DI
├── Phase 7 (Hafta 20-21)   → Section 10, 12   DDD basics + Resilience & Distributed patterns
├── Phase 8 (Hafta 22-23)   → Section 14, 15, 16 Anti-patterns, Refactoring to patterns, Testing patterns
└── Phase 9 (Hafta 24+)     → Section 17-21    Comparisons, Projects, Interview prep, Capstone

PARALLEL (poore time chalte rahenge)
├── Har pattern ka chhota exercise + test (Section 18 ka 10-step method)
├── Open source code mein pattern spotting (roz 1)
└── Notes / blog (apne words mein)
```

---

# Quick Map: "Problem → Pattern"

```bash
⚡ Problem ho toh kaun sa pattern?
+-------------------------------------------------- +---------------------------------+
| Problem                                           | Pattern                         |
|-------------------------------------------------- |---------------------------------|
| Object banane ka logic alag chahiye               | Factory Method / Simple Factory |
| Related objects ki poori family banani hai        | Abstract Factory                |
| Object bahut steps / optional params se banta hai | Builder (ya dataclass + kwargs) |
| Existing object ka copy chahiye                   | Prototype (copy.deepcopy)       |
| Sirf ek instance chahiye                          | Singleton (ya module / DI)      |
| Mehenge objects baar-baar nahi banane             | Object Pool / Flyweight         |
| Incompatible interface ko jodna hai               | Adapter                         |
| Complex system ke liye simple interface           | Facade                          |
| Behavior dynamically add karna (bina subclass)    | Decorator                       |
| Access control / lazy loading / caching           | Proxy                           |
| Tree / hierarchy (part-whole)                     | Composite                       |
| Abstraction aur implementation alag badalne       | Bridge                          |
| Bahut saare similar objects, memory bachani       | Flyweight                       |
| Algorithm runtime par badalna                     | Strategy                        |
| State badalne par behavior badalna                | State                           |
| Ek algorithm ka skeleton, steps alag              | Template Method                 |
| Ek change par kai objects ko notify               | Observer                        |
| Objects ke beech messy communication              | Mediator                        |
| Request ko object banana (queue, undo, log)       | Command                         |
| Undo / restore state                              | Memento (+ Command)             |
| Request kai handlers se guzre                     | Chain of Responsibility         |
| Collection par traversal                          | Iterator / Generator            |
| Class badle bina naye operations                  | Visitor / singledispatch        |
| Chhoti language / rules evaluate karna            | Interpreter / Specification     |
| None checks se chhutkara                          | Null Object                     |
| Resource ka safe open / close                     | Context Manager                 |
| DB access ko business logic se alag               | Repository (+ Unit of Work)     |
| Business logic ko UI / DB se alag                 | Service Layer / Clean / Hexagona|
| Dependencies ko testable banana                   | Dependency Injection            |
| Bahar ki service fail hoti hai                    | Retry + Timeout + Circuit Breake|
| Multi-service transaction                         | Saga + Outbox                   |
+-------------------------------------------------- +---------------------------------+
```

---

> **Tip:** Pehle Section 21 ka "Top 15 Must-Know Patterns" pakdo, baaki baad mein.
> Sabse badi galti: **har jagah pattern thoondhna** (over-engineering). Pehle problem feel karo, phir pattern lagao.
> Python mein bahut saare patterns language features se hi ho jaate hain (functions, decorators, generators, modules). Isliye har pattern ka "Pythonic version" zaroor seekho, sirf Java-style classes nahi.
> Is roadmap mein har pattern ka alag topic / notes chahiye ho toh batao, main ek-ek pattern ke detailed notes (intent, UML, code, example, interview questions) isi format mein bana dunga.