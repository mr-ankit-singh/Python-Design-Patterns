# Python Iterators, Generators, Context Managers

# Ye teeno "lazy" aur "safe resource handling" ke liye hain.
# Design patterns me Iterator pattern ka base yahi hai.

'''
  1. Iterator protocol
  2. Generators (yield, yield from)
  3. contextlib (contextmanager, ExitStack, nullcontext, suppress)
  4. itertools
'''


# ============================================================
# 1. Iterator protocol
# ============================================================

# Iterable -> jisse iterator mil sake (__iter__)     : list, str, dict, set
# Iterator -> jo ek ek karke value de (__next__)     : iter(list)
#
# for loop internally yeh karta hai:
#   it = iter(obj)
#   while True:
#       try: x = next(it)
#       except StopIteration: break

nums = [10, 20, 30]
it = iter(nums)
print(next(it))              # Output: 10
print(next(it))              # Output: 20
print(next(it))              # Output: 30
try:
    next(it)
except StopIteration:
    print("Khatam")          # Output: Khatam

# Iterator ek baar use hone ke baad khatam (list dobara use ho sakti hai)
it = iter([1, 2, 3])
print(list(it))              # Output: [1, 2, 3]
print(list(it))              # Output: []     (iterator exhaust ho gaya)

# --- Apna iterator ---
class Countdown:
    def __init__(self, start):
        self.current = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value

for n in Countdown(3):
    print(n, end=" ")        # Output: 3 2 1
print()

# --- Iterable aur Iterator alag rakhna (best practice, baar baar loop chale) ---
class Range3:
    def __iter__(self):                  # har baar naya iterator
        return iter([1, 2, 3])

r = Range3()
print(list(r), list(r))      # Output: [1, 2, 3] [1, 2, 3]


# ============================================================
# 2. Generators (yield, yield from)
# ============================================================

# Generator = function jo return ki jagah yield karta hai.
# Ye iterator apne aap ban jata hai, aur values ek ek karke (lazy) deta hai.
# Fayda: Memory bahut kam (10 lakh items ki list nahi banti).

def countdown(n):
    while n > 0:
        yield n                  # value do, yahin ruk jao, agli baar yahin se chalo
        n -= 1

print(list(countdown(3)))        # Output: [3, 2, 1]

# Execution kaise chalta hai
def demo():
    print("Step 1")
    yield 1
    print("Step 2")
    yield 2
    print("Step 3")

g = demo()
print("Generator bana, kuch run nahi hua")
print(next(g))
# Output:
# Step 1
# 1
print(next(g))
# Output:
# Step 2
# 2

# --- Memory comparison ---
import sys
big_list = [x * 2 for x in range(100000)]
big_gen = (x * 2 for x in range(100000))      # generator expression
print(sys.getsizeof(big_list) > sys.getsizeof(big_gen))    # Output: True
print(sum(big_gen))                                        # Output: 9999900000

# --- Infinite generator (list me ye possible hi nahi) ---
def naturals():
    n = 1
    while True:
        yield n
        n += 1

gen = naturals()
print([next(gen) for _ in range(5)])      # Output: [1, 2, 3, 4, 5]

# --- Real example: File line by line padhna (badi file bhi chalegi) ---
def read_lines(lines):
    for line in lines:
        yield line.strip().upper()

print(list(read_lines(["  hello ", "world  "])))     # Output: ['HELLO', 'WORLD']

# --- Pipeline (ek generator ka output doosre ko) ---
def numbers():
    for i in range(1, 8):
        yield i

def evens(source):
    for n in source:
        if n % 2 == 0:
            yield n

def squares(source):
    for n in source:
        yield n * n

print(list(squares(evens(numbers()))))    # Output: [4, 16, 36]

# --- yield from : doosre iterable ko delegate karna ---
def chain_two(a, b):
    yield from a
    yield from b

print(list(chain_two([1, 2], "ab")))      # Output: [1, 2, 'a', 'b']

# Recursive example: nested list flatten
def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item

print(list(flatten([1, [2, [3, 4]], 5])))     # Output: [1, 2, 3, 4, 5]

# --- send() : generator ko value bhejna (advanced) ---
def averager():
    total, count = 0, 0
    avg = None
    while True:
        value = yield avg
        total += value
        count += 1
        avg = total / count

a = averager()
next(a)                        # pehle ek baar start karna padta hai
print(a.send(10))              # Output: 10.0
print(a.send(20))              # Output: 15.0


# ============================================================
# 3. contextlib (contextmanager, ExitStack, nullcontext, suppress)
# ============================================================

# "with" statement setup + cleanup (file close, lock release) ko safe banata hai.
# Class se banane ke liye __enter__/__exit__ (file 03 me). Yahan aasan tareeka.

from contextlib import contextmanager, ExitStack, nullcontext, suppress

# --- @contextmanager : generator se context manager ---
@contextmanager
def my_timer(label):
    print(f"[{label}] start")
    try:
        yield                        # yahan with ka body chalta hai
    finally:
        print(f"[{label}] end")      # error aaye tab bhi chalega

with my_timer("task"):
    print("kaam ho raha hai")
# Output:
# [task] start
# kaam ho raha hai
# [task] end

# yield se value bhi de sakte ho
@contextmanager
def open_resource(name):
    print(f"{name} opened")
    try:
        yield name.upper()
    finally:
        print(f"{name} closed")

with open_resource("db") as r:
    print("Using", r)
# Output:
# db opened
# Using DB
# db closed

# --- suppress : specific error ignore karna ---
import os
with suppress(FileNotFoundError):
    os.remove("yeh_file_nahi_hai.txt")
print("Error ignore ho gaya")        # Output: Error ignore ho gaya

# --- nullcontext : kabhi with chahiye kabhi nahi ---
def process(lock=None):
    with lock or nullcontext():      # lock ho to use karo, nahi to kuch mat karo
        return "processed"

print(process())                     # Output: processed

# --- ExitStack : kitne context managers chahiye wo runtime pe pata chale ---
@contextmanager
def res(name):
    print(f"open {name}")
    yield name
    print(f"close {name}")

with ExitStack() as stack:
    items = [stack.enter_context(res(n)) for n in ["a", "b", "c"]]
    print("Using", items)
# Output:
# open a
# open b
# open c
# Using ['a', 'b', 'c']
# close c
# close b
# close a       (ulte order me band hote hain)


# ============================================================
# 4. itertools
# ============================================================

# Iterators ke saath kaam karne wale ready-made tools (fast aur lazy).

import itertools as it

# --- Infinite ---
print(list(it.islice(it.count(10, 5), 4)))       # Output: [10, 15, 20, 25]
print(list(it.islice(it.cycle("AB"), 5)))        # Output: ['A', 'B', 'A', 'B', 'A']
print(list(it.repeat("hi", 3)))                  # Output: ['hi', 'hi', 'hi']

# --- Combine ---
print(list(it.chain([1, 2], [3], [4, 5])))       # Output: [1, 2, 3, 4, 5]
print(list(zip("abc", [1, 2, 3])))               # Output: [('a', 1), ('b', 2), ('c', 3)]
print(list(it.zip_longest("ab", [1, 2, 3], fillvalue="-")))
# Output: [('a', 1), ('b', 2), ('-', 3)]

# --- Combinatorics ---
print(list(it.permutations([1, 2, 3], 2)))
# Output: [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]
print(list(it.combinations([1, 2, 3], 2)))       # Output: [(1, 2), (1, 3), (2, 3)]
print(list(it.product("AB", [1, 2])))            # Output: [('A', 1), ('A', 2), ('B', 1), ('B', 2)]

# --- Filter/slice ---
print(list(it.takewhile(lambda x: x < 4, [1, 2, 5, 3])))   # Output: [1, 2]
print(list(it.dropwhile(lambda x: x < 4, [1, 2, 5, 3])))   # Output: [5, 3]
print(list(it.islice("abcdef", 1, 4)))                      # Output: ['b', 'c', 'd']

# --- Accumulate ---
print(list(it.accumulate([1, 2, 3, 4])))         # Output: [1, 3, 6, 10]

# --- groupby (pehle sort karna zaruri!) ---
data = ["apple", "avocado", "banana", "blueberry", "cherry"]
for letter, group in it.groupby(data, key=lambda w: w[0]):
    print(letter, list(group))
# Output:
# a ['apple', 'avocado']
# b ['banana', 'blueberry']
# c ['cherry']


# ============================================================
# Quick Comparison
# ============================================================

# list            -> sab items memory me
# generator       -> ek ek karke (lazy), ek baar chalta hai
# Iterable        -> __iter__ hai
# Iterator        -> __iter__ + __next__
# class context   -> __enter__ / __exit__
# @contextmanager -> generator se same kaam (chhota code)


# ============================================================
# Quick Revision
# ============================================================

# iter() / next()
#     -> iterator protocol, khatam par StopIteration
#
# yield
#     -> generator, lazy values, memory bachata hai
#
# yield from
#     -> doosre iterable ko delegate
#
# @contextmanager
#     -> try/yield/finally se context manager
#
# itertools
#     -> chain, islice, product, permutations, groupby, accumulate


# ============================================================
# Easy Memory Trick
# ============================================================

# iterator       -> "EK EK KARKE DO"
# yield          -> "DO AUR RUKO"
# yield from     -> "TUM DE DO"
# generator      -> "LAZY LIST"
# contextmanager -> "SHURU, KAAM, SAFAI"
# itertools      -> "ITERATOR KI TOOLBOX"
