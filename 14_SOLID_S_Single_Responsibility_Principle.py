# SOLID - S: Single Responsibility Principle (SRP)

# "Ek class ka ek hi badalne ka karan hona chahiye."
# (A class should have only one reason to change.) - Robert C. Martin (Uncle Bob)
#
# Matlab: Ek class ek hi kaam/zimmedari (responsibility) sambhale.
# Agar ek class ko badalne ke 2-3 alag wajah ho sakte hain, to wo bahut kaam kar rahi hai.
#
# Real life: Restaurant me chef khana banata hai, waiter serve karta hai,
# cashier bill banata hai. Agar ek hi aadmi teeno kare, to ek jagah gadbad
# hone par poora system ruk jayega.

'''
  1. SRP kya hai (reason to change, actor)
  2. Bina SRP ka code (God class) aur uske nuksan
  3. SRP ke saath refactor (Invoice example)
  4. Example 2: User Registration
  5. Example 3: Report generator
  6. SRP functions par bhi lagta hai
  7. Kaise pehchane ki SRP tut raha hai (smell, tests)
  8. SRP ko zyada kheench dena (over-splitting) se bachna
  9. SRP aur Cohesion
'''


# ============================================================
# 1. SRP kya hai
# ============================================================

# "Responsibility" = "badalne ka karan". Aur badalne ka karan = koi ek insaan/team (actor).
#
#  Invoice class me ye sab ho to:
#    - Tax calculation       -> Accounts team ke rules badle to class badlegi
#    - Print format          -> Design team format badle to class badlegi
#    - Database save         -> DBA ne DB badla to class badlegi
#
#  3 actor = 3 reason to change = SRP violation.
#
# Sawal poochho: "Is class ko badalne ke kitne alag karan ho sakte hain?"
# Jawab 1 hai to SRP follow ho raha hai.
#
# Trick: Class ka description "AND" ke bina ek line me do. 
#   "Ye class invoice ka total nikalti hai AND print karti hai AND save karti hai" -> galat.


# ============================================================
# 2. Bina SRP: God Class
# ============================================================

class InvoiceBad:
    def __init__(self, customer, items):
        self.customer = customer
        self.items = items                        # [(naam, price, qty)]

    # Zimmedari 1: calculation
    def calculate_total(self):
        subtotal = sum(price * qty for _, price, qty in self.items)
        return round(subtotal * 1.18, 2)          # 18% GST

    # Zimmedari 2: formatting / printing
    def print_invoice(self):
        lines = [f"Invoice for {self.customer}"]
        for name, price, qty in self.items:
            lines.append(f"  {name} x{qty} = {price * qty}")
        lines.append(f"Total (with GST): {self.calculate_total()}")
        return "\n".join(lines)

    # Zimmedari 3: storage
    def save_to_db(self):
        return f"INSERT INTO invoices ... {self.customer}"

    # Zimmedari 4: email
    def send_email(self):
        return f"Emailing {self.customer}"

inv = InvoiceBad("Amit", [("Pen", 10, 5), ("Book", 100, 2)])
print(inv.print_invoice())
# Output:
# Invoice for Amit
#   Pen x5 = 50
#   Book x2 = 200
# Total (with GST): 295.0

# NUKSAN:
# 1. GST 18% se 12% hua -> Invoice class badlo (aur dobara test karo, print/save bhi toot sakte hain)
# 2. Print format HTML chahiye -> Invoice class badlo
# 3. DB MySQL se Postgres -> Invoice class badlo
# 4. Test likhna mushkil: sirf total test karna ho to DB aur email bhi saath aate hain
# 5. Team me 3 log ek hi file badlenge -> merge conflict
# 6. Reuse nahi: sirf calculation chahiye (kisi aur jagah) par poori class kheechni padegi


# ============================================================
# 3. SRP ke saath refactor
# ============================================================

# Har zimmedari ki alag class.

class Invoice:
    """Sirf DATA rakhti hai. Aur total ka business rule."""
    GST_RATE = 0.18

    def __init__(self, customer, items):
        self.customer = customer
        self.items = items

    def subtotal(self):
        return sum(price * qty for _, price, qty in self.items)

    def total(self):
        return round(self.subtotal() * (1 + self.GST_RATE), 2)

class InvoicePrinter:
    """Sirf FORMAT / print."""
    def render(self, invoice):
        lines = [f"Invoice for {invoice.customer}"]
        for name, price, qty in invoice.items:
            lines.append(f"  {name} x{qty} = {price * qty}")
        lines.append(f"Total (with GST): {invoice.total()}")
        return "\n".join(lines)

class InvoiceRepository:
    """Sirf STORAGE."""
    def save(self, invoice):
        return f"Saved invoice of {invoice.customer} to DB"

class InvoiceMailer:
    """Sirf EMAIL."""
    def send(self, invoice):
        return f"Mail sent to {invoice.customer}"

inv = Invoice("Amit", [("Pen", 10, 5), ("Book", 100, 2)])
print(InvoicePrinter().render(inv))
# Output:
# Invoice for Amit
#   Pen x5 = 50
#   Book x2 = 200
# Total (with GST): 295.0
print(InvoiceRepository().save(inv))   # Output: Saved invoice of Amit to DB
print(InvoiceMailer().send(inv))       # Output: Mail sent to Amit

# Ab:
# - GST badla          -> sirf Invoice
# - HTML format        -> sirf InvoicePrinter (ya naya HTMLPrinter banao, purana mat chhedo)
# - DB badla           -> sirf InvoiceRepository
# - Total ka test      -> DB/email ke bina, ek line me

# Test ka fayda dekho:
assert Invoice("X", [("A", 100, 1)]).total() == 118.0
print("Total test pass")               # Output: Total test pass

# Sab ko jodne wali class (orchestrator / service) alag:
class InvoiceService:
    def __init__(self, printer, repo, mailer):
        self.printer = printer
        self.repo = repo
        self.mailer = mailer

    def process(self, invoice):
        text = self.printer.render(invoice)
        saved = self.repo.save(invoice)
        sent = self.mailer.send(invoice)
        return text, saved, sent

svc = InvoiceService(InvoicePrinter(), InvoiceRepository(), InvoiceMailer())
text, saved, sent = svc.process(inv)
print(saved, "|", sent)                # Output: Saved invoice of Amit to DB | Mail sent to Amit
# InvoiceService ki ek hi zimmedari: "invoice process ka flow chalana" (coordination).


# ============================================================
# 4. Example 2: User Registration
# ============================================================

# --- Bina SRP ---
class UserManagerBad:
    def register(self, email, password):
        # 1. validation
        if "@" not in email:
            raise ValueError("Bad email")
        if len(password) < 6:
            raise ValueError("Weak password")
        # 2. password hash
        hashed = "hashed_" + password[::-1]
        # 3. DB save
        record = {"email": email, "password": hashed}
        # 4. welcome mail
        print(f"Welcome mail to {email}")
        return record

# --- SRP ke saath ---
class UserValidator:
    def validate(self, email, password):
        if "@" not in email:
            raise ValueError("Bad email")
        if len(password) < 6:
            raise ValueError("Weak password")

class PasswordHasher:
    def hash(self, password):
        return "hashed_" + password[::-1]        # (demo, real me bcrypt use karo)

class UserRepository:
    def __init__(self):
        self._db = []
    def add(self, record):
        self._db.append(record)
        return record

class WelcomeMailer:
    def send(self, email):
        return f"Welcome mail to {email}"

class RegistrationService:
    def __init__(self, validator, hasher, repo, mailer):
        self.validator = validator
        self.hasher = hasher
        self.repo = repo
        self.mailer = mailer

    def register(self, email, password):
        self.validator.validate(email, password)
        record = self.repo.add({"email": email, "password": self.hasher.hash(password)})
        self.mailer.send(email)
        return record

service = RegistrationService(UserValidator(), PasswordHasher(), UserRepository(), WelcomeMailer())
print(service.register("amit@x.com", "secret123"))
# Output: {'email': 'amit@x.com', 'password': 'hashed_321terces'}

try:
    service.register("bademail", "secret123")
except ValueError as e:
    print("Error:", e)                  # Output: Error: Bad email

# Password rule badla (min 8 chars) -> sirf UserValidator.
# Hash algorithm badla -> sirf PasswordHasher.


# ============================================================
# 5. Example 3: Report Generator
# ============================================================

# Alag alag change ke karan:
#   - Data kahan se aaye (CSV, DB, API)           -> DataSource
#   - Data kaise calculate hota hai (average, sum) -> Calculator
#   - Output kis format me (text, HTML, JSON)      -> Formatter

class SalesData:
    def load(self):
        return [("Jan", 100), ("Feb", 150), ("Mar", 200)]

class SalesCalculator:
    def total(self, rows):
        return sum(v for _, v in rows)

    def average(self, rows):
        return sum(v for _, v in rows) / len(rows)

class TextFormatter:
    def format(self, rows, total, avg):
        lines = [f"{m}: {v}" for m, v in rows]
        lines.append(f"Total={total}, Avg={avg}")
        return "\n".join(lines)

class JsonFormatter:
    def format(self, rows, total, avg):
        import json
        return json.dumps({"rows": dict(rows), "total": total, "avg": avg})

rows = SalesData().load()
calc = SalesCalculator()
total, avg = calc.total(rows), calc.average(rows)

print(TextFormatter().format(rows, total, avg))
# Output:
# Jan: 100
# Feb: 150
# Mar: 200
# Total=450, Avg=150.0

print(JsonFormatter().format(rows, total, avg))
# Output: {"rows": {"Jan": 100, "Feb": 150, "Mar": 200}, "total": 450, "avg": 150.0}

# Naya format (XML) chahiye -> ek nayi class, baaki sab waisa ka waisa.


# ============================================================
# 6. SRP functions par bhi lagta hai
# ============================================================

# --- Bura function: ek function, kai kaam ---
def process_order_bad(order):
    # validate
    if not order["items"]:
        raise ValueError("Empty")
    # calculate
    total = sum(p * q for p, q in order["items"])
    # print
    print(f"Order total: {total}")
    # save
    return {"saved": True, "total": total}

# --- Achha: har function ek kaam ---
def validate_order(order):
    if not order["items"]:
        raise ValueError("Empty")

def calculate_total(order):
    return sum(p * q for p, q in order["items"])

def format_total(total):
    return f"Order total: {total}"

def save_order(order, total):
    return {"saved": True, "total": total}

order = {"items": [(10, 2), (5, 4)]}
validate_order(order)
total = calculate_total(order)
print(format_total(total))             # Output: Order total: 40
print(save_order(order, total))        # Output: {'saved': True, 'total': 40}

# Function ka naam "and" wala ho (validate_and_save, parse_and_print) to shak karo.
# Test: har chhote function ko alag test kar sakte ho.

# Ek aur famous galti: function print bhi kare aur value bhi return kare, ya kai flags leta ho
def do_stuff(data, save=False, notify=False, as_json=False):   # flag arguments = kai kaam
    pass
# Flags ka matlab: function 2^3 = 8 alag kaam kar raha hai. Alag functions banao.


# ============================================================
# 7. Kaise pehchane ki SRP tut raha hai
# ============================================================

# Signs (smells):
#   1. Class ka naam "Manager", "Handler", "Processor", "Utils", "Helper" (bahut generic)
#   2. Class me bahut saare unrelated methods (print, save, calculate, email...)
#   3. Class ke methods ek doosre ke attributes use hi nahi karte (alag alag groups)
#   4. Ek chhote change se 5 alag jagah test toot'ti hain
#   5. Class ka description "AND" ke bina nahi ho pata
#   6. Imports me bahut alag alag domain ke modules (smtplib, sqlite3, json, requests ek hi file me)
#   7. File 500+ line ki ho gayi
#   8. Git me ek hi file pe bahut logo ke saath conflict

# Ek quick check: class ke methods ko attribute usage se dekho
class Mixed:
    def __init__(self):
        self.a = 1
        self.b = 2
    def use_a(self):  return self.a      # sirf a use karta hai
    def use_a2(self): return self.a * 2  # sirf a use karta hai
    def use_b(self):  return self.b      # sirf b use karta hai
    def use_b2(self): return self.b * 2  # sirf b use karta hai
# Do alag groups hain (a wale, b wale). Ye 2 alag classes banni chahiye. (low cohesion)


# ============================================================
# 8. Over-splitting (SRP ko zyada kheench dena)
# ============================================================

# SRP ka matlab "ek class me ek method" NAHI hai.
# Class me kai methods ho sakte hain, jab tak wo ek hi zimmedari (ek hi reason to change) ke hain.

# Galat (over-engineering): har chhoti cheez ke liye class
class AddNumbers:
    def run(self, a, b): return a + b
class SubtractNumbers:
    def run(self, a, b): return a - b

# Sahi: ek hi zimmedari ("arithmetic"), ek class ya sirf functions
class Calculator:
    def add(self, a, b): return a + b
    def sub(self, a, b): return a - b
    def mul(self, a, b): return a * b

print(Calculator().add(2, 3))          # Output: 5

# Thumb rules:
#  - Pehle simple likho. Jab 2nd reason to change SACH ME aaye, tab alag karo (YAGNI).
#  - Alag classes ke beech dependency simple rakho (file 19 me coupling).
#  - Tum jitni chhoti classes banaoge utna zyada jodna padega (complexity shift hoti hai).


# ============================================================
# 9. SRP aur Cohesion
# ============================================================

# SRP follow = High Cohesion (class ke andar ki cheezein ek doosre se judi hui).
# Cohesion naapna: kya class ke saare methods same attributes use karte hain?

class HighCohesion:
    def __init__(self, items):
        self.items = items
    def total(self):    return sum(self.items)
    def average(self):  return sum(self.items) / len(self.items)
    def biggest(self):  return max(self.items)
# Sab methods self.items use karte hain -> cohesive.

hc = HighCohesion([10, 20, 30])
print(hc.total(), hc.average(), hc.biggest())     # Output: 60 20.0 30


# ============================================================
# Quick Comparison
# ============================================================

# Bina SRP         | SRP ke saath
# -----------------|--------------------------------
# God class        | Chhoti focused classes
# Kai karan badlav | Ek karan badlav
# Test mushkil     | Test aasan (har ek alag)
# Reuse mushkil    | Reuse aasan
# Merge conflict   | Alag files, kam conflict
#
# SRP != "ek method ek class"
# SRP == "ek reason to change"


# ============================================================
# Quick Revision
# ============================================================

# SRP
#     -> ek class, ek reason to change (ek actor ke liye)
#
# Check
#     -> "AND" ke bina class ka kaam batao
#
# Refactor
#     -> data / calculation / format / storage / email ko alag karo
#     -> ek service class sab ko jode (orchestration)
#
# Function par bhi lagu
#     -> "and" wale naam, flag arguments se bacho
#
# Over-splitting
#     -> jab zarurat aaye tabhi todo, shuru me simple


# ============================================================
# Easy Memory Trick
# ============================================================

# SRP         -> "EK CLASS, EK KAAM"
# God class   -> "SAB KUCH KARNE WALA, SAB KUCH TODNE WALA"
# Reason to change -> "KITNE LOG BADLAV MANGENGE?"
# "AND" test  -> "AGAR AND AAYA, TO TODO"
# Over-split  -> "BHAIYA, ITNA BHI MAT TODO"
