# Python Functions as First-Class Objects

# Python me function bhi ek object hai. Matlab function ko:
# - Variable me store kar sakte ho
# - Argument ki tarah pass kar sakte ho
# - Doosre function se return kar sakte ho
#
# Yehi concept closures, decorators, aur design patterns
# (Strategy, Command, Decorator) ka base hai.

'''
  1. First-class functions basics
  2. Closures, nonlocal
  3. Decorators (basic, with arguments, class based)
  4. functools (wraps, partial, lru_cache, cache, singledispatch, reduce)
  5. Lambda, higher-order functions
'''


# ============================================================
# 1. First-class functions basics
# ============================================================

def greet(name):
    return f"Hello {name}"

hello = greet                         # function ko variable me rakha (call nahi kiya)
print(hello("Amit"))                  # Output: Hello Amit
print(hello.__name__)                 # Output: greet

def apply(func, value):               # function ko argument me bheja
    return func(value)

print(apply(str.upper, "python"))     # Output: PYTHON
print(apply(len, "python"))           # Output: 6

def get_operation(kind):              # function ne function return kiya
    def add(a, b): return a + b
    def mul(a, b): return a * b
    return add if kind == "add" else mul

print(get_operation("add")(2, 3))     # Output: 5
print(get_operation("mul")(2, 3))     # Output: 6

# Functions ko dict me rakh sakte ho (if-else ka badal / Strategy pattern jaisa)
ops = {"add": lambda a, b: a + b, "sub": lambda a, b: a - b}
print(ops["sub"](10, 4))              # Output: 6


# ============================================================
# 2. Closures, nonlocal
# ============================================================

# Closure = andar wala function bahar wale function ke variable ko "yaad" rakhta hai,
# bahar wala function khatam hone ke baad bhi.

def make_multiplier(n):
    def multiply(x):
        return x * n                  # n bahar se aaya (yaad hai)
    return multiply

double = make_multiplier(2)
triple = make_multiplier(3)
print(double(5))                      # Output: 10
print(triple(5))                      # Output: 15

# Closure ke andar kya store hai?
print(double.__closure__[0].cell_contents)   # Output: 2

# nonlocal : bahar ke variable ko andar se BADALNE ke liye
def make_counter():
    count = 0
    def counter():
        nonlocal count                # nonlocal nahi likha to UnboundLocalError aayega
        count += 1
        return count
    return counter

c1 = make_counter()
c2 = make_counter()
print(c1(), c1(), c1())               # Output: 1 2 3
print(c2())                           # Output: 1    (c2 ka apna count hai)

# Famous trap: loop me closure
funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])           # Output: [2, 2, 2]   (sab ne last i dekha)

funcs = [lambda i=i: i for i in range(3)]   # default argument se fix
print([f() for f in funcs])           # Output: [0, 1, 2]


# ============================================================
# 3. Decorators
# ============================================================

# Decorator = function ko wrap karke uska behaviour badal deta hai,
# bina original code chhede. @decorator ek shortcut hai.
#
#   @my_decorator
#   def f(): ...
# ka matlab hai:  f = my_decorator(f)

import functools
import time

# --- Basic decorator ---
def log_call(func):
    @functools.wraps(func)            # original function ka naam/doc bacha ke rakhta hai
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__} with {args}")
        result = func(*args, **kwargs)
        print(f"Returned {result}")
        return result
    return wrapper

@log_call
def add(a, b):
    """Do numbers jodta hai"""
    return a + b

add(2, 3)
# Output:
# Calling add with (2, 3)
# Returned 5

print(add.__name__)                   # Output: add   (wraps ke bina 'wrapper' aata)
print(add.__doc__)                    # Output: Do numbers jodta hai

# --- Timer decorator ---
def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.4f}s")
        return result
    return wrapper

@timer
def slow():
    time.sleep(0.1)
    return "done"

print(slow())                         # Output: slow took 0.10xxs  phir  done

# --- Decorator with arguments (teen layer) ---
def repeat(times):                    # 1: arguments leta hai
    def decorator(func):              # 2: function leta hai
        @functools.wraps(func)
        def wrapper(*args, **kwargs): # 3: asli kaam
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def say_hi():
    print("Hi!")

say_hi()
# Output:
# Hi!
# Hi!
# Hi!

# --- Multiple decorators (neeche wala pehle lagta hai) ---
def bold(f):
    return lambda: "<b>" + f() + "</b>"

def italic(f):
    return lambda: "<i>" + f() + "</i>"

@bold
@italic
def text():
    return "Hello"

print(text())                         # Output: <b><i>Hello</i></b>

# --- Class based decorator (state rakhne ke liye) ---
class CountCalls:
    def __init__(self, func):
        functools.update_wrapper(self, func)
        self.func = func
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        print(f"Call number {self.calls}")
        return self.func(*args, **kwargs)

@CountCalls
def hello():
    return "hello"

hello()                               # Output: Call number 1
hello()                               # Output: Call number 2
print(hello.calls)                    # Output: 2


# ============================================================
# 4. functools
# ============================================================

from functools import wraps, partial, lru_cache, cache, singledispatch, reduce

# --- partial : function ke kuch arguments pehle se fix karo ---
def power(base, exponent):
    return base ** exponent

square = partial(power, exponent=2)
cube = partial(power, exponent=3)
print(square(5))                      # Output: 25
print(cube(2))                        # Output: 8

# --- lru_cache : result yaad rakho (memoization) ---
@lru_cache(maxsize=None)
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(50))                        # Output: 12586269025   (cache ke bina bahut slow)
print(fib.cache_info())               # Output: CacheInfo(hits=48, misses=51, maxsize=None, currsize=51)
fib.cache_clear()

# --- cache : lru_cache(maxsize=None) ka chhota naam (Python 3.9+) ---
@cache
def square_slow(n):
    print("calculating...")
    return n * n

print(square_slow(4))                 # Output: calculating...  phir  16
print(square_slow(4))                 # Output: 16   (cache se, calculating nahi)

# --- singledispatch : type ke hisaab se alag function (overloading jaisa) ---
@singledispatch
def show(x):
    return f"Unknown: {x}"

@show.register(int)
def _(x):
    return f"Integer: {x}"

@show.register(list)
def _(x):
    return f"List of {len(x)} items"

print(show(10))                       # Output: Integer: 10
print(show([1, 2, 3]))                # Output: List of 3 items
print(show(3.5))                      # Output: Unknown: 3.5

# --- reduce : list ko ek value me badalna ---
print(reduce(lambda a, b: a + b, [1, 2, 3, 4]))      # Output: 10
print(reduce(lambda a, b: a * b, [1, 2, 3, 4], 1))   # Output: 24
print(reduce(max, [3, 9, 2]))                        # Output: 9


# ============================================================
# 5. Lambda, higher-order functions
# ============================================================

# lambda = chhota, bina naam ka, single-expression function
square = lambda x: x * x
print(square(4))                      # Output: 16

# Higher-order function = jo function leta ya return karta hai
nums = [1, 2, 3, 4, 5, 6]

print(list(map(lambda x: x * 2, nums)))            # Output: [2, 4, 6, 8, 10, 12]
print(list(filter(lambda x: x % 2 == 0, nums)))    # Output: [2, 4, 6]

words = ["banana", "kiwi", "apple"]
print(sorted(words, key=len))                      # Output: ['kiwi', 'apple', 'banana']
print(sorted(words, key=lambda w: w[-1]))          # Output: ['banana', 'apple', 'kiwi']
print(max(words, key=len))                         # Output: banana

students = [("Amit", 80), ("Riya", 95), ("Aman", 70)]
print(sorted(students, key=lambda s: s[1], reverse=True))
# Output: [('Riya', 95), ('Amit', 80), ('Aman', 70)]

# Tip: Complex logic ho to lambda ki jagah normal def likho (readable rehta hai).
# List comprehension aksar map/filter se zyada Pythonic hai:
print([x * 2 for x in nums if x % 2 == 0])         # Output: [4, 8, 12]


# ============================================================
# Quick Comparison
# ============================================================

# Closure          -> function + uske bahar ke variables ki yaad
# Decorator        -> function ko wrap karke behaviour badalna
# partial          -> arguments pehle se fix
# lru_cache/cache  -> result yaad rakhna
# singledispatch   -> type ke hisaab se function
# map / filter     -> har item badlo / chhaanto
# reduce           -> sab ko ek me combine


# ============================================================
# Quick Revision
# ============================================================

# Function = object
#     -> variable, argument, return value ban sakta hai
#
# Closure + nonlocal
#     -> bahar ka variable yaad rakhna / badalna
#
# Decorator
#     -> @wrapper, hamesha @functools.wraps lagao
#
# Decorator with args
#     -> teen layer (args -> func -> wrapper)
#
# functools
#     -> wraps, partial, lru_cache, cache, singledispatch, reduce


# ============================================================
# Easy Memory Trick
# ============================================================

# Closure        -> "FUNCTION KI YAADDASHT"
# nonlocal       -> "BAHAR WALA BADLO"
# Decorator      -> "FUNCTION PE GIFT WRAP"
# wraps          -> "ASLI NAAM BACHAO"
# partial        -> "PEHLE SE BHARO"
# lru_cache      -> "JAWAB YAAD RAKHO"
# singledispatch -> "TYPE DEKHO, FUNCTION CHUNO"
