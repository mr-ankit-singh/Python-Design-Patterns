# Behavioral Pattern: State

# Intent (maqsad):
#   Allow an object to ALTER ITS BEHAVIOR when its INTERNAL STATE changes. The object will appear to change its class.
#   Matlab: Ek hi object ka behaviour uski current "halat" (state) par depend karta hai. Har halat ka alag
#   class/object banao jisme us halat ka behaviour ho. Object (Context) current state ko delegate karta hai,
#   aur state khud decide karti hai ki agla state kaun sa hoga (transition).
#
# Real life: Traffic light (red -> green -> yellow -> red), ATM card (active/blocked), phone ka mode
# (normal/silent/flight), order ki zindagi (new -> paid -> shipped -> delivered). Same button "press" ka
# matlab halat ke hisaab se alag: music player me "play" button: stopped me gaana shuru, playing me pause,
# paused me resume. Button wahi, behaviour halat ka.
#
# State = object KHUD apni state badalta (transitions), states ek-doosre ko jaanti hain. Strategy = client bahar se
# algorithm chunta, strategies ek-doosre ko nahi jaanti. Dono ka structure same, intent alag.

'''
  1. Intent aur Problem (if-elif state checks har method me)
  2. Structure (Context, State, ConcreteState)
  3. Context + State classes
     3.1 Order lifecycle
     3.2 Invalid transitions
     3.3 Vending machine
  4. State transitions, state machines
     4.1 Kaun transition decide kare (state vs context vs table)
     4.2 Table-driven FSM (Enum + dict), entry/exit actions, guards
     4.3 Traffic light, TCP connection
  5. Python tools
     5.1 Enum + dict dispatch
     5.2 Functions as states (state function returns next state)
     5.3 __class__ switching trick
     5.4 `transitions` library
     5.5 State persist karna (DB me save/restore)
  6. State vs Strategy
  7. Real-world examples
     7.1 Order lifecycle (3.1), TCP, traffic light, vending machine (upar)
     7.2 Circuit breaker (CLOSED / OPEN / HALF_OPEN)
     7.3 Media player, document workflow, game character
     7.4 Aur jagah
  8. Pitfalls (state explosion, shared state, concurrency)
  9. UML diagram
  10. Fayde-Nuksan, kab use karein / kab nahi
  11. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: har method me state ke hisaab se if-elif ---
class OrderBad:
    def __init__(self):
        self.state = "new"

    def pay(self):
        if self.state == "new":
            self.state = "paid"
        elif self.state == "paid":
            raise ValueError("already paid")
        elif self.state == "shipped":
            raise ValueError("already shipped")
        elif self.state == "delivered":
            raise ValueError("already delivered")
        elif self.state == "cancelled":
            raise ValueError("order cancelled")

    def ship(self):
        if self.state == "paid":
            self.state = "shipped"
        elif self.state == "new":
            raise ValueError("pay first")
        else:
            raise ValueError(f"cannot ship in state {self.state}")
    # cancel(), deliver(), refund()... har method me wahi 5-state if-elif

ob = OrderBad()
ob.pay(); ob.ship()
print(ob.state)                                      # Output: shipped

# NUKSAN:
# 1. Har method me poori state ki if-elif chain (states x actions ka jaal)
# 2. Naya state (returned) = SAARE methods me naya elif (OCP toota, kuch methods me bhool jane ka khatra)
# 3. State ka behaviour bikhra hua (ek state ke saare rules ek jagah nahi dikhte)
# 4. State ke strings (typos: "shiped"), valid transitions ka koi ek naksha nahi
# 5. Test mushkil: har state par har action
#
# Chahiye: har state ka behaviour ek class me; Context sirf current state ko delegate kare.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Context        : jiska behaviour state par depend karta (Order); current State ka reference rakhta, requests delegate karta
#   State          : interface jisme saari state-dependent actions (pay, ship, ...) declare
#   ConcreteState  : ek halat ka behaviour implement karti; aur zaruri ho to Context ko NAYA state set karti (transition)
#
# Flow:  order.pay() -> state.pay(order) -> (kaam) -> order.set_state(NewState())
#
# Kuncha: behaviour state ke saath bandha (polymorphism), if-elif nahi. Context ko state ke andar ka nahi pata.


# ============================================================
# 3. Context + State classes
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Order lifecycle
# ------------------------------------------------------------
class InvalidTransition(Exception):
    pass

class OrderState(ABC):                               # State interface
    name = "base"

    # default: har action invalid. Concrete state sirf apne valid actions override kare.
    def pay(self, order):     raise InvalidTransition(f"{self.name}: pay nahi ho sakta")
    def ship(self, order):    raise InvalidTransition(f"{self.name}: ship nahi ho sakta")
    def deliver(self, order): raise InvalidTransition(f"{self.name}: deliver nahi ho sakta")
    def cancel(self, order):  raise InvalidTransition(f"{self.name}: cancel nahi ho sakta")

class NewState(OrderState):                          # ConcreteStates
    name = "new"
    def pay(self, order):
        order.set_state(PaidState())
        return "payment received"
    def cancel(self, order):
        order.set_state(CancelledState())
        return "order cancelled (no charge)"

class PaidState(OrderState):
    name = "paid"
    def ship(self, order):
        order.set_state(ShippedState())
        return "package shipped"
    def cancel(self, order):
        order.set_state(CancelledState())
        return "order cancelled, refund initiated"

class ShippedState(OrderState):
    name = "shipped"
    def deliver(self, order):
        order.set_state(DeliveredState())
        return "package delivered"
    # cancel nahi: default (invalid) lagega

class DeliveredState(OrderState):                    # terminal: koi action valid nahi
    name = "delivered"

class CancelledState(OrderState):                    # terminal
    name = "cancelled"

class Order:                                         # Context
    def __init__(self):
        self.state = NewState()
        self.history = ["new"]

    def set_state(self, state):
        self.state = state
        self.history.append(state.name)

    # delegate: Context me koi if-elif nahi
    def pay(self):     return self.state.pay(self)
    def ship(self):    return self.state.ship(self)
    def deliver(self): return self.state.deliver(self)
    def cancel(self):  return self.state.cancel(self)

order = Order()
print(order.pay())                                   # Output: payment received
print(order.ship())                                  # Output: package shipped
print(order.deliver())                               # Output: package delivered
print(order.history)                                 # Output: ['new', 'paid', 'shipped', 'delivered']
print(order.state.name)                              # Output: delivered

o2 = Order()
o2.pay()
print(o2.cancel())                                   # Output: order cancelled, refund initiated
print(o2.history)                                    # Output: ['new', 'paid', 'cancelled']

# Same method (cancel) alag state me alag behaviour: new me "no charge", paid me "refund", shipped me error.
o3 = Order()
print(o3.cancel())                                   # Output: order cancelled (no charge)

# ------------------------------------------------------------
# 3.2 Invalid transitions
# ------------------------------------------------------------
o4 = Order()
for action in ("ship", "deliver"):
    try:
        getattr(o4, action)()
    except InvalidTransition as e:
        print(e)
# Output:
# new: ship nahi ho sakta
# new: deliver nahi ho sakta

o4.pay(); o4.ship()
try:
    o4.cancel()
except InvalidTransition as e:
    print(e)                                         # Output: shipped: cancel nahi ho sakta

o4.deliver()
try:
    o4.pay()
except InvalidTransition as e:
    print(e)                                         # Output: delivered: pay nahi ho sakta
# Har state ke valid actions us state ki class me dikhte hain. Naya state (Returned): ek nayi class (+ delivered ka
# return() method); baaki states/Order nahi badle.

class ReturnedState(OrderState):
    name = "returned"

class DeliveredState2(DeliveredState):               # delivered ko extend: return allow
    def return_order(self, order):
        order.set_state(ReturnedState())
        return "return accepted"

# ------------------------------------------------------------
# 3.3 Vending machine
# ------------------------------------------------------------
class VendingState(ABC):
    def insert_coin(self, vm): raise NotImplementedError
    def push_button(self, vm): raise NotImplementedError
    def refund(self, vm):      raise NotImplementedError

class NoCoin(VendingState):
    def insert_coin(self, vm):
        vm.state = HasCoin()
        return "coin accepted"
    def push_button(self, vm): return "pehle coin daalo"
    def refund(self, vm):      return "refund ke liye coin nahi hai"

class HasCoin(VendingState):
    def insert_coin(self, vm): return "coin pehle se hai"
    def push_button(self, vm):
        vm.items -= 1
        vm.state = NoCoin() if vm.items > 0 else SoldOut()
        return f"item mila (bacha: {vm.items})"
    def refund(self, vm):
        vm.state = NoCoin()
        return "coin wapas"

class SoldOut(VendingState):
    def insert_coin(self, vm): return "sold out: coin wapas"
    def push_button(self, vm): return "sold out"
    def refund(self, vm):      return "refund ke liye coin nahi hai"

class VendingMachine:                                # Context
    def __init__(self, items):
        self.items, self.state = items, (NoCoin() if items else SoldOut())
    def insert_coin(self): return self.state.insert_coin(self)
    def push_button(self): return self.state.push_button(self)
    def refund(self): return self.state.refund(self)

vm = VendingMachine(items=2)
print(vm.push_button())                              # Output: pehle coin daalo
print(vm.insert_coin())                              # Output: coin accepted
print(vm.insert_coin())                              # Output: coin pehle se hai
print(vm.refund())                                   # Output: coin wapas
print(vm.insert_coin(), "|", vm.push_button())       # Output: coin accepted | item mila (bacha: 1)
print(vm.insert_coin(), "|", vm.push_button())       # Output: coin accepted | item mila (bacha: 0)
print(type(vm.state).__name__, vm.insert_coin())     # Output: SoldOut sold out: coin wapas


# ============================================================
# 4. State transitions, state machines
# ============================================================

# ------------------------------------------------------------
# 4.1 Kaun transition decide kare (state vs context vs table)
# ------------------------------------------------------------
#   (a) State khud (upar ke examples): har ConcreteState agla state set karti.
#       + Transition logic state ke saath (kam if-elif); naya state aasan
#       - States ek-doosre ko jaanti (coupling); poora naksha kai classes me bikhra
#   (b) Context: Context decide karta (transition table/rules Context me).
#       + Ek jagah poora naksha; states chhoti (sirf behaviour)
#       - Context bhaari ho sakta
#   (c) Table-driven (data): transitions dict/table me; engine generic.
#       + Naksha ek jagah, dikhane/validate/visualize (diagram) aasan, config se load
#       - Complex behaviour/guards ke liye callable chahiye
#
# Chhote/bade state machine ke liye (c) behtar; behaviour-heavy states ke liye (a) (GoF State).

# ------------------------------------------------------------
# 4.2 Table-driven FSM (Enum + dict), entry/exit actions, guards
# ------------------------------------------------------------
from enum import Enum

class Light(Enum):
    GREEN = "green"
    YELLOW = "yellow"
    RED = "red"

class StateMachine:
    def __init__(self, initial, transitions, on_enter=None, on_exit=None):
        self.state = initial
        self.transitions = transitions               # {(state, event): next_state | (next_state, guard)}
        self.on_enter = on_enter or {}               # {state: fn}   entry action
        self.on_exit = on_exit or {}                 # {state: fn}   exit action
        self.log = []

    def fire(self, event, **ctx):
        key = (self.state, event)
        if key not in self.transitions:
            raise InvalidTransition(f"{self.state.name}: '{event}' valid nahi")
        target = self.transitions[key]
        guard = None
        if isinstance(target, tuple):
            target, guard = target
        if guard and not guard(**ctx):               # guard: shart poori nahi to transition nahi
            self.log.append(f"{event}: guard ne roka")
            return False
        if self.state in self.on_exit:
            self.log.append(self.on_exit[self.state]())
        prev, self.state = self.state, target
        self.log.append(f"{prev.name} -> {target.name} ({event})")
        if target in self.on_enter:
            self.log.append(self.on_enter[target]())
        return True

TRAFFIC = {
    (Light.GREEN,  "timer"): Light.YELLOW,
    (Light.YELLOW, "timer"): Light.RED,
    (Light.RED,    "timer"): Light.GREEN,
    (Light.GREEN,  "emergency"): Light.RED,
    (Light.YELLOW, "emergency"): Light.RED,
}

tl = StateMachine(Light.GREEN, TRAFFIC,
                  on_enter={Light.RED: lambda: "  [enter RED: stop traffic]"},
                  on_exit={Light.RED: lambda: "  [exit RED: start traffic]"})
for ev in ["timer", "timer", "timer", "emergency"]:
    tl.fire(ev)
print(tl.state)                                      # Output: Light.RED
print("\n".join(tl.log))
# Output:
# GREEN -> YELLOW (timer)
# YELLOW -> RED (timer)
#   [enter RED: stop traffic]
#   [exit RED: start traffic]
# RED -> GREEN (timer)
# GREEN -> RED (emergency)
#   [enter RED: stop traffic]

try:
    tl.fire("emergency")                             # RED me emergency ka koi transition nahi
except InvalidTransition as e:
    print(e)                                         # Output: RED: 'emergency' valid nahi

# Guard (shart): doc review: submit tabhi jab content khali na ho
class Doc(Enum):
    DRAFT, REVIEW, PUBLISHED, ARCHIVED = "draft", "review", "published", "archived"

DOC_FLOW = {
    (Doc.DRAFT, "submit"):     (Doc.REVIEW, lambda text, **_: len(text) > 0),      # guard
    (Doc.REVIEW, "approve"):   (Doc.PUBLISHED, lambda role, **_: role == "editor"),
    (Doc.REVIEW, "reject"):    Doc.DRAFT,
    (Doc.PUBLISHED, "archive"): Doc.ARCHIVED,
}
doc = StateMachine(Doc.DRAFT, DOC_FLOW)
print(doc.fire("submit", text=""))                   # Output: False      (khali text: guard ne roka)
print(doc.fire("submit", text="Hello"))              # Output: True
print(doc.fire("approve", role="writer"))            # Output: False      (editor nahi)
print(doc.fire("approve", role="editor"))            # Output: True
print(doc.state, doc.log)
# Output: Doc.PUBLISHED ['submit: guard ne roka', 'DRAFT -> REVIEW (submit)', 'approve: guard ne roka', 'REVIEW -> PUBLISHED (approve)']

# ------------------------------------------------------------
# 4.3 Traffic light, TCP connection
# ------------------------------------------------------------
# TCP connection (bahut simplified): CLOSED -> LISTEN/SYN_SENT -> ESTABLISHED -> FIN_WAIT -> CLOSED
class Tcp(Enum):
    CLOSED, LISTEN, SYN_SENT, ESTABLISHED, FIN_WAIT, CLOSE_WAIT = (
        "CLOSED", "LISTEN", "SYN_SENT", "ESTABLISHED", "FIN_WAIT", "CLOSE_WAIT")

TCP_FLOW = {
    (Tcp.CLOSED, "passive_open"):     Tcp.LISTEN,
    (Tcp.CLOSED, "active_open"):      Tcp.SYN_SENT,
    (Tcp.LISTEN, "syn_received"):     Tcp.ESTABLISHED,
    (Tcp.SYN_SENT, "syn_ack"):        Tcp.ESTABLISHED,
    (Tcp.ESTABLISHED, "close"):       Tcp.FIN_WAIT,
    (Tcp.ESTABLISHED, "fin_received"): Tcp.CLOSE_WAIT,
    (Tcp.FIN_WAIT, "fin_ack"):        Tcp.CLOSED,
    (Tcp.CLOSE_WAIT, "close"):        Tcp.CLOSED,
}
conn = StateMachine(Tcp.CLOSED, TCP_FLOW)
for ev in ["active_open", "syn_ack", "close", "fin_ack"]:
    conn.fire(ev)
print(conn.state.value)                              # Output: CLOSED
print(conn.log)
# Output: ['CLOSED -> SYN_SENT (active_open)', 'SYN_SENT -> ESTABLISHED (syn_ack)', 'ESTABLISHED -> FIN_WAIT (close)', 'FIN_WAIT -> CLOSED (fin_ack)']
try:
    conn.fire("syn_ack")                             # CLOSED me syn_ack valid nahi
except InvalidTransition as e:
    print(e)                                         # Output: CLOSED: 'syn_ack' valid nahi
# Poora naksha ek dict me dikhta hai (diagram banana, validate karna, test aasan).

# Transition table se diagram text (documentation):
def to_mermaid(transitions):
    lines = ["stateDiagram-v2"]
    for (src, ev), dst in transitions.items():
        dst = dst[0] if isinstance(dst, tuple) else dst
        lines.append(f"    {src.name} --> {dst.name}: {ev}")
    return "\n".join(lines)

print(to_mermaid(TCP_FLOW).splitlines()[:3])
# Output: ['stateDiagram-v2', '    CLOSED --> LISTEN: passive_open', '    CLOSED --> SYN_SENT: active_open']


# ============================================================
# 5. Python tools
# ============================================================

# ------------------------------------------------------------
# 5.1 Enum + dict dispatch
# ------------------------------------------------------------
# State classes ki jagah: Enum state + dict me handler functions (chhote state machine ke liye).
class Player(Enum):
    STOPPED = 1
    PLAYING = 2
    PAUSED = 3

def on_play_button(state):                           # play button ka behaviour state par depend
    return {
        Player.STOPPED: (Player.PLAYING, "gaana shuru"),
        Player.PLAYING: (Player.PAUSED, "pause"),
        Player.PAUSED:  (Player.PLAYING, "resume"),
    }[state]

st = Player.STOPPED
for _ in range(4):
    st, msg = on_play_button(st)
    print(f"{st.name}: {msg}")
# Output:
# PLAYING: gaana shuru
# PAUSED: pause
# PLAYING: resume
# PAUSED: pause
# Same button, state ke hisaab se alag. (3 state, 1 action: dict kaafi. Kai actions + complex behaviour: State classes.)

# match-case se (3.10+):
def next_light(color):
    match color:
        case "green":  return "yellow"
        case "yellow": return "red"
        case "red":    return "green"
        case _:        raise ValueError(color)
print([next_light(c) for c in ("green", "yellow", "red")])       # Output: ['yellow', 'red', 'green']

# ------------------------------------------------------------
# 5.2 Functions as states (state function returns next state)
# ------------------------------------------------------------
# Har state ek function: (event) -> (next_state_function, output). Parser/lexer/protocol ke liye aam.
def locked(event):
    if event == "coin":
        return unlocked, "unlocked"
    return locked, "locked (coin daalo)" if event == "push" else "ignored"

def unlocked(event):
    if event == "push":
        return locked, "passed, locked again"
    return unlocked, "already unlocked"

state_fn = locked
outputs = []
for ev in ["push", "coin", "coin", "push", "push"]:
    state_fn, out = state_fn(ev)
    outputs.append(f"{ev}: {out}")
print(outputs)
# Output: ['push: locked (coin daalo)', 'coin: unlocked', 'coin: already unlocked', 'push: passed, locked again', 'push: locked (coin daalo)']
print(state_fn.__name__)                             # Output: locked

# Generator se state machine: state local variables me, yield events leta
def turnstile():
    unlocked_ = False
    msg = None
    while True:
        event = yield msg
        if event == "coin":
            unlocked_, msg = True, "unlocked"
        elif event == "push":
            msg, unlocked_ = ("passed" if unlocked_ else "blocked"), False

ts = turnstile(); next(ts)
print([ts.send(e) for e in ["push", "coin", "push", "push"]])    # Output: ['blocked', 'unlocked', 'passed', 'blocked']

# ------------------------------------------------------------
# 5.3 __class__ switching trick
# ------------------------------------------------------------
# Context aur State alag objects ki jagah: object ki __class__ hi badal do. obj.method() automatically sahi
# state ka method bulata. (Chhota, par "magic": type checkers/IDE/pickle ke liye dhyan; sirf compatible layouts.)
class Connection:
    def __init__(self): self.__class__ = Closed; self.sent = []
class Closed(Connection):
    def send(self, data): raise ConnectionError("closed hai")
    def open(self): self.__class__ = Open; return "opened"
class Open(Connection):
    def send(self, data): self.sent.append(data); return f"sent {data}"
    def close(self): self.__class__ = Closed; return "closed"

c = Connection()
print(type(c).__name__)                              # Output: Closed
try:
    c.send("x")
except ConnectionError as e:
    print(e)                                         # Output: closed hai
print(c.open(), "|", c.send("hello"), "|", type(c).__name__)       # Output: opened | sent hello | Open
print(c.close(), "|", type(c).__name__)              # Output: closed | Closed
print(hasattr(c, "open"), hasattr(c, "close"))       # Output: True False    (state ke hisaab se methods bhi badle)
# Dhyan: Connection.__init__ me class badli: Connection() ka type Closed. Clarity ke liye explicit Context+State behtar.

# ------------------------------------------------------------
# 5.4 `transitions` library
# ------------------------------------------------------------
# Production me state machine library: `transitions` (pytransitions), `python-statemachine`, `django-fsm`, XState (JS).
#   from transitions import Machine
#   class Order: pass
#   states = ["new", "paid", "shipped", "delivered", "cancelled"]
#   machine = Machine(model=Order(), states=states, initial="new")
#   machine.add_transition("pay", "new", "paid", conditions=["has_funds"], after="send_receipt")
#   machine.add_transition("ship", "paid", "shipped")
#   machine.add_transition("cancel", ["new", "paid"], "cancelled")
#   order.pay(); order.state  ->  "paid"
#   order.may_ship() -> True ;  order.ship() ;  diagrams (graphviz) bhi
# Library ka fayda: guards, callbacks (before/after/on_enter/on_exit), hierarchical states, diagrams, async.
# Hamara StateMachine (4.2) usi ka chhota roop hai.

# ------------------------------------------------------------
# 5.5 State persist karna (DB me save/restore)
# ------------------------------------------------------------
# State objects DB me nahi rakh sakte; naam (string/Enum value) rakho, phir registry se wapas banao.
STATE_REGISTRY = {cls.name: cls for cls in (NewState, PaidState, ShippedState, DeliveredState, CancelledState)}

def order_to_dict(order):
    return {"state": order.state.name, "history": list(order.history)}

def order_from_dict(data):
    order = Order()
    order.state = STATE_REGISTRY[data["state"]]()
    order.history = list(data["history"])
    return order

original = Order(); original.pay(); original.ship()
saved = order_to_dict(original)
print(saved)                                         # Output: {'state': 'shipped', 'history': ['new', 'paid', 'shipped']}
restored = order_from_dict(saved)
print(restored.deliver(), restored.history)          # Output: package delivered ['new', 'paid', 'shipped', 'delivered']
# State classes stateless (koi instance data nahi) hone se naye object se bhi kaam chalta.


# ============================================================
# 6. State vs Strategy
# ============================================================

# | Point             | State                                    | Strategy                                  |
# |-------------------|------------------------------------------|-------------------------------------------|
# | Maqsad            | Behaviour STATE ke hisaab se badalna     | Algorithm SWAP (ek kaam ke kai tareeke)   |
# | Kaun badalta      | Context/States khud (transition)         | CLIENT strategy chunta                    |
# | States/Strategies ek-doosre ko | States jaanti (next state)  | Strategies ek-doosre ko nahi jaanti       |
# | Kitni baar badla  | Baar-baar (lifecycle)                    | Aam taur par ek baar set (ya kabhi-kabhi) |
# | Context ko pata   | State badalti rehti (hidden)             | Strategy bahar se di                      |
# | Interface         | State-dependent actions (pay, ship...)   | Ek algorithm (calculate)                  |
# | Example           | Order lifecycle, TCP, traffic light      | sorted(key=), payment method, shipping    |
#
# Ek line: Strategy = "tareeka CHUNO" (client). State = "halat ke hisaab se KHUD badlo" (object).
#
# Same structure, alag intent: dono me Context HAS-A (State|Strategy) interface aur delegate karta.
# Test: "kya objects ek-doosre ko trigger karke agla object set karte hain (transition)?" haan -> State.

# Side by side code:
class PlayerStrategyCtx:                             # Strategy: client volume curve chunta, badalta nahi khud
    def __init__(self, curve): self.curve = curve
    def volume(self, level): return self.curve(level)

print(PlayerStrategyCtx(lambda x: x).volume(5), PlayerStrategyCtx(lambda x: x * 2).volume(5))    # Output: 5 10

class Light2:                                        # State: khud transition (client "next" bolta, kaunsa state nahi)
    def __init__(self): self.state = "red"
    def next(self): self.state = {"red": "green", "green": "yellow", "yellow": "red"}[self.state]; return self.state

lt = Light2()
print([lt.next() for _ in range(4)])                 # Output: ['green', 'yellow', 'red', 'green']


# ============================================================
# 7. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 7.1 Order lifecycle, TCP, traffic light, vending machine
# ------------------------------------------------------------
# Upar 3.1, 3.3, 4.2, 4.3 me.

# ------------------------------------------------------------
# 7.2 Circuit breaker (CLOSED / OPEN / HALF_OPEN)
# ------------------------------------------------------------
# Microservices me: baar-baar fail hone wali service ko kuch der call mat karo (cascading failure se bachav).
#   CLOSED    : normal, calls chalti; failures gini jati
#   OPEN      : failures threshold par pahunche; calls turant reject (fail-fast); timeout tak
#   HALF_OPEN : timeout ke baad ek test call; success to CLOSED, fail to wapas OPEN
class CBState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

class CircuitOpenError(Exception):
    pass

class CircuitBreaker:
    def __init__(self, threshold=3, reset_timeout=10, clock=None):
        self.threshold, self.reset_timeout = threshold, reset_timeout
        self.clock = clock or (lambda: 0)
        self.state, self.failures, self.opened_at = CBState.CLOSED, 0, None

    def call(self, fn, *args):
        if self.state == CBState.OPEN:
            if self.clock() - self.opened_at >= self.reset_timeout:
                self.state = CBState.HALF_OPEN                  # timeout poora: ek test call allow
            else:
                raise CircuitOpenError("circuit open: call roka")
        try:
            result = fn(*args)
        except Exception:
            self._on_failure()
            raise
        self._on_success()
        return result

    def _on_failure(self):
        self.failures += 1
        if self.state == CBState.HALF_OPEN or self.failures >= self.threshold:
            self.state, self.opened_at = CBState.OPEN, self.clock()

    def _on_success(self):
        self.failures, self.state = 0, CBState.CLOSED

now = [0.0]
healthy = {"up": False}
def service(x):
    if not healthy["up"]:
        raise ConnectionError("service down")
    return f"ok {x}"

cb = CircuitBreaker(threshold=3, reset_timeout=10, clock=lambda: now[0])
results = []
for i in range(5):
    try:
        results.append(cb.call(service, i))
    except ConnectionError:
        results.append(f"fail({cb.state.value})")
    except CircuitOpenError:
        results.append("rejected")
print(results)
# Output: ['fail(closed)', 'fail(closed)', 'fail(open)', 'rejected', 'rejected']
# 3 failures par OPEN; baad ki 2 calls service tak gayi hi nahi (fail-fast).

now[0] = 11.0                                        # 11 sec baad (timeout 10)
healthy["up"] = True                                 # service theek ho gayi
print(cb.call(service, "x"), cb.state.value)         # Output: ok x closed        (HALF_OPEN test call safal -> CLOSED)
healthy["up"] = False
for _ in range(3):
    try: cb.call(service, 1)
    except ConnectionError: pass
print(cb.state.value)                                # Output: open
now[0] = 25.0
try:
    cb.call(service, 1)                              # HALF_OPEN test, par service down -> wapas OPEN
except ConnectionError:
    print("half-open test fail:", cb.state.value)    # Output: half-open test fail: open
# (Libraries: pybreaker, tenacity, resilience4j, Hystrix, Polly.)

# ------------------------------------------------------------
# 7.3 Media player, document workflow, game character
# ------------------------------------------------------------
# Media player (State classes): same button, alag state me alag
class PlayerState(ABC):
    @abstractmethod
    def play_pause(self, p): ...
    @abstractmethod
    def stop(self, p): ...

class Stopped(PlayerState):
    def play_pause(self, p): p.state = Playing(); return "playing"
    def stop(self, p): return "already stopped"
class Playing(PlayerState):
    def play_pause(self, p): p.state = Paused(); return "paused"
    def stop(self, p): p.state = Stopped(); return "stopped"
class Paused(PlayerState):
    def play_pause(self, p): p.state = Playing(); return "resumed"
    def stop(self, p): p.state = Stopped(); return "stopped"

class MediaPlayer:
    def __init__(self): self.state = Stopped()
    def play_pause(self): return self.state.play_pause(self)
    def stop(self): return self.state.stop(self)

mp = MediaPlayer()
print([mp.play_pause(), mp.play_pause(), mp.play_pause(), mp.stop(), mp.stop()])
# Output: ['playing', 'paused', 'resumed', 'stopped', 'already stopped']

# Game character: Idle / Running / Jumping, input ka matlab state par depend
class CharState(ABC):
    @abstractmethod
    def handle(self, ch, key): ...
class Idle(CharState):
    def handle(self, ch, key):
        if key == "right": ch.state = Running(); return "start running"
        if key == "space": ch.state = Jumping(); return "jump"
        return "idle"
class Running(CharState):
    def handle(self, ch, key):
        if key == "space": ch.state = Jumping(); return "running jump"
        if key == "none": ch.state = Idle(); return "stop"
        return "running"
class Jumping(CharState):
    def handle(self, ch, key):
        if key == "land": ch.state = Idle(); return "landed"
        return "in air (input ignored)"
class Character:
    def __init__(self): self.state = Idle()
    def press(self, key): return self.state.handle(self, key)

hero = Character()
print([hero.press(k) for k in ["right", "space", "right", "land", "none"]])
# Output: ['start running', 'running jump', 'in air (input ignored)', 'landed', 'idle']
# "right" Idle me running, Jumping me ignore: input same, behaviour state ka.

# ------------------------------------------------------------
# 7.4 Aur jagah jahan State dikhta hai
# ------------------------------------------------------------
#   - Systems/Networking: TCP connection states, HTTP/2 stream states, TLS handshake, OS process states
#                         (new/ready/running/waiting/terminated), thread states
#   - Business workflows: order, loan application, ticket (open/in progress/resolved/closed), document approval,
#                         user account (pending/active/suspended), payment (pending/captured/refunded)
#   - UI: button (normal/hover/pressed/disabled), form wizard steps, media player, modal open/closed
#   - Games: character AI/animation state machines, game states (menu/playing/paused/game over), Unity Animator
#   - Parsers/compilers: lexer/tokenizer states, regex engines (DFA/NFA), protocol parsers
#   - Embedded/hardware: traffic lights, elevators, vending machines, washing machines
#   - Libraries: transitions, python-statemachine, django-fsm, XState (JS), AWS Step Functions, Temporal workflows
#   - Resilience: circuit breaker, retry policies (backoff states)
#
# Python std lib: asyncio Future states (PENDING/CANCELLED/FINISHED), http.client states, threading, enum.Flag,
# zipfile/tarfile modes. asyncio.Future (ASLI): state transitions pending -> finished
import asyncio

async def future_states():
    fut = asyncio.get_running_loop().create_future()
    before = (fut.done(), fut.cancelled())
    fut.set_result(7)
    after = (fut.done(), fut.cancelled(), fut.result())
    try:
        fut.set_result(8)                            # finished state me dobara set invalid
    except asyncio.InvalidStateError:
        err = "InvalidStateError"
    return before, after, err

print(asyncio.run(future_states()))                  # Output: ((False, False), (True, False, 7), 'InvalidStateError')


# ============================================================
# 8. Pitfalls (state explosion, shared state, concurrency)
# ============================================================

# --- 8.1 State explosion: states x actions ki classes/entries ka jaal ---
# 10 states x 8 actions = 80 behaviours. Default (invalid) base class se bachaya (3.1); table-driven (4.2) me
# sirf VALID transitions likhne padte. Hierarchical states (parent state ka behaviour inherit) ya sub-machine se.

# --- 8.2 Stateful ConcreteState ko share karna ---
# State objects me instance data (e.g. attempts) ho to ek instance kai Contexts me share na karo.
# Stateless states = shared singleton (ek hi instance, Flyweight, file 41) safe:
class StatelessOn:
    def toggle(self, ctx): ctx.state = OFF; return "off"
class StatelessOff:
    def toggle(self, ctx): ctx.state = ON; return "on"
ON, OFF = StatelessOn(), StatelessOff()              # shared instances
class Switch:
    def __init__(self): self.state = OFF
    def toggle(self): return self.state.toggle(self)
s1, s2 = Switch(), Switch()
print(s1.toggle(), s1.toggle(), s2.toggle())         # Output: on off on        (do Contexts, shared states, mix nahi)

# --- 8.3 Concurrency: do threads ek saath transition ---
# State change check-then-act hota (pay: new? -> paid): race ho sakta (double pay). Lock lagao ya DB me
# atomic update ("UPDATE orders SET state='paid' WHERE id=? AND state='new'" aur rows_affected check).
import threading
class SafeOrder(Order):
    def __init__(self): super().__init__(); self._lock = threading.Lock()
    def pay(self):
        with self._lock:                             # check aur transition ek saath (atomic)
            return super().pay()

so = SafeOrder()
results = []
def try_pay():
    try: results.append(so.pay())
    except InvalidTransition: results.append("rejected")
threads = [threading.Thread(target=try_pay) for _ in range(5)]
for t in threads: t.start()
for t in threads: t.join()
print(sorted(results))                               # Output: ['payment received', 'rejected', 'rejected', 'rejected', 'rejected']

# --- 8.4 Terminal states aur unreachable states ---
# Table se check: kaun se states se bahar jaana mumkin nahi (terminal), kaun se kabhi reach nahi hote (dead states).
def analyze(transitions, initial):
    states = {s for (s, _) in transitions} | {(d[0] if isinstance(d, tuple) else d) for d in transitions.values()}
    sources = {s for (s, _) in transitions}
    reachable, frontier = {initial}, [initial]
    while frontier:
        cur = frontier.pop()
        for (s, _), d in transitions.items():
            d = d[0] if isinstance(d, tuple) else d
            if s == cur and d not in reachable:
                reachable.add(d); frontier.append(d)
    return sorted(x.name for x in states - sources), sorted(x.name for x in states - reachable)

print(analyze(DOC_FLOW, Doc.DRAFT))                  # Output: (['ARCHIVED'], [])      (ARCHIVED terminal; sab reachable)


# ============================================================
# 9. UML diagram
# ============================================================

#      +----------------------+   state    +----------------------+
#      |       Context        |----------->|  <<interface>>       |
#      +----------------------+            |  State               |
#      | - state: State       |            +----------------------+
#      | + request()          |            | + handle(context)    |
#      |    state.handle(self)|            +----------------------+
#      | + setState(s)        |                      ^
#      +----------------------+            +---------+---------+
#                  ^                +------------------+ +------------------+
#                  |                | ConcreteStateA   | | ConcreteStateB   |
#                  |                +------------------+ +------------------+
#                  |                | handle(ctx):     | | handle(ctx):     |
#                  +----------------|   ctx.setState(B)| |   ctx.setState(A)|
#                   (transition)    +------------------+ +------------------+
#
# Mermaid:
mermaid_state = """
classDiagram
    class Context {
        -state: State
        +request()
        +setState(s)
    }
    class State {
        <<interface>>
        +handle(context)
    }
    class ConcreteStateA {
        +handle(context)
    }
    class ConcreteStateB {
        +handle(context)
    }
    Context o--> State : delegates
    State <|.. ConcreteStateA
    State <|.. ConcreteStateB
    ConcreteStateA ..> Context : setState(B)
    ConcreteStateB ..> Context : setState(A)
"""
print(mermaid_state.strip().splitlines()[0])         # Output: classDiagram

# Flow:  context.request() -> state.handle(context) -> (state ka behaviour) -> context.setState(next)
#        agli request nayi state se handle hoti


# ============================================================
# 10. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. if-elif ka jungle khatam: har state ka behaviour ek class/entry me
#   2. Open/Closed: naya state = nayi class/entry, baaki nahi badla
#   3. Valid transitions ek jagah dikhte (state class ya table), invalid ko rokna aasan
#   4. State-specific code ek jagah (cohesion), testing per state aasan
#   5. Context simple (delegate)
#   6. Table-driven: diagram/validation/config se, dynamic aasan
#   7. States stateless ho to shared (memory bachat)
#
# --- Nuksan ---
#   1. Classes ki ginti badhti (har state ek class): chhote machine me over-engineering
#   2. Transition logic kai classes me bikhra (poora naksha ek nazar me nahi: table/diagram banao)
#   3. States ek-doosre ko jaanti (coupling) jab state khud transition set kare
#   4. Context aur States ka tight relation (Context ke attributes states ko dikhane padte)
#   5. State persistence/serialization ka jhamela (naam se registry)
#   6. Concurrency: check-then-transition race
#   7. State explosion (states x actions) ya hierarchical states ki zarurat
#
# --- Kab USE karein ---
#   [ok] Object ka behaviour uski state par bahut depend karta (lifecycle) aur states badalti rehti
#   [ok] Bahut saari state-based if-elif/switch har method me
#   [ok] Naye states aate rehne wale hain, valid transitions ka saaf naksha chahiye
#   [ok] Workflow/protocol/game/UI state machine
#
# --- Kab NAHI karein ---
#   [x] 2-3 state, 1-2 action: simple if / Enum + dict kaafi
#   [x] State ek baar set hoti, badalti nahi (client chunta) -> Strategy
#   [x] Sirf data field hai (status) bina behaviour badlav -> Enum field
#   [x] Bahut zyada states aur transitions (30+): library (transitions/XState) ya table + diagram
#   [x] Algorithm ka skeleton fix, steps alag -> Template Method


# ============================================================
# 11. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. State aur Strategy ko ek samajhna (khud transition vs client chunta)
#   2. Context me hi if-elif (state check) rakh ke State classes ka matlab khatam
#   3. Invalid transitions silently ignore karna (bug chhupta): exception ya explicit False + log
#   4. Terminal state se bahar nikalne ka rasta (delivered -> shipped): table se validate
#   5. Stateful ConcreteState ko kai Contexts me share karna (data mix)
#   6. Check-then-transition race (double pay): lock / atomic DB update
#   7. State ko DB me object ki jagah naam se na rakhna (serialization problem): registry/Enum value
#   8. Context ko poora internals dikhana (states ko sab chhune dena)
#   9. Bahut chhoti state machine ke liye 8 classes (Enum + dict kaafi)
#  10. Transition logic ka diagram na rakhna (kisi ko poora naksha pata nahi)
#  11. Entry/exit actions ko transition me bikhera hua rakhna (on_enter/on_exit hooks)
#  12. State me Context ka concrete type par depend (state reuse nahi)
#
# Interview Q&A:
#   Q1. State pattern kya hai?
#       A: Object ka behaviour uski internal state ke hisaab se badalna: har state ek alag class/object, Context
#          current state ko delegate karta aur state transition set karti.
#
#   Q2. State aur Strategy me farak?
#       A: Structure same. Strategy: client bahar se algorithm chunta, strategies ek-doosre ko nahi jaanti.
#          State: object khud (states ke zariye) state badalta, states ek-doosre (next) ko jaanti, lifecycle.
#
#   Q3. Transition kaun decide kare?
#       A: State khud (GoF), Context, ya data table (table-driven FSM). Table naksha ek jagah deta, State
#          class behaviour-heavy cases me behtar.
#
#   Q4. Python me State ke tareeke?
#       A: State classes (Context+State), Enum + dict dispatch, functions as states, __class__ switching,
#          libraries (transitions, python-statemachine, django-fsm).
#
#   Q5. FSM me guard aur entry/exit action kya?
#       A: Guard = transition ki shart (condition). Entry/exit action = state me aate/jate waqt chalne wala code.
#
#   Q6. State explosion kaise handle karein?
#       A: Default invalid base, table-driven machine, hierarchical states, sub-machines, library.
#
#   Q7. State ko DB me kaise rakhein?
#       A: Naam/Enum value store karo; load par registry se State object banao (state classes stateless rakho).
#
#   Q8. Concurrency issue?
#       A: Check-then-transition race (double pay): lock ya atomic DB update (WHERE state='new').
#
#   Q9. Real-world examples?
#       A: TCP states, order/ticket/document workflows, traffic light, vending machine, media player, game character,
#          circuit breaker, asyncio.Future.
#
#   Q10. State aur Flyweight/Singleton ka rishta?
#        A: Stateless ConcreteStates ko shared singleton (Flyweight) bana sakte (memory bachat, naye object nahi).
#
#   Q11. State aur Template Method?
#        A: Template Method skeleton fix, steps subclass (class-time). State behaviour runtime me state ke hisaab se
#           badalta.
#
#   Q12. State SOLID ka kaun sa principle follow karta hai?
#        A: OCP (naya state bina Context badle), SRP (har state ka behaviour alag), polymorphism se conditionals hatana.


# ============================================================
# Quick Comparison
# ============================================================

# State           -> object KHUD state ke hisaab se behaviour badalta (transitions)
# Strategy        -> CLIENT algorithm chunta (swap)
# Template Method -> skeleton base me, steps subclass me (class-time)
# Command         -> request ko object
# Memento         -> state ka snapshot (restore)
# Enum field      -> sirf label, behaviour nahi
#
# State = "traffic light: red -> green -> yellow"


# ============================================================
# Quick Revision
# ============================================================

# State
#     -> behaviour state ke hisaab se; Context + State classes; Context delegate, state transition set kare
#
# Participants
#     -> Context, State, ConcreteState
#
# Transition
#     -> state khud / Context / table-driven FSM (guards, entry/exit actions)
#
# Python
#     -> State classes, Enum + dict, functions as states, __class__ switch, transitions library, persist by name
#
# Dhyan
#     -> invalid transitions error, stateful state share mat karo, race (lock/atomic), state explosion, diagram rakho
#
# Real-world
#     -> order lifecycle, TCP, traffic light, vending machine, circuit breaker, media player, game character
#
# vs Strategy
#     -> khud badlo vs client chune
#
# Principles
#     -> OCP, SRP, polymorphism over conditionals


# ============================================================
# Easy Memory Trick
# ============================================================

# State          -> "TRAFFIC LIGHT: HALAT KE HISAAB SE BEHAVIOUR"
# Context        -> "DELEGATE KARTA, IF-ELIF NAHI"
# Transition     -> "STATE KHUD AGLA STATE SET KARTI"
# vs Strategy    -> "STATE KHUD BADLE, STRATEGY CLIENT CHUNE"
# Table FSM      -> "NAKSHA EK DICT ME"
# Guard          -> "SHART PURI TO TRANSITION"
# Persist        -> "NAAM SAVE KARO, REGISTRY SE WAPAS"
# Race           -> "CHECK + TRANSITION = LOCK"
