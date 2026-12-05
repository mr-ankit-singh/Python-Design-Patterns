# Python OOP Basics

# OOP = Object Oriented Programming.
# Idea: Code ko "objects" me baanto. Har object ke paas
# - Data hota hai (attributes)
# - Kaam hote hain (methods)
#
# Real life example: "Car" ek blueprint (class) hai,
# aur tumhari Swift, mera Creta -> ye objects hain.
#
# Is file me ye topics hain:
'''
  1. Classes & Objects, __init__, self
  2. Instance vs Class vs Static methods
  3. Class attributes vs Instance attributes
  4. Inheritance (single, multiple, MRO, super())
  5. Polymorphism & Duck typing
  6. Encapsulation (_protected, __private, name mangling)
  7. Abstraction
  8. Composition vs Inheritance
'''


# ============================================================
# 1. Classes & Objects, __init__, self
# ============================================================

# class     -> blueprint (naksha)
# object    -> blueprint se bani asli cheez
# __init__  -> constructor, object banate hi automatically chalta hai
# self      -> "current object" ka reference (jis object pe method chala)

class Dog:
    def __init__(self, name, age):
        self.name = name      # instance attribute
        self.age = age

    def bark(self):
        return f"{self.name} says Woof!"

d1 = Dog("Tommy", 3)
d2 = Dog("Bruno", 5)

print(d1.bark())    # Output: Tommy says Woof!
print(d2.name)      # Output: Bruno
print(d1 is d2)     # Output: False (dono alag objects hain)

# Note: d1.bark() internally Dog.bark(d1) hota hai.
# Isiliye method ke andar pehla parameter "self" hota hai.
print(Dog.bark(d1))  # Output: Tommy says Woof!


# ============================================================
# 2. Instance vs Class vs Static methods
# ============================================================

# Instance method -> self leta hai, object ka data use karta hai
# @classmethod    -> cls leta hai, poori class ka data use karta hai
#                    (alternative constructor banane me bahut useful)
# @staticmethod   -> na self na cls, bas class ke andar rakha normal function

class Employee:
    company = "TechCorp"     # class attribute
    count = 0

    def __init__(self, name, salary):
        self.name = name
        self.salary = salary
        Employee.count += 1

    def show(self):                          # instance method
        return f"{self.name} earns {self.salary}"

    @classmethod
    def change_company(cls, new_name):       # class method
        cls.company = new_name

    @classmethod
    def from_string(cls, text):              # alternative constructor
        name, salary = text.split("-")
        return cls(name, int(salary))

    @staticmethod
    def is_valid_salary(salary):             # static method
        return salary > 0

e1 = Employee("Amit", 50000)
e2 = Employee.from_string("Riya-60000")

print(e2.show())                       # Output: Riya earns 60000
print(Employee.count)                  # Output: 2
print(Employee.is_valid_salary(-5))    # Output: False

Employee.change_company("NewCorp")
print(e1.company)                      # Output: NewCorp

# Kab kya use karein?
# - Object ka data chahiye          -> instance method
# - Class ka data / naya object     -> classmethod
# - Sirf utility, kisi data ki zarurat nahi -> staticmethod


# ============================================================
# 3. Class attributes vs Instance attributes
# ============================================================

# Class attribute    -> sab objects me shared
# Instance attribute -> har object ka apna

class Student:
    school = "DPS"                # class attribute

    def __init__(self, name):
        self.name = name          # instance attribute

s1 = Student("Ankit")
s2 = Student("Rahul")
print(s1.school, s2.school)       # Output: DPS DPS

Student.school = "KV"             # class se badla -> sab pe asar
print(s1.school, s2.school)       # Output: KV KV

s1.school = "Private"             # object pe naya instance attribute bana (shadowing)
print(s1.school, s2.school, Student.school)   # Output: Private KV KV

# DANGER: Mutable class attribute (list/dict) sab objects me shared hota hai!

class BadCart:
    items = []                    # galat: shared list
    def add(self, x):
        self.items.append(x)

a = BadCart()
b = BadCart()
a.add("apple")
print(b.items)                    # Output: ['apple']  (b ne to add hi nahi kiya!)

class GoodCart:
    def __init__(self):
        self.items = []           # sahi: har object ki apni list
    def add(self, x):
        self.items.append(x)

a = GoodCart()
b = GoodCart()
a.add("apple")
print(b.items)                    # Output: []


# ============================================================
# 4. Inheritance (single, multiple, MRO, super())
# ============================================================

# Inheritance = Child class, Parent class ka code reuse karti hai ("is-a" relation)

# --- Single inheritance ---
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "Some sound"

class Cat(Animal):
    def __init__(self, name, color):
        super().__init__(name)      # parent ka __init__ call
        self.color = color

    def speak(self):                # method overriding
        return f"{self.name} says Meow"

c = Cat("Kitty", "white")
print(c.speak())                    # Output: Kitty says Meow
print(isinstance(c, Animal))        # Output: True
print(issubclass(Cat, Animal))      # Output: True

# --- Multiple inheritance + MRO ---
# MRO = Method Resolution Order -> Python kis order me parent classes me method dhundta hai

class A:
    def hello(self):
        return "A"

class B(A):
    def hello(self):
        return "B->" + super().hello()

class C(A):
    def hello(self):
        return "C->" + super().hello()

class D(B, C):
    def hello(self):
        return "D->" + super().hello()

print(D().hello())                          # Output: D->B->C->A
print([cls.__name__ for cls in D.__mro__])  # Output: ['D', 'B', 'C', 'A', 'object']

# Note: super() "parent" nahi, MRO me "agli class" ko call karta hai.
# Isiliye B ka super().hello() A nahi, C ko call karta hai (diamond problem solve).


# ============================================================
# 5. Polymorphism & Duck typing
# ============================================================

# Polymorphism = "Ek naam, kai roop". Same method name, alag behaviour.

class Shape:
    def area(self):
        raise NotImplementedError

class Circle(Shape):
    def __init__(self, r):
        self.r = r
    def area(self):
        return round(3.14 * self.r ** 2, 2)

class Rectangle(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h

for shape in [Circle(2), Rectangle(3, 4)]:
    print(shape.area())             # Output: 12.56  aur  12

# Duck typing = "Agar cheez duck jaisi chalti aur bolti hai, to wo duck hai."
# Python type nahi dekhta, sirf ye dekhta hai ki method hai ya nahi.

class Duck:
    def speak(self):
        return "Quack"

class Robot:                         # Animal se inherit nahi kiya!
    def speak(self):
        return "Beep"

def make_it_speak(thing):
    print(thing.speak())

make_it_speak(Duck())                # Output: Quack
make_it_speak(Robot())               # Output: Beep


# ============================================================
# 6. Encapsulation (_protected, __private, name mangling)
# ============================================================

# Encapsulation = Data ko class ke andar chhupana, bahar se control me access dena.
#
#  name      -> public       (sab use kar sakte hain)
#  _name     -> protected    (convention: "andar ki cheez hai, mat chhuo")
#  __name    -> private      (Python naam badal deta hai: name mangling)

class BankAccount:
    def __init__(self, owner, balance):
        self.owner = owner           # public
        self._bank = "SBI"           # protected (sirf convention)
        self.__balance = balance     # private (mangled)

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount

    def get_balance(self):
        return self.__balance

acc = BankAccount("Ravi", 1000)
acc.deposit(500)

print(acc.get_balance())             # Output: 1500
print(acc._bank)                     # Output: SBI  (chal jata hai, par galat practice)

try:
    print(acc.__balance)
except AttributeError as e:
    print("Error:", e)               # Output: Error: 'BankAccount' object has no attribute '__balance'

# Name mangling: __balance asal me _BankAccount__balance ban jata hai
print(acc._BankAccount__balance)     # Output: 1500
print([a for a in dir(acc) if "balance" in a])   # Output: ['_BankAccount__balance', 'get_balance']

# Note: Python me "true private" nahi hota. Ye sirf accident se bachne ke liye hai.


# ============================================================
# 7. Abstraction
# ============================================================

# Abstraction = Andar ki complexity chhupao, bahar sirf zaruri interface dikhao.
# Example: Car chalate waqt tum sirf steering/accelerator use karte ho,
# engine ke andar kya ho raha hai wo nahi jaante.

class CoffeeMachine:
    def make_coffee(self):               # user ko sirf ye dikhta hai
        self._boil_water()
        self._add_coffee()
        return "Coffee ready!"

    def _boil_water(self):               # internal details chhupi hui
        pass

    def _add_coffee(self):
        pass

print(CoffeeMachine().make_coffee())     # Output: Coffee ready!

# Abstraction ko force karne ke liye abc.ABC use hota hai
# (uska detail file 02 me hai).


# ============================================================
# 8. Composition vs Inheritance
# ============================================================

# Inheritance -> "is-a"  (Dog IS-A Animal)
# Composition -> "has-a" (Car HAS-A Engine)
#
# Golden rule: "Favour composition over inheritance"
# Kyunki inheritance classes ko tightly jod deta hai,
# composition me parts badalna aasan hota hai.

class Engine:
    def start(self):
        return "Engine started"

class Car:
    def __init__(self):
        self.engine = Engine()           # Car ke andar Engine object

    def start(self):
        return self.engine.start() + " -> Car running"

print(Car().start())                     # Output: Engine started -> Car running

# Composition ka fayda: engine badalna ho to bas object swap karo

class ElectricEngine:
    def start(self):
        return "Silent motor started"

class FlexibleCar:
    def __init__(self, engine):
        self.engine = engine             # bahar se do (dependency injection)

    def start(self):
        return self.engine.start()

print(FlexibleCar(Engine()).start())          # Output: Engine started
print(FlexibleCar(ElectricEngine()).start())  # Output: Silent motor started


# ============================================================
# Quick Comparison
# ============================================================

# Instance method  -> self, object ka data
# @classmethod     -> cls, class ka data / alternative constructor
# @staticmethod    -> kuch nahi, bas utility function
#
# Class attribute    -> sab objects me shared
# Instance attribute -> har object ka apna
#
# _x   -> protected (convention)
# __x  -> private (name mangling)
#
# Inheritance -> is-a
# Composition -> has-a


# ============================================================
# Quick Revision
# ============================================================

# class / object
#     -> blueprint / uski asli copy
#
# __init__ , self
#     -> constructor / current object
#
# super()
#     -> MRO me agli class ko call karta hai
#
# Polymorphism
#     -> same method naam, alag behaviour
#
# Duck typing
#     -> type nahi, behaviour dekho
#
# Encapsulation
#     -> data chhupao (_x, __x)
#
# Composition
#     -> object ke andar object (has-a), inheritance se zyada flexible


# ============================================================
# Easy Memory Trick
# ============================================================

# self          -> "MAIN KHUD"
# cls           -> "MERI CLASS"
# staticmethod  -> "BINA SELF-CLS"
# _x            -> "MAT CHHUO"
# __x           -> "CHHUPA DIYA"
# super()       -> "AGLI CLASS (MRO)"
# Composition   -> "HAS-A"
# Inheritance   -> "IS-A"
