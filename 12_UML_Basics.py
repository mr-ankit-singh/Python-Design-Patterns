# UML Basics (design samajhne ke liye)

# UML = Unified Modeling Language.
# Code likhne se pehle (ya code samajhne ke liye) design ko DRAWING me dikhane ka standard tareeka.
# Design patterns ki book/blog me jo diagrams hote hain, wo sab UML hi hain.
#
# Is file me:
# - Har relationship ka Python code + diagram (text/Mermaid/PlantUML)
# - Class diagram ki 5 relationships
# - Sequence diagram
# - Tools

'''
  1. Class diagram (box, visibility, relationships)
     a. Association
     b. Aggregation
     c. Composition
     d. Inheritance (Generalization)
     e. Realization (Interface implement)
     f. Dependency
  2. Multiplicity (1, 0..1, *, 1..*)
  3. Sequence diagram
  4. Tools: PlantUML, Mermaid, draw.io
  5. Python code se UML padhna (poora example)
'''


# ============================================================
# 1. Class diagram
# ============================================================

# Class ka box 3 hisson me hota hai:
#
#   +--------------------+
#   |      Student       |   <- 1. Class ka naam
#   +--------------------+
#   | - name: str        |   <- 2. Attributes (data)
#   | - marks: int       |
#   +--------------------+
#   | + get_grade(): str |   <- 3. Methods (kaam)
#   | + study(): None    |
#   +--------------------+
#
# Visibility symbols:
#   +   public      (name)
#   -   private     (__name)
#   #   protected   (_name)
#   ~   package     (rarely used)
#
# Static member       -> underline karte hain
# Abstract class/method -> italic karte hain (ya <<abstract>> likhte hain)
# Interface           -> <<interface>> likhte hain

# Python code -> box
class Student:
    def __init__(self, name, marks):
        self.name = name            # + name: str
        self._city = "Delhi"        # # city: str
        self.__marks = marks        # - marks: int

    def get_grade(self):            # + get_grade(): str
        return "A" if self.__marks > 80 else "B"

print(Student("Amit", 90).get_grade())    # Output: A


# ------------------------------------------------------------
# a. Association  ( ------> )   "use karta hai / jaanta hai"
# ------------------------------------------------------------
# Ek class ka doosri class se saadha sa sambandh.
# Dono ki zindagi alag alag hai.
#
#   Teacher ---------> Student
#   (Teacher ke paas Student ka reference hai)
#
# Text diagram:
#   +---------+  teaches   +---------+
#   | Teacher |----------->| Student |
#   +---------+            +---------+

class Student1:
    def __init__(self, name):
        self.name = name

class Teacher:
    def __init__(self, name):
        self.name = name
        self.students = []                 # Student ka reference

    def add_student(self, student):
        self.students.append(student)

st = Student1("Amit")
t = Teacher("Sharma sir")
t.add_student(st)
del t                                      # Teacher gaya
print(st.name)                             # Output: Amit   (Student zinda hai, alag zindagi)


# ------------------------------------------------------------
# b. Aggregation  ( <>------ khali heera )   "has-a, par alag zinda reh sakta hai"
# ------------------------------------------------------------
# "Whole-Part" relation, par part whole ke bina bhi zinda rehta hai.
# Example: Department aur Teacher. Department band ho jaye, Teacher kahin aur kaam karega.
#
#   +------------+ <>-------- +---------+
#   | Department |            | Teacher |
#   +------------+            +---------+
#   (khali heera Department ki taraf)

class Teacher2:
    def __init__(self, name):
        self.name = name

class Department:
    def __init__(self, name, teachers):    # teachers BAHAR se aaye (inject hue)
        self.name = name
        self.teachers = teachers

ramesh = Teacher2("Ramesh")
dept = Department("Maths", [ramesh])
del dept                                   # Department khatam
print(ramesh.name)                         # Output: Ramesh   (Teacher zinda hai)


# ------------------------------------------------------------
# c. Composition  ( <>------ bhara heera )   "has-a, mar jayega saath"
# ------------------------------------------------------------
# Strong whole-part. Part whole ke bina exist nahi karta.
# Example: House aur Room. House gaya to Room bhi gaya.
#
#   +-------+ <#>-------- +------+
#   | House |             | Room |
#   +-------+             +------+
#   (bhara heera House ki taraf)
#
# Python me pehchaan: part ka object whole ke __init__ ke ANDAR banta hai.

class Room:
    def __init__(self, name):
        self.name = name

class House:
    def __init__(self):
        self.rooms = [Room("Hall"), Room("Kitchen")]    # andar hi bane

house = House()
print([r.name for r in house.rooms])       # Output: ['Hall', 'Kitchen']
# del house karte hi rooms ka koi doosra owner nahi, wo bhi khatam.

# Aggregation vs Composition ka trick:
#   Part bahar se aaya (parameter)      -> Aggregation
#   Part andar banaya (__init__ me)     -> Composition


# ------------------------------------------------------------
# d. Inheritance / Generalization  ( ---------|> )   "is-a"
# ------------------------------------------------------------
# Khali tikona (triangle) PARENT ki taraf, solid line.
#
#          +--------+
#          | Animal |
#          +--------+
#              ^
#              |
#          +--------+
#          |  Dog   |
#          +--------+

class Animal:
    def speak(self):
        return "..."

class Dog(Animal):                         # Dog IS-A Animal
    def speak(self):
        return "Woof"

print(Dog().speak())                       # Output: Woof


# ------------------------------------------------------------
# e. Realization  ( - - - -|> )   "interface implement karta hai"
# ------------------------------------------------------------
# Dotted (tooti hui) line, khali tikona interface ki taraf.
#
#   +-------------------+
#   | <<interface>>     |
#   |    Payment        |
#   +-------------------+
#            ^
#            :   (dotted)
#   +-------------------+
#   |       UPI         |
#   +-------------------+

from abc import ABC, abstractmethod

class Payment(ABC):                        # <<interface>>
    @abstractmethod
    def pay(self, amount): ...

class UPI(Payment):                        # UPI realizes Payment
    def pay(self, amount):
        return f"UPI se Rs.{amount} diye"

print(UPI().pay(100))                      # Output: UPI se Rs.100 diye


# ------------------------------------------------------------
# f. Dependency  ( - - - -> )   "kuch der ke liye use karta hai"
# ------------------------------------------------------------
# Sabse kamzor relation. Class sirf method ke parameter / local variable me
# doosri class use karti hai, attribute ke roop me store nahi karti.
#
#   +--------+  - - - ->  +-----------+
#   | Order  |            | Printer   |
#   +--------+            +-----------+

class Printer:
    def print_text(self, text):
        return f"Printing: {text}"

class Order:
    def print_bill(self, printer: Printer):     # sirf parameter me aaya
        return printer.print_text("Bill")

print(Order().print_bill(Printer()))       # Output: Printing: Bill


# ------------------------------------------------------------
# Relationships ki taqat (kamzor -> mazboot)
# ------------------------------------------------------------
#   Dependency  <  Association  <  Aggregation  <  Composition  <  Inheritance
#
# Cheat sheet:
#   Relation      Line               Arrow/Heera          Python me
#   -----------   ----------------   ------------------   ---------------------------
#   Dependency    dotted             ->  (khula)          method ke parameter me
#   Association   solid              ->  (khula)          self.x = other (reference)
#   Aggregation   solid              khali heera          self.x = bahar se aaya
#   Composition   solid              bhara heera          self.x = andar banaya
#   Inheritance   solid              khali tikona         class B(A)
#   Realization   dotted             khali tikona         class B(InterfaceABC)


# ============================================================
# 2. Multiplicity (kitne objects)
# ============================================================

# Line ke dono ends pe likhte hain:
#   1       exactly ek
#   0..1    zero ya ek (optional)
#   *       zero ya zyada
#   1..*    kam se kam ek
#   2..5    2 se 5 ke beech
#
# Example:
#   Customer 1 --------- 0..* Order
#   (ek Customer ke 0 ya zyada Orders ho sakte hain, ek Order ka exactly ek Customer)

class Customer:
    def __init__(self, name):
        self.name = name
        self.orders = []                   # 0..*  (list)

class OrderItem:
    def __init__(self, customer):
        self.customer = customer           # 1  (exactly ek)
        customer.orders.append(self)

c = Customer("Riya")
OrderItem(c)
OrderItem(c)
print(len(c.orders))                       # Output: 2


# ============================================================
# 3. Sequence diagram
# ============================================================

# Class diagram = STRUCTURE (kaun kaun hai)
# Sequence diagram = BEHAVIOUR (kab kisne kisse kya bola, time ke order me)
#
# Parts:
#   Lifeline        -> upar box + neeche dashed line (har object ka)
#   Message         -> solid arrow  (method call)
#   Return          -> dashed arrow (jawab)
#   Activation bar  -> lambi patli box (object kaam kar raha hai)
#   alt / loop      -> condition aur loop ke frame
#
# Text diagram (login ka flow):
#
#   User          App            AuthService       Database
#    |             |                 |                |
#    |--login()--->|                 |                |
#    |             |--verify(u,p)--->|                |
#    |             |                 |--find_user()-->|
#    |             |                 |<---user--------|
#    |             |<---token--------|                |
#    |<--success---|                 |                |
#    |             |                 |                |
#
# Isko code me likho to:

class Database:
    def find_user(self, username):
        return {"name": username, "password": "123"}

class AuthService:
    def __init__(self, db):
        self.db = db

    def verify(self, username, password):
        user = self.db.find_user(username)
        if user["password"] == password:
            return "TOKEN123"
        return None

class App:
    def __init__(self, auth):
        self.auth = auth

    def login(self, username, password):
        token = self.auth.verify(username, password)
        return "success" if token else "failed"

app = App(AuthService(Database()))
print(app.login("amit", "123"))            # Output: success


# ============================================================
# 4. Tools: PlantUML, Mermaid, draw.io
# ============================================================

# --- Mermaid (text se diagram, GitHub/Notion/Markdown me seedha render hota hai) ---
# Class diagram:
mermaid_class = """
classDiagram
    class Animal {
        +String name
        +speak() str
    }
    class Dog {
        +speak() str
    }
    class Owner
    class Engine
    class Car
    Animal <|-- Dog
    Owner "1" --> "*" Dog : owns
    Car *-- Engine : composition
    Car o-- Owner : aggregation
"""

# Sequence diagram:
mermaid_seq = """
sequenceDiagram
    participant U as User
    participant A as App
    participant S as AuthService
    U->>A: login()
    A->>S: verify(u, p)
    S-->>A: token
    A-->>U: success
"""

# Mermaid arrows (class diagram):
#   <|--    inheritance          *--    composition
#   o--     aggregation          -->    association
#   ..>     dependency           ..|>   realization

print(mermaid_class.strip().splitlines()[0])    # Output: classDiagram
# Isse https://mermaid.live pe paste karke dekh sakte ho.

# --- PlantUML ---
plantuml = """
@startuml
interface Payment {
    +pay(amount)
}
class UPI
class Card
Payment <|.. UPI
Payment <|.. Card
class Order
Order ..> Payment : uses
@enduml
"""

# PlantUML arrows:
#   <|--   inheritance       <|..   realization
#   *--    composition       o--    aggregation
#   -->    association       ..>    dependency
#
# Run: VS Code me "PlantUML" extension, ya https://www.plantuml.com/plantuml

# --- draw.io (diagrams.net) ---
# Drag-and-drop tool, free, browser me chalta hai: https://app.diagrams.net
# UML shapes library on karni padti hai (More Shapes -> UML).
# Jab sundar diagram ya presentation chahiye tab achha hai.

# Kab kya?
#   Mermaid   -> README/docs me, git me text ki tarah save, sabse jaldi
#   PlantUML  -> detailed UML, bade projects
#   draw.io   -> manually drag-drop, presentation


# ============================================================
# 5. Python code se UML padhna (poora example)
# ============================================================

# Neeche ka code padho aur UML me soch: kaunsa relation hai?

class Engine:
    def start(self):
        return "Engine on"

class Driver:
    def __init__(self, name):
        self.name = name

class Logger:
    def log(self, msg):
        print("LOG:", msg)

class Vehicle(ABC):                         # abstract class
    @abstractmethod
    def drive(self): ...

class CarFull(Vehicle):                     # Inheritance: CarFull ---|> Vehicle
    def __init__(self, driver):
        self.engine = Engine()              # Composition: CarFull <#>--- Engine
        self.driver = driver                # Aggregation: CarFull <>--- Driver (bahar se aaya)

    def drive(self, logger: Logger):        # Dependency: CarFull - - -> Logger
        logger.log(f"{self.driver.name} drives, {self.engine.start()}")

car = CarFull(Driver("Amit"))
car.drive(Logger())                         # Output: LOG: Amit drives, Engine on

# Is code ka diagram:
#
#                +-----------------+
#                | <<abstract>>    |
#                |    Vehicle      |
#                +-----------------+
#                         ^
#                         |  (inheritance)
#                +-----------------+  - - - - - - ->  +--------+
#                |     CarFull     |     dependency   | Logger |
#                +-----------------+                  +--------+
#                   <#>         <>
#            composition       aggregation
#                   |             |
#              +--------+     +--------+
#              | Engine |     | Driver |
#              +--------+     +--------+


# ============================================================
# UML kab aur kitna banana chahiye (practical advice)
# ============================================================

# - Poora project ka UML banana zaruri nahi. Sirf complex hisse ka banao.
# - Design pattern seekhte waqt class diagram ko pehle padho, phir code.
# - Interview me design (LLD) ke liye class diagram banana aana chahiye.
# - Pehle class diagram seekho (sabse zyada kaam aata hai), phir sequence diagram.
# - Perfect UML ke chakkar me mat pado, samajh aana zyada zaruri hai.


# ============================================================
# Quick Comparison
# ============================================================

# Association  -> jaanta hai (kamzor link)
# Aggregation  -> has-a, part alag zinda reh sakta hai   (khali heera)
# Composition  -> has-a, part saath marta hai            (bhara heera)
# Inheritance  -> is-a                                   (khali tikona, solid)
# Realization  -> interface implement                    (khali tikona, dotted)
# Dependency   -> temporarily use karta hai              (dotted arrow)
#
# Class diagram    -> structure (kaun kaun)
# Sequence diagram -> behaviour (kab kya hua)


# ============================================================
# Quick Revision
# ============================================================

# Class box
#     -> naam / attributes / methods   (+ public, - private, # protected)
#
# 6 relationships
#     -> Dependency, Association, Aggregation, Composition, Inheritance, Realization
#
# Multiplicity
#     -> 1, 0..1, *, 1..*
#
# Sequence diagram
#     -> lifelines + messages (time upar se neeche)
#
# Tools
#     -> Mermaid (fast), PlantUML (detailed), draw.io (drag-drop)


# ============================================================
# Easy Memory Trick
# ============================================================

# Association  -> "JAANTA HAI"
# Aggregation  -> "HAI, PAR ALAG BHI JEE SAKTA" (khali heera, bahar se aaya)
# Composition  -> "HAI, SAATH MARE"             (bhara heera, andar bana)
# Inheritance  -> "IS-A"                        (khali tikona)
# Realization  -> "WADA KIYA (interface)"       (dotted + tikona)
# Dependency   -> "BAS ABHI KE LIYE"            (dotted arrow)
# Class diagram -> "KAUN HAI"
# Sequence diagram -> "KAB KYA HUA"
