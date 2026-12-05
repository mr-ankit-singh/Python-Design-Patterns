# Pillars of OOP (Encapsulation, Abstraction, Inheritance, Polymorphism)

# OOP ke 4 stambh (pillars) hain. Har design pattern, har SOLID principle
# inhi 4 par khada hai. Isliye inko sirf definition se nahi, REAL examples se samjho.
#
# Ek line me:
#   Encapsulation -> Data + uske methods ek jagah, data ko surakshit rakho
#   Abstraction   -> Andar ki complexity chhupao, bahar sirf zaruri dikhao
#   Inheritance   -> Purani class se naya code banao (code reuse, is-a)
#   Polymorphism  -> Ek hi naam, alag alag behaviour
#
# Is file ke topics:
'''
  1. Encapsulation
     - Kya hai, kyun zaruri hai (bina encapsulation ke bug)
     - Public / _protected / __private
     - Getter/Setter ki jagah @property
     - Invariants (class ke rules) ko bachana
     - Encapsulation ka mistake: getter-setter spam
  2. Abstraction
     - Interface vs Implementation
     - ABC se abstraction force karna
     - Abstraction vs Encapsulation (farak)
     - Leaky abstraction
  3. Inheritance
     - Single, Multilevel, Hierarchical, Multiple
     - Method overriding, super()
     - is-a test, kab inheritance galat hai
     - Inheritance ke nuksan (fragile base class)
  4. Polymorphism
     - Method overriding (runtime)
     - Duck typing
     - Operator overloading
     - Overloading ka Python tareeka (default args, singledispatch)
     - Polymorphism ka fayda: if-elif hatana
  5. Chaaron ko ek saath (Library / Payment example)
'''


# ============================================================
# 1. ENCAPSULATION
# ============================================================

# Definition:
# Data (attributes) aur us data pe kaam karne wale methods ko EK class me bandhna,
# aur data ko seedha bahar se chhoone se rokna. Data tak sirf methods ke raaste jao.
#
# Real life: ATM machine. Tum paise seedha vault se nahi nikalte,
# ATM ke buttons (methods) se nikalte ho. ATM check karta hai PIN, balance, limit.

# --- 1.1 Bina Encapsulation: bug ka ghar ---
class BadAccount:
    def __init__(self, balance):
        self.balance = balance        # public, koi bhi badal sakta hai

acc = BadAccount(1000)
acc.balance = -99999                  # koi rok nahi raha
print(acc.balance)                    # Output: -99999   (bank ke liye disaster)

acc.balance = "abc"                   # string bhi daal di
print(acc.balance)                    # Output: abc

# --- 1.2 Encapsulation ke saath ---
class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.__balance = 0            # private
        self.__transactions = []      # private
        if balance:
            self.deposit(balance)     # rule setter se hi guzre

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit positive hona chahiye")
        self.__balance += amount
        self.__transactions.append(("deposit", amount))

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdraw positive hona chahiye")
        if amount > self.__balance:
            raise ValueError("Balance kam hai")
        self.__balance -= amount
        self.__transactions.append(("withdraw", amount))

    @property
    def balance(self):                # read-only: bahar se sirf dekh sakte
        return self.__balance

    def history(self):
        return list(self.__transactions)   # COPY do, original list nahi (leak mat karo)

acc = BankAccount("Amit", 1000)
acc.deposit(500)
acc.withdraw(200)
print(acc.balance)                    # Output: 1300

try:
    acc.withdraw(5000)
except ValueError as e:
    print("Error:", e)                # Output: Error: Balance kam hai

try:
    acc.balance = 0                   # property ka setter hai hi nahi
except AttributeError:
    print("Balance seedha nahi badal sakte")   # Output: Balance seedha nahi badal sakte

# History ki copy badalne se asli history nahi badalti
h = acc.history()
h.clear()
print(len(acc.history()))             # Output: 3   (asli safe hai)

# --- 1.3 Visibility levels (Python me convention + mangling) ---
class Demo:
    def __init__(self):
        self.public = 1               # sab use karein
        self._protected = 2           # "andar ki cheez, mat chhuo" (convention)
        self.__private = 3            # naam badal jata hai (name mangling)

d = Demo()
print(d.public)                       # Output: 1
print(d._protected)                   # Output: 2   (chal jata hai, par galat practice)
print(d._Demo__private)               # Output: 3   (mangled naam se mil jata hai)
# Python "consenting adults" philosophy: rok nahi, sirf ishara karta hai.

# --- 1.4 Invariants (class ke rules) ---
# Invariant = wo rule jo object ki poori zindagi me SAHI rehna chahiye.
# Encapsulation ka asli maqsad: invariant ko toot'ne se bachana.

class Temperature:
    """Invariant: temperature absolute zero (-273.15) se neeche nahi ja sakti."""
    def __init__(self, celsius):
        self.celsius = celsius        # setter se guzrega

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("Absolute zero se neeche nahi")
        self._celsius = value

t = Temperature(25)
t.celsius = -10
print(t.celsius)                      # Output: -10
try:
    t.celsius = -500
except ValueError as e:
    print(e)                          # Output: Absolute zero se neeche nahi

# Object kabhi "invalid state" me nahi hona chahiye, bante hi aur badalte waqt bhi.

# --- 1.5 Internal list leak karne ka bug ---
class BadTeam:
    def __init__(self):
        self.__members = []

    def get_members(self):
        return self.__members         # asli list de di -> encapsulation tut gayi

tm = BadTeam()
tm.get_members().append("Hacker")     # bahar se andar ghus gaye
print(tm.get_members())               # Output: ['Hacker']

class GoodTeam:
    def __init__(self):
        self.__members = []

    def add(self, name):
        if name in self.__members:
            raise ValueError("Already hai")
        self.__members.append(name)

    def members(self):
        return tuple(self.__members)  # immutable copy

g = GoodTeam()
g.add("Ravi")
print(g.members())                    # Output: ('Ravi',)

# --- 1.6 Mistake: Getter/Setter spam (Java style) ---
# Python me har attribute ke liye get_x / set_x mat likho.
# Pehle normal attribute rakho. Jab rule chahiye tab @property laga do.
# Bahar ka code (obj.x) change nahi hota.

class Point:                          # simple data: public attribute bilkul theek
    def __init__(self, x, y):
        self.x = x
        self.y = y

p = Point(1, 2)
p.x = 10
print(p.x)                            # Output: 10


# ============================================================
# 2. ABSTRACTION
# ============================================================

# Definition:
# Bahar sirf "kya kar sakte ho" dikhao, "kaise hota hai" chhupao.
# User ko complexity se bachana. Interface simple, implementation andar.
#
# Real life: TV remote. Button dabao, channel badal jata hai.
# Andar kaunsa circuit hai, tumhe jaanne ki zarurat nahi.

# --- 2.1 Simple abstraction (saaf interface) ---
class EmailSender:
    def send(self, to, subject, body):    # user ko sirf ye dikhta hai
        conn = self._connect()
        msg = self._format(to, subject, body)
        self._transmit(conn, msg)
        return f"Email sent to {to}"

    def _connect(self):                   # andar ki details
        return "smtp-connection"

    def _format(self, to, subject, body):
        return f"To:{to}|{subject}|{body}"

    def _transmit(self, conn, msg):
        pass

print(EmailSender().send("a@x.com", "Hi", "Hello"))   # Output: Email sent to a@x.com

# --- 2.2 ABC se abstraction force karna ---
from abc import ABC, abstractmethod

class Database(ABC):
    @abstractmethod
    def connect(self): ...
    @abstractmethod
    def query(self, sql): ...

class MySQL(Database):
    def connect(self):
        return "MySQL connected"
    def query(self, sql):
        return f"MySQL ran: {sql}"

class MongoDB(Database):
    def connect(self):
        return "Mongo connected"
    def query(self, sql):
        return f"Mongo ran: {sql}"

def run_report(db: Database):             # sirf abstraction jaanta hai
    print(db.connect())
    print(db.query("SELECT 1"))

run_report(MySQL())
# Output:
# MySQL connected
# MySQL ran: SELECT 1
run_report(MongoDB())
# Output:
# Mongo connected
# Mongo ran: SELECT 1

try:
    Database()
except TypeError:
    print("Abstract class ka object nahi banta")   # Output: Abstract class ka object nahi banta

# --- 2.3 Abstraction vs Encapsulation (SABSE ZARURI FARAK) ---
# Abstraction   -> DESIGN level pe: "kya dikhana hai" (interface), complexity chhupana
# Encapsulation -> IMPLEMENTATION level pe: "data ko kaise surakshit rakhna hai"
#
# Ek example:
#   Car ka steering/accelerator -> ABSTRACTION (simple interface)
#   Engine ka band dabba, fuel level seedha badal nahi sakte -> ENCAPSULATION
#
# Abstraction ek sawal hai: "User ko kya chahiye?"
# Encapsulation ek sawal hai: "Data ko galat haath me jaane se kaise bachaun?"

# --- 2.4 Leaky abstraction (jab abstraction fail ho jaye) ---
# Abstraction ke andar ki detail bahar nikal aaye to wo "leaky" hai.

class LeakyStorage:
    def save(self, data):
        # Bahar wale ko sql ka format pata hona padta hai -> leak
        return f"INSERT INTO t VALUES ('{data}')"

class CleanStorage:
    def save(self, data):
        self._write(data)
        return "saved"

    def _write(self, data):
        pass

# Abstraction accha tab hai jab bahar wale ko andar ki technology (SQL, file, network)
# ke baare me kuch na jaanna pade.


# ============================================================
# 3. INHERITANCE
# ============================================================

# Definition:
# Child class parent ka code (attributes + methods) paa leti hai, aur apna extra jod sakti hai.
# Relation: "IS-A". Dog IS-A Animal.
#
# Fayda: Code reuse, common cheez ek jagah.

# --- 3.1 Single inheritance ---
class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        return f"{self.name} is eating"

    def speak(self):
        return "..."

class Dog(Animal):
    def speak(self):                      # overriding
        return f"{self.name} says Woof"

class Cat(Animal):
    def speak(self):
        return f"{self.name} says Meow"

d = Dog("Tommy")
print(d.eat())                            # Output: Tommy is eating   (parent se mila)
print(d.speak())                          # Output: Tommy says Woof   (apna)

# --- 3.2 Multilevel inheritance (dada -> papa -> bachcha) ---
class Vehicle:
    def start(self):
        return "Vehicle start"

class Car(Vehicle):
    def drive(self):
        return "Car drive"

class SportsCar(Car):
    def turbo(self):
        return "Turbo ON"

s = SportsCar()
print(s.start(), "|", s.drive(), "|", s.turbo())
# Output: Vehicle start | Car drive | Turbo ON

# --- 3.3 Hierarchical (ek parent, kai bachche) ---  (Animal -> Dog, Cat upar dekha)

# --- 3.4 Multiple inheritance ---
class Flyer:
    def fly(self):
        return "Flying"

class Swimmer:
    def swim(self):
        return "Swimming"

class Duck(Flyer, Swimmer):
    pass

dk = Duck()
print(dk.fly(), dk.swim())                # Output: Flying Swimming

# --- 3.5 super() aur parent ka kaam extend karna ---
class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def details(self):
        return f"{self.name} earns {self.salary}"

class Manager(Employee):
    def __init__(self, name, salary, team_size):
        super().__init__(name, salary)    # parent ka setup
        self.team_size = team_size

    def details(self):
        return super().details() + f" and manages {self.team_size} people"

print(Manager("Riya", 90000, 5).details())
# Output: Riya earns 90000 and manages 5 people

# --- 3.6 is-a test ---
# Inheritance tab lagao jab "B IS-A A" sach me sahi ho AUR A ke SAARE behaviours B pe lagu hon.
#   Dog IS-A Animal          -> sahi
#   Car IS-A Engine          -> galat (Car HAS-A Engine, composition)
#   Stack IS-A list          -> galat (Stack me list.insert(0, x) nahi hona chahiye)

# Galat inheritance ka nuksan
class BadStack(list):
    def push(self, x):
        self.append(x)

bs = BadStack()
bs.push(1)
bs.push(2)
bs.insert(0, 99)                          # stack me neeche se insert, stack tut gaya
print(bs)                                 # Output: [99, 1, 2]

class GoodStack:                          # composition
    def __init__(self):
        self._items = []
    def push(self, x):
        self._items.append(x)
    def pop(self):
        return self._items.pop()

gs = GoodStack()
gs.push(1)
gs.push(2)
print(gs.pop())                           # Output: 2

# --- 3.7 Inheritance ke nuksan: Fragile Base Class ---
# Parent me chhota badlav, saare bachchon ko tod sakta hai.
class Counter:
    def __init__(self):
        self.count = 0

    def add(self, x):
        self.count += 1
        return x

    def add_all(self, items):
        for i in items:
            self.add(i)             # andar add() call hota hai

class DoubleCounter(Counter):
    def add(self, x):
        self.count += 1             # extra gin liya
        return super().add(x)

dc = DoubleCounter()
dc.add_all([1, 2, 3])
print(dc.count)                     # Output: 6   (3 expected tha, par add_all ne add call kiya)
# Parent ki internal detail (add_all me add call) child ke liye surprise ban gayi.
# Isiliye "Composition over inheritance" (file 19).

# isinstance / issubclass
print(isinstance(d, Dog), isinstance(d, Animal))   # Output: True True
print(issubclass(Dog, Animal))                     # Output: True


# ============================================================
# 4. POLYMORPHISM
# ============================================================

# Definition:
# "Poly" = kai, "morph" = roop. Ek hi interface (method naam), alag alag behaviour.
# Calling code ko pata nahi hota (aur zarurat bhi nahi) ki asli object kaunsa hai.

# --- 4.1 Method overriding (runtime polymorphism) ---
class Shape:
    def area(self):
        raise NotImplementedError

class Circle(Shape):
    def __init__(self, r):
        self.r = r
    def area(self):
        return round(3.14159 * self.r ** 2, 2)

class Rectangle(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h

class Triangle(Shape):
    def __init__(self, b, h):
        self.b, self.h = b, h
    def area(self):
        return 0.5 * self.b * self.h

shapes = [Circle(2), Rectangle(3, 4), Triangle(4, 5)]
for s in shapes:
    print(type(s).__name__, s.area())
# Output:
# Circle 12.57
# Rectangle 12
# Triangle 10.0

print(sum(s.area() for s in shapes))      # Output: 34.57
# Naya shape (Square) add karo to upar wala loop badalna nahi padega.

# --- 4.2 Polymorphism ka asli fayda: if-elif hatana ---
# BINA polymorphism:
def area_bad(shape):
    if shape["type"] == "circle":
        return 3.14159 * shape["r"] ** 2
    elif shape["type"] == "rect":
        return shape["w"] * shape["h"]
    # naya shape = yahan aur elif (har baar purani function badlo)

# Polymorphism ke saath: object khud jaanta hai kaise area nikalna hai. (upar dekha)

# --- 4.3 Duck typing ---
# Class ka inheritance zaruri nahi, bas method hona chahiye.
class Dog2:
    def speak(self): return "Woof"

class Robot:
    def speak(self): return "Beep"

class Person:
    def speak(self): return "Hello"

for thing in (Dog2(), Robot(), Person()):
    print(thing.speak())
# Output:
# Woof
# Beep
# Hello

# Built-in me duck typing: len() kisi bhi us cheez pe chalta hai jisme __len__ ho
print(len("abc"), len([1, 2]), len({"a": 1}))    # Output: 3 2 1

# --- 4.4 Operator overloading (+ ke alag alag matlab) ---
print(1 + 2)                              # Output: 3
print("a" + "b")                          # Output: ab
print([1] + [2])                          # Output: [1, 2]

class Money:
    def __init__(self, amount):
        self.amount = amount
    def __add__(self, other):
        return Money(self.amount + other.amount)
    def __repr__(self):
        return f"Money({self.amount})"

print(Money(50) + Money(25))              # Output: Money(75)

# --- 4.5 Method overloading: Python me nahi hota, tareeke ye hain ---
# Java me same naam, alag parameters. Python me aakhri def jeet'ti hai.
class Calc:
    def add(self, a, b):
        return a + b
    def add(self, a, b, c):               # upar wala overwrite ho gaya
        return a + b + c

try:
    Calc().add(1, 2)
except TypeError:
    print("Pehla add gayab ho gaya")      # Output: Pehla add gayab ho gaya

# Tareeka 1: default arguments
class Calc2:
    def add(self, a, b, c=0):
        return a + b + c

print(Calc2().add(1, 2), Calc2().add(1, 2, 3))    # Output: 3 6

# Tareeka 2: *args
def total(*nums):
    return sum(nums)

print(total(1, 2), total(1, 2, 3, 4))     # Output: 3 10

# Tareeka 3: functools.singledispatch (type ke hisaab se)
from functools import singledispatch

@singledispatch
def describe(x):
    return f"Object: {x}"

@describe.register(int)
def _(x):
    return f"Integer {x}"

@describe.register(str)
def _(x):
    return f"String '{x}'"

@describe.register(list)
def _(x):
    return f"List of {len(x)}"

print(describe(5))                        # Output: Integer 5
print(describe("hi"))                     # Output: String 'hi'
print(describe([1, 2]))                   # Output: List of 2
print(describe(2.5))                      # Output: Object: 2.5

# --- 4.6 Compile-time vs Runtime polymorphism ---
# Compile-time (overloading)  -> Python me nahi (dynamic language)
# Runtime (overriding)        -> Python me haan, har method call runtime pe decide hota hai


# ============================================================
# 5. CHAARON PILLARS EK SAATH (Payment System)
# ============================================================

class Payment(ABC):                       # ABSTRACTION: interface
    def __init__(self, amount):
        if amount <= 0:
            raise ValueError("Amount positive ho")
        self._amount = amount             # ENCAPSULATION: andar ka data

    @abstractmethod
    def pay(self): ...

    def receipt(self):                    # INHERITANCE: common code parent me
        return f"Receipt: Rs.{self._amount} via {type(self).__name__}"

class UPIPayment(Payment):                # INHERITANCE
    def pay(self):                        # POLYMORPHISM: apna tareeka
        return f"UPI se Rs.{self._amount} bheje"

class CardPayment(Payment):
    def __init__(self, amount, card_no):
        super().__init__(amount)
        self.__card_no = card_no          # ENCAPSULATION: private data

    def pay(self):
        return f"Card ****{self.__card_no[-4:]} se Rs.{self._amount} kate"

class CashPayment(Payment):
    def pay(self):
        return f"Cash Rs.{self._amount} liya"

def checkout(payments):                   # sirf Payment jaanta hai (abstraction + polymorphism)
    for p in payments:
        print(p.pay())
        print(p.receipt())

checkout([UPIPayment(500), CardPayment(1200, "1234567812345678"), CashPayment(300)])
# Output:
# UPI se Rs.500 bheje
# Receipt: Rs.500 via UPIPayment
# Card ****5678 se Rs.1200 kate
# Receipt: Rs.1200 via CardPayment
# Cash Rs.300 liya
# Receipt: Rs.300 via CashPayment

# Kaun sa pillar kahan:
#   Payment(ABC) + @abstractmethod -> Abstraction
#   _amount, __card_no, validation -> Encapsulation
#   Payment se bache, receipt reuse -> Inheritance
#   checkout() me p.pay()          -> Polymorphism


# ============================================================
# Quick Comparison
# ============================================================

# Encapsulation -> DATA ko bachana         (private, property, validation)
# Abstraction   -> COMPLEXITY chhupana     (simple interface, ABC)
# Inheritance   -> CODE reuse              (is-a, parent/child)
# Polymorphism  -> EK interface, KAI roop  (overriding, duck typing)
#
# Encapsulation vs Abstraction:
#   Encapsulation = "data ko tala lagao"
#   Abstraction   = "andar ka kaam parde me rakho"
#
# Inheritance vs Composition:
#   Inheritance = is-a (tight)   |   Composition = has-a (flexible)


# ============================================================
# Quick Revision
# ============================================================

# Encapsulation
#     -> data + methods ek jagah, invariant bachao, _x / __x / @property
#     -> internal mutable objects ki copy do, original nahi
#
# Abstraction
#     -> interface vs implementation, ABC, leaky abstraction se bacho
#
# Inheritance
#     -> is-a, super(), overriding; galat jagah use = fragile base class
#
# Polymorphism
#     -> overriding + duck typing; if-elif ka badal
#     -> Python me overloading nahi (default args / singledispatch)


# ============================================================
# Easy Memory Trick
# ============================================================

# Encapsulation -> "TALA LAGAO"
# Abstraction   -> "PARDA DALO"
# Inheritance   -> "VIRASAT"
# Polymorphism  -> "EK NAAM, KAI KAAM"
# invariant     -> "RULE JO KABHI NA TOOTE"
# Fragile base  -> "PAPA BADLE, BACHCHE ROYE"
