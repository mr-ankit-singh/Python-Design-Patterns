# Behavioral Pattern: Mediator

# Intent (maqsad):
#   Define an object that ENCAPSULATES how a set of objects INTERACT. Mediator promotes LOOSE COUPLING by keeping
#   objects from referring to each other EXPLICITLY, and lets you vary their interaction INDEPENDENTLY.
#   Matlab: Kai objects ek-doosre se seedha baat karte hain to har object ko baaki sab ka pata rakhna padta
#   (jaal: many-to-many). Beech me ek "mediator" rakh do: sab sirf mediator se baat karein, mediator decide kare
#   kisko kya batana hai. Objects ko ek-doosre ka pata nahi, bas mediator ka.
#
# Real life: Air traffic control tower. Pilots (planes) aapas me baat karke runway tay nahi karte (dhamaka!).
# Sab tower se baat karte hain, tower sabko coordinate karta hai. Ya: chat group (sab group se baat karte, ek-doosre
# ko seedha nahi), wedding planner, class monitor, restaurant ka waiter.
#
# Mediator = many-to-many interaction ka central coordinator (colleagues mediator ko jaante). Observer = one-to-many
# broadcast (subject observers ko nahi jaanta). Facade = ek-taraf simplification (subsystem facade ko nahi jaanta).

'''
  1. Intent aur Problem (objects ke beech jaal)
  2. Structure (Mediator, ConcreteMediator, Colleague)
  3. Colleague objects + Mediator
     3.1 Chat room
     3.2 UI dialog controller (widgets ek-doosre ko nahi jaante)
     3.3 Air traffic control
  4. Mediator vs Observer (poora farak)
  5. Event-based mediator, request/handler mediator (MediatR jaisa)
  6. Pythonic tareeke (callbacks, event names, asyncio)
  7. Real-world examples
  8. Pitfalls (God mediator, circular updates, testing)
  9. UML diagram
  10. Fayde-Nuksan, kab use karein / kab nahi
  11. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: har object doosre sab ka reference rakhta hai ---
class UserBad:
    def __init__(self, name):
        self.name, self.others, self.inbox = name, [], []
    def connect(self, other):
        self.others.append(other)
    def send(self, msg):
        for o in self.others:                        # har user har doosre ko jaanta
            o.inbox.append(f"{self.name}: {msg}")

users = [UserBad(n) for n in ("amit", "riya", "karan", "sana")]
for u in users:
    for v in users:
        if u is not v:
            u.connect(v)                             # 4 users = 12 links (n x (n-1))
print(sum(len(u.others) for u in users))             # Output: 12
users[0].send("hi")
print(users[1].inbox)                                # Output: ['amit: hi']
# 10 users = 90 links, 100 users = 9900. Naya user aaya to SAARE purane users me connect karna padega.

# NUKSAN:
# 1. Many-to-many links: n objects = n x (n-1) references (jaal), maintain karna mushkil
# 2. Tight coupling: har object baaki sab ka concrete type/interface jaanta
# 3. Naya object = sab purane objects badlo
# 4. Interaction ke rules (mute, private message, kaun kisko) har object me bikhre
# 5. Objects reuse nahi hote (kisi aur context me le jao to saare dependencies saath)
#
# Chahiye: beech me ek coordinator. Har object sirf coordinator se baat kare (n links), rules ek jagah.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Mediator            : interface (notify/send) jisse colleagues baat karte
#   ConcreteMediator    : colleagues ko jaanta; unke beech coordination ke rules rakhta
#   Colleague           : har object jo mediator se baat karta; sirf mediator ka reference rakhta
#
# Flow:  colleagueA.changed() -> mediator.notify(colleagueA, event) -> mediator decide kare -> colleagueB.react()
#
# Kuncha: colleagues ek-doosre ko NAHI jaante. Saara interaction logic mediator me (centralized).
# n objects = n links (har ek mediator se), n x (n-1) nahi.


# ============================================================
# 3. Colleague objects + Mediator
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Chat room
# ------------------------------------------------------------
class ChatMediator(ABC):                             # Mediator interface
    @abstractmethod
    def register(self, user): ...
    @abstractmethod
    def send(self, message, sender, to=None): ...

class User:                                          # Colleague
    def __init__(self, name):
        self.name, self.room, self.inbox = name, None, []

    def join(self, room: ChatMediator):
        self.room = room
        room.register(self)

    def say(self, message, to=None):
        return self.room.send(message, self, to)     # sirf mediator se baat

    def receive(self, message, sender):
        self.inbox.append(f"{sender.name}: {message}")

class ChatRoom(ChatMediator):                        # ConcreteMediator
    def __init__(self):
        self.users, self.muted, self.history = {}, set(), []

    def register(self, user):
        self.users[user.name] = user
        self.history.append(f"{user.name} joined")

    def send(self, message, sender, to=None):
        # interaction ke saare rules yahin: mute, private, broadcast
        if sender.name in self.muted:
            return f"{sender.name} muted hai"
        if to:                                        # private message
            self.users[to].receive(f"(private) {message}", sender)
            return f"{sender.name} -> {to}"
        for user in self.users.values():              # broadcast (sender ko chhod ke)
            if user is not sender:
                user.receive(message, sender)
        return f"{sender.name} -> everyone"

room = ChatRoom()
amit, riya, karan = User("amit"), User("riya"), User("karan")
for u in (amit, riya, karan):
    u.join(room)                                      # har user sirf room se judta (3 links, 6 nahi)

print(amit.say("hello all"))                          # Output: amit -> everyone
print(riya.say("hi amit!", to="amit"))                # Output: riya -> amit
print(amit.inbox)                                     # Output: ['riya: (private) hi amit!']
print(riya.inbox, karan.inbox)                        # Output: ['amit: hello all'] ['amit: hello all']

room.muted.add("karan")                               # rule ek jagah (mediator me): karan ko mute
print(karan.say("spam"))                              # Output: karan muted hai
print(amit.inbox)                                     # Output: ['riya: (private) hi amit!']      (spam nahi aaya)

dave = User("dave"); dave.join(room)                  # naya user: baaki users me kuch nahi badla
print(dave.say("hey"))                                # Output: dave -> everyone
print(amit.inbox[-1], "|", len(room.users))           # Output: dave: hey | 4
print(room.history)                                   # Output: ['amit joined', 'riya joined', 'karan joined', 'dave joined']
# User ko kisi doosre User ka pata nahi. Mute, private, broadcast: sab rules ChatRoom me.

# ------------------------------------------------------------
# 3.2 UI dialog controller (widgets ek-doosre ko nahi jaante)
# ------------------------------------------------------------
# GoF ka classic example: signup dialog. Checkbox tick ho to email box enable, aur Submit tabhi enable jab
# checkbox tick AND email me "@". Agar widgets ek-doosre ko seedha jaanein to spaghetti: har widget ko baaki dikhte.
class Widget:                                         # Colleague
    def __init__(self, name):
        self.name, self.mediator, self.enabled = name, None, True
    def changed(self):
        self.mediator.notify(self, "changed")         # sirf mediator ko batao

class Checkbox(Widget):
    def __init__(self, name):
        super().__init__(name); self.checked = False
    def toggle(self):
        self.checked = not self.checked
        self.changed()

class TextBox(Widget):
    def __init__(self, name):
        super().__init__(name); self.text = ""
    def type(self, text):
        if not self.enabled:
            return                                    # disabled box me type nahi
        self.text = text
        self.changed()

class Button(Widget):
    pass

class SignupDialog:                                   # ConcreteMediator
    def __init__(self):
        self.subscribe = Checkbox("subscribe")
        self.email = TextBox("email")
        self.submit = Button("submit")
        for w in (self.subscribe, self.email, self.submit):
            w.mediator = self
        self.email.enabled = False                    # shuru me email band, submit band
        self.submit.enabled = False

    def notify(self, sender, event):
        # saare widget-interaction rules yahin
        if sender is self.subscribe:
            self.email.enabled = self.subscribe.checked
            if not self.subscribe.checked:
                self.email.text = ""
        self.submit.enabled = self.subscribe.checked and "@" in self.email.text

    def state(self):
        return (self.subscribe.checked, self.email.enabled, repr(self.email.text), self.submit.enabled)

dlg = SignupDialog()
print(dlg.state())                                    # Output: (False, False, "''", False)
dlg.email.type("amit@x.com")                          # email band hai: type nahi hoga
print(dlg.state())                                    # Output: (False, False, "''", False)
dlg.subscribe.toggle()                                # checkbox tick
print(dlg.state())                                    # Output: (True, True, "''", False)
dlg.email.type("amit")
print(dlg.state())                                    # Output: (True, True, "'amit'", False)
dlg.email.type("amit@x.com")
print(dlg.state())                                    # Output: (True, True, "'amit@x.com'", True)
dlg.subscribe.toggle()                                # untick: email clear + band, submit band
print(dlg.state())                                    # Output: (False, False, "''", False)
# Checkbox, TextBox, Button ko ek-doosre ka naam tak nahi pata. Naya widget (phone box) = mediator me rule badlo.

# ------------------------------------------------------------
# 3.3 Air traffic control
# ------------------------------------------------------------
class Tower:                                          # ConcreteMediator
    def __init__(self):
        self.runway_busy_with = None
        self.waiting = []
        self.log = []

    def request_landing(self, plane):
        if self.runway_busy_with is None:
            self.runway_busy_with = plane
            self.log.append(f"{plane.name}: land karo")
            plane.cleared()
        else:
            self.waiting.append(plane)
            self.log.append(f"{plane.name}: wait (runway {self.runway_busy_with.name} ke paas)")

    def landed(self, plane):
        self.log.append(f"{plane.name}: landed")
        self.runway_busy_with = None
        if self.waiting:                              # agla plane (planes ek-doosre se baat nahi karte)
            self.request_landing(self.waiting.pop(0))

class Plane:                                          # Colleague
    def __init__(self, name, tower):
        self.name, self.tower, self.state = name, tower, "airborne"
    def request(self):
        self.tower.request_landing(self)
    def cleared(self):
        self.state = "landing"
    def touch_down(self):
        self.state = "landed"
        self.tower.landed(self)

tower = Tower()
p1, p2, p3 = Plane("AI-101", tower), Plane("6E-202", tower), Plane("UK-303", tower)
p1.request(); p2.request(); p3.request()
print(tower.log)
# Output: ['AI-101: land karo', '6E-202: wait (runway AI-101 ke paas)', 'UK-303: wait (runway AI-101 ke paas)']
p1.touch_down()
print(tower.log[-2:], p2.state, p3.state)
# Output: ['AI-101: landed', '6E-202: land karo'] landing airborne
p2.touch_down(); p3.touch_down()
print([p.state for p in (p1, p2, p3)])                # Output: ['landed', 'landed', 'landed']
print(tower.log[-1], "|", p3.state)                   # Output: UK-303: landed | landed
# Planes ne ek-doosre ko kabhi seedha nahi bulaya; runway ki baari tower ne tay ki.


# ============================================================
# 4. Mediator vs Observer (poora farak)
# ============================================================

# | Point              | Mediator                                   | Observer                                    |
# |--------------------|--------------------------------------------|---------------------------------------------|
# | Maqsad             | Colleagues ke beech interaction COORDINATE | Ek ke badlav par kai ko NOTIFY              |
# | Direction          | Many-to-many (do-taraf, beech me hub)      | One-to-many (ek-taraf: subject -> observers)|
# | Knowledge          | Colleagues MEDIATOR ko jaante              | Subject observers ko (interface se) jaanta, observers subject ko|
# | Logic kahan        | Mediator me (centralized rules)            | Har observer me (distributed)               |
# | Subscribe          | Colleagues register hote (mediator ke)     | Observers dynamically subscribe/unsubscribe |
# | Decision           | Mediator DECIDE karta kisko kya            | Subject sabko broadcast, observer khud decide|
# | Coupling           | Colleagues <-> mediator                    | Subject <-> observer interface              |
# | Risk               | Mediator "God object" ban sakta            | Cascading updates, memory leaks             |
# | Example            | Chat room, ATC, dialog controller          | Events, signals, notifications              |
#
# Ek line: Observer = "ek bolta, sab sunte (broadcast)". Mediator = "sab tower se baat karte, tower faisla karta".
#
# Mediator aksar Observer ke upar bana hota: mediator colleagues ke events (observer ki tarah) sunta hai aur
# rules lagakar dusre colleagues ko bolta. Fark: Observer me reaction logic observers me bikhra; Mediator me
# ek jagah.

# Side by side: wahi "checkbox badla to email enable"
# (A) Observer: checkbox listeners ko broadcast; email box checkbox ko jaanta (subscribe karta)
class ObsCheckbox:
    def __init__(self): self.checked, self._subs = False, []
    def subscribe(self, fn): self._subs.append(fn)
    def toggle(self):
        self.checked = not self.checked
        for fn in self._subs: fn(self.checked)

class ObsEmail:
    def __init__(self, checkbox):
        self.enabled = False
        checkbox.subscribe(lambda checked: setattr(self, "enabled", checked))   # email checkbox ko jaanta

cb = ObsCheckbox(); em = ObsEmail(cb)
cb.toggle()
print(em.enabled)                                     # Output: True

# (B) Mediator: dono sirf mediator ko jaanein (dialog.notify). Ek-doosre ka reference nahi.
# (3.2 me dekha: Checkbox ne kabhi TextBox ka naam nahi liya.)
# Observer me jaise-jaise rule badhte, har observer apna logic le leta (bikhra); Mediator me ek hi jagah (3.2 notify()).


# ============================================================
# 5. Event-based mediator, request/handler mediator (MediatR jaisa)
# ============================================================

# --- Event-based mediator: colleagues event naam ke saath notify karte, mediator rule table se dispatch ---
class EventMediator:
    def __init__(self):
        self.rules = {}                               # (colleague naam, event) -> handler
        self.colleagues = {}

    def register(self, name, colleague):
        self.colleagues[name] = colleague
        colleague.mediator = self

    def when(self, sender, event):
        def deco(fn):
            self.rules[(sender, event)] = fn
            return fn
        return deco

    def notify(self, sender, event, **data):
        handler = self.rules.get((sender, event))
        return handler(self.colleagues, **data) if handler else None

class Part:
    def __init__(self): self.mediator, self.log = None, []
    def emit(self, name, event, **data): return self.mediator.notify(name, event, **data)

hub = EventMediator()
login, cart, mailer = Part(), Part(), Part()
for n, c in (("login", login), ("cart", cart), ("mailer", mailer)):
    hub.register(n, c)

@hub.when("login", "logged_in")
def on_login(colleagues, user):
    colleagues["cart"].log.append(f"restore cart for {user}")      # login ne cart ko khud nahi bulaya
    colleagues["mailer"].log.append(f"welcome back {user}")

@hub.when("cart", "checked_out")
def on_checkout(colleagues, total):
    colleagues["mailer"].log.append(f"receipt Rs{total}")

login.emit("login", "logged_in", user="amit")
cart.emit("cart", "checked_out", total=499)
print(cart.log, mailer.log)
# Output: ['restore cart for amit'] ['welcome back amit', 'receipt Rs499']
# Login, Cart, Mailer ko ek-doosre ka pata nahi. Sab "kab kya hoga" ka naksha hub ke rules me ek jagah.

# --- Request/handler mediator (MediatR .NET, CQRS): request object bhejo, mediator uske handler tak pahunchaye ---
from dataclasses import dataclass

@dataclass
class CreateUser:
    name: str
@dataclass
class GetUser:
    user_id: int

class RequestMediator:
    def __init__(self):
        self._handlers, self._behaviors = {}, []
    def register(self, request_type, handler):
        self._handlers[request_type] = handler
    def add_behavior(self, behavior):                  # pipeline (logging/validation) har request par
        self._behaviors.append(behavior)
    def send(self, request):
        handler = self._handlers[type(request)]
        call = handler
        for b in reversed(self._behaviors):
            call = (lambda nxt, bh: lambda r: bh(r, nxt))(call, b)
        return call(request)

db = {}
def create_user_handler(req: CreateUser):
    uid = len(db) + 1
    db[uid] = req.name
    return uid
def get_user_handler(req: GetUser):
    return db.get(req.user_id, "not found")

med = RequestMediator()
med.register(CreateUser, create_user_handler)
med.register(GetUser, get_user_handler)
audit = []
med.add_behavior(lambda req, nxt: (audit.append(type(req).__name__), nxt(req))[1])

uid = med.send(CreateUser("amit"))
print(uid, med.send(GetUser(uid)), med.send(GetUser(99)))     # Output: 1 amit not found
print(audit)                                                  # Output: ['CreateUser', 'GetUser', 'GetUser']
# Controller ko handler ka naam/class nahi pata: sirf mediator.send(request). Handler badla, controller same.


# ============================================================
# 6. Pythonic tareeke (callbacks, event names, asyncio)
# ============================================================

# --- 6.1 Callbacks se chhota mediator ---
# Colleague ko mediator ka poora interface nahi, sirf ek callback (notify function) do.
class SmartButton:
    def __init__(self, notify): self.notify, self.clicks = notify, 0
    def click(self): self.clicks += 1; self.notify("clicked", self)

class Counter:
    def __init__(self): self.value = 0

counter, trail = Counter(), []
def tiny_mediator(event, sender):
    if event == "clicked":
        counter.value += 1
        trail.append(f"button clicked {sender.clicks}x")

btn = SmartButton(tiny_mediator)
btn.click(); btn.click()
print(counter.value, trail)                            # Output: 2 ['button clicked 1x', 'button clicked 2x']

# --- 6.2 asyncio chat room (asli): har user ki queue, room mediator ---
import asyncio

class AsyncRoom:
    def __init__(self): self.queues = {}
    def join(self, name):
        self.queues[name] = asyncio.Queue()
        return self.queues[name]
    async def send(self, sender, message):
        for name, q in self.queues.items():
            if name != sender:
                await q.put(f"{sender}: {message}")

async def chat_demo():
    room = AsyncRoom()
    qa, qb = room.join("amit"), room.join("riya")
    await room.send("amit", "hello")
    await room.send("riya", "hi")
    got_a = [await qa.get()]
    got_b = [await qb.get()]
    return got_a, got_b

print(asyncio.run(chat_demo()))                        # Output: (['riya: hi'], ['amit: hello'])


# ============================================================
# 7. Real-world examples
# ============================================================

#   - Chat apps / group messaging: chat room/server (WhatsApp group, Slack channel): users ek-doosre ko seedha nahi
#   - Air traffic control, traffic police (intersection coordinator), airport gate/runway scheduling
#   - UI: dialog/form controllers (widgets ke dependencies), MVC/MVP/MVVM controller/presenter (View aur Model ke
#         beech), Redux store (components store se baat karte, ek-doosre se nahi), Qt signal-slot hubs
#   - Message brokers / Event bus / Pub-Sub (RabbitMQ, Kafka): services broker se baat karte (file 59, Mediator ka bada roop)
#   - Microservices orchestration: orchestrator service (Saga orchestrator) services ko coordinate karti
#   - Workflow engines (Airflow, Temporal): tasks ek-doosre ko nahi bulate, scheduler/orchestrator
#   - Libraries: MediatR (.NET), Python `pymediator`, Django signals dispatcher (central), Flask app (blueprints ko
#                coordinate), asyncio event loop (tasks/futures ko coordinate), tkinter root (widgets ke events)
#   - Game engines: scene manager / event manager (entities ek-doosre ko nahi jaante)
#   - Real life: air hostess, wedding planner, class monitor, restaurant waiter, stock exchange (buyers/sellers
#                exchange ke through)
#
# asyncio event loop (asli): tasks ek-doosre ko nahi bulate; loop (mediator) schedule karta
async def worker(name, delay, out):
    await asyncio.sleep(delay)
    out.append(name)

async def run_workers():
    out = []
    await asyncio.gather(worker("slow", 0.03, out), worker("fast", 0.01, out), worker("mid", 0.02, out))
    return out

print(asyncio.run(run_workers()))                      # Output: ['fast', 'mid', 'slow']       (loop ne order tay kiya)

# Stock exchange: buyers/sellers ek-doosre ko nahi jaante; exchange (mediator) orders match karta
class Exchange:
    def __init__(self): self.bids, self.asks, self.trades = [], [], []
    def place(self, side, trader, price):
        book, other = (self.bids, self.asks) if side == "buy" else (self.asks, self.bids)
        for o in other:
            if (side == "buy" and o[1] <= price) or (side == "sell" and o[1] >= price):
                other.remove(o)
                buyer, seller = (trader, o[0]) if side == "buy" else (o[0], trader)
                self.trades.append(f"{buyer} bought from {seller} @ {o[1]}")
                return
        book.append((trader, price))

ex = Exchange()
ex.place("sell", "riya", 100)
ex.place("sell", "karan", 95)
ex.place("buy", "amit", 96)                            # sasta seller (karan @95) se match
ex.place("buy", "sana", 90)                            # koi match nahi
print(ex.trades, ex.bids, ex.asks)
# Output: ['amit bought from karan @ 95'] [('sana', 90)] [('riya', 100)]


# ============================================================
# 8. Pitfalls (God mediator, circular updates, testing)
# ============================================================

# --- 8.1 Mediator "God object" ban jata hai ---
# Saare rules ek class me jama = bahut bada, samajhna/badalna mushkil. Mediator ko chhoti zimmedari me baanto
# (ek dialog = ek mediator; ek domain = ek mediator), ya event-based rules table (5) se, ya sub-mediators.

# --- 8.2 Circular updates (mediator A ko badle, A ne mediator ko wapas notify...) ---
class Cell:
    def __init__(self, name, mediator): self.name, self.value, self.mediator = name, 0, mediator
    def set(self, v):
        if v != self.value:
            self.value = v
            self.mediator.notify(self)

class Sync:
    def __init__(self):
        self.a, self.b = Cell("a", self), Cell("b", self)
        self.calls = 0
    def notify(self, sender):
        self.calls += 1
        other = self.b if sender is self.a else self.a
        other.set(sender.value)                        # a badla to b ko set, b ne wapas notify... (value same: ruk jata)

s = Sync()
s.a.set(5)
print(s.a.value, s.b.value, s.calls)                   # Output: 5 5 2     (guard "v != value" ne loop roka)
# Guard (sirf asli badlav par notify) na ho to infinite ping-pong. Ya mediator me `_updating` flag.

class NaiveSync:
    def __init__(self):
        self.a = self.b = 0
        self.depth = 0
    def set_a(self, v):
        self.a = v
        self.depth += 1
        if self.depth < 5:                             # (demo: asli me bina guard ke infinite)
            self.set_b(v + 1)                          # b ko badlo
    def set_b(self, v):
        self.b = v
        self.set_a(v + 1)                              # a wapas badle: ping-pong

ns = NaiveSync()
ns.set_a(0)
print(ns.depth)                                        # Output: 5         (guard na ho to yeh chalta hi rehta)

# --- 8.3 Colleagues ab bhi mediator ke concrete type se bandhe ---
# Colleague ko Mediator ka interface (notify) do, ConcreteMediator nahi: colleague reuse aur test aasan.
class FakeMediator:
    def __init__(self): self.seen = []
    def notify(self, sender, event): self.seen.append((sender.name, event))

w = Checkbox("c")
w.mediator = FakeMediator()
w.toggle()
print(w.mediator.seen, w.checked)                      # Output: [('c', 'changed')] True
# Colleague ko fake mediator se akele test kar liya (SignupDialog ke bina).

# --- 8.4 Mediator vs sirf Observer: kab Mediator zyada accha? ---
# Jab interaction RULES hon (conditions, order, state) aur colleagues ke beech do-taraf dependency: Mediator.
# Jab sirf "badlav hua, jinko chahiye wo sunein": Observer.


# ============================================================
# 9. UML diagram
# ============================================================

#      +------------------------+          +----------------------+
#      |  <<interface>>         |<---------|   <<interface>>      |
#      |  Mediator              | mediator |   Colleague          |
#      +------------------------+          +----------------------+
#      | + notify(sender, event)|          | - mediator           |
#      +------------------------+          | + changed()          |
#                 ^                        |    mediator.notify() |
#                 |                        +----------------------+
#      +------------------------+                    ^
#      |   ConcreteMediator     |-------+   +--------+---------+
#      +------------------------+       |   |                  |
#      | - colleagueA           |  knows|  +-------------+ +-------------+
#      | - colleagueB           |-------+->| ColleagueA  | | ColleagueB  |
#      | + notify(): rules,     |          +-------------+ +-------------+
#      |   A.react(), B.react() |
#      +------------------------+
#
#      Colleagues sirf Mediator ko jaante (A aur B ek-doosre ko nahi).
#
# Mermaid:
mermaid_mediator = """
classDiagram
    class Mediator {
        <<interface>>
        +notify(sender, event)
    }
    class ConcreteMediator {
        -colleagueA
        -colleagueB
        +notify(sender, event)
    }
    class Colleague {
        -mediator: Mediator
        +changed()
    }
    class ColleagueA
    class ColleagueB
    Mediator <|.. ConcreteMediator
    Colleague <|-- ColleagueA
    Colleague <|-- ColleagueB
    Colleague --> Mediator : notify
    ConcreteMediator --> ColleagueA : controls
    ConcreteMediator --> ColleagueB : controls
"""
print(mermaid_mediator.strip().splitlines()[0])        # Output: classDiagram

# Flow:  colleagueA.changed() -> mediator.notify(A, event) -> mediator rules -> colleagueB.react()
#        (A aur B ke beech seedha koi call nahi)


# ============================================================
# 10. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Loose coupling: colleagues ek-doosre ko nahi jaante (n links, n x (n-1) nahi)
#   2. Interaction logic ek jagah (centralized): samajhna, badalna, test karna aasan
#   3. Colleagues reuse: unme doosre colleagues ka reference nahi, naye context me aasan
#   4. Naya colleague/rule = mediator me badlav, baaki colleagues safe
#   5. One-to-many ki jagah many-to-many ko one-to-many me badalta
#   6. Single Responsibility: interaction coordination colleagues se alag
#   7. Colleagues ko fake mediator se test kar sakte ho
#
# --- Nuksan ---
#   1. Mediator "God object" ban sakta (saara logic ek jagah: bada, complex, maintain mushkil)
#   2. Single point of failure/bottleneck (sab traffic mediator se)
#   3. Complexity colleagues se mediator me shift hoti, khatam nahi
#   4. Circular updates (A -> mediator -> B -> mediator -> A) ka khatra
#   5. Colleagues ab mediator se coupled (par ek, kam)
#   6. Debug: flow kai jagah ghoomta (colleague -> mediator -> colleague)
#   7. Chhote setup (2-3 objects) me overkill
#
# --- Kab USE karein ---
#   [ok] Kai objects ek-doosre se seedha complex/many-to-many baat karte aur jaal ban gaya
#   [ok] Objects ke reuse me dikkat kyunki wo kai doosre objects se bandhe hain
#   [ok] Interaction ke rules/policy ek jagah chahiye, aur badalte rehte hain
#   [ok] UI dialogs/forms, chat/room, workflow/orchestration, ATC, game managers
#
# --- Kab NAHI karein ---
#   [x] Sirf do-teen objects ya simple one-way notification -> seedha call / Observer
#   [x] Ek ke badlav par kai ko broadcast (rules nahi) -> Observer
#   [x] Mediator me bahut saare rules aane lage (God object) -> chhote mediators / events rule table / State / Strategy
#   [x] Subsystem ko simple interface dena -> Facade
#   [x] Distributed async messaging (alag processes) -> message broker / Event Bus (file 59)


# ============================================================
# 11. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Mediator ko God object banana (saare business rules thoos dena)
#   2. Colleagues ko ek-doosre ka reference dena (mediator ka point khatam)
#   3. Circular notifications (A -> M -> B -> M -> A): guard (asli badlav par), updating flag
#   4. Mediator aur Observer ko ek samajhna (hub + rules vs broadcast)
#   5. Mediator aur Facade ko ek samajhna (do-taraf coordination vs ek-taraf simplification)
#   6. Colleague ko ConcreteMediator se bandhna (interface do, test aasan)
#   7. Mediator me colleagues ke internals tak pahunchna (encapsulation todna)
#   8. Chhote setup ke liye bhaari mediator (2-3 objects)
#   9. Mediator me state/threading ka dhyan na rakhna (shared mediator, concurrent notify)
#  10. Mediator ke andar hi UI/IO/DB sab karwa dena (separation todna)
#  11. Colleagues ke events ko string naam se bina constants/Enum ke (typos)
#  12. Mediator ko test karne ke liye real colleagues par nirbhar (fake colleagues use karo)
#
# Interview Q&A:
#   Q1. Mediator pattern kya hai?
#       A: Ek central object jo kai objects (colleagues) ke beech interaction encapsulate karta, taaki wo ek-doosre ko
#          seedha na jaanein (loose coupling) aur interaction logic ek jagah rahe.
#
#   Q2. Mediator kab use karte hain?
#       A: Jab objects ke beech many-to-many jaal ho, ya unke interaction ke rules ek jagah chahiye (chat room, dialog
#          controller, ATC, orchestration).
#
#   Q3. Mediator aur Observer me farak?
#       A: Observer one-to-many broadcast (ek subject, kai observers; logic observers me). Mediator many-to-many
#          coordinator (colleagues mediator se baat karte, mediator rules se decide karta). Mediator aksar Observer
#          ke upar banta.
#
#   Q4. Mediator aur Facade me farak?
#       A: Facade ek-taraf: client -> facade -> subsystem (subsystem ko facade ka pata nahi). Mediator do-taraf:
#          colleagues mediator ko jaante aur mediator colleagues ko.
#
#   Q5. Mediator aur Event Bus/Pub-Sub?
#       A: Event Bus Mediator ka decoupled, topic-based roop: publisher aur subscriber ek-doosre ko nahi jaante,
#          aur bus me rules nahi (sirf routing). Mediator me rules/logic hota.
#
#   Q6. Mediator ka sabse bada khatra?
#       A: God object: saara interaction logic ek class me jama ho kar bada aur complex ho jata.
#
#   Q7. Mediator ke bina kya hota?
#       A: n objects ke beech n x (n-1) direct links, tight coupling, naya object = sab badlo.
#
#   Q8. Real-world examples?
#       A: Chat room, air traffic control, UI dialog/form controller, MVC controller, Redux store, message broker,
#          asyncio event loop, MediatR (CQRS), stock exchange.
#
#   Q9. Colleagues ko kya pata hona chahiye?
#       A: Sirf Mediator ka interface (notify). Doosre colleagues ka kuch nahi.
#
#   Q10. Mediator aur Controller (MVC)?
#        A: MVC Controller View aur Model ke beech mediator jaisa kaam karta (View -> Controller -> Model).
#
#   Q11. Circular update kaise roke?
#        A: Sirf asli badlav (value change) par notify, updating flag, ya event ke source ko track karna.
#
#   Q12. Mediator SOLID ka kaun sa principle follow karta hai?
#        A: SRP (interaction logic alag), OCP (naya colleague/rule), DIP (colleagues Mediator interface par);
#           Law of Demeter (colleagues sirf mediator se baat).


# ============================================================
# Quick Comparison
# ============================================================

# Mediator  -> many-to-many coordinator (colleagues mediator ko jaante, rules ek jagah)
# Observer  -> one-to-many broadcast (subject -> observers, logic bikhra)
# Facade    -> ek-taraf simple interface (subsystem facade ko nahi jaanta)
# Event Bus -> topic-based decoupled Mediator (file 59)
# Command   -> request ko object (file 48)
# Chain of Responsibility -> request chain me (file 52)
#
# Mediator = "air traffic control tower"


# ============================================================
# Quick Revision
# ============================================================

# Mediator
#     -> objects ke beech interaction ek central mediator me; colleagues sirf mediator ko jaante
#
# Participants
#     -> Mediator, ConcreteMediator, Colleague
#
# Links
#     -> n x (n-1) -> n (har colleague sirf mediator se)
#
# Python
#     -> class mediator, event-name rule table, request/handler mediator (MediatR), callbacks, asyncio queues
#
# Dhyan
#     -> God object, circular updates (guard), colleague ko mediator interface do, mediator me IO/UI mat bharo
#
# Real-world
#     -> chat room, ATC, dialog controller, MVC controller, Redux, message broker, asyncio loop, stock exchange
#
# vs Observer
#     -> hub + rules (many-to-many) vs broadcast (one-to-many)
#
# Principles
#     -> SRP, OCP, DIP, Law of Demeter


# ============================================================
# Easy Memory Trick
# ============================================================

# Mediator       -> "AIR TRAFFIC CONTROL TOWER"
# Colleagues     -> "EK-DOOSRE SE NAHI, TOWER SE BAAT"
# Links          -> "n x (n-1)  ->  n"
# vs Observer    -> "MEDIATOR = HUB + RULES, OBSERVER = BROADCAST"
# God object     -> "SAB KUCH MEDIATOR ME = MUSIBAT"
# Circular       -> "ASLI BADLAV PAR HI NOTIFY"
# Test           -> "FAKE MEDIATOR, AKELA COLLEAGUE"
# Python         -> "CALLBACK / RULE TABLE / send(request)"
