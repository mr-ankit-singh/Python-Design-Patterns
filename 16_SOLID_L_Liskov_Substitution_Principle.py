# SOLID - L: Liskov Substitution Principle (LSP)

# "Subclass ko parent ki jagah use karne par program sahi chalna chahiye."
# (Objects of a superclass should be replaceable with objects of its subclasses
#  without breaking the program.) - Barbara Liskov
#
# Matlab: Agar code Parent se kaam kar raha hai, to Parent ki jagah koi bhi Child
# daalo, code ko pata bhi nahi chalna chahiye aur kuch tutna nahi chahiye.
#
# Real life: Tumne "pen" maanga. Koi bhi pen (ball pen, gel pen, fountain pen)
# do, likha jayega. Par agar koi "pen" aisa ho jo likhta hi nahi, to wo pen nahi hai,
# chahe naam pen ho. Naam se "is-a" kaafi nahi, BEHAVIOUR bhi same hona chahiye.

'''
  1. LSP kya hai (is-a behaviour wala hai, sirf naam wala nahi)
  2. Classic galat example: Rectangle - Square
  3. Fix: Rectangle-Square ko sahi design karna
  4. Example 2: Bird - Penguin (flying)
  5. LSP ke rules (preconditions, postconditions, invariants, exceptions)
  6. Example 3: Parent ka kaam bigaadna (return type / exception)
  7. Example 4: NotImplementedError smell
  8. Example 5: Read-only collection
  9. LSP ko test se verify karna (contract test)
  10. Type hints aur LSP (mypy)
  11. LSP todne ke signs
  12. LSP aur Inheritance vs Composition
'''


# ============================================================
# 1. LSP kya hai
# ============================================================

# Inheritance me IS-A ka matlab sirf "naam me relation" nahi.
# Child ko Parent ka "contract" (wada) nibhana padta hai:
#
#   1. Parent jo input accept karta hai, child bhi kare (zyada sakht na bane)
#   2. Parent jo guarantee deta hai (output), child bhi de (kam na kare)
#   3. Parent ke rules (invariants) child tode nahi
#   4. Parent jo exceptions deta hai, child naye surprise exceptions na de
#
# Agar ye toot gaye -> child parent ki jagah SUBSTITUTE nahi ho sakta -> LSP violation.


# ============================================================
# 2. Classic galat example: Rectangle - Square
# ============================================================

# Maths me "Square IS-A Rectangle" sach hai. Code me nahi!

class Rectangle:
    def __init__(self, width, height):
        self._width = width
        self._height = height

    @property
    def width(self):
        return self._width

    @width.setter
    def width(self, value):
        self._width = value

    @property
    def height(self):
        return self._height

    @height.setter
    def height(self, value):
        self._height = value

    def area(self):
        return self._width * self._height

class Square(Rectangle):
    def __init__(self, side):
        super().__init__(side, side)

    @Rectangle.width.setter
    def width(self, value):
        self._width = value
        self._height = value           # square me dono same rakhne hain

    @Rectangle.height.setter
    def height(self, value):
        self._width = value
        self._height = value

# Ek aisa function jo Rectangle ke saath bilkul theek kaam karta hai:
def resize_and_check(rect):
    rect.width = 5
    rect.height = 4
    return rect.area()                 # Rectangle ke liye 5*4 = 20 hona chahiye

print(resize_and_check(Rectangle(1, 1)))    # Output: 20   (sahi)
print(resize_and_check(Square(1)))          # Output: 16   (GALAT! 20 hona chahiye tha)

# Kya hua?
#   rect.width = 5   -> Square me height bhi 5 ho gayi
#   rect.height = 4  -> Square me width bhi 4 ho gayi
#   area = 4*4 = 16
#
# Function ne Rectangle ka behaviour maana ("width aur height alag alag hain"),
# Square ne wo wada tod diya. Square, Rectangle ki jagah substitute nahi ho paya.
# -> LSP violation. Problem inheritance ki hai: "behaviour" same nahi tha.


# ============================================================
# 3. Fix: Sahi design
# ============================================================

# Tareeka 1: Common abstract Shape banao, dono us se inherit (siblings), ek doosre se nahi.

from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self): ...

class Rect(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height
    def area(self):
        return self.width * self.height

class Sq(Shape):
    def __init__(self, side):
        self.side = side
    def area(self):
        return self.side ** 2

shapes = [Rect(5, 4), Sq(4)]
print([s.area() for s in shapes])      # Output: [20, 16]
# Ab koi ye nahi maanta ki "width/height alag set kar sakte ho" jo Sq tod de.

# Tareeka 2: Immutable shapes (setter hi nahi -> mutation ka contract hi nahi)
from dataclasses import dataclass

@dataclass(frozen=True)
class ImmRect:
    width: float
    height: float
    def area(self): return self.width * self.height

@dataclass(frozen=True)
class ImmSquare:
    side: float
    def area(self): return self.side ** 2

# Tareeka 3: Composition ya factory function
def make_square(side):
    return Rect(side, side)            # Square ek alag class nahi, bas special Rect

print(make_square(3).area())           # Output: 9

# Seekh: Real-world "is-a" aur code ka "is-a" alag hota hai.
# Code me "is-a" ka matlab: "Parent ke saare kaam jaise parent karta hai, waise kar sakta hai".


# ============================================================
# 4. Example 2: Bird - Penguin
# ============================================================

# --- Galat design ---
class BirdBad:
    def fly(self):
        return "Flying"

class SparrowBad(BirdBad):
    pass

class PenguinBad(BirdBad):
    def fly(self):
        raise Exception("Penguin udd nahi sakta!")     # parent ka wada tod diya

def make_it_fly(bird):
    return bird.fly()

print(make_it_fly(SparrowBad()))       # Output: Flying
try:
    print(make_it_fly(PenguinBad()))   # Program crash
except Exception as e:
    print("Crash:", e)                 # Output: Crash: Penguin udd nahi sakta!

# Is-a: "Penguin is a Bird" (sach), par "BirdBad" ne wada kiya "har bird udd sakta hai" (galat).
# Galti parent ki design me thi.

# --- Sahi design: capability ke hisaab se alag karo ---
class Bird:
    def eat(self):
        return "Eating"

class FlyingBird(Bird):
    def fly(self):
        return "Flying"

class Sparrow(FlyingBird):
    pass

class Penguin(Bird):                   # FlyingBird se inherit nahi
    def swim(self):
        return "Swimming"

def make_fly(bird: FlyingBird):        # sirf udne wale chidiya maangta hai
    return bird.fly()

print(make_fly(Sparrow()))             # Output: Flying
# make_fly(Penguin())                  # mypy pehle hi error dega

# Ya Protocol/capability se (Python ka tareeka)
from typing import Protocol

class CanFly(Protocol):
    def fly(self) -> str: ...

class Eagle:
    def fly(self): return "Eagle soars"

def launch(thing: CanFly):
    return thing.fly()

print(launch(Eagle()))                 # Output: Eagle soars


# ============================================================
# 5. LSP ke rules (Design by Contract)
# ============================================================

# Rule 1: Preconditions (input ki shart) child me SAKHT nahi ho sakti.
#         Parent "kuch bhi number" le sakta tha, child sirf positive le to galat.
#
# Rule 2: Postconditions (output ki guarantee) child me KAMZOR nahi ho sakti.
#         Parent "hamesha list deta tha" to child kabhi None nahi de sakta.
#
# Rule 3: Invariants (jo cheez hamesha sach rehni chahiye) child tode nahi.
#
# Rule 4: Exceptions: child naye (parent ke contract se bahar ke) exception na phenke.
#
# Rule 5: Return type: child ka return type parent ka subtype ho (covariant).
#         Argument type: child ka argument type parent se bada/barabar ho (contravariant).
#
# Aasan bhasha: Child ko parent se "zyada udaar" hona chahiye input me,
#               aur "zyada imaandar" hona chahiye output me.


# ============================================================
# 6. Example 3: Rule-by-rule violation
# ============================================================

# --- Rule 1 violation: precondition sakht ---
class Greeter:
    def greet(self, name):             # koi bhi string
        return f"Hello {name}"

class StrictGreeter(Greeter):
    def greet(self, name):
        if not name.isalpha():
            raise ValueError("Sirf letters")    # parent ne ye shart nahi lagayi thi
        return f"Hello {name}"

def welcome(g, name):
    return g.greet(name)

print(welcome(Greeter(), "Amit_123"))           # Output: Hello Amit_123
try:
    welcome(StrictGreeter(), "Amit_123")
except ValueError as e:
    print("Tuta:", e)                           # Output: Tuta: Sirf letters

# --- Rule 2 violation: postcondition kamzor ---
class Repo:
    def find_all(self):
        return ["a", "b"]                       # hamesha list

class BrokenRepo(Repo):
    def find_all(self):
        return None                             # parent ki guarantee tut gayi

def count(repo):
    return len(repo.find_all())

print(count(Repo()))                            # Output: 2
try:
    count(BrokenRepo())
except TypeError:
    print("None ka len nahi")                   # Output: None ka len nahi

# Sahi: child khaali list de.
class SafeRepo(Repo):
    def find_all(self):
        return []                               # parent ka wada: hamesha list

print(count(SafeRepo()))                        # Output: 0

# --- Rule 3 violation: invariant ---
class Account:
    """Invariant: balance kabhi negative nahi hoga."""
    def __init__(self, balance):
        self.balance = balance
    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("Insufficient")
        self.balance -= amount

class OverdraftAccount(Account):
    def withdraw(self, amount):
        self.balance -= amount                  # negative jaane diya, invariant tut gayi

def pay_bill(acc, amount):
    acc.withdraw(amount)
    assert acc.balance >= 0, "Balance negative nahi hona chahiye"

pay_bill(Account(100), 50)                      # theek
try:
    pay_bill(OverdraftAccount(100), 500)
except AssertionError as e:
    print("Invariant tuti:", e)                 # Output: Invariant tuti: Balance negative nahi hona chahiye
# Agar overdraft chahiye to usko alag concept banao (alag interface), parent ke naam pe nahi.

# --- Rule 4 violation: naya exception ---
class Reader:
    def read(self):
        return "data"                           # kabhi exception nahi deta

class NetworkReader(Reader):
    def read(self):
        raise ConnectionError("Network down")   # caller ko iska andaza hi nahi tha

def load(reader):
    return reader.read()

try:
    load(NetworkReader())
except ConnectionError:
    print("Naya surprise exception")            # Output: Naya surprise exception
# Fix: parent ke docs me ye exception contract ka hissa banao ya alag interface rakho.


# ============================================================
# 7. Example 4: NotImplementedError smell
# ============================================================

# Agar child ko parent ka method "nahi chahiye" aur wo NotImplementedError / pass kare,
# to isse LSP toot raha hai (ya ISP, file 17).

class Worker:
    def work(self): return "Working"
    def eat(self):  return "Eating"

class Robot(Worker):
    def eat(self):
        raise NotImplementedError("Robot khaana nahi khata")    # smell

def lunch_break(workers):
    return [w.eat() for w in workers]

try:
    lunch_break([Worker(), Robot()])
except NotImplementedError as e:
    print("Tuta:", e)                           # Output: Tuta: Robot khaana nahi khata

# Fix: interface chhote karo.
class Workable(Protocol):
    def work(self) -> str: ...

class Eatable(Protocol):
    def eat(self) -> str: ...

class Human:
    def work(self): return "Human working"
    def eat(self):  return "Human eating"

class RobotWorker:
    def work(self): return "Robot working"

def run_shift(ws):
    return [w.work() for w in ws]

def run_lunch(es):
    return [e.eat() for e in es]

print(run_shift([Human(), RobotWorker()]))      # Output: ['Human working', 'Robot working']
print(run_lunch([Human()]))                     # Output: ['Human eating']


# ============================================================
# 8. Example 5: Read-only collection
# ============================================================

class Basket:
    def __init__(self):
        self._items = []
    def add(self, item):
        self._items.append(item)
    def items(self):
        return list(self._items)

class ReadOnlyBasket(Basket):
    def add(self, item):
        raise PermissionError("Read-only hai")  # parent ka add() ka wada tod diya

def fill(basket):
    basket.add("apple")
    return basket.items()

print(fill(Basket()))                           # Output: ['apple']
try:
    fill(ReadOnlyBasket())
except PermissionError as e:
    print("Tuta:", e)                           # Output: Tuta: Read-only hai

# Fix: ReadOnlyBasket ko Basket ka child mat banao.
# Python ke collections.abc me bhi yehi hai: Sequence (read-only) aur MutableSequence (add/remove).
# Isiliye tuple "Sequence" hai par "MutableSequence" nahi.
from collections.abc import Sequence, MutableSequence
print(isinstance((1, 2), Sequence), isinstance((1, 2), MutableSequence))   # Output: True False
print(isinstance([1, 2], Sequence), isinstance([1, 2], MutableSequence))   # Output: True True


# ============================================================
# 9. LSP ko test se verify karna (Contract test)
# ============================================================

# Ek hi test parent aur sab children pe chalao. Koi child fail ho to LSP toot raha hai.

def contract_test_shape(shape_factory):
    s = shape_factory()
    area = s.area()
    assert isinstance(area, (int, float)), "area number hona chahiye"
    assert area >= 0, "area negative nahi ho sakta"

for factory in (lambda: Rect(2, 3), lambda: Sq(4)):
    contract_test_shape(factory)
print("Saare shapes contract me pass")          # Output: Saare shapes contract me pass

# Rectangle-Square wala test (jo fail karega):
def contract_test_rect(factory):
    r = factory()
    r.width = 5
    r.height = 4
    assert r.area() == 20, f"area {r.area()} mila, 20 chahiye"

contract_test_rect(lambda: Rectangle(1, 1))     # pass
try:
    contract_test_rect(lambda: Square(1))
except AssertionError as e:
    print("LSP fail:", e)                       # Output: LSP fail: area 16 mila, 20 chahiye


# ============================================================
# 10. Type hints aur LSP (mypy)
# ============================================================

# mypy overriding me argument type narrow karne par error deta hai (Rule 5):
class Animal: ...
class Dog(Animal): ...

class Feeder:
    def feed(self, animal: Animal) -> None: ...

class DogFeeder(Feeder):
    def feed(self, animal: Dog) -> None: ...    # mypy: LSP violation (argument narrow)

# Sahi: argument type chauda ya barabar, return type sankra (subtype) ya barabar.
class GoodFeeder(Feeder):
    def feed(self, animal: Animal) -> None: ...

class Maker:
    def make(self) -> Animal:
        return Animal()

class DogMaker(Maker):
    def make(self) -> Dog:                      # return type narrow = theek (covariant)
        return Dog()


# ============================================================
# 11. LSP todne ke signs
# ============================================================

# 1. Child me method override karke NotImplementedError / pass / raise
# 2. Caller code me "if isinstance(x, Child)" ya "if type(x) is Child" check
# 3. Child parent ke method ka behaviour badal deta hai (aur koi doosra tarika nahi)
# 4. Child, parent ke method ko khaali / no-op bana deta hai
# 5. Child ke liye parent ke docs me likhna padta hai "except when..."
# 6. Naye exceptions, None return, kam guarantee
# 7. Parent ke tests child pe chalate hi fail

# Sign 2 ka example:
def feed_all(animals):
    for a in animals:
        if isinstance(a, Dog):                  # caller ko special case sambhalna pad raha hai
            pass
        # ... ye LSP toot'ne ka dhua hai


# ============================================================
# 12. LSP aur Inheritance vs Composition
# ============================================================

# LSP ka seedha sabak: Inheritance tabhi lagao jab child SACH ME poori tarah parent jaisa ho.
# Shak ho to composition use karo (has-a).

class Engine:
    def start(self): return "Engine started"

class Car:
    def __init__(self):
        self.engine = Engine()
    def start(self):
        return self.engine.start()

print(Car().start())                            # Output: Engine started

# "Penguin IS-A Bird", par code ki nazar me "Bird" ka contract kya hai? Wo decide karta hai.


# ============================================================
# Quick Comparison
# ============================================================

# LSP follow                     | LSP violation
# -------------------------------|--------------------------------------
# Child parent ki jagah chalta   | Child se program tutta
# Same ya zyada udaar input      | Sakht input shart
# Same ya zyada imaandar output  | None / kam guarantee
# Parent ke invariants bache     | Invariants tut gaye
# isinstance chain nahi          | isinstance chain
#
# Fix: sahi hierarchy (capabilities alag), Protocol, composition, immutable


# ============================================================
# Quick Revision
# ============================================================

# LSP
#     -> child, parent ki jagah bina kuch tode chal sake
#
# Rules
#     -> input sakht na ho, output kam na ho, invariants na tute, naye exceptions na aaye
#
# Classic
#     -> Square-Rectangle (setter), Penguin-Bird (fly)
#
# Smell
#     -> NotImplementedError, isinstance check, empty override
#
# Fix
#     -> chhote interfaces, capability alag, composition, contract test


# ============================================================
# Easy Memory Trick
# ============================================================

# LSP         -> "BACHCHA, BAAP KI JAGAH CHALE"
# Rectangle-Square -> "MATHS ME IS-A, CODE ME NAHI"
# Penguin     -> "BIRD HAI, PAR UDD NAHI SAKTA"
# Input       -> "ZYADA UDAAR"
# Output      -> "ZYADA IMAANDAR"
# NotImplementedError -> "LSP KA DHUAN"
