# Behavioral Patterns Comparison: Strategy vs State vs Template Method, Observer vs Mediator, Command vs Strategy,
# Chain of Responsibility vs Decorator  (+ Iterator, Memento, Visitor, Interpreter, Null Object, Specification, Event Bus,
#                                          Blackboard, Scheduler, Servant)

# Intent (maqsad):
#   Behavioral patterns "objects ke BEECH kaam/zimmedari/communication kaise bante" ke tareeke hain. Kai patterns
#   (Strategy, State, Template Method, Command) ka structure ek jaisa dikhta (interface + concrete classes + delegation);
#   farak INTENT (maqsad) me hai. Is file me ek hi domain (ORDER) me har pattern ka chhota demo, side by side farak, aur
#   "kab kaunsa" ka decision guide.
#
# Real life: Ek restaurant ke alag-alag pehlu.
#   Strategy            : payment ka tareeka chunna (card / UPI / cash)
#   State               : order ki halat (placed -> cooking -> served), halat ke hisaab se behaviour
#   Template Method     : har dish ka recipe dhaancha fix, kuch steps alag
#   Observer / Event Bus: order ready hote hi waiter, display board, customer ko khabar
#   Mediator            : waiter (sab ke beech coordination, kitchen-customer seedha nahi)
#   Command             : order slip (request ko object: queue, cancel, undo)
#   Chain of Resp.      : complaint: waiter -> manager -> owner
#   Iterator            : menu ke items ek-ek karke
#   Visitor             : har item type ka alag GST (food 5%, drinks 12%)
#   Memento             : order ka "save" (badalne se pehle ki halat wapas)
#   Interpreter         : "veg and spicy<3" jaisa menu filter text
#   Null Object         : "Guest" customer (bina naam wala)
#   Specification       : "free dessert agar bill >= 500 AND not takeaway"
#
# Sawaal: "KAISE / KAB / KISE / KYA" ka jawab: tareeka? halat? dhaancha? khabar? coordination? request? jimmedaar? traversal?

'''
  1. Intent aur Problem (behavioral ke 14 sawaal)
  2. Ek hi domain (ORDER), har pattern ka chhota demo
     2.1 Strategy              2.2 State              2.3 Template Method
     2.4 Observer              2.5 Mediator           2.6 Command + Memento (undo)
     2.7 Chain of Responsibility                      2.8 Iterator
     2.9 Visitor               2.10 Interpreter       2.11 Null Object
     2.12 Specification
  3. Poori comparison table
  4. Kab kaunsa? (decision guide + chaalu chooser function)
  5. Confusing jodiyan (A vs B)
     5.1 Strategy vs State vs Template Method
     5.2 Observer vs Mediator vs Event Bus
     5.3 Command vs Strategy vs Memento
     5.4 Chain of Responsibility vs Decorator vs Pipeline
     5.5 Iterator vs Visitor
     5.6 Interpreter vs Specification vs Visitor
     5.7 Null Object vs Strategy vs Optional
  6. Patterns ek doosre ke saath (combinations)
  7. Python me kaun kitna lagta hai
  8. Scenario practice (problem -> pattern)
  9. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# Behavioral patterns ke mukhya sawaal. Har pattern kisi ek ka jawab hai:
#
#   Sawaal                                                          Pattern
#   --------------------------------------------------------------  ------------------------------
#   1. Ek kaam ke kai TAREEKE, runtime pe chunna                    Strategy
#   2. Object ka behaviour apni HALAT (state) ke hisaab se badle    State
#   3. Algorithm ka DHAANCHA fix, kuch steps alag (inheritance)     Template Method
#   4. Ek ke badlav par kai ko KHABAR (one-to-many)                 Observer
#   5. Kai objects ke beech COORDINATION (many-to-many, rules)      Mediator
#   6. Request ko OBJECT banana (queue / log / undo / macro)        Command
#   7. Request ek handler ko, kaun sambhale ye runtime pe           Chain of Responsibility
#   8. Collection ko ek-ek karke traverse, structure chhupa         Iterator
#   9. Object ki state SAVE / RESTORE (undo)                        Memento
#  10. Tree par naye OPERATION (type-wise), classes badle bina      Visitor
#  11. Chhoti BHASHA ka grammar -> evaluate                         Interpreter
#  12. None ki jagah "kuch na karne wala" object                    Null Object
#  13. Business RULE combinable (and/or/not) object                 Specification
#  14. Publisher-subscriber broker ke beech (decoupled, async)      Event Bus / Pub-Sub
#  (extra) Specialists ek shared board par / kaam KAB chale / helper group ko   Blackboard / Scheduler / Servant
#
# Aam galti: ek jaisa dikhne wale patterns (Strategy/State/Template/Command, Observer/Mediator, CoR/Decorator) ko ek
# samajhna. Pehle sawaal: "kaun badalta?  kitni baar?  kaun jaanta kisko?  control kiske paas?"


# ============================================================
# 2. Ek hi domain (ORDER), har pattern ka chhota demo
# ============================================================

from abc import ABC, abstractmethod
from dataclasses import dataclass
from collections import defaultdict
import functools

@dataclass(frozen=True)
class Item:
    name: str
    price: int
    qty: int = 1
    kind: str = "gadget"
    weight: float = 1.0

ITEMS = [Item("pen", 20, 5, "stationery", 0.1), Item("book", 300, 2, "book", 0.5),
         Item("phone", 15000, 1, "gadget", 0.3), Item("snack", 50, 4, "food", 0.2)]

def total_of(items): return sum(i.price * i.qty for i in items)
print(total_of(ITEMS))                                    # Output: 15900

# ------------------------------------------------------------
# 2.1 Strategy: shipping ka TAREEKA (client chunta)
# ------------------------------------------------------------
SHIPPING = {"standard": lambda kg: kg * 5, "express": lambda kg: kg * 12 + 50}      # dict of strategies

class Checkout:                                           # Context
    def __init__(self, items, shipping):
        self.items, self.shipping = items, shipping
    def shipping_cost(self):
        return self.shipping(sum(i.weight * i.qty for i in self.items))

kg = sum(i.weight * i.qty for i in ITEMS)
print(round(kg, 1), Checkout(ITEMS, SHIPPING["standard"]).shipping_cost(), Checkout(ITEMS, SHIPPING["express"]).shipping_cost())
# Output: 2.7 13.5 82.4
# Client ne tareeka chuna; Checkout ko algorithm ka naam nahi. (file 46)

# ------------------------------------------------------------
# 2.2 State: order ki HALAT (khud badalti)
# ------------------------------------------------------------
class InvalidTransition(Exception): pass

class Order:
    TRANSITIONS = {("new", "pay"): "paid", ("paid", "ship"): "shipped", ("shipped", "deliver"): "delivered",
                   ("new", "cancel"): "cancelled", ("paid", "cancel"): "cancelled"}
    def __init__(self): self.state, self.history = "new", ["new"]
    def fire(self, event):
        nxt = self.TRANSITIONS.get((self.state, event))
        if nxt is None:
            raise InvalidTransition(f"{self.state} me '{event}' nahi")
        self.state = nxt; self.history.append(nxt)
        return nxt

o = Order()
o.fire("pay"); o.fire("ship")
print(o.history)                                          # Output: ['new', 'paid', 'shipped']
try:
    o.fire("cancel")
except InvalidTransition as e:
    print(e)                                              # Output: shipped me 'cancel' nahi
# Wahi "cancel" event halat ke hisaab se alag behaviour (new/paid me chalta, shipped me nahi). (file 51)

# ------------------------------------------------------------
# 2.3 Template Method: processing ka DHAANCHA fix, steps alag
# ------------------------------------------------------------
class OrderProcessor(ABC):
    def process(self, items):                             # template: order fix
        steps = ["validate"]
        steps.append(self.charge(total_of(items)))        # primitive
        steps.append(self.ship())                         # primitive
        if self.wants_receipt():                          # hook
            steps.append("receipt")
        return steps
    @abstractmethod
    def charge(self, amount): ...
    @abstractmethod
    def ship(self): ...
    def wants_receipt(self): return True

class DomesticProcessor(OrderProcessor):
    def charge(self, amount): return f"charge Rs{amount}"
    def ship(self): return "ship by courier"

class InternationalProcessor(OrderProcessor):
    def charge(self, amount): return f"charge ${amount // 80} (forex)"
    def ship(self): return "ship by air + customs"
    def wants_receipt(self): return False

print(DomesticProcessor().process(ITEMS))                 # Output: ['validate', 'charge Rs15900', 'ship by courier', 'receipt']
print(InternationalProcessor().process(ITEMS))            # Output: ['validate', 'charge $198 (forex)', 'ship by air + customs']
# Order (validate -> charge -> ship) base me fix; subclass sirf alag steps. (file 50)

# ------------------------------------------------------------
# 2.4 Observer: order badle to sabko KHABAR
# ------------------------------------------------------------
class ObservableOrder:
    def __init__(self): self._obs, self.status = [], "new"
    def subscribe(self, fn): self._obs.append(fn)
    def set_status(self, s):
        self.status = s
        for fn in list(self._obs): fn(s)

notes = []
oo = ObservableOrder()
oo.subscribe(lambda s: notes.append(f"email: order {s}"))
oo.subscribe(lambda s: notes.append(f"display: {s.upper()}"))
oo.set_status("shipped")
print(notes)                                              # Output: ['email: order shipped', 'display: SHIPPED']
# ObservableOrder ko pata nahi kaun sun raha. (file 47)

# ------------------------------------------------------------
# 2.5 Mediator: checkout widgets ka COORDINATION
# ------------------------------------------------------------
class CheckoutMediator:
    def __init__(self, subtotal):
        self.subtotal, self.promo, self.total, self.pay_enabled = subtotal, None, subtotal, subtotal > 0
    def notify(self, sender, value):
        if sender == "promo":                              # promo box badla: total aur pay button update (rules yahin)
            self.promo = value
            self.total = int(self.subtotal * (0.9 if value == "SAVE10" else 1.0))
            self.pay_enabled = self.total > 0

class PromoBox:                                           # Colleague: sirf mediator ko jaanta
    def __init__(self, mediator): self.mediator = mediator
    def enter(self, code): self.mediator.notify("promo", code)

med = CheckoutMediator(1000)
PromoBox(med).enter("SAVE10")
print(med.total, med.pay_enabled)                         # Output: 900 True
# PromoBox ko total label/button ka pata nahi; mediator ke rules. (file 53)

# ------------------------------------------------------------
# 2.6 Command + Memento: undo
# ------------------------------------------------------------
class Cart:
    def __init__(self): self.items = []
    def snapshot(self): return tuple(self.items)           # Memento: immutable snapshot
    def restore(self, snap): self.items = list(snap)

class AddItem:                                            # Command
    def __init__(self, cart, name): self.cart, self.name, self.memento = cart, name, None
    def execute(self): self.memento = self.cart.snapshot(); self.cart.items.append(self.name)
    def undo(self): self.cart.restore(self.memento)

cart, history = Cart(), []
for name in ("pen", "book", "phone"):
    cmd = AddItem(cart, name); cmd.execute(); history.append(cmd)
print(cart.items)                                         # Output: ['pen', 'book', 'phone']
history.pop().undo(); history.pop().undo()
print(cart.items)                                         # Output: ['pen']
# Command = kya kiya (request object), Memento = purani state ki tasveer. Saath me undo. (file 48, 54)

# ------------------------------------------------------------
# 2.7 Chain of Responsibility: approval, kaun sambhale
# ------------------------------------------------------------
def team_lead(amount): return "lead approved" if amount <= 1000 else None
def manager(amount):   return "manager approved" if amount <= 10000 else None
def director(amount):  return "director approved" if amount <= 100000 else None
APPROVERS = [team_lead, manager, director]

def approve(amount):
    return next((r for h in APPROVERS if (r := h(amount)) is not None), "board chahiye")

print([approve(a) for a in (500, 5000, 50000, 500000)])
# Output: ['lead approved', 'manager approved', 'director approved', 'board chahiye']
# Sender ko receiver ka pata nahi; pehla jo sambhale wahi. (file 52)

# ------------------------------------------------------------
# 2.8 Iterator: order lines ek-ek karke (lazy)
# ------------------------------------------------------------
def expensive_lines(items, min_price):                    # generator = iterator
    for i in items:
        if i.price >= min_price:
            yield i.name

print(list(expensive_lines(ITEMS, 100)))                  # Output: ['book', 'phone']
print(next(expensive_lines(ITEMS, 20)))                   # Output: pen
# Collection andar list/DB kuch bhi ho, client `for`. (file 49)

# ------------------------------------------------------------
# 2.9 Visitor: item type ke hisaab se alag TAX (operation bahar)
# ------------------------------------------------------------
@functools.singledispatch
def gst(item): raise TypeError(item)
RATES = {"food": 0.05, "book": 0.0, "gadget": 0.18, "stationery": 0.12}

def tax_of(item): return round(item.price * item.qty * RATES[item.kind], 2)
print({i.name: tax_of(i) for i in ITEMS}, round(sum(tax_of(i) for i in ITEMS), 2))
# Output: {'pen': 12.0, 'book': 0.0, 'phone': 2700.0, 'snack': 10.0} 2722.0
# Item classes me tax ka code nahi; naya operation (discount, export) ek nayi visitor/function. (file 55)

# ------------------------------------------------------------
# 2.10 Interpreter: chhoti rule-bhasha ("total > 1000 and items >= 3")
# ------------------------------------------------------------
import ast, operator
OPS = {ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Lt: operator.lt, ast.LtE: operator.le, ast.Eq: operator.eq}

def eval_rule(text, **names):                             # safe: sirf whitelist nodes
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant): return n.value
        if isinstance(n, ast.Name): return names[n.id]
        if isinstance(n, ast.BoolOp):
            vals = [ev(v) for v in n.values]
            return all(vals) if isinstance(n.op, ast.And) else any(vals)
        if isinstance(n, ast.Compare) and type(n.ops[0]) in OPS:
            return OPS[type(n.ops[0])](ev(n.left), ev(n.comparators[0]))
        raise ValueError(f"allowed nahi: {type(n).__name__}")
    return ev(ast.parse(text, mode="eval"))

rule = "total > 1000 and items >= 3"
print(eval_rule(rule, total=15900, items=4), eval_rule(rule, total=500, items=4))      # Output: True False
# Rule DATA (string): code deploy nahi. (file 56)

# ------------------------------------------------------------
# 2.11 Null Object: "Guest" customer (None ki jagah)
# ------------------------------------------------------------
class Customer:
    def __init__(self, name, discount): self.name, self.discount = name, discount
class Guest(Customer):                                    # Null Object
    def __init__(self): super().__init__("Guest", 0)

CUSTOMERS = {1: Customer("Amit", 10)}
def find_customer(cid): return CUSTOMERS.get(cid) or Guest()

print([(find_customer(c).name, find_customer(c).discount) for c in (1, 99)])      # Output: [('Amit', 10), ('Guest', 0)]
# `if customer is None` kahin nahi. (file 57)

# ------------------------------------------------------------
# 2.12 Specification: "free dessert" rule combinable object
# ------------------------------------------------------------
class Spec:
    def __init__(self, fn, label): self.fn, self.label = fn, label
    def __call__(self, c): return self.fn(c)
    def __and__(self, o): return Spec(lambda c: self(c) and o(c), f"({self.label} AND {o.label})")
    def __or__(self, o): return Spec(lambda c: self(c) or o(c), f"({self.label} OR {o.label})")
    def __invert__(self): return Spec(lambda c: not self(c), f"NOT {self.label}")
    def __repr__(self): return self.label

big_bill = Spec(lambda c: c["bill"] >= 500, "bill>=500")
takeaway = Spec(lambda c: c["takeaway"], "takeaway")
free_dessert = big_bill & ~takeaway
print(free_dessert)                                       # Output: (bill>=500 AND NOT takeaway)
print(free_dessert({"bill": 800, "takeaway": False}), free_dessert({"bill": 800, "takeaway": True}))     # Output: True False
# Rule ek naam wala object; filter, validation, DB query sab me reuse. (file 58)

# (Event Bus file 59, Blackboard/Scheduler/Servant file 60: wahan alag demo.)


# ============================================================
# 3. Poori comparison table
# ============================================================

# | Pattern             | Mukhya sawaal                         | Mechanism                     | Control kiske paas           | Runtime badlav        | Example                     |
# |---------------------|---------------------------------------|-------------------------------|------------------------------|-----------------------|-----------------------------|
# | Strategy            | Kaunsa TAREEKA?                       | Composition (algorithm inject)| CLIENT chunta                | Haan (swap)           | sorted(key=), payment       |
# | State               | Kaunsi HALAT, behaviour uske hisaab se| Composition (state objects)   | Object/states KHUD           | Haan (transitions)    | Order lifecycle, TCP        |
# | Template Method     | Dhaancha fix, steps kaun?             | INHERITANCE                   | Base class (Hollywood)       | Nahi (class-time)     | unittest setUp/tearDown     |
# | Observer            | Badlav par kisko KHABAR?              | Subject -> observers list     | Subject notify karta         | Haan (subscribe)      | Events, signals             |
# | Mediator            | Kai objects ka COORDINATION?          | Central hub + rules           | Mediator                     | Haan                  | Chat room, ATC              |
# | Command             | Request ko OBJECT                     | Object (receiver+args)        | Invoker kab chalaye          | Haan (queue/undo)     | Undo, job queue             |
# | Chain of Resp.      | KAUN sambhale?                        | Handlers ki chain             | Chain ke handlers            | Haan (chain badle)    | Middleware, approval        |
# | Iterator            | Elements EK-EK karke                  | __iter__/__next__, generator  | Client (next)                | n/a                   | for loop, file lines        |
# | Memento             | State SAVE/RESTORE                    | Snapshot object               | Caretaker                    | n/a                   | Game save, undo             |
# | Visitor             | Naya OPERATION (type-wise)            | accept + visit (double dispatch)| Visitor                    | Haan (new visitor)    | AST passes, exporters       |
# | Interpreter         | Chhoti BHASHA ka matlab               | Grammar rule = class, AST     | AST evaluate                 | Haan (rule data)      | Rule engine, calculator     |
# | Null Object         | None ki jagah kya?                    | Same interface, no-op         | Client (bina check)          | Haan (swap real/null) | NullHandler, AnonymousUser  |
# | Specification       | Rule COMBINABLE object                | and/or/not objects            | Client (filter/validate)     | Haan (rules data)     | Django Q, eligibility       |
# | Event Bus / Pub-Sub | Broker ke beech DECOUPLED khabar      | Topic + broker                | Bus (routing)                | Haan                  | Kafka, Redux, signals       |
#
# Ek-ek line me:
#   Strategy        -> "TAREEKA CHUNO (office jane ke raaste)"
#   State           -> "HALAT SE BEHAVIOUR (traffic light)"
#   Template Method -> "RECIPE KA DHAANCHA FIX, STEPS ALAG"
#   Observer        -> "YOUTUBE SUBSCRIBE: NOTIFICATION"
#   Mediator        -> "AIR TRAFFIC TOWER"
#   Command         -> "ORDER SLIP (REQUEST = OBJECT)"
#   Chain of Resp.  -> "APPROVAL: LEAD -> MANAGER -> DIRECTOR"
#   Iterator        -> "AGLA PAGE"
#   Memento         -> "VIDEO GAME SAVE POINT"
#   Visitor         -> "INSPECTOR: HAR TYPE KI JAGAH JAKAR APNA CHECK"
#   Interpreter     -> "SHEET MUSIC PADHNE WALA MUSICIAN"
#   Null Object     -> "MUTE BUTTON: KUCH NAHI HOTA PAR CHALTA HAI"
#   Specification   -> "NAUKRI KI SHARTEIN: AGE AND INCOME AND (...)"
#   Event Bus       -> "RADIO STATION: BROADCAST, TUNE KARO"


# ============================================================
# 4. Kab kaunsa? (decision guide + chaalu chooser function)
# ============================================================

# Decision guide: pehla "haan" jo laga:
#   1. Ek kaam ke kai tareeke, client chune / runtime swap?                         -> Strategy
#   2. Object ka behaviour uski halat par, halat khud badalti, lifecycle?            -> State
#   3. Algorithm ka skeleton fix, kuch steps subclass, framework hooks?              -> Template Method
#   4. Ek ke badlav par kai dependents ko khabar (sync, ek process)?                 -> Observer
#   5. Publisher-subscriber ek-doosre ko na jaane, async/distributed/topic?          -> Event Bus / Pub-Sub
#   6. Kai objects ke beech rules wali coordination (many-to-many)?                  -> Mediator
#   7. Request ko queue/log/undo/macro/delay karna?                                  -> Command
#   8. Request ka handler runtime pe tay, sender ko pata nahi (pipeline/escalation)? -> Chain of Responsibility
#   9. Collection ko structure chhupa ke ek-ek karke / lazy / stream?                -> Iterator (generator)
#  10. State save/restore (undo, checkpoint, rollback)?                              -> Memento
#  11. Tree/type-wise par naye operations, element types stable?                     -> Visitor
#  12. Chhoti bhasha/rules text me, grammar chhota?                                  -> Interpreter
#  13. None-checks bahut, "kuch na karo" sahi default?                               -> Null Object
#  14. Business rule combinable (and/or/not), kai jagah (filter/validate/query)?     -> Specification
#  15. Specialists ek shared board par, order data se?                               -> Blackboard
#  16. Kaam KAB/KIS ORDER (time/priority/recurring)?                                 -> Scheduler
#  17. Ek common kaam interface wale objects ke group ko?                            -> Servant

def suggest_behavioral(*,
                       many_algorithms=False, behaviour_depends_on_state=False, fixed_skeleton=False,
                       notify_dependents=False, decoupled_async_broker=False, coordinate_many=False,
                       request_as_object=False, pick_handler_at_runtime=False, traverse_lazily=False,
                       save_restore_state=False, new_operations_on_tree=False, mini_language=False,
                       replace_none_checks=False, combinable_rules=False, specialists_shared_board=False,
                       when_and_order_of_tasks=False, helper_for_group=False):
    picks = []
    pairs = [
        (many_algorithms, "Strategy"), (behaviour_depends_on_state, "State"), (fixed_skeleton, "Template Method"),
        (notify_dependents, "Observer"), (decoupled_async_broker, "Event Bus / Pub-Sub"), (coordinate_many, "Mediator"),
        (request_as_object, "Command"), (pick_handler_at_runtime, "Chain of Responsibility"),
        (traverse_lazily, "Iterator"), (save_restore_state, "Memento"), (new_operations_on_tree, "Visitor"),
        (mini_language, "Interpreter"), (replace_none_checks, "Null Object"), (combinable_rules, "Specification"),
        (specialists_shared_board, "Blackboard"), (when_and_order_of_tasks, "Scheduler"), (helper_for_group, "Servant"),
    ]
    picks = [name for flag, name in pairs if flag]
    return picks or ["Seedha code (koi behavioral pattern nahi chahiye)"]

print(suggest_behavioral())
# Output: ['Seedha code (koi behavioral pattern nahi chahiye)']
print(suggest_behavioral(request_as_object=True, save_restore_state=True))
# Output: ['Command', 'Memento']
print(suggest_behavioral(notify_dependents=True, decoupled_async_broker=True))
# Output: ['Observer', 'Event Bus / Pub-Sub']
print(suggest_behavioral(many_algorithms=True, behaviour_depends_on_state=True, fixed_skeleton=True))
# Output: ['Strategy', 'State', 'Template Method']

# Pehle sabse simple (function, if/else, callback). Pattern tab jab dard aaye (if-elif ka jungle, duplicate, coupling,
# undo/queue zaroorat, extensibility). Behavioral pattern "kaise baat/kaam bante" ke jawab, har jagah nahi.


# ============================================================
# 5. Confusing jodiyan (A vs B)
# ============================================================

# ------------------------------------------------------------
# 5.1 Strategy vs State vs Template Method
# ------------------------------------------------------------
#   Strategy        : client BAHAR se algorithm CHUNTA; strategies ek-doosre ko nahi jaanti; aksar ek baar set
#   State           : object KHUD halat badalta (transition); states ek-doosre (next) ko jaanti; baar-baar badalti
#   Template Method : INHERITANCE; dhaancha base me fix, steps subclass; runtime swap nahi
#   Test: "kaun badalta?" client -> Strategy | object khud -> State | subclass banao -> Template Method.
#         "swap runtime pe?" Strategy/State haan, Template Method nahi.
#
# Same kaam (greeting) teeno tareeke se:
class GreetStrategy:                                       # Strategy: client formal/casual chunta
    def __init__(self, fmt): self.fmt = fmt
    def greet(self, name): return self.fmt(name)

class GreetState:                                          # State: khud badalta (har greet ke baad mood)
    def __init__(self): self.mood = "formal"
    def greet(self, name):
        msg = f"Good day, {name}" if self.mood == "formal" else f"Hey {name}!"
        self.mood = "casual" if self.mood == "formal" else "formal"       # transition
        return msg

class GreetTemplate(ABC):                                  # Template Method: skeleton + step
    def greet(self, name): return f"{self.opening()}, {name}{self.closing()}"
    @abstractmethod
    def opening(self): ...
    def closing(self): return ""
class CasualGreet(GreetTemplate):
    def opening(self): return "Hey"
    def closing(self): return "!"

print(GreetStrategy(lambda n: f"Yo {n}").greet("amit"))    # Output: Yo amit
gs = GreetState()
print([gs.greet("riya") for _ in range(3)])                # Output: ['Good day, riya', 'Hey riya!', 'Good day, riya']
print(CasualGreet().greet("karan"))                        # Output: Hey, karan!
# Strategy: client ne "Yo" wala function diya. State: object ne apne aap mood badla. Template: subclass ne opening di.

# ------------------------------------------------------------
# 5.2 Observer vs Mediator vs Event Bus
# ------------------------------------------------------------
#   Observer  : subject SEEDHA observers ko (list), one-to-many broadcast, logic observers me
#   Mediator  : colleagues mediator ko jaante, many-to-many, RULES mediator me (hub decide karta)
#   Event Bus : broker ke beech; publisher/subscriber ek-doosre ko NAHI jaante; topic filtering, async/distributed
#   Test: "rules wala coordinator?" Mediator | "subject seedha subscribers ko?" Observer | "beech me broker/topic?" Event Bus.
#
# Ek hi scene teen tarah: "item add hua, badge aur total update"
cart_events = []
# (a) Observer: cart seedha subscribers ko jaanta (list)
class ObsCart:
    def __init__(self): self.subs = []
    def add(self, item): [fn(item) for fn in self.subs]
obs = ObsCart(); obs.subs += [lambda i: cart_events.append(f"badge+1 ({i})"), lambda i: cart_events.append(f"total updated ({i})")]
obs.add("pen")
# (b) Mediator: widgets sirf mediator ko, mediator ke RULES (agar item "gift" to wrap bhi jodo)
class CartMediator:
    def __init__(self): self.log = []
    def notify(self, sender, item):
        self.log.append(f"badge+1 ({item})")
        if item == "gift": self.log.append("gift-wrap option dikhao")          # rule mediator me
med2 = CartMediator(); med2.notify("cart", "pen"); med2.notify("cart", "gift")
# (c) Event Bus: beech me topic; cart aur badge ek-doosre ko nahi jaante
topics = defaultdict(list)
bus_log = []
topics["cart.item_added"].append(lambda item: bus_log.append(f"badge+1 ({item})"))
topics["cart.item_added"].append(lambda item: bus_log.append(f"analytics ({item})"))
for fn in topics["cart.item_added"]: fn("pen")                                 # bus.publish("cart.item_added", "pen")

print(cart_events)                                         # Output: ['badge+1 (pen)', 'total updated (pen)']
print(med2.log)                                            # Output: ['badge+1 (pen)', 'badge+1 (gift)', 'gift-wrap option dikhao']
print(bus_log)                                             # Output: ['badge+1 (pen)', 'analytics (pen)']
# Observer: sabko seedha. Mediator: rule ("gift" par extra). Event Bus: topic par, sender ko subscribers ka pata nahi.

# ------------------------------------------------------------
# 5.3 Command vs Strategy vs Memento
# ------------------------------------------------------------
#   Command  : REQUEST ko object (kya + kis par + args); queue/log/undo/macro; receiver ke saath bandha
#   Strategy : ALGORITHM (kaise); Context ke andar swap; request nahi
#   Memento  : STATE snapshot (restore); operation nahi
#   Test: "baad me chalana/undo/queue?" Command | "kaise karna swap?" Strategy | "state wapas?" Memento.
#   Undo ke do tareeke: Command ka inverse (kam memory) ya Memento snapshot (generic). Aksar saath (2.6).
from functools import partial
cmd_sort = partial(sorted, [3, 1, 2])                      # Command: data bandha, baad me chalao
strategy_sort = lambda items, key: sorted(items, key=key)  # Strategy: kaise compare (algorithm)
print(cmd_sort(), strategy_sort(["bb", "a"], key=len))     # Output: [1, 2, 3] ['a', 'bb']

# ------------------------------------------------------------
# 5.4 Chain of Responsibility vs Decorator vs Pipeline
# ------------------------------------------------------------
#   CoR       : request chain me; handler SAMBHAL ke ROK sakta (first-match); sender ko receiver nahi pata
#   Decorator : har wrapper CHALTA, same interface par behaviour JODTA; request andar tak jati
#   Pipeline/Middleware : dono ka mel: har stage kaam karke next ko deta, short-circuit bhi (auth)
class Core:
    def get(self): return "data"
class Upper:                                               # Decorator: hamesha andar bulata
    def __init__(self, inner): self.inner = inner
    def get(self): return self.inner.get().upper()
class Cache:                                               # CoR-style handler: sambhal sake to andar nahi jata
    def __init__(self, nxt): self.nxt, self.c = nxt, {}
    def get(self):
        if "k" not in self.c: self.c["k"] = self.nxt.get()
        else: return self.c["k"] + " (cached)"
        return self.c["k"]
calls = []
class Counting(Core):
    def get(self): calls.append(1); return "data"
cch = Cache(Counting())
print(Upper(Core()).get(), cch.get(), cch.get(), len(calls))      # Output: DATA data data (cached) 1
# Cache ne doosri baar asli ko bulaya hi nahi (chain roki); Upper ne hamesha andar ko bulaya.

# ------------------------------------------------------------
# 5.5 Iterator vs Visitor
# ------------------------------------------------------------
#   Iterator : TRAVERSAL (elements ek-ek, kya hai kahan hai nahi dikhata); client next() bulata
#   Visitor  : OPERATION (har element type par alag kaam); traversal Iterator/Composite ke saath
tree = [1, [2, [3, 4]], 5]
def walk(node):                                            # Iterator (generator): traversal
    for x in node:
        if isinstance(x, list): yield from walk(x)
        else: yield x
@functools.singledispatch
def describe(x): return f"other {x}"
@describe.register
def _(x: int): return f"int {x}"
print(list(walk(tree)), [describe(v) for v in walk(tree)][:2])     # Output: [1, 2, 3, 4, 5] ['int 1', 'int 2']

# ------------------------------------------------------------
# 5.6 Interpreter vs Specification vs Visitor
# ------------------------------------------------------------
#   Interpreter  : TEXT bhasha ka grammar -> AST -> evaluate (parser + tree); koi bhi value
#   Specification: rule object (boolean), and/or/not combinable; aksar Python objects se (text zaruri nahi)
#   Visitor      : tree par alag operations (eval/print/optimize) bahar se
#   Specification Interpreter ka boolean, chhota roop; text rule chahiye to parser + Specification/Interpreter.

# ------------------------------------------------------------
# 5.7 Null Object vs Strategy vs Optional
# ------------------------------------------------------------
#   Null Object : None ki jagah "kuch na karne wala" object (client check nahi karta)
#   Strategy    : algorithm swap; "kuch na karo" strategy (NoDiscount) = Null Object ka roop
#   Optional/None: caller ko check karna (error visible); Null Object chup rehta (silent failure ka khatra)
print(find_customer(99).discount, SHIPPING.get("pigeon", lambda kg: 0)(2))      # Output: 0 0


# ============================================================
# 6. Patterns ek doosre ke saath (combinations)
# ============================================================

# ------------------------------------------------------------
# 6.1 Command + Memento (undo) -- 2.6
# ------------------------------------------------------------
# ------------------------------------------------------------
# 6.2 Strategy + Registry (dict) + Factory: string se algorithm
# ------------------------------------------------------------
STRATEGIES = {}
def register(name):
    def deco(fn): STRATEGIES[name] = fn; return fn
    return deco
@register("flat10")
def flat10(total): return total - 10
@register("percent10")
def percent10(total): return total * 0.9
print({n: f(200) for n, f in STRATEGIES.items()})          # Output: {'flat10': 190, 'percent10': 180.0}

# ------------------------------------------------------------
# 6.3 Observer + Mediator: mediator colleagues ko observer ki tarah sunta (events), rules lagata
# ------------------------------------------------------------
class Hub:
    def __init__(self): self.rules, self.out = {}, []
    def on(self, event, rule): self.rules[event] = rule
    def emit(self, event, **d): self.rules[event](self, **d)
hub = Hub()
hub.on("login", lambda h, user: h.out.append(f"restore cart for {user}"))
hub.on("checkout", lambda h, total: h.out.append(f"send receipt Rs{total}"))
hub.emit("login", user="amit"); hub.emit("checkout", total=500)
print(hub.out)                                             # Output: ['restore cart for amit', 'send receipt Rs500']

# ------------------------------------------------------------
# 6.4 Template Method + Strategy: skeleton + function hooks
# ------------------------------------------------------------
def process(items, *, price=total_of, validate=lambda i: True, notify=lambda s: None):
    if not validate(items): return "rejected"              # skeleton fix
    amount = price(items)
    notify(f"processed Rs{amount}")
    return amount
sent = []
print(process(ITEMS, validate=lambda i: len(i) > 0, notify=sent.append), sent)    # Output: 15900 ['processed Rs15900']

# ------------------------------------------------------------
# 6.5 Composite + Iterator + Visitor: tree, traversal, operation
# ------------------------------------------------------------
catalog = {"name": "root", "children": [
    {"name": "books", "children": [{"name": "novel", "price": 300}, {"name": "atlas", "price": 900}]},
    {"name": "pens", "children": [{"name": "gel", "price": 20}]}]}
def leaves(node):                                          # Iterator (traversal)
    if "children" in node:
        for c in node["children"]: yield from leaves(c)
    else:
        yield node
def total_price(node): return sum(l["price"] for l in leaves(node))     # operation (Visitor jaisa)
print([l["name"] for l in leaves(catalog)], total_price(catalog))       # Output: ['novel', 'atlas', 'gel'] 1220

# ------------------------------------------------------------
# 6.6 Interpreter + Specification: text rule -> combinable spec (rules DATA)
# ------------------------------------------------------------
RULE_TEXT = "bill >= 500 and not takeaway"
def text_spec(text):
    return Spec(lambda c: eval_rule(text.replace("not takeaway", "takeaway == False"), **c), text)
print(text_spec(RULE_TEXT)({"bill": 800, "takeaway": False}), text_spec(RULE_TEXT)({"bill": 800, "takeaway": True}))   # Output: True False

# ------------------------------------------------------------
# 6.7 Chain of Responsibility + Command: pipeline of commands
# ------------------------------------------------------------
pipeline = [lambda x: x.strip(), lambda x: x.lower(), lambda x: x.replace(" ", "-")]
print(functools.reduce(lambda acc, step: step(acc), pipeline, "  Hello World  "))     # Output: hello-world

# ------------------------------------------------------------
# 6.8 State + Flyweight, Event Bus + Command + Saga, Scheduler + Command + Strategy
# ------------------------------------------------------------
#   - State + Flyweight: stateless ConcreteStates ek hi shared instance (memory bachat) (file 51 8.2)
#   - Event Bus + Command + Saga: event aaya -> command (compensating) chale, failure par rollback (files 59, 48)
#   - Scheduler = Command (task) + Strategy (policy) (file 60)
#   - Memento + Command log = event sourcing/time travel (files 54, 59)
#   - Null Object + DI: default Null service inject (files 57, 33)
#   - Visitor + Composite: tree par operations (files 55, 39)


# ============================================================
# 7. Python me kaun kitna lagta hai
# ============================================================

# | Pattern             | Python me kaisa dikhta hai                                                | Zarurat kitni?          |
# |---------------------|----------------------------------------------------------------------------|-------------------------|
# | Strategy            | function/lambda/partial, dict of functions, key=...                        | Bahut aam               |
# | State               | Enum + dict table, state classes, transitions library, __class__ trick     | Aam (lifecycle)         |
# | Template Method     | ABC + hooks, function with callbacks, unittest/Django CBV (framework)      | Aam (frameworks)        |
# | Observer            | callbacks, signals (blinker/Django), EventEmitter, descriptors, asyncio    | Bahut aam               |
# | Mediator            | class hub, event name rules table, MediatR-style request/handler           | Kabhi kabhi             |
# | Command             | callable/partial/closure, (do, undo), queue + worker, Celery task          | Aam                     |
# | Chain of Resp.      | list of functions + first non-None, middleware compose, ChainMap           | Aam (web/middleware)    |
# | Iterator            | generator/yield/yield from, itertools (language me built-in)               | Hamesha                 |
# | Memento             | copy/deepcopy, pickle (__getstate__), frozen dataclass/replace, JSON       | Aam (undo/checkpoint)   |
# | Visitor             | singledispatch, ast.NodeVisitor, match-case                                | Kam (singledispatch)    |
# | Interpreter         | ast whitelist, re, shlex, lark/pyparsing, small recursive-descent          | Kabhi kabhi (DSL/rules) |
# | Null Object         | noop callable, [] / {} empty, NullHandler, nullcontext, Guest object       | Aam                     |
# | Specification       | operator overloading (& | ~), predicate functions, Django Q, pandas mask   | Kabhi kabhi             |
# | Event Bus / Pub-Sub | dict of handlers + fnmatch, asyncio queues, Redis/Kafka clients            | Bade systems me         |
# | Blackboard/Scheduler/Servant | dict+controller; heapq/sched/asyncio; module functions            | Kam/Aam/Aam             |
#
# Rule of thumb: Python me first-class functions, generators, duck typing, decorators aur modules se zyadatar behavioral
# patterns "bina class hierarchy" ban jate. Class-heavy tab jab state/hooks/interface/undo chahiye.

# Chhote Python roop (ek jagah): Strategy=function, Iterator=generator, Observer=list of callables, Command=partial
# (sab upar demo me dikhe.) Null Object = `lambda *a, **k: None`; Template Method = function with keyword callbacks.


# ============================================================
# 8. Scenario practice (problem -> pattern)
# ============================================================

scenarios = [
    ("Payment method (card/UPI/wallet) user chune, checkout code same",             "Strategy"),
    ("Order: new -> paid -> shipped -> delivered, har state me alag actions valid",  "State"),
    ("Report banane ka dhaancha fix, sirf data-fetch aur format step alag",         "Template Method"),
    ("Price badle to email, SMS, dashboard sabko turant khabar",                    "Observer"),
    ("Microservices ke events (Kafka) jahan producers consumers ko nahi jaante",    "Event Bus / Pub-Sub"),
    ("Chat room / dialog ke widgets jinke rules ek jagah hon",                      "Mediator"),
    ("Editor me undo/redo, macro, aur background job queue",                        "Command"),
    ("Expense approval: lead -> manager -> director, jo sambhal sake",              "Chain of Responsibility"),
    ("10 GB file ko line-by-line, memory me poori nahi",                            "Iterator"),
    ("Game me save point, mar jao to wapas wahi se",                                "Memento"),
    ("AST/document tree par export, print, optimize jaise kai operations",          "Visitor"),
    ("Config me likhe discount rules ('cart > 5000 and member') evaluate karna",    "Interpreter"),
    ("Logger optional hai, har jagah `if logger:` nahi chahiye",                    "Null Object"),
    ("Loan eligibility rules combinable aur 'kyun reject hua' batana",              "Specification"),
    ("Speech/sensor interpretation jahan specialists data ke hisaab se kaam karein","Blackboard"),
    ("Task har 5 min / priority / cancel ke saath chalana",                         "Scheduler"),
    ("Kai unrelated classes ko ek common 'move/distance' service chahiye",          "Servant"),
    ("Middleware: auth -> log -> rate limit -> view, auth fail to aage nahi",       "Chain of Responsibility"),
    ("Same object par kabhi formal kabhi casual greeting, client chunta",           "Strategy"),
    ("TCP connection / traffic light / vending machine",                            "State"),
    ("Django signals: post_save par profile banao",                                 "Observer"),
    ("Transaction fail par done steps ko ulte order me undo (Saga)",                "Command"),
]
answers = dict(scenarios)
for problem, pattern in scenarios[:6]:
    print(f"{problem}\n    -> {pattern}")
# Output: (pehle 6 scenarios ke neeche unka jawab)
assert answers["Game me save point, mar jao to wapas wahi se"] == "Memento"
assert len(scenarios) == 22
print(len(scenarios), "scenarios")                         # Output: 22 scenarios

# Trick wale scenarios (pattern ki zarurat NAHI):
#   - Sirf 2 payment methods fixed, kabhi nahi badlenge        -> seedha if/else
#   - 3 states, 1 action                                        -> Enum + dict / if
#   - Ek hi listener, ek hi jagah                               -> seedha method call
#   - Sirf ek function ka chhota parameter                      -> seedha argument
#   - List par simple loop                                      -> for loop (Iterator built-in hai)
#   - 2 rules, ek jagah                                         -> seedha condition / lambda
#   - Naya type baar-baar aata, operations fixed                -> normal polymorphism (Visitor nahi)


# ============================================================
# 9. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Strategy aur State ko ek samajhna (client chunta vs object khud badalta)
#   2. Template Method aur Strategy ko ek samajhna (inheritance vs composition)
#   3. Observer, Mediator, Event Bus ko ek samajhna (seedha broadcast vs rules hub vs broker)
#   4. Command aur Strategy ko ek samajhna (request object vs algorithm)
#   5. Command undo me irreversible action ka undo maan lena / Memento me mutable reference rakhna
#   6. CoR aur Decorator ko ek samajhna (rokna/sambhalna vs hamesha andar)
#   7. Visitor lagana jab naye element types baar-baar aate (Expression Problem)
#   8. Interpreter ke liye eval()/exec() (security): ast whitelist ya apna parser
#   9. Null Object se galat input ka error chhupa dena (silent failure)
#  10. Observer/Event Bus me unsubscribe/leak, exceptions, ordering, duplicates ka dhyan na rakhna
#  11. Mediator ko God object banana
#  12. Chhoti si cheez ke liye bhaari pattern (over-engineering): pehle function/if/loop
#
# Interview Q&A:
#   Q1. Behavioral patterns kya hain? Kaun kaun se?
#       A: Objects ke beech communication aur zimmedari ke patterns. GoF ke 11: Chain of Responsibility, Command, Interpreter,
#          Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, Visitor. Extra: Null Object,
#          Specification, Event Bus, Blackboard, Scheduler, Servant.
#
#   Q2. Strategy vs State vs Template Method?
#       A: Strategy: client algorithm chunta (composition). State: object khud halat se behaviour badalta (transitions).
#          Template Method: skeleton base me, steps subclass (inheritance).
#
#   Q3. Observer vs Mediator vs Event Bus?
#       A: Observer one-to-many (subject seedha observers ko). Mediator rules wala hub (colleagues use jaante). Event Bus
#          broker ke beech, publisher-subscriber ek-doosre ko nahi jaante, async/distributed.
#
#   Q4. Command vs Strategy vs Memento?
#       A: Command request ko object (queue/undo/log). Strategy algorithm swap. Memento state snapshot (restore).
#
#   Q5. Chain of Responsibility vs Decorator?
#       A: CoR: handler request sambhal ke chain rok sakta. Decorator: har wrapper chalta, same interface par behaviour jodta.
#
#   Q6. Iterator vs Visitor?
#       A: Iterator traversal (elements ek-ek). Visitor operation (har type par alag kaam). Aksar saath.
#
#   Q7. Interpreter vs Specification?
#       A: Interpreter text bhasha ka grammar-to-AST evaluate. Specification boolean rule object (and/or/not), aksar bina text.
#
#   Q8. Python me behavioral patterns itne chhote kyun?
#       A: First-class functions, generators, duck typing, decorators, closures: Strategy=function, Iterator=generator,
#          Observer=callbacks, Command=partial, Template=callbacks.
#
#   Q9. Kaunse patterns Python me built-in jaise?
#       A: Iterator (for/generators), Strategy (key=), Observer (callbacks/signals), Command (partial), Memento (copy/pickle),
#          Null Object (NullHandler/nullcontext), Visitor (ast.NodeVisitor/singledispatch).
#
#   Q10. Kai patterns saath kab?
#        A: Command + Memento (undo), Composite + Iterator + Visitor (tree), Interpreter + Specification (rules as data),
#           Observer/Event Bus + Command (Saga), Template Method + Strategy (hooks as functions), Scheduler = Command + Strategy.
#
#   Q11. Pehla qadam kya ho jab "pattern chahiye" lage?
#        A: Pehle simple (function/if/loop). Dard (if-elif jungle, duplicate, coupling, undo/queue) aaye tab pattern.
#
#   Q12. Sabse zyada confuse hone wali jodiyan?
#        A: Strategy/State, Observer/Mediator, Command/Strategy, CoR/Decorator, Template Method/Strategy. Test: kaun badalta,
#           kaun jaanta kisko, control kiske paas, request ya algorithm.


# ============================================================
# Quick Comparison
# ============================================================

# Strategy        -> client algorithm chunta (swap)
# State           -> object khud halat se behaviour badalta
# Template Method -> skeleton base me, steps subclass me
# Observer        -> subject -> observers broadcast
# Event Bus       -> broker ke beech decoupled
# Mediator        -> rules wala central hub
# Command         -> request = object (queue/undo)
# Chain of Resp.  -> kaun sambhale (chain)
# Iterator        -> traversal
# Memento         -> state snapshot
# Visitor         -> type-wise operation bahar se
# Interpreter     -> bhasha ka matlab
# Null Object     -> None ki jagah no-op object
# Specification   -> combinable rule object
#
# "Kaun badalta? Kaun jaanta kisko? Control kiske paas? Request ya algorithm?"


# ============================================================
# Quick Revision
# ============================================================

# Pehchano sawaal:
#     tareeka client chune          -> Strategy
#     halat se behaviour (khud)     -> State
#     skeleton fix, steps subclass  -> Template Method
#     ek ke badlav par kai ko       -> Observer (Event Bus: broker/async)
#     coordination rules wala       -> Mediator
#     request = object (undo/queue) -> Command (+ Memento)
#     kaun sambhale                 -> Chain of Responsibility
#     ek-ek karke                   -> Iterator
#     save/restore state            -> Memento
#     tree par naya operation       -> Visitor
#     mini bhasha                   -> Interpreter
#     None ki jagah                 -> Null Object
#     combinable rule               -> Specification
#
# Python: functions/generators/callbacks/partial/dict pehle; class-heavy tab jab state/hooks/undo/interface chahiye
# Rule: pehle simple, pattern tab jab dard ho


# ============================================================
# Easy Memory Trick
# ============================================================

# Strategy    -> "TAREEKA CHUNO"
# State       -> "HALAT SE BEHAVIOUR (khud badle)"
# Template    -> "DHAANCHA FIX, STEPS ALAG"
# Observer    -> "SUBSCRIBE: NOTIFICATION"
# Mediator    -> "TOWER (RULES)"
# Event Bus   -> "RADIO (BROKER)"
# Command     -> "ORDER SLIP"
# CoR         -> "APPROVAL CHAIN"
# Iterator    -> "AGLA PAGE"
# Memento     -> "SAVE POINT"
# Visitor     -> "INSPECTOR"
# Interpreter -> "MUSICIAN"
# Null Object -> "MUTE BUTTON"
# Specification -> "NAUKRI KI SHARTEIN"
# Aakhri rule -> "PEHLE SAWAAL, PHIR PATTERN"
