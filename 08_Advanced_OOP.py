# Python Advanced OOP (baad mein padhne wala)

# Ye topics design patterns ke advanced hisse (Registry, Singleton via metaclass,
# Plugin systems, Mixins) me kaam aate hain.

'''
  1. Metaclasses, type(), __init_subclass__
  2. Class decorators
  3. Mixins & multiple inheritance
  4. Generics (TypeVar, Generic)
'''


# ============================================================
# 1. Metaclasses, type(), __init_subclass__
# ============================================================

# Python me HAR cheez object hai, class bhi!
# Object ki class hoti hai. To class ki bhi koi class hogi? Haan: "type".
#
#   obj      ---> banaya hai ---> class
#   class    ---> banaya hai ---> metaclass (default: type)

class Dog:
    pass

d = Dog()
print(type(d))              # Output: <class '__main__.Dog'>
print(type(Dog))            # Output: <class 'type'>   (class ki class = type)
print(type(type))           # Output: <class 'type'>

# --- type() se dynamic class banana ---
# type(name, bases, attributes)
def speak(self):
    return "Woof"

DynamicDog = type("DynamicDog", (object,), {"legs": 4, "speak": speak})
x = DynamicDog()
print(x.legs)               # Output: 4
print(x.speak())            # Output: Woof
print(type(x).__name__)     # Output: DynamicDog

# --- Custom metaclass ---
# Metaclass class banne ke waqt hi control deta hai.

class UpperAttrMeta(type):
    def __new__(mcs, name, bases, attrs):
        new_attrs = {}
        for key, value in attrs.items():
            if key.startswith("__"):
                new_attrs[key] = value
            else:
                new_attrs[key.upper()] = value      # attribute naam CAPS kar do
        return super().__new__(mcs, name, bases, new_attrs)

class Config(metaclass=UpperAttrMeta):
    host = "localhost"
    port = 8080

print(Config.HOST)          # Output: localhost
print(hasattr(Config, "host"))   # Output: False

# --- Metaclass se Singleton ---
class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Database(metaclass=SingletonMeta):
    def __init__(self):
        print("DB connected")

db1 = Database()            # Output: DB connected
db2 = Database()            # (kuch nahi, wahi object)
print(db1 is db2)           # Output: True

# --- Metaclass se rule enforce ---
class RequireDocMeta(type):
    def __new__(mcs, name, bases, attrs):
        if "__doc__" not in attrs or attrs["__doc__"] is None:
            raise TypeError(f"{name} me docstring zaruri hai")
        return super().__new__(mcs, name, bases, attrs)

try:
    class NoDoc(metaclass=RequireDocMeta):
        pass
except TypeError as e:
    print(e)                # Output: NoDoc me docstring zaruri hai

# --- __init_subclass__ : metaclass ka aasan alternative ---
# Jab bhi koi class inherit kare, parent ka ye method chalta hai.
# 90% kaam me metaclass ki zarurat hi nahi, ye kaafi hai.

class Plugin:
    registry = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Plugin.registry[cls.__name__] = cls      # automatic registration

class CSVPlugin(Plugin):
    pass

class JSONPlugin(Plugin):
    pass

print(list(Plugin.registry))    # Output: ['CSVPlugin', 'JSONPlugin']

# Argument ke saath
class Base:
    def __init_subclass__(cls, tag="none", **kwargs):
        super().__init_subclass__(**kwargs)
        cls.tag = tag

class Child(Base, tag="special"):
    pass

print(Child.tag)            # Output: special

# Tim Peters ka quote: "Metaclasses are deeper magic than 99% of users should worry about."
# Pehle __init_subclass__ ya class decorator try karo.


# ============================================================
# 2. Class decorators
# ============================================================

# Function decorator ki tarah, par class pe lagta hai.
# Class ko modify karke (ya naya wrapper) wapas karta hai.

# --- Method add karna ---
def add_repr(cls):
    def __repr__(self):
        attrs = ", ".join(f"{k}={v!r}" for k, v in vars(self).items())
        return f"{cls.__name__}({attrs})"
    cls.__repr__ = __repr__
    return cls

@add_repr
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age

print(User("Amit", 25))     # Output: User(name='Amit', age=25)

# --- Singleton decorator ---
def singleton(cls):
    instances = {}
    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    return get_instance

@singleton
class Logger:
    def __init__(self):
        print("Logger created")

l1 = Logger()               # Output: Logger created
l2 = Logger()
print(l1 is l2)             # Output: True

# --- Registry decorator ---
handlers = {}

def register(name):
    def decorator(cls):
        handlers[name] = cls
        return cls
    return decorator

@register("pdf")
class PDFHandler:
    pass

@register("csv")
class CSVHandler:
    pass

print(handlers)             # Output: {'pdf': <class '__main__.PDFHandler'>, 'csv': <class '__main__.CSVHandler'>}


# ============================================================
# 3. Mixins & multiple inheritance
# ============================================================

# Mixin = chhoti class jo ek "extra ability" deti hai.
# Ye akele use nahi hoti, doosri class ke saath mix hoti hai.
# Rule: Mixin ke paas apna state (__init__) nahi hota, aur naam "...Mixin" hota hai.

import json

class JsonMixin:
    def to_json(self):
        return json.dumps(vars(self))

class ReprMixin:
    def __repr__(self):
        return f"{type(self).__name__}({vars(self)})"

class LogMixin:
    def log(self, msg):
        print(f"[{type(self).__name__}] {msg}")

class Product(JsonMixin, ReprMixin, LogMixin):
    def __init__(self, name, price):
        self.name = name
        self.price = price

p = Product("Pen", 10)
print(p.to_json())          # Output: {"name": "Pen", "price": 10}
print(p)                    # Output: Product({'name': 'Pen', 'price': 10})
p.log("created")            # Output: [Product] created

# Mixin ka fayda: deep inheritance tree ki jagah chhoti chhoti abilities jodo.

# --- Cooperative multiple inheritance (hamesha super() use karo) ---
class Base2:
    def setup(self):
        print("Base2 setup")

class A(Base2):
    def setup(self):
        print("A setup")
        super().setup()

class B(Base2):
    def setup(self):
        print("B setup")
        super().setup()

class C(A, B):
    def setup(self):
        print("C setup")
        super().setup()

C().setup()
# Output:
# C setup
# A setup
# B setup
# Base2 setup
print([k.__name__ for k in C.__mro__])    # Output: ['C', 'A', 'B', 'Base2', 'object']

# Mixin order matter karta hai: bayen taraf wali class ko pehle priority milti hai.


# ============================================================
# 4. Generics (TypeVar, Generic)
# ============================================================

# Generics = "kisi bhi type ke saath kaam kare, par type safe rahe".
# Sirf type-checker (mypy/pyright) ke liye, runtime pe koi farak nahi.

from typing import TypeVar, Generic

T = TypeVar("T")

# --- Generic function ---
def first(items: list[T]) -> T:
    return items[0]

x = first([1, 2, 3])          # type checker jaanta hai: int
y = first(["a", "b"])         # type checker jaanta hai: str
print(x, y)                   # Output: 1 a

# --- Generic class ---
class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        return self._items.pop()

    def __len__(self) -> int:
        return len(self._items)

int_stack = Stack[int]()
int_stack.push(1)
int_stack.push(2)
# int_stack.push("hello")     # mypy yahan error dega
print(int_stack.pop())        # Output: 2

str_stack: Stack[str] = Stack()
str_stack.push("a")
print(len(str_stack))         # Output: 1

# --- Bounded TypeVar : sirf kuch types allowed ---
from typing import Sequence

N = TypeVar("N", int, float)           # sirf int ya float

def add(a: N, b: N) -> N:
    return a + b

print(add(1, 2))              # Output: 3
print(add(1.5, 2.5))          # Output: 4.0

# --- Repository pattern me generics ka use ---
class Repository(Generic[T]):
    def __init__(self) -> None:
        self._data: dict[int, T] = {}

    def save(self, id: int, item: T) -> None:
        self._data[id] = item

    def get(self, id: int) -> T | None:
        return self._data.get(id)

class UserModel:
    def __init__(self, name):
        self.name = name

repo: Repository[UserModel] = Repository()
repo.save(1, UserModel("Amit"))
print(repo.get(1).name)       # Output: Amit
print(repo.get(99))           # Output: None

# Python 3.12+ me naya syntax: class Stack[T]: ...   aur   def first[T](items: list[T]) -> T: ...


# ============================================================
# Quick Comparison
# ============================================================

# type()              -> class banata hai (dynamic)
# Metaclass           -> class banne ka process control karta hai
# __init_subclass__   -> child class banne par hook (aasan)
# Class decorator     -> bani hui class ko modify karta hai (sabse aasan)
# Mixin               -> chhoti ability, multiple inheritance se
# Generic[T]          -> type-safe reusable container


# ============================================================
# Quick Revision
# ============================================================

# type(obj)           -> class, type(class) -> type
# Metaclass           -> class ki class (type ko inherit)
# __init_subclass__   -> plugin registry jaise kaam ke liye
# Class decorator     -> @decorator class pe
# Mixin               -> no __init__, ek hi kaam, naam ...Mixin
# TypeVar / Generic   -> Stack[int], Repository[User]
#
# Order of preference: class decorator > __init_subclass__ > metaclass


# ============================================================
# Easy Memory Trick
# ============================================================

# type          -> "CLASS KI CLASS"
# Metaclass     -> "CLASS KA FACTORY"
# __init_subclass__ -> "BACHA PAIDA HUA, PAPA KO KHABAR"
# Class decorator -> "BANI CLASS PE MAKEUP"
# Mixin         -> "EXTRA SKILL"
# Generic[T]    -> "KISI BHI TYPE, SAFE"
