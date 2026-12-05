# Python Dataclasses & Modern Data Containers

# Problem: Sirf data rakhne wali class me __init__, __repr__, __eq__
# baar baar likhna padta hai (boilerplate).
# Solution: @dataclass ye sab automatically bana deta hai.

'''
  1. @dataclass (default, field, frozen, order, slots, __post_init__)
  2. NamedTuple
  3. TypedDict
  4. attrs, pydantic (validation)
  5. enum.Enum (Flag, auto)
'''


# ============================================================
# 1. @dataclass
# ============================================================

# --- Bina dataclass ---
class StudentOld:
    def __init__(self, name, marks):
        self.name = name
        self.marks = marks
    def __repr__(self):
        return f"StudentOld(name={self.name!r}, marks={self.marks})"
    def __eq__(self, other):
        return (self.name, self.marks) == (other.name, other.marks)

# --- Dataclass ke saath (same kaam, 4 line) ---
from dataclasses import dataclass, field, asdict, astuple, replace

@dataclass
class Student:
    name: str
    marks: int
    city: str = "Delhi"          # default value

s1 = Student("Amit", 90)
s2 = Student("Amit", 90)

print(s1)                        # Output: Student(name='Amit', marks=90, city='Delhi')
print(s1 == s2)                  # Output: True
print(asdict(s1))                # Output: {'name': 'Amit', 'marks': 90, 'city': 'Delhi'}
print(astuple(s1))               # Output: ('Amit', 90, 'Delhi')

s3 = replace(s1, marks=95)       # copy banao, sirf marks badlo
print(s3.marks, s1.marks)        # Output: 95 90

# Rule: default wale fields hamesha bina-default wale ke BAAD aate hain.


# --- field(): mutable default (list/dict) ---
# Seedha items: list = [] likhoge to ValueError aayega.
# default_factory use karo.

@dataclass
class Team:
    name: str
    members: list = field(default_factory=list)

t1 = Team("A")
t2 = Team("B")
t1.members.append("Ravi")
print(t1.members, t2.members)    # Output: ['Ravi'] []   (alag alag list)

# field ke aur options
@dataclass
class Item:
    name: str
    price: float
    secret: str = field(default="xyz", repr=False)    # print me nahi dikhega
    id: int = field(default=0, compare=False)         # == me ginti nahi hogi

print(Item("Pen", 10))           # Output: Item(name='Pen', price=10)


# --- frozen=True : immutable ---
@dataclass(frozen=True)
class Point:
    x: int
    y: int

p = Point(1, 2)
try:
    p.x = 10
except Exception as e:
    print(type(e).__name__)      # Output: FrozenInstanceError

print(hash(p) == hash(Point(1, 2)))   # Output: True  (frozen ko dict key / set me use kar sakte)


# --- order=True : <, > chalega ---
@dataclass(order=True)
class Version:
    major: int
    minor: int

print(Version(1, 2) < Version(1, 5))   # Output: True
print(sorted([Version(2, 0), Version(1, 9)]))
# Output: [Version(major=1, minor=9), Version(major=2, minor=0)]


# --- __post_init__ : __init__ ke baad extra kaam ---
@dataclass
class Rectangle:
    w: float
    h: float
    area: float = field(init=False)     # init me nahi maangna, khud calculate hoga

    def __post_init__(self):
        if self.w <= 0 or self.h <= 0:
            raise ValueError("Positive chahiye")
        self.area = self.w * self.h

print(Rectangle(3, 4))           # Output: Rectangle(w=3, h=4, area=12)


# --- slots=True (Python 3.10+) : memory kam ---
@dataclass(slots=True)
class Light:
    x: int
    y: int

print(hasattr(Light(1, 2), "__dict__"))   # Output: False


# --- Dataclass inheritance ---
@dataclass
class Animal:
    name: str

@dataclass
class Dog(Animal):
    breed: str = "Desi"

print(Dog("Tommy"))              # Output: Dog(name='Tommy', breed='Desi')


# ============================================================
# 2. NamedTuple
# ============================================================

# Tuple jaisa (immutable, unpack ho sakta) + naam se access.
# Dataclass se halka, par fields badal nahi sakte.

from typing import NamedTuple

class Coordinate(NamedTuple):
    lat: float
    lon: float
    label: str = "unknown"

c = Coordinate(28.6, 77.2, "Delhi")
print(c)                         # Output: Coordinate(lat=28.6, lon=77.2, label='Delhi')
print(c.lat, c[1])               # Output: 28.6 77.2
lat, lon, label = c              # tuple unpacking
print(label)                     # Output: Delhi
print(c._replace(label="NCR"))   # Output: Coordinate(lat=28.6, lon=77.2, label='NCR')
print(c._asdict())               # Output: {'lat': 28.6, 'lon': 77.2, 'label': 'Delhi'}

try:
    c.lat = 0
except AttributeError:
    print("Immutable hai")       # Output: Immutable hai


# ============================================================
# 3. TypedDict
# ============================================================

# Dict hi rehta hai (runtime pe normal dict), bas type-checker ko batata hai
# ki kaun si keys aur kaunse type ki values honi chahiye.
# JSON / API response ke liye perfect.

from typing import TypedDict

class Movie(TypedDict):
    title: str
    year: int

m: Movie = {"title": "Dangal", "year": 2016}
print(m["title"])                # Output: Dangal
print(type(m))                   # Output: <class 'dict'>   (runtime pe normal dict)

# Optional keys
class MovieFull(TypedDict, total=False):    # saari keys optional
    title: str
    rating: float

# Note: runtime pe koi validation NAHI hoti, mypy/pyright check karte hain.
bad: Movie = {"title": 123}      # runtime pe chal jayega, mypy error dega
print(bad)                       # Output: {'title': 123}


# ============================================================
# 4. attrs, pydantic (validation)
# ============================================================

# Ye third-party libraries hain: pip install attrs pydantic

# --- attrs: dataclass ka advanced version (validators, converters) ---
try:
    import attrs

    @attrs.define
    class User:
        name: str
        age: int = attrs.field(validator=attrs.validators.gt(0))

    print(User("Amit", 25))      # Output: User(name='Amit', age=25)
    try:
        User("Bad", -1)
    except ValueError:
        print("attrs validation fail")   # Output: attrs validation fail
except ImportError:
    print("attrs install nahi hai: pip install attrs")

# --- pydantic: runtime pe data validate + convert karta hai ---
# Dataclass type hint dekhta nahi, pydantic dekhta hai aur type convert bhi karta hai.
try:
    from pydantic import BaseModel, ValidationError

    class Account(BaseModel):
        name: str
        age: int

    a = Account(name="Riya", age="25")     # "25" string ko int me convert kar dega
    print(a)                               # Output: name='Riya' age=25
    print(a.model_dump())                  # Output: {'name': 'Riya', 'age': 25}

    try:
        Account(name="X", age="abc")
    except ValidationError:
        print("pydantic validation fail")  # Output: pydantic validation fail
except ImportError:
    print("pydantic install nahi hai: pip install pydantic")

# Kab kya?
# - Simple internal data      -> dataclass
# - Immutable, tuple jaisa    -> NamedTuple
# - JSON/dict ka type hint    -> TypedDict
# - API/user input validation -> pydantic
# - Dataclass + extra power   -> attrs


# ============================================================
# 5. enum.Enum (aur Flag, auto)
# ============================================================

# Enum = fixed naamo ka set (magic numbers/strings se bachne ke liye)

from enum import Enum, IntEnum, Flag, auto, unique

class Color(Enum):
    RED = 1
    GREEN = 2
    BLUE = 3

print(Color.RED)                 # Output: Color.RED
print(Color.RED.name)            # Output: RED
print(Color.RED.value)           # Output: 1
print(Color(2))                  # Output: Color.GREEN    (value se)
print(Color["BLUE"])             # Output: Color.BLUE     (naam se)
print(Color.RED is Color.RED)    # Output: True
print(list(Color))               # Output: [<Color.RED: 1>, <Color.GREEN: 2>, <Color.BLUE: 3>]

for c in Color:
    print(c.name, c.value, end=" | ")   # Output: RED 1 | GREEN 2 | BLUE 3 |
print()

# --- auto() : values khud ban jati hain ---
class Status(Enum):
    PENDING = auto()
    ACTIVE = auto()
    DONE = auto()

print(Status.ACTIVE.value)       # Output: 2

# --- String values + methods ---
class Day(Enum):
    MON = "monday"
    SAT = "saturday"
    SUN = "sunday"

    def is_weekend(self):
        return self in (Day.SAT, Day.SUN)

print(Day.SAT.is_weekend())      # Output: True
print(Day.MON.is_weekend())      # Output: False

# --- IntEnum : integer ki tarah compare ho sakta hai ---
class Priority(IntEnum):
    LOW = 1
    HIGH = 3

print(Priority.HIGH > Priority.LOW)   # Output: True
print(Priority.HIGH == 3)             # Output: True    (normal Enum me False hota)

# --- @unique : duplicate values nahi ---
try:
    @unique
    class Bad(Enum):
        A = 1
        B = 1
except ValueError:
    print("Duplicate value allowed nahi")   # Output: Duplicate value allowed nahi

# --- Flag : bitwise combine kar sakte ho (permissions jaise) ---
class Perm(Flag):
    R = auto()      # 1
    W = auto()      # 2
    X = auto()      # 4

rw = Perm.R | Perm.W
print(rw.value)                  # Output: 3
print(Perm.R in rw)              # Output: True
print(Perm.X in rw)              # Output: False

# Enum ka fayda: Status.ACTIVE likhna "active" jaisi string se safe hai (typo pakda jata hai).


# ============================================================
# Quick Comparison
# ============================================================

# @dataclass   -> mutable data class, boilerplate khatam
# frozen=True  -> immutable dataclass
# NamedTuple   -> immutable, tuple jaisa
# TypedDict    -> dict ka type hint (runtime check nahi)
# pydantic     -> runtime validation + conversion
# Enum         -> fixed constants
# Flag         -> combine hone wale constants


# ============================================================
# Quick Revision
# ============================================================

# @dataclass
#     -> __init__, __repr__, __eq__ automatic
#
# field(default_factory=list)
#     -> mutable default ke liye
#
# __post_init__
#     -> init ke baad validation / calculation
#
# frozen=True / slots=True / order=True
#     -> immutable / memory kam / sorting
#
# Enum + auto()
#     -> constants bina magic numbers ke


# ============================================================
# Easy Memory Trick
# ============================================================

# dataclass    -> "BOILERPLATE KHATAM"
# frozen       -> "BADAL NAHI SAKTE"
# NamedTuple   -> "TUPLE + NAAM"
# TypedDict    -> "DICT KA NAKSHA"
# pydantic     -> "CHECK + CONVERT"
# Enum         -> "FIXED LIST"
# Flag         -> "COMBINE HO SAKE"
