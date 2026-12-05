# GRASP Principles (overview)

# GRASP = General Responsibility Assignment Software Patterns (Craig Larman).
# Sawal jo ye answer karte hain: "Ye zimmedari (method/kaam) KIS class ko di jaye?"
# OOP design me sabse mushkil sawal yehi hota hai. GRASP ke 9 principles iska jawab dete hain.
#
# 9 principles:
#   1. Information Expert
#   2. Creator
#   3. Controller
#   4. Low Coupling
#   5. High Cohesion
#   6. Polymorphism
#   7. Pure Fabrication
#   8. Indirection
#   9. Protected Variations
#
# SOLID aur GRASP me kaafi overlap hai (Low Coupling/High Cohesion = SRP/DIP ki soch,
# Polymorphism = OCP/LSP, Protected Variations = OCP).

'''
  1. Information Expert
  2. Creator
  3. Controller
  4. Low Coupling
  5. High Cohesion
  6. Polymorphism
  7. Pure Fabrication
  8. Indirection
  9. Protected Variations
  10. Poora example: Shopping system me sab GRASP ek saath
'''


# ============================================================
# 1. Information Expert
# ============================================================

# "Zimmedari us class ko do jiske paas us kaam ke liye ZARURI JAANKARI (data) hai."
#
# Real life: "Is class me kitne bachche hain?" -> class teacher se poochho, principal se nahi,
# kyunki teacher ke paas list hai.
#
# Faida: Data aur uspe kaam ek jagah (encapsulation), coupling kam.

# --- Galat: bahar wala data khinch ke calculate kare ---
class OrderItemBad:
    def __init__(self, price, qty):
        self.price = price
        self.qty = qty

class OrderBad:
    def __init__(self, items):
        self.items = items

def order_total_bad(order):                  # bahar ka function sab ke andar ghus raha hai
    total = 0
    for item in order.items:
        total += item.price * item.qty
    return total

# --- Sahi: jiske paas data hai wahi calculate kare ---
class OrderItem:
    def __init__(self, name, price, qty):
        self.name = name
        self.price = price
        self.qty = qty

    def subtotal(self):                      # OrderItem ke paas price aur qty hai -> expert
        return self.price * self.qty

class Order:
    def __init__(self, items):
        self.items = items                   # Order ke paas items ki list hai

    def total(self):                         # Order expert hai total ka
        return sum(item.subtotal() for item in self.items)

order = Order([OrderItem("Pen", 10, 5), OrderItem("Book", 100, 2)])
print(order.total())                         # Output: 250

# Har level apne data ke baare me expert: Item -> subtotal, Order -> total.
# (Tell Don't Ask + Law of Demeter se milta hai, file 20.)

# Dhyan: Information Expert ka matlab ye nahi ki save_to_db() bhi Order me dalo.
# Persistence alag concern hai (SRP/Pure Fabrication dekho).


# ============================================================
# 2. Creator
# ============================================================

# "Class B ka object banane ki zimmedari class A ko do agar:
#    - A, B ko CONTAIN / aggregate karta hai
#    - A, B ko RECORD karta hai
#    - A, B ko CLOSELY USE karta hai
#    - A ke paas B ko banane ka INITIALIZING data hai"
#
# Real life: Class (school ki) apne students ko admit karti hai, student khud ko admit nahi karta.

class Cart:
    def __init__(self):
        self.items = []

    def add(self, name, price, qty=1):       # Cart OrderItem ko contain karta hai -> wahi banaye
        item = OrderItem(name, price, qty)
        self.items.append(item)
        return item

    def total(self):
        return sum(i.subtotal() for i in self.items)

cart = Cart()
cart.add("Pen", 10, 5)
cart.add("Book", 100)
print(cart.total())                          # Output: 150
print(len(cart.items))                       # Output: 2

# Bahar se `OrderItem(...)` banake cart.items.append() karna bhi chalega par Cart ke rules
# (jaise duplicate item merge karna) tab bypass ho jayenge. Creator ko Cart hona chahiye.

class SmartCart:
    def __init__(self):
        self.items = {}

    def add(self, name, price, qty=1):
        if name in self.items:               # rule: same item ho to qty badhao
            self.items[name].qty += qty
        else:
            self.items[name] = OrderItem(name, price, qty)

    def total(self):
        return sum(i.subtotal() for i in self.items.values())

sc = SmartCart()
sc.add("Pen", 10, 2)
sc.add("Pen", 10, 3)                         # merge hoga
print(sc.items["Pen"].qty, sc.total())       # Output: 5 50

# Jab object banane ka logic complex ho, to Creator ki jagah Factory pattern (aage ki files).


# ============================================================
# 3. Controller
# ============================================================

# "UI (ya bahari event) se aane wale system events ko handle karne ke liye
#  UI ke baad pehla object (controller) decide karo, jo kaam doosre objects ko DELEGATE kare.
#  Controller khud business logic nahi karta."
#
# Controller = "traffic police": request leta hai, sahi jagah bhej deta hai.
#
# Kaunsa controller?
#   - Facade controller: poore system ya subsystem ka representative (CheckoutController)
#   - Use-case controller: ek use case ke liye (PlaceOrderController)
#
# Galat: UI (button handler/route) me hi business logic, DB code sab kuch.
# Sahi: UI -> Controller -> Service/Domain

class InventoryService:
    def __init__(self):
        self.stock = {"Pen": 100, "Book": 2}

    def reserve(self, name, qty):
        if self.stock.get(name, 0) < qty:
            raise ValueError(f"{name} ka stock kam hai")
        self.stock[name] -= qty

class PaymentService:
    def charge(self, amount):
        return f"Charged Rs.{amount}"

class CheckoutController:
    """Request leta hai, services ko bulata hai. Khud calculation/rule nahi."""
    def __init__(self, inventory, payment):
        self.inventory = inventory
        self.payment = payment

    def place_order(self, cart):
        for item in cart.items:
            self.inventory.reserve(item.name, item.qty)
        return self.payment.charge(cart.total())

controller = CheckoutController(InventoryService(), PaymentService())
print(controller.place_order(cart))          # Output: Charged Rs.150

try:
    big = Cart()
    big.add("Book", 100, 5)                  # stock sirf 2
    controller.place_order(big)
except ValueError as e:
    print(e)                                 # Output: Book ka stock kam hai

# Web frameworks me: Flask route / Django view / FastAPI endpoint = controller.
# Thin controller, fat model/service. Controller me 100 line ka if-else = bura.


# ============================================================
# 4. Low Coupling
# ============================================================

# "Classes ek doosre par KAM se kam depend karein."
# Coupling kam = ek class badle to doosri na tute, reuse aasan, test aasan.
# (File 19, topic 8 me detail me dekha. Yahan GRASP ke nazariye se.)
#
# Zimmedari assign karte waqt sawal: "Konsa option coupling kam rakhega?"

# --- Tight ---
class SmsSenderTight:
    def send(self, num, msg): return f"SMS {num}: {msg}"

class OtpServiceTight:
    def __init__(self):
        self.sender = SmsSenderTight()       # seedha concrete

    def send_otp(self, num):
        return self.sender.send(num, "OTP 1234")

# --- Loose ---
class OtpService:
    def __init__(self, sender):              # koi bhi sender jisme send(num, msg) ho
        self.sender = sender

    def send_otp(self, num):
        return self.sender.send(num, "OTP 1234")

class WhatsAppSender:
    def send(self, num, msg): return f"WA {num}: {msg}"

print(OtpService(SmsSenderTight()).send_otp("99"))     # Output: SMS 99: OTP 1234
print(OtpService(WhatsAppSender()).send_otp("99"))     # Output: WA 99: OTP 1234

# Coupling kam karne ke tarike: interface/Protocol, dependency injection, events,
# kam parameters, sirf zaruri data pass karna.


# ============================================================
# 5. High Cohesion
# ============================================================

# "Class ki saari cheezein ek hi maqsad ke liye kaam karein (focused)."
# High cohesion = class chhoti, samajhne me aasan, reuse aasan.
# Low Coupling + High Cohesion = GRASP ke "evaluating principles": dusre principles ke beech
# decision lete waqt inse tulna karo.

# --- Low cohesion ---
class EverythingManager:
    def calc_tax(self): ...
    def send_mail(self): ...
    def draw_chart(self): ...
    def save_file(self): ...

# --- High cohesion ---
class TaxCalculator:
    RATES = {"book": 0.05, "phone": 0.18}

    def rate_for(self, category):
        return self.RATES.get(category, 0.12)

    def tax(self, category, amount):
        return round(amount * self.rate_for(category), 2)

tc = TaxCalculator()
print(tc.tax("phone", 1000))                 # Output: 180.0
print(tc.tax("book", 1000))                  # Output: 50.0
print(tc.tax("toy", 1000))                   # Output: 120.0

# Cohesion check: kya sab methods same data/topic pe kaam kar rahe hain?
# Decision example: "Tax kaun calculate kare: Order ya TaxCalculator?"
#  - Order me daalo -> Order cohesive nahi rahega (tax rules ka bojh).
#  - TaxCalculator me -> cohesive. Order TaxCalculator ko use kare (coupling thodi badhi, par cohesion behtar).
# Trade-off me judgment lagao.


# ============================================================
# 6. Polymorphism (GRASP version)
# ============================================================

# "Jab behaviour TYPE ke hisaab se badalta hai, to if-elif ki jagah polymorphic operations use karo
#  (type-wise alag class, same method naam)."
# (OCP aur Tell Don't Ask se milta hai, file 13, 15.)

class Shape:
    def area(self): raise NotImplementedError

class Circle(Shape):
    def __init__(self, r): self.r = r
    def area(self): return round(3.14 * self.r ** 2, 2)

class Square(Shape):
    def __init__(self, s): self.s = s
    def area(self): return self.s ** 2

print([s.area() for s in (Circle(1), Square(3))])    # Output: [3.14, 9]

# Payment types:
class PaymentMethod:
    def pay(self, amount): raise NotImplementedError

class UPI(PaymentMethod):
    def pay(self, amount): return f"UPI {amount}"

class Card(PaymentMethod):
    def pay(self, amount): return f"Card {amount}"

for m in (UPI(), Card()):
    print(m.pay(500))
# Output:
# UPI 500
# Card 500
# Naya type (NetBanking) = nayi class. Koi if-elif nahi.


# ============================================================
# 7. Pure Fabrication
# ============================================================

# "Agar real-world concept (domain class) me zimmedari daalne se Cohesion/Coupling kharab hota hai,
#  to ek KAAL-PANIK (artificial) class banao jo domain me nahi hai, sirf design ke liye."
#
# Matlab: Har class real-world cheez nahi hoti. Kabhi kabhi "Repository", "Service",
# "Logger", "Mailer", "Factory" jaisi banawati classes banani padti hain.
#
# Example: Order ko DB me save karna. Information Expert kehta hai "Order ke paas data hai,
# Order save kare." Par isse Order me DB ka code aa jata hai (low cohesion, high coupling).
# Isliye OrderRepository (pure fabrication) banao.

class OrderRepository:                       # real world me aisa koi "repository" nahi hota
    def __init__(self):
        self._db = {}

    def save(self, order_id, order):
        self._db[order_id] = order.total()
        return f"Saved #{order_id}"

    def load_total(self, order_id):
        return self._db.get(order_id)

repo = OrderRepository()
print(repo.save(1, order))                   # Output: Saved #1
print(repo.load_total(1))                    # Output: 250

# Order class ko DB ke baare me kuch nahi pata -> cohesive. Pure Fabrication ne bachaya.
# Pure Fabrication ke jaane-pehchane roop: Repository, Service, Factory, Mapper, Logger, Validator, Helper.
# Dhyan: bahut saari "Manager/Helper" fabrications bana ke domain ko "anemic" (sirf data, koi behaviour nahi)
# mat bana do. Information Expert pehle, fabrication tab jab zarurat ho.


# ============================================================
# 8. Indirection
# ============================================================

# "Do cheezon ke beech direct coupling hatane ke liye BEECH me ek intermediate object daalo."
# Kehte hain: "Computer science me har problem ek aur level of indirection se solve ho jati hai."
#
# Real life: Travel agent (tum aur hotel ke beech). Tum hotel ki detail nahi jaante, agent jaanta hai.
# Indirection ke roop: Adapter, Facade, Mediator, Proxy, Repository, Controller, Message queue, API Gateway.

# --- Bina indirection: client seedha third-party library se ---
class ThirdPartyPaymentLib:
    def make_payment_v2(self, cents, cur):   # library ka ajeeb interface
        return f"lib paid {cents} {cur}"

# --- Indirection: Adapter beech me ---
class PaymentAdapter:
    def __init__(self, lib):
        self.lib = lib

    def pay(self, rupees):                   # hamara simple interface
        return self.lib.make_payment_v2(int(rupees * 100), "INR")

class Shop:
    def __init__(self, payment):
        self.payment = payment               # sirf pay() jaanta hai
    def checkout(self, amount):
        return self.payment.pay(amount)

print(Shop(PaymentAdapter(ThirdPartyPaymentLib())).checkout(50))   # Output: lib paid 5000 INR
# Library badli (v3) -> sirf adapter badlo, Shop nahi.

# --- Facade (complex subsystem ke saamne ek simple darwaza) ---
class VideoDecoder:
    def decode(self): return "decoded"
class AudioMixer:
    def mix(self): return "mixed"
class Subtitle:
    def load(self): return "subs"

class MediaPlayerFacade:
    def __init__(self):
        self.v, self.a, self.s = VideoDecoder(), AudioMixer(), Subtitle()
    def play(self):
        return [self.v.decode(), self.a.mix(), self.s.load()]

print(MediaPlayerFacade().play())            # Output: ['decoded', 'mixed', 'subs']

# Dhyan: Har jagah indirection mat lagao, nahi to code me bahut layers aur samajhna mushkil.
# Python me function ya module bhi simple indirection ka kaam kar dete hain.


# ============================================================
# 9. Protected Variations
# ============================================================

# "Jahan badlav (instability) ki sambhavna hai, us jagah ko ek STABLE INTERFACE ke peeche chhupa do,
#  taaki badlav baaki system tak na pahunche."
# (Ye OCP ka hi doosra roop hai. "Encapsulate what varies" jaisa, file 19.)
#
# Steps:
#   1. Pehchano: kahan badlav hoga (variation point) ya kahan kamzor hai (evolution point)?
#   2. Us point ke aage stable interface banao
#   3. Alag alag implementations is interface ke peeche
#
# Real life: Wall socket. Bijli ka source (solar/thermal) badle, ghar ke appliance ko farak nahi.

from abc import ABC, abstractmethod

class ExchangeRateProvider(ABC):             # stable interface
    @abstractmethod
    def rate(self, currency): ...

class FixedRates(ExchangeRateProvider):
    def rate(self, currency):
        return {"USD": 83.0, "EUR": 90.0}[currency]

class FakeLiveRates(ExchangeRateProvider):   # kal asli API se aa sakta hai
    def rate(self, currency):
        return {"USD": 84.5, "EUR": 91.2}[currency]

class PriceConverter:
    def __init__(self, provider: ExchangeRateProvider):
        self.provider = provider
    def to_inr(self, amount, currency):
        return round(amount * self.provider.rate(currency), 2)

print(PriceConverter(FixedRates()).to_inr(10, "USD"))       # Output: 830.0
print(PriceConverter(FakeLiveRates()).to_inr(10, "USD"))    # Output: 845.0

# Rate ka source badla (fixed -> API), PriceConverter ek line nahi badla.
# Protected Variations ke mechanisms: interface, polymorphism, adapter, facade, data-driven design
# (config/dict), service lookup, DI.


# ============================================================
# 10. Poora example: Shopping system me sab GRASP ek saath
# ============================================================

# Order flow: UI -> Controller -> Services -> Domain
#
#   Controller          : CheckoutController            (traffic police)
#   Information Expert  : Item.subtotal(), Cart.total() (jiske paas data)
#   Creator             : Cart.add() banata hai Item    (container banaye)
#   Pure Fabrication    : OrderRepository, TaxCalculator(real-world concept nahi)
#   Polymorphism        : PaymentMethod (UPI/Card)      (type-wise behaviour)
#   Indirection         : PaymentAdapter                (library aur shop ke beech)
#   Protected Variations: ExchangeRateProvider          (badlav ke aage stable interface)
#   Low Coupling        : sab DI se jude, interface se baat
#   High Cohesion       : har class ek kaam (Tax -> tax, Repo -> save)

class CheckoutFlow:
    def __init__(self, controller_cart_cls, tax_calc, repo, payment_method):
        self.cart_cls = controller_cart_cls
        self.tax = tax_calc
        self.repo = repo
        self.payment = payment_method

    def run(self, order_id, lines, category):
        cart = self.cart_cls()                      # Creator
        for name, price, qty in lines:
            cart.add(name, price, qty)              # Cart item banata hai
        subtotal = cart.total()                     # Information Expert
        tax = self.tax.tax(category, subtotal)      # Pure Fabrication
        total = subtotal + tax
        self.repo.save(order_id, cart)              # Pure Fabrication (persistence)
        return self.payment.pay(total)              # Polymorphism

flow = CheckoutFlow(Cart, TaxCalculator(), OrderRepository(), UPI())
print(flow.run(7, [("Phone", 1000, 1)], "phone"))   # Output: UPI 1180.0


# ============================================================
# GRASP vs SOLID (mapping)
# ============================================================

# Information Expert    ~ Encapsulation, Tell Don't Ask
# Creator               ~ Factory pattern ka beej
# Controller            ~ MVC me C, Facade
# Low Coupling          ~ DIP, ISP
# High Cohesion         ~ SRP
# Polymorphism          ~ OCP, LSP
# Pure Fabrication      ~ SRP ka natija (naye class jab zarurat ho)
# Indirection           ~ Adapter, Facade, Mediator, Proxy
# Protected Variations  ~ OCP, "encapsulate what varies"


# ============================================================
# Quick Comparison
# ============================================================

# Information Expert  -> jiske paas data, wahi kaam kare
# Creator             -> jo contain/use kare, wahi banaye
# Controller          -> event handle karke delegate kare, khud kaam nahi
# Low Coupling        -> kam dependency
# High Cohesion       -> focused class
# Polymorphism        -> if-elif ki jagah type-wise class
# Pure Fabrication    -> artificial class jab domain class me daalna bura ho
# Indirection         -> beech me intermediary
# Protected Variations-> badlav ke aage stable interface


# ============================================================
# Quick Revision
# ============================================================

# GRASP = "zimmedari kise do?" ke 9 jawab
# Expert, Creator, Controller    -> kaun karega / banayega / handle karega
# Low Coupling, High Cohesion    -> tulna ke liye evaluating principles
# Polymorphism, Pure Fabrication, Indirection, Protected Variations
#                                -> flexibility aur badlav se bachav ke tareeke


# ============================================================
# Easy Memory Trick
# ============================================================

# Expert     -> "DATA JISKE PAAS, KAAM USKA"
# Creator    -> "JO RAKHE, WO BANAYE"
# Controller -> "TRAFFIC POLICE"
# Low Coupling -> "KAM RISHTA"
# High Cohesion -> "EK HI KAAM"
# Polymorphism -> "TYPE WISE ALAG"
# Pure Fabrication -> "NAKLI CLASS, ASLI FAYDA"
# Indirection -> "BEECH ME AGENT"
# Protected Variations -> "BADLAV KE AAGE DEEWAR"
