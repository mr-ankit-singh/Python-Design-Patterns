# Python Type Hints & Static Analysis

# Python dynamically typed hai (type runtime pe decide hota hai).
# Type hints sirf "ishara" hain, Python unhe ENFORCE NAHI karta.
# Unka use hota hai:
# - Editor autocomplete aur error highlighting
# - mypy / pyright jaise tools se bug pehle hi pakadna
# - Code samajhne me aasani
#
# Design patterns me interfaces (Protocol), Generics, Callable
# sab type hints ke bina adhoore hain.

'''
  1. typing basics (Optional, Union, Callable, Literal ...)
  2. mypy / pyright
  3. ruff / black (code quality)
'''


# ============================================================
# 1. typing basics
# ============================================================

# --- Basic hints ---
def add(a: int, b: int) -> int:
    return a + b

name: str = "Amit"
age: int = 25
price: float = 99.5
active: bool = True

print(add(2, 3))              # Output: 5

# Hints enforce nahi hote!
print(add("a", "b"))          # Output: ab   (chal gaya, mypy error dega)

# --- Collections (Python 3.9+: seedha list[int] likh sakte ho) ---
scores: list[int] = [90, 80]
user: dict[str, int] = {"amit": 25}
point: tuple[int, int] = (1, 2)
tags: set[str] = {"a", "b"}
anything: tuple[int, ...] = (1, 2, 3, 4)       # kitne bhi ints wala tuple

# --- Optional : value ya None ---
from typing import Optional, Union

def find_user(user_id: int) -> Optional[str]:     # Optional[str] == str | None
    users = {1: "Amit"}
    return users.get(user_id)

print(find_user(1))           # Output: Amit
print(find_user(5))           # Output: None

# --- Union : kai types me se koi ek ---
def double(x: Union[int, str]) -> Union[int, str]:
    return x * 2

print(double(4), double("ab"))    # Output: 8 abab

# Modern syntax (Python 3.10+): | operator
def square(x: int | float) -> int | float:
    return x * x

def greet(name: str | None = None) -> str:
    return f"Hi {name or 'guest'}"

print(greet())                # Output: Hi guest

# --- Any ---
from typing import Any
def show(x: Any) -> None:         # kuch bhi chalega (type check band, kam use karo)
    print(x)

# --- Callable : function ka type ---
from typing import Callable

def apply(func: Callable[[int, int], int], a: int, b: int) -> int:
    return func(a, b)

print(apply(lambda x, y: x + y, 2, 3))    # Output: 5
# Callable[[arg types], return type]

# --- Literal : sirf kuch fixed values ---
from typing import Literal

def set_mode(mode: Literal["read", "write"]) -> str:
    return f"Mode: {mode}"

print(set_mode("read"))       # Output: Mode: read
# set_mode("delete")           # mypy error dega

# --- Final, ClassVar ---
from typing import Final, ClassVar

MAX_USERS: Final = 100            # reassign karoge to mypy error
class Config:
    instances: ClassVar[int] = 0  # class variable hai, instance ka nahi

# --- TypeVar (Generics, file 08 me tha) ---
from typing import TypeVar, Sequence
T = TypeVar("T")

def last(items: Sequence[T]) -> T:
    return items[-1]

print(last([1, 2, 3]), last("abc"))    # Output: 3 c

# --- Iterable / Iterator / Generator ---
from typing import Iterable, Iterator, Generator

def total(nums: Iterable[int]) -> int:
    return sum(nums)

def countdown(n: int) -> Iterator[int]:
    while n > 0:
        yield n
        n -= 1

print(total(countdown(3)))    # Output: 6

# --- Protocol, TypedDict, NamedTuple (pehle files me dekha) ---

# --- Type alias ---
UserId = int
Matrix = list[list[float]]

def get_name(uid: UserId) -> str:
    return f"user{uid}"

# --- NewType : alag type jaisa, par runtime me normal ---
from typing import NewType
OrderId = NewType("OrderId", int)
print(OrderId(5) + 1)         # Output: 6

# --- Self type (Python 3.11+) : method chaining me ---
from typing import Self

class Builder:
    def __init__(self):
        self.parts: list[str] = []

    def add(self, part: str) -> Self:
        self.parts.append(part)
        return self

print(Builder().add("a").add("b").parts)    # Output: ['a', 'b']

# --- Hints runtime pe dekhna ---
from typing import get_type_hints
def f(a: int, b: str = "x") -> bool:
    return True

print(get_type_hints(f))
# Output: {'a': <class 'int'>, 'b': <class 'str'>, 'return': <class 'bool'>}

# --- Forward reference (class apne aap ko hint me use kare) ---
class Node:
    def __init__(self, value: int, next: "Node | None" = None):
        self.value = value
        self.next = next

# ya file ke top pe:  from __future__ import annotations  (phir quotes ki zarurat nahi)


# ============================================================
# 2. mypy / pyright
# ============================================================

# Ye STATIC type checkers hain: code chalaye bina type errors pakadte hain.
#
# Install:
#   pip install mypy
#   pip install pyright     (ya VS Code me Pylance extension, jisme pyright built-in hai)
#
# Use (terminal me):
#   mypy file.py
#   mypy src/ --strict
#   pyright file.py
#
# Example code jisme error hai (file test.py):
#
#   def add(a: int, b: int) -> int:
#       return a + b
#
#   add("5", 3)
#
# mypy output:
#   test.py:4: error: Argument 1 to "add" has incompatible type "str"; expected "int"
#
# Config (pyproject.toml):
#   [tool.mypy]
#   strict = true
#   python_version = "3.12"
#
# mypy vs pyright:
#   mypy    -> original, Python me bana, plugins bahut
#   pyright -> Microsoft ka, zyada fast, VS Code (Pylance) me default
#
# Kab ignore karein (kam use karo):
#   x: int = "hello"   # type: ignore


# ============================================================
# 3. ruff / black (code quality)
# ============================================================

# black -> code formatter. Style ki bahes khatam: sabka code ek jaisa dikhega.
# ruff  -> bahut fast linter (pyflakes + flake8 + isort + bahut kuch, Rust me bana)
#          Ye formatter bhi hai (ruff format, black jaisa).
#
# Install:
#   pip install black ruff
#
# Commands:
#   black .                 -> poore project ko format karo
#   black --check .         -> sirf check karo, badlo nahi (CI me)
#   ruff check .            -> errors/warnings dikhao
#   ruff check . --fix      -> jo auto-fix ho sake wo fix karo
#   ruff format .           -> format karo
#
# Black se pehle:
#   def f(a,b):
#       x = {'a':1,'b':2}
#       return a+b
#
# Black ke baad:
#   def f(a, b):
#       x = {"a": 1, "b": 2}
#       return a + b
#
# ruff kya pakadta hai (examples):
#   F401  unused import
#   F841  unused variable
#   E501  line bahut lambi
#   I001  imports sorted nahi hain
#
# Config (pyproject.toml):
#   [tool.ruff]
#   line-length = 88
#   [tool.ruff.lint]
#   select = ["E", "F", "I", "UP", "B"]
#
# Best practice: pre-commit hook me ruff + black + mypy lagao,
# taaki commit se pehle automatically check ho.


# ============================================================
# Quick Comparison
# ============================================================

# Optional[X]   -> X | None
# Union[X, Y]   -> X | Y
# Callable      -> function ka type
# Literal       -> fixed values
# Final         -> reassign nahi hoga
# mypy/pyright  -> type errors (code chalaye bina)
# black         -> formatting
# ruff          -> linting (+ formatting)


# ============================================================
# Quick Revision
# ============================================================

# Type hints
#     -> runtime pe enforce nahi, tools ke liye hain
#
# X | None
#     -> Optional
#
# Callable[[int], str]
#     -> function type
#
# mypy / pyright
#     -> static checking
#
# black + ruff
#     -> format + lint, pre-commit me lagao


# ============================================================
# Easy Memory Trick
# ============================================================

# Type hint   -> "ISHARA, HUKM NAHI"
# Optional    -> "HAI YA NONE"
# Literal     -> "SIRF YE VALUES"
# mypy        -> "BUG PEHLE PAKDO"
# black       -> "SAB EK JAISA DIKHE"
# ruff        -> "FAST SAFAI"
