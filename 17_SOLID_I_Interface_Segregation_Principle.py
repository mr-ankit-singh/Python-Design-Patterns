# SOLID - I: Interface Segregation Principle (ISP)

# "Client ko aise methods par depend karne par majboor nahi karna chahiye
#  jo wo use hi nahi karta."  - Robert C. Martin
#
# Matlab: Ek bada "fat" interface ki jagah, chhote chhote focused interfaces banao.
# Jo class jitna chahiye utna hi interface implement kare.
#
# Real life: Restaurant ka menu. Ek bada menu (Chinese + Italian + Indian + Dessert + Bar)
# har customer ko pakda do to confusion. Alag alag menu (Veg menu, Drinks menu, Dessert menu)
# do, jisko jo chahiye wo wahi dekhe.
#
# Python me interface = ABC ya Protocol.

'''
  1. ISP kya hai, kyun zaruri
  2. Bina ISP: Fat interface (Machine example)
  3. ISP ke saath: chhote interfaces (ABC se)
  4. ISP ke saath: Protocol se (Pythonic)
  5. Example 2: Worker (Human / Robot)
  6. Example 3: Repository (Read / Write alag)
  7. Example 4: Client ko sirf utna interface do jitna chahiye
  8. Example 5: Document / Printer / Scanner
  9. Python ki standard library me ISP (collections.abc)
  10. ISP aur LSP, SRP ka rishta
  11. ISP ki limit (bahut zyada tukde mat karo)
  12. Common galtiyan
'''


# ============================================================
# 1. ISP kya hai
# ============================================================

# Problem: Bada interface -> har class ko saare methods implement karne padte hain,
# chahe wo zarurat na ho. Result:
#   - Faltu methods me NotImplementedError / pass / koi dummy
#   - Interface badla to saari classes ko badlana
#   - Class ke baare me galat impression (ye scan bhi kar sakta hai? par nahi kar sakta)
#
# Solution: "Role interfaces" - har role ka alag chhota interface:
#   Printable, Scannable, Faxable, ...
# Class jo roles nibhati hai, bas wahi interfaces implement kare.


# ============================================================
# 2. Bina ISP: Fat interface
# ============================================================

from abc import ABC, abstractmethod

class MultiFunctionDevice(ABC):             # fat interface
    @abstractmethod
    def print_doc(self, doc): ...
    @abstractmethod
    def scan_doc(self, doc): ...
    @abstractmethod
    def fax_doc(self, doc): ...

class AllInOnePrinter(MultiFunctionDevice):    # teeno kaam kar sakta hai
    def print_doc(self, doc): return f"Printing {doc}"
    def scan_doc(self, doc):  return f"Scanning {doc}"
    def fax_doc(self, doc):   return f"Faxing {doc}"

class BasicPrinter(MultiFunctionDevice):       # sirf print kar sakta hai!
    def print_doc(self, doc):
        return f"Printing {doc}"
    def scan_doc(self, doc):
        raise NotImplementedError("Ye printer scan nahi karta")     # majboori me
    def fax_doc(self, doc):
        raise NotImplementedError("Ye printer fax nahi karta")      # majboori me

bp = BasicPrinter()
print(bp.print_doc("a.pdf"))                   # Output: Printing a.pdf
try:
    bp.scan_doc("a.pdf")
except NotImplementedError as e:
    print("Tuta:", e)                          # Output: Tuta: Ye printer scan nahi karta

# NUKSAN:
# 1. BasicPrinter ko 2 faltu method likhne pade (jo exception dete hain)
# 2. Koi bhi code jo MultiFunctionDevice leta hai, wo ye maan'ke chalta hai ki scan kaam karega -> runtime crash
# 3. Interface me "fax2()" jaisa naya method jode to BasicPrinter bhi badlo (jo fax jaanta hi nahi)
# 4. LSP bhi tut raha hai (BasicPrinter, MultiFunctionDevice ki jagah nahi chal sakta)


# ============================================================
# 3. ISP ke saath: chhote interfaces (ABC)
# ============================================================

class Printer(ABC):
    @abstractmethod
    def print_doc(self, doc): ...

class Scanner(ABC):
    @abstractmethod
    def scan_doc(self, doc): ...

class Fax(ABC):
    @abstractmethod
    def fax_doc(self, doc): ...

class SimplePrinter(Printer):                   # sirf jo chahiye
    def print_doc(self, doc):
        return f"Simple printing {doc}"

class Photocopier(Printer, Scanner):            # do role
    def print_doc(self, doc): return f"Copier printing {doc}"
    def scan_doc(self, doc):  return f"Copier scanning {doc}"

class OfficeMachine(Printer, Scanner, Fax):     # teeno role
    def print_doc(self, doc): return f"Office printing {doc}"
    def scan_doc(self, doc):  return f"Office scanning {doc}"
    def fax_doc(self, doc):   return f"Office faxing {doc}"

# Client sirf utna maangta hai jitna chahiye
def print_report(printer: Printer):
    return printer.print_doc("report.pdf")

def digitize(scanner: Scanner):
    return scanner.scan_doc("old_paper")

print(print_report(SimplePrinter()))            # Output: Simple printing report.pdf
print(print_report(Photocopier()))              # Output: Copier printing report.pdf
print(digitize(Photocopier()))                  # Output: Copier scanning old_paper
# digitize(SimplePrinter())                     # mypy pehle hi pakad lega, ya runtime pe AttributeError

# Fayda:
# - SimplePrinter me koi faltu method nahi
# - Fax ka interface badla -> SimplePrinter/Photocopier pe koi asar nahi


# ============================================================
# 4. ISP ke saath: Protocol (Pythonic, inherit bhi nahi karna)
# ============================================================

from typing import Protocol

class CanPrint(Protocol):
    def print_doc(self, doc: str) -> str: ...

class CanScan(Protocol):
    def scan_doc(self, doc: str) -> str: ...

class Inkjet:                                    # kisi se inherit nahi kiya
    def print_doc(self, doc):
        return f"Inkjet printing {doc}"

class FlatbedScanner:
    def scan_doc(self, doc):
        return f"Flatbed scanning {doc}"

def do_print(p: CanPrint):
    return p.print_doc("x.pdf")

def do_scan(s: CanScan):
    return s.scan_doc("y.jpg")

print(do_print(Inkjet()))                        # Output: Inkjet printing x.pdf
print(do_scan(FlatbedScanner()))                 # Output: Flatbed scanning y.jpg

# Python me Protocol ISP ke liye sabse achha hai: client apna chhota interface khud define kar leta hai
# (jo use karna hai bas utna). Implementation ko us se inherit karna bhi nahi padta.


# ============================================================
# 5. Example 2: Worker (Human / Robot)
# ============================================================

# --- Bina ISP ---
class WorkerBad(ABC):
    @abstractmethod
    def work(self): ...
    @abstractmethod
    def eat(self): ...
    @abstractmethod
    def sleep(self): ...

class HumanBad(WorkerBad):
    def work(self):  return "Human working"
    def eat(self):   return "Human eating"
    def sleep(self): return "Human sleeping"

class RobotBad(WorkerBad):
    def work(self):  return "Robot working"
    def eat(self):   raise NotImplementedError    # robot khata nahi
    def sleep(self): raise NotImplementedError    # robot sota nahi

# --- ISP ke saath ---
class Workable(Protocol):
    def work(self) -> str: ...

class Eatable(Protocol):
    def eat(self) -> str: ...

class Sleepable(Protocol):
    def sleep(self) -> str: ...

class Human:
    def work(self):  return "Human working"
    def eat(self):   return "Human eating"
    def sleep(self): return "Human sleeping"

class Robot:
    def work(self):  return "Robot working"

class Manager:
    def run_shift(self, workers: list[Workable]):
        return [w.work() for w in workers]

    def lunch_break(self, eaters: list[Eatable]):
        return [e.eat() for e in eaters]

m = Manager()
print(m.run_shift([Human(), Robot()]))            # Output: ['Human working', 'Robot working']
print(m.lunch_break([Human()]))                   # Output: ['Human eating']


# ============================================================
# 6. Example 3: Repository (Read aur Write alag)
# ============================================================

# Kai jagah sirf padhna hota hai (report, dashboard). Un ko save/delete ka access kyun mile?

# --- Fat interface ---
class UserRepoFat(ABC):
    @abstractmethod
    def get(self, user_id): ...
    @abstractmethod
    def list_all(self): ...
    @abstractmethod
    def save(self, user): ...
    @abstractmethod
    def delete(self, user_id): ...

# --- Segregated interfaces ---
class UserReader(Protocol):
    def get(self, user_id: int): ...
    def list_all(self): ...

class UserWriter(Protocol):
    def save(self, user: dict): ...
    def delete(self, user_id: int): ...

class InMemoryUserRepo:                           # dono role nibhata hai
    def __init__(self):
        self._data = {}
    def get(self, user_id):
        return self._data.get(user_id)
    def list_all(self):
        return list(self._data.values())
    def save(self, user):
        self._data[user["id"]] = user
    def delete(self, user_id):
        self._data.pop(user_id, None)

class ReportService:
    """Sirf padhta hai, to sirf UserReader maangta hai."""
    def __init__(self, reader: UserReader):
        self.reader = reader

    def user_count(self):
        return len(self.reader.list_all())

class SignupService:
    """Sirf likhta hai."""
    def __init__(self, writer: UserWriter):
        self.writer = writer

    def signup(self, uid, name):
        self.writer.save({"id": uid, "name": name})

repo = InMemoryUserRepo()
SignupService(repo).signup(1, "Amit")
SignupService(repo).signup(2, "Riya")
print(ReportService(repo).user_count())           # Output: 2

# ReportService me delete() ka access hi nahi hai (galti se bhi data nahi udega).
# Ye CQRS (Command Query Responsibility Segregation) jaise bade architecture ka chhota roop hai.

# Read-only replica (sirf padhne wala) ab asaani se banta hai:
class ReadOnlyUserRepo:
    def __init__(self, data):
        self._data = dict(data)
    def get(self, user_id):
        return self._data.get(user_id)
    def list_all(self):
        return list(self._data.values())

ro = ReadOnlyUserRepo({1: {"id": 1, "name": "A"}})
print(ReportService(ro).user_count())             # Output: 1
# Fat interface hota to ReadOnlyUserRepo ko save/delete ka NotImplementedError likhna padta.


# ============================================================
# 7. Example 4: Client ko sirf utna interface do jitna chahiye
# ============================================================

# Function ka parameter bhi ek interface hai. Poora object mat maango, jo chahiye wahi.

class Employee:
    def __init__(self, name, salary, address, phone):
        self.name = name
        self.salary = salary
        self.address = address
        self.phone = phone

# --- Fat: poora Employee maang liya, sirf naam chahiye tha ---
def greet_bad(employee: Employee):
    return f"Hello {employee.name}"

# --- ISP: sirf wo cheez jo chahiye ---
class HasName(Protocol):
    name: str

def greet(entity: HasName):
    return f"Hello {entity.name}"

class Company:
    def __init__(self, name):
        self.name = name

print(greet(Employee("Amit", 50000, "Delhi", "999")))    # Output: Hello Amit
print(greet(Company("TechCorp")))                         # Output: Hello TechCorp
# Employee na ho, Company ho tab bhi chala.  Coupling kam, reuse zyada.

# Bahut simple: function ko poora object ki jagah seedha value bhi de sakte ho.
def greet_name(name: str):
    return f"Hello {name}"


# ============================================================
# 8. Example 5: Document tools
# ============================================================

class Readable(Protocol):
    def read(self) -> str: ...

class Writable(Protocol):
    def write(self, text: str) -> None: ...

class Closable(Protocol):
    def close(self) -> None: ...

class TextFile:
    def __init__(self):
        self._text = ""
        self.closed = False
    def read(self):
        return self._text
    def write(self, text):
        self._text += text
    def close(self):
        self.closed = True

class Constant:                                    # sirf read kar sakta hai
    def read(self):
        return "FIXED"

def print_content(src: Readable):                  # sirf read chahiye
    return src.read()

def save(dst: Writable, text):                     # sirf write chahiye
    dst.write(text)

f = TextFile()
save(f, "hello")
print(print_content(f))                            # Output: hello
print(print_content(Constant()))                   # Output: FIXED


# ============================================================
# 9. Python ki standard library me ISP
# ============================================================

# collections.abc khud chhote interfaces ka bada example hai:
from collections.abc import Iterable, Sized, Container, Sequence, MutableSequence

# Alag alag chhote role:
#   Iterable   -> sirf "for" chalane layak (__iter__)
#   Sized      -> sirf len() layak (__len__)
#   Container  -> sirf "in" layak (__contains__)
# Bade roles inko jodkar bante hain:
#   Sequence        = Reversible + Collection + index/count
#   MutableSequence = Sequence + insert/delete/set

def count_words(items: Iterable[str]) -> int:      # sirf Iterable chahiye, list/tuple/set/generator sab chalega
    return sum(1 for _ in items)

print(count_words(["a", "b"]))                     # Output: 2
print(count_words(("x", "y", "z")))                # Output: 3
print(count_words(w for w in "hello world".split()))   # Output: 2

# Agar tum list type likh dete (items: list) to tuple/generator nahi chalte. Interface jitna chhota, utna reuse.
# Rule of thumb: "Argument me sabse chhota (broad) type maango, return me sabse specific type do."

# File-like objects bhi aise hi: bahut jagah sirf .read() hona kaafi hai (duck typing + Protocol).
import io
def first_line(source):                            # kisi bhi cheez pe chalega jisme readline() ho
    return source.readline()

print(first_line(io.StringIO("line1\nline2")))     # Output: line1\n  (newline ke saath)


# ============================================================
# 10. ISP, SRP, LSP ka rishta
# ============================================================

# SRP: CLASS ka ek hi kaam
# ISP: INTERFACE ka ek hi role (client ke nazariye se)
# LSP: child parent ka wada nibhaye
#
# Fat interface -> kai classes ko faltu methods dene padte hain
#               -> unme NotImplementedError aata hai
#               -> LSP tutta hai (ISP violation ka natija aksar LSP violation hota hai)
#
# Fix hamesha ek hi: chhote, role-based interfaces.


# ============================================================
# 11. ISP ki limit
# ============================================================

# Har method ka alag interface bana dena over-engineering hai:
class Add(Protocol):
    def add(self, a, b): ...
class Sub(Protocol):
    def sub(self, a, b): ...
# Ye zyada hai. Agar kisi ko sirf add chahiye par sab calculator ke methods ek saath use hote hain,
# to ek "Calculator" interface theek hai.
#
# Guide:
#  - Interface "client ke dekhne ke nazariye" se banao (client ko kya chahiye)
#  - Ek interface me wo methods jo hamesha SAATH use hote hain
#  - Jo methods alag alag clients use karte hain unko alag karo
#  - Shuru me simple rakho, jab koi class faltu method implement karne lage tab todo


# ============================================================
# 12. Common galtiyan
# ============================================================

# Galti 1: Base class me "sab kuch ho sakta hai" wale saare methods daal dena (God interface)
# Galti 2: Child me NotImplementedError / pass / return None likh ke aage badh jana
# Galti 3: Function me poora object lena jab sirf ek field chahiye
# Galti 4: Interface ko provider ke nazariye se banana ("mere paas ye ye hai") ki jagah
#          client ke nazariye se ("mujhe ye chahiye")
# Galti 5: Ek hi interface me read aur write dono daal dena jab zyada clients sirf read karte hain


# ============================================================
# Quick Comparison
# ============================================================

# Fat interface                        | Segregated interfaces
# -------------------------------------|-----------------------------------
# Saare methods implement karne padte  | Sirf jo chahiye
# NotImplementedError ka kachra        | Saaf
# Ek badlav, sab pe asar               | Badlav sirf wahi pe
# Client ko sab kuch dikhta            | Client ko sirf apna role dikhta
#
# Tools: Protocol (best), chhote ABC, collections.abc ke chhote roles


# ============================================================
# Quick Revision
# ============================================================

# ISP
#     -> bade interface ki jagah chhote focused interfaces
#
# Smell
#     -> NotImplementedError, faltu methods, "mujhe ye nahi chahiye"
#
# Fix
#     -> role interfaces (Printer, Scanner), Protocol, read/write alag
#
# Python
#     -> Protocol aur collections.abc (Iterable, Sized...) ka use
#
# Client-driven
#     -> interface wo hai jo CLIENT ko chahiye, provider ke paas jo hai wo nahi


# ============================================================
# Easy Memory Trick
# ============================================================

# ISP        -> "JO CHAHIYE WAHI DO"
# Fat interface -> "THALI ME 50 DISH, KHANA EK"
# Role interface -> "ALAG MENU, ALAG LOG"
# Protocol   -> "CHHOTA CONTRACT, APNA APNA"
# NotImplementedError -> "ISP KA DHUAN"
