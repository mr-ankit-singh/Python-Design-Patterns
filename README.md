<div align="center">

# 🏛️ Python Design Patterns & Principles — Detailed Notes & Code Examples

### A complete, structured, and deeply-commented guide to Design Principles and Design Patterns in Python

![Python](https://img.shields.io/badge/Language-Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge)
![Level](https://img.shields.io/badge/Level-Intermediate%20to%20Advanced-orange?style=for-the-badge)
![Patterns](https://img.shields.io/badge/Patterns-35%2B-blueviolet?style=for-the-badge)

</div>

---

## 📖 About This Repository

This repository is a **topic-wise, deeply-commented collection of Design Principles and Design Patterns in Python**, built while learning software design from OOP foundations to the full GoF catalogue and beyond. Every file focuses on **one concept or pattern**, explained with:

- ❓ The **problem** the pattern solves
- 💡 Real-life analogies, explained in **Hinglish** (Hindi + English)
- ⚙️ Clean, runnable Python implementations
- 🌍 Real-world use cases, pros & cons
- 🎯 Interview-focused key points

Whether you're **learning design patterns for the first time** or **preparing for an LLD / system design interview**, these notes give you both **conceptual clarity** and **practical code** in one place.

📖 **Full Roadmap** (tree structure with ⭐ importance & level tags) → [00_Design Patterns & Principles.md](00_Design%20Patterns%20%26%20Principles.md)

---

## 🗂️ Repository Structure

One file = one concept. Files are numbered in **learning order** (00 → 61).

```
📦 Python-Design-Patterns
 ┃
 ┣ 📜 00_Design Patterns & Principles.md   → Full roadmap (topic tree + importance)
 ┃
 ┣ 🧱 PART A — PYTHON FOUNDATIONS
 ┣ 📜 01_Python_OOP_Basics.py               → Classes, objects, attributes, methods
 ┣ 📜 02_Abstract_Classes_and_Interfaces.py → ABC, abstractmethod, Protocols
 ┣ 📜 03_Dunder_Magic_Methods.py            → __init__, __repr__, __eq__, operator overloading
 ┣ 📜 04_Properties_and_Descriptors.py      → @property, descriptor protocol
 ┣ 📜 05_Dataclasses_and_Modern_Data_Containers.py → dataclass, NamedTuple, TypedDict
 ┣ 📜 06_Functions_as_First_Class_Objects.py → Closures, higher-order functions
 ┣ 📜 07_Iterators_Generators_Context_Managers.py → Iteration & resource protocols
 ┣ 📜 08_Advanced_OOP.py                    → MRO, metaclasses, __slots__, class methods
 ┣ 📜 09_Type_Hints_and_Static_Analysis.py  → typing, generics, mypy
 ┣ 📜 10_Modules_and_Packages.py            → Imports, packages, __init__.py
 ┣ 📜 11_Memory_Model.py                    → References, mutability, garbage collection
 ┣ 📜 12_UML_Basics.py                      → Class diagrams & relationships
 ┃
 ┣ 📐 PART B — DESIGN PRINCIPLES
 ┣ 📜 13_Pillars_of_OOP.py                  → Encapsulation, Abstraction, Inheritance, Polymorphism
 ┣ 📜 14 → 18  SOLID                        → S · O · L · I · D (one file each)
 ┣ 📜 19_General_Design_Principles_Part1.py → DRY, KISS, YAGNI ...
 ┣ 📜 20_General_Design_Principles_Part2.py → Composition over inheritance, LoD ...
 ┣ 📜 21_Package_Module_Level_Principles.py → Cohesion & coupling at package level
 ┣ 📜 22_GRASP_Principles.py                → Information Expert, Creator, Controller ...
 ┣ 📜 23_Pythonic_Principles.py             → Zen of Python, EAFP, duck typing
 ┣ 📜 24_Design_Patterns_Kya_Hain.py        → What design patterns are & how to read them
 ┃
 ┣ 🏗️ PART C — CREATIONAL PATTERNS
 ┣ 📜 25 → 33                               → Singleton, Factory Method, Abstract Factory, Builder,
 ┃                                            Prototype, Object Pool, Lazy Init, Registry, DI
 ┣ 📜 34_Creational_Patterns_Comparison.py  → When to use which
 ┃
 ┣ 🧩 PART D — STRUCTURAL PATTERNS
 ┣ 📜 35 → 44                               → Adapter, Decorator, Facade, Proxy, Composite, Bridge,
 ┃                                            Flyweight, Module, Mixin, Private Class Data ...
 ┣ 📜 45_Structural_patterns_comparison.py  → When to use which
 ┃
 ┣ 🔁 PART E — BEHAVIORAL PATTERNS
 ┣ 📜 46 → 60                               → Strategy, Observer, Command, Iterator, Template Method,
 ┃                                            State, Chain of Responsibility, Mediator, Memento,
 ┃                                            Visitor, Interpreter, Null Object, Specification,
 ┃                                            Event Bus, Blackboard ...
 ┣ 📜 61_Behavioral_patterns_comparison.py  → When to use which
 ┃
 ┗ 📜 README.md                             → You are here 📍
```

---

## 📌 Topics Covered

<table>
<tr>
<td valign="top">

### 🧱 Python Foundations
- ✅ [OOP Basics](01_Python_OOP_Basics.py)
- ✅ [Abstract Classes & Interfaces](02_Abstract_Classes_and_Interfaces.py)
- ✅ [Dunder / Magic Methods](03_Dunder_Magic_Methods.py)
- ✅ [Properties & Descriptors](04_Properties_and_Descriptors.py)
- ✅ [Dataclasses & Data Containers](05_Dataclasses_and_Modern_Data_Containers.py)
- ✅ [First-Class Functions](06_Functions_as_First_Class_Objects.py)
- ✅ [Iterators, Generators, Context Managers](07_Iterators_Generators_Context_Managers.py)
- ✅ [Advanced OOP](08_Advanced_OOP.py)
- ✅ [Type Hints & Static Analysis](09_Type_Hints_and_Static_Analysis.py)
- ✅ [Modules & Packages](10_Modules_and_Packages.py)
- ✅ [Memory Model](11_Memory_Model.py)
- ✅ [UML Basics](12_UML_Basics.py)

</td>
<td valign="top">

### 📐 Design Principles
- ✅ [4 Pillars of OOP](13_Pillars_of_OOP.py)
- ✅ [**S** — Single Responsibility](14_SOLID_S_Single_Responsibility_Principle.py)
- ✅ [**O** — Open / Closed](15_SOLID_O_Open_Closed_Principle.py)
- ✅ [**L** — Liskov Substitution](16_SOLID_L_Liskov_Substitution_Principle.py)
- ✅ [**I** — Interface Segregation](17_SOLID_I_Interface_Segregation_Principle.py)
- ✅ [**D** — Dependency Inversion](18_SOLID_D_Dependency_Inversion_Principle.py)
- ✅ [General Principles — Part 1](19_General_Design_Principles_Part1.py)
- ✅ [General Principles — Part 2](20_General_Design_Principles_Part2.py)
- ✅ [Package / Module Principles](21_Package_Module_Level_Principles.py)
- ✅ [GRASP Principles](22_GRASP_Principles.py)
- ✅ [Pythonic Principles](23_Pythonic_Principles.py)
- ✅ [Design Patterns — Kya Hain?](24_Design_Patterns_Kya_Hain.py)

</td>
</tr>
<tr>
<td valign="top">

### 🏗️ Creational Patterns
- ✅ [Singleton](25_Creational_Singleton_Pattern.py)
- ✅ [Factory Method](26_Creational_Factory_Method_Pattern.py)
- ✅ [Abstract Factory](27_Creational_Abstract_Factory_Pattern.py)
- ✅ [Builder](28_Builder.py)
- ✅ [Prototype](29_Prototype.py)
- ✅ [Object Pool](30_Object_Pool.py)
- ✅ [Lazy Initialization](31_Lazy_Initialization.py)
- ✅ [Registry / Multiton](32_Registry_Multiton.py)
- ✅ [Dependency Injection](33_Dependency_Injection.py)
- 📊 [Comparison](34_Creational_Patterns_Comparison.py)

### 🧩 Structural Patterns
- ✅ [Adapter](35_Adapter.py)
- ✅ [Decorator](36_Decorator.py)
- ✅ [Facade](37_Facade.py)
- ✅ [Proxy](38_Proxy.py)
- ✅ [Composite](39_Composite.py)
- ✅ [Bridge](40_Bridge.py)
- ✅ [Flyweight](41_Flyweight.py)
- ✅ [Module Pattern](42_Module_Pattern.py)
- ✅ [Mixin](43_Mixin.py)
- ✅ [Private Class Data, Front Controller, Extension Object](44_Private_class_data_front_controller_extension_object.py)
- 📊 [Comparison](45_Structural_patterns_comparison.py)

</td>
<td valign="top">

### 🔁 Behavioral Patterns
- ✅ [Strategy](46_Strategy.py)
- ✅ [Observer](47_Observer.py)
- ✅ [Command](48_Command.py)
- ✅ [Iterator](49_Iterator.py)
- ✅ [Template Method](50_Template_Method.py)
- ✅ [State](51_State.py)
- ✅ [Chain of Responsibility](52_Chain_Of_Responsibility.py)
- ✅ [Mediator](53_Mediator.py)
- ✅ [Memento](54_Memento.py)
- ✅ [Visitor](55_Visitor.py)
- ✅ [Interpreter](56_Interpreter.py)
- ✅ [Null Object](57_Null_Object.py)
- ✅ [Specification](58_Specification.py)
- ✅ [Event Bus / Pub-Sub / Event Emitter](59_Event_Bus_pubsub_event_emitter.py)
- ✅ [Blackboard, Scheduler, Servant](60_Blackboard_scheduler_servant.py)
- 📊 [Comparison](61_Behavioral_patterns_comparison.py)

</td>
</tr>
</table>

---

## 🎯 Why This Repository?

| Feature | Description |
|---|---|
| ❓ **Problem-first** | Every pattern starts with the problem it solves, before showing the solution |
| 🐍 **Pythonic** | Shows where Python features (decorators, modules, first-class functions) replace classic patterns |
| 🎯 **Interview-ready** | Key points, comparisons and "when to use which" for LLD interviews |
| 🧱 **Structured** | Numbered files (00 → 61) follow the roadmap order |
| 💻 **Runnable code** | Pure Python standard library — no `pip install` needed |

---

## 🚀 How to Use

1. **Clone the repository**
   ```bash
   git clone https://github.com/mr-ankit-singh/Python-Design-Patterns.git
   cd Python-Design-Patterns
   ```

2. **Run any file** (Python 3.10+ recommended)
   ```bash
   python 46_Strategy.py
   ```

3. **Start with the roadmap** ([00_Design Patterns & Principles.md](00_Design%20Patterns%20%26%20Principles.md)), then follow the numbering (01 → 61), or jump directly to the pattern you want to revise.

---

## 🧭 Recommended Learning Path

```
00_Roadmap → 01–12 Python Foundations
     ↓                                         (OOP, ABCs, dunders, typing, UML)
13_Pillars_of_OOP → 14–18 SOLID → 19–23 General, Package, GRASP & Pythonic Principles
     ↓                                         (how to think about good design)
24_Design_Patterns_Kya_Hain
     ↓
25–34 Creational Patterns   →  how objects are CREATED
     ↓
35–45 Structural Patterns   →  how objects are COMPOSED
     ↓
46–61 Behavioral Patterns   →  how objects COMMUNICATE
```

> Why Principles before Patterns? Every design pattern is an application of
> principles like SOLID and "composition over inheritance" — learn the *why*
> first, and the patterns become easy to recognise.

---

## 🏷️ Tech Stack

![Python](https://img.shields.io/badge/-Python%203-3776AB?style=flat-square&logo=python&logoColor=white)
![VS Code](https://img.shields.io/badge/-VS%20Code-007ACC?style=flat-square&logo=visualstudiocode&logoColor=white)
![Git](https://img.shields.io/badge/-Git-F05032?style=flat-square&logo=git&logoColor=white)

---

## 🔗 Related Repositories

| Repo | Description |
|---|---|
| 🐍 [Python-Tutorial](https://github.com/mr-ankit-singh/Python-Tutorial) | Python fast-revision notes — basics, modules, advanced & DSA |
| 🧩 [Python-OOPs](https://github.com/mr-ankit-singh/Python-OOPs) | Object-Oriented Programming in Python |
| ⚙️ [CPP-Design-Patterns](https://github.com/mr-ankit-singh/CPP-Design-Patterns) | Design patterns in C++ |

---

## 🤝 Contributing

Found a typo, mistake, or want to add a missing pattern? Feel free to open an **Issue** or submit a **Pull Request** — contributions are always welcome!

---

## ⭐ Support

If these notes helped you understand design patterns better, consider giving this repo a **⭐ star** — it motivates further improvements and helps others discover it too.

---

<div align="center">

### 📚 Made with dedication while mastering software design in Python.

**Happy Learning! 🚀**

</div>
