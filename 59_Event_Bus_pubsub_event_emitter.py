# Behavioral Pattern (extra): Event Bus / Publish-Subscribe / Event Emitter

# Intent (maqsad):
#   Publishers EVENTS (ya messages) ek beech ke BUS/BROKER par PUBLISH karte hain; Subscribers apni dilchaspi ke
#   TOPICS/EVENT TYPES ko SUBSCRIBE karte hain. Publisher ko pata nahi kaun sun raha hai, Subscriber ko pata nahi
#   kisne bheja: dono sirf bus ko jaante hain. Isse components bahut zyada DECOUPLED ho jate hain.
#   Matlab: "order place hua" ek event ban gaya. Email, inventory, analytics, loyalty points: sab us event ko suneinge,
#   OrderService ko in sab ka naam bhi nahi pata. Naya subscriber add karna = OrderService ko chhue bina.
#
# Real life: Radio station. Station (publisher) ek frequency (topic) par gaana bajata hai; kitne log sun rahe hain
# station ko nahi pata. Jo sunna chahe frequency tune kare (subscribe), chhodna ho to band kare. Ya: akhbar ki alag
# alag sections ki subscription, WhatsApp Channels, YouTube notification bell, society ka notice board.
#
# Observer = subject apne observers ko seedha jaanta hai (list rakhta). Pub-Sub/Event Bus = beech me BROKER, publisher
# aur subscriber ek-doosre ko nahi jaante (aur async/distributed ho sakta). Mediator = rules wala central coordinator.

'''
  1. Intent aur Problem (direct calls, tight coupling)
  2. Structure (Event, Publisher, Event Bus / Broker, Subscriber, Topic)
  3. In-process Event Bus
     3.1 Topic based bus (subscribe, publish, unsubscribe, wildcard)
     3.2 Typed events (dataclass) + inheritance
     3.3 Handler error isolation, priority, event-loop guard
  4. Observer vs Pub-Sub vs Mediator
  5. Event Emitter (Node.js style): on / once / off / emit
  6. Async Event Bus
     6.1 asyncio.gather (concurrent handlers)
     6.2 Queue + background worker (publisher block nahi hota)
  7. Delivery guarantees
     7.1 At-most-once vs at-least-once vs exactly-once
     7.2 Retry + Dead Letter Queue
     7.3 Idempotent consumer (duplicate se bachav)
     7.4 Ordering
  8. Event Store aur Replay (event sourcing)
  9. Domain Events + Outbox pattern (transaction ke saath, sqlite asli)
  10. Thread safety, weak subscribers, threading.Event
  11. Real-world examples (Kafka, RabbitMQ, Redis, SNS/SQS, Redux, DOM, Django signals, blinker)
  12. UML diagram
  13. Fayde-Nuksan, kab use karein / kab nahi
  14. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: OrderService har dusre module ko seedha bulata ---
class EmailBad:
    def __init__(self): self.sent = []
    def send(self, order_id): self.sent.append(order_id)
class InventoryBad:
    def __init__(self): self.reserved = []
    def reserve(self, order_id): self.reserved.append(order_id)
class AnalyticsBad:
    def __init__(self): self.events = []
    def track(self, name): self.events.append(name)

class OrderServiceBad:
    def __init__(self, email, inventory, analytics):
        self.email, self.inventory, self.analytics = email, inventory, analytics     # sabke naam pata
    def place_order(self, order_id):
        self.inventory.reserve(order_id)
        self.email.send(order_id)
        self.analytics.track("order_placed")
        # Loyalty points chahiye? Fraud check? Slack alert? Har ek ke liye ye class badlo.
        return f"order {order_id} placed"

email_b, inv_b, an_b = EmailBad(), InventoryBad(), AnalyticsBad()
print(OrderServiceBad(email_b, inv_b, an_b).place_order(1))       # Output: order 1 placed
print(email_b.sent, inv_b.reserved, an_b.events)                  # Output: [1] [1] ['order_placed']

# NUKSAN:
# 1. Tight coupling: OrderService email/inventory/analytics ke concrete classes ko jaanta
# 2. Naya listener (loyalty points) = OrderService me change (OCP toota), constructor lamba
# 3. Ek listener fail (email down) to poora place_order fail, ya har jagah try/except
# 4. Order ka core kaam (order banana) side-effects (notifications) se ghul-mil gaya (SRP toota)
# 5. Services alag process/machine me hon to seedha call mushkil (network, retry)
# 6. Test: place_order test karne ke liye 3 fake dependencies
#
# Chahiye: OrderService sirf "OrderPlaced" event announce kare. Jise chahiye wo sune. Naya listener = bus par ek subscribe.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Event / Message    : kya hua (data: order_id, total, time). Aam taur par immutable.
#   Publisher          : event publish karta (OrderService). Subscribers ko nahi jaanta.
#   Event Bus / Broker : beech ka hub: subscriptions rakhta, event ko sahi subscribers tak pahunchata (routing).
#   Subscriber         : bus par topic/event type subscribe karta aur handler chalata (Email, Inventory).
#   Topic / Channel    : event ki category ("order.placed", "payment.*") ya event ki class (OrderPlaced).
#
# Flow:  subscriber.subscribe("order.placed", handler) ... publisher.publish("order.placed", data) -> bus -> handlers
#
# Kuncha: Publisher aur Subscriber ek-doosre ko NAHI jaante: sirf bus aur event ka contract. Many-to-many, async,
#         distributed possible. (Observer me subject observers ko seedha jaanta.)


# ============================================================
# 3. In-process Event Bus
# ============================================================

import fnmatch
from collections import defaultdict
from dataclasses import dataclass, field

# ------------------------------------------------------------
# 3.1 Topic based bus (subscribe, publish, unsubscribe, wildcard)
# ------------------------------------------------------------
class EventBus:
    def __init__(self):
        self._subs = []                                   # [(pattern, priority, order, handler)]
        self._order = 0
        self.errors = []                                  # handler ke errors (3.3)

    def subscribe(self, pattern, handler=None, priority=0):
        def register(fn):
            self._order += 1
            self._subs.append((pattern, priority, self._order, fn))
            return fn
        return register(handler) if handler else register          # decorator ya direct

    def unsubscribe(self, handler):
        self._subs = [s for s in self._subs if s[3] is not handler]

    def publish(self, topic, **payload):
        # matching subscribers: priority (zyada pehle), phir subscribe order
        matched = sorted((s for s in self._subs if fnmatch.fnmatch(topic, s[0])),
                         key=lambda s: (-s[1], s[2]))
        for _, _, _, handler in matched:
            try:
                handler(topic, **payload)
            except Exception as e:                       # ek handler fail: baaki chalein (3.3)
                self.errors.append((topic, getattr(handler, "__name__", "?"), type(e).__name__))
        return len(matched)

bus = EventBus()
log = []

@bus.subscribe("order.placed")
def send_email(topic, order_id, total): log.append(f"email: order {order_id} confirmed")

@bus.subscribe("order.*")                                 # wildcard: order.placed, order.cancelled...
def update_inventory(topic, **p): log.append(f"inventory: handle {topic} #{p['order_id']}")

@bus.subscribe("*")                                       # sab events
def analytics(topic, **p): log.append(f"analytics: {topic}")

class OrderService:                                       # Publisher: bus ke alawa kisi ko nahi jaanta
    def __init__(self, bus): self.bus = bus
    def place_order(self, order_id, total):
        # ... order DB me save ...
        n = self.bus.publish("order.placed", order_id=order_id, total=total)
        return f"order {order_id} placed ({n} listeners)"

svc = OrderService(bus)
print(svc.place_order(1, 500))                            # Output: order 1 placed (3 listeners)
print(log)
# Output: ['email: order 1 confirmed', 'inventory: handle order.placed #1', 'analytics: order.placed']

# Naya listener (loyalty points): OrderService ko chhue bina
points = {}
@bus.subscribe("order.placed")
def loyalty(topic, order_id, total): points[order_id] = int(total // 100)

log.clear()
svc.place_order(2, 750)
print(points, len(log))                                   # Output: {2: 7} 3
bus.publish("order.cancelled", order_id=2)
print(log[-2:])                                           # Output: ['inventory: handle order.cancelled #2', 'analytics: order.cancelled']
# email aur loyalty "order.cancelled" par nahi chale (pattern match nahi). Publisher ne nahi jaana kaun kaun sun raha.

bus.unsubscribe(loyalty)                                  # unsubscribe
points.clear()
svc.place_order(3, 900)
print(points)                                             # Output: {}

# ------------------------------------------------------------
# 3.2 Typed events (dataclass) + inheritance
# ------------------------------------------------------------
# String topics me typos ka darr; dataclass events + type-based subscribe: IDE/type-checker madad, schema saaf.
# Base class par subscribe = saare subtypes ke events (audit/logging ke liye).
@dataclass(frozen=True)
class DomainEvent:
    pass

@dataclass(frozen=True)
class OrderPlaced(DomainEvent):
    order_id: int
    total: int

@dataclass(frozen=True)
class OrderCancelled(DomainEvent):
    order_id: int
    reason: str

@dataclass(frozen=True)
class PaymentFailed(DomainEvent):
    order_id: int

class TypedBus:
    def __init__(self): self._handlers = defaultdict(list)
    def subscribe(self, event_type, handler):
        self._handlers[event_type].append(handler)
        return handler
    def publish(self, event):
        count = 0
        for cls in type(event).__mro__:                   # event ki class + uske parents (DomainEvent tak)
            for h in list(self._handlers.get(cls, [])):
                h(event); count += 1
        return count

tbus = TypedBus()
seen = []
tbus.subscribe(OrderPlaced, lambda e: seen.append(f"billing: invoice for #{e.order_id} Rs{e.total}"))
tbus.subscribe(OrderCancelled, lambda e: seen.append(f"refund #{e.order_id} ({e.reason})"))
tbus.subscribe(DomainEvent, lambda e: seen.append(f"audit: {type(e).__name__}"))       # sab events

print(tbus.publish(OrderPlaced(7, 1200)))                 # Output: 2         (OrderPlaced handler + DomainEvent audit)
print(tbus.publish(OrderCancelled(7, "customer request")))    # Output: 2
print(tbus.publish(PaymentFailed(8)))                     # Output: 1         (sirf audit)
print(seen)
# Output: ['billing: invoice for #7 Rs1200', 'audit: OrderPlaced', 'refund #7 (customer request)',
#          'audit: OrderCancelled', 'audit: PaymentFailed']
# Event ek typed, immutable object (frozen dataclass): fields ka contract saaf, typos nahi.

# ------------------------------------------------------------
# 3.3 Handler error isolation, priority, event-loop guard
# ------------------------------------------------------------
bus2 = EventBus()
order_of_calls = []

@bus2.subscribe("task.done", priority=0)
def normal(topic, **p): order_of_calls.append("normal")

@bus2.subscribe("task.done", priority=10)                 # zyada priority: pehle
def urgent(topic, **p): order_of_calls.append("urgent")

@bus2.subscribe("task.done", priority=5)
def buggy(topic, **p): raise RuntimeError("handler me bug")

@bus2.subscribe("task.done", priority=-5)
def last(topic, **p): order_of_calls.append("last")

print(bus2.publish("task.done"))                          # Output: 4
print(order_of_calls)                                     # Output: ['urgent', 'normal', 'last']     (buggy ne baaki nahi roke)
print(bus2.errors)                                        # Output: [('task.done', 'buggy', 'RuntimeError')]
# Ek subscriber ka bug publisher aur baaki subscribers ko nahi girata. (Errors ko log/dead-letter me bhejo, chupao mat.)

# Event loop: handler wahi event dobara publish kare to infinite recursion. Depth guard.
class GuardedBus(EventBus):
    MAX_DEPTH = 5
    def __init__(self):
        super().__init__(); self._depth = 0
    def publish(self, topic, **payload):
        if self._depth >= self.MAX_DEPTH:
            raise RuntimeError(f"event loop: {topic} bahut nested publish")
        self._depth += 1
        try:
            return super().publish(topic, **payload)
        finally:
            self._depth -= 1

gbus = GuardedBus()
calls = []
@gbus.subscribe("ping")
def ping_handler(topic, **p):
    calls.append(1)
    gbus.publish("ping")                                  # khud ko dobara trigger: loop

gbus.publish("ping")
print(len(calls), gbus.errors[-1][2])                     # Output: 5 RuntimeError         (guard ne chain roki, error capture hua)
# Event-driven design ka khatra: A event -> B handler -> B event -> A handler -> ... cycle. Guard/design se bachna.


# ============================================================
# 4. Observer vs Pub-Sub vs Mediator
# ============================================================

# | Point              | Observer                               | Pub-Sub / Event Bus                       | Mediator                               |
# |--------------------|----------------------------------------|-------------------------------------------|----------------------------------------|
# | Beech me kaun      | Koi nahi (subject seedha observers ko) | BROKER/bus (topic ya event type)          | Mediator (rules wala coordinator)      |
# | Knowledge          | Subject observers ko (interface se) jaanta | Publisher aur Subscriber ek-doosre ko nahi| Colleagues mediator ko jaante          |
# | Coupling           | Subject <-> observer interface         | Dono sirf bus/event contract se (kam)     | Colleagues <-> mediator                |
# | Routing            | Sab observers ko                       | TOPIC/type ke hisaab se filter            | Mediator ke rules se (kisko kya)       |
# | Logic kahan        | Har observer me                        | Har subscriber me                         | Mediator me (centralized)              |
# | Sync/async         | Aksar sync, ek process                 | Sync/async, queue, distributed (Kafka)    | Aksar sync, ek process                 |
# | Delivery           | Direct call (guarantee: turant)        | Guarantees (at-least-once), retry, replay | Direct call                            |
# | Scale              | Chhota (ek object)                     | Bada (kai services/machines)              | Chhota/medium                          |
# | Example            | Button click listeners, Django signal  | Kafka, RabbitMQ, SNS, Redux, DOM events   | Chat room, ATC, dialog controller      |
#
# Ek line: Observer = "subject seedha sabko batata". Pub-Sub = "beech me notice board/radio: publisher aur sunne wale
# ek-doosre ko nahi jaante". Mediator = "tower rules ke saath faisla karta".
#
# Pub-Sub ko Observer ka "decoupled, topic-based, aksar async" version samjho; Event Bus ko Mediator ka rules-rahit,
# routing-only version. Observer chhote in-process kaam ke liye, Pub-Sub bade/loosely-coupled/distributed system ke liye.


# ============================================================
# 5. Event Emitter (Node.js style): on / once / off / emit
# ============================================================

# Event Emitter = object ka apna chhota bus: `emitter.on("event", handler)`, `emitter.emit("event", ...)`.
# (File 47 me detail: yahan namespaces aur 'error' event ke saath.)
class Emitter:
    def __init__(self):
        self._handlers = defaultdict(list)

    def on(self, event, handler=None):
        def register(fn):
            self._handlers[event].append(fn)
            return fn
        return register(handler) if handler else register

    def once(self, event, handler):
        def wrapper(*a, **k):
            self.off(event, wrapper)
            return handler(*a, **k)
        return self.on(event, wrapper)

    def off(self, event, handler):
        if handler in self._handlers[event]:
            self._handlers[event].remove(handler)

    def emit(self, event, *args, **kwargs):
        handlers = list(self._handlers.get(event, []))
        if not handlers and event == "error":             # Node jaisa: 'error' ka koi listener nahi to raise
            raise args[0] if args and isinstance(args[0], Exception) else RuntimeError("unhandled error event")
        for h in handlers:
            h(*args, **kwargs)
        return bool(handlers)                             # kisi ne suna? (Node: emit true/false)

class Downloader(Emitter):                                # class khud emitter (inheritance) ya ek emitter rakhe (composition)
    def run(self, chunks):
        self.emit("start", len(chunks))
        for i, c in enumerate(chunks, 1):
            self.emit("progress", i, len(chunks))
        self.emit("done", "".join(chunks))

dl = Downloader()
events = []
dl.on("start", lambda n: events.append(f"start {n}"))
dl.on("progress", lambda i, n: events.append(f"{i}/{n}"))
dl.once("done", lambda data: events.append(f"done {data}"))
dl.run(["a", "b", "c"])
dl.run(["x"])                                             # 'done' once tha: dusri baar nahi chalega
print(events)                                             # Output: ['start 3', '1/3', '2/3', '3/3', 'done abc', 'start 1', '1/1']
print(dl.emit("nobody_listens"))                          # Output: False
try:
    dl.emit("error", ValueError("download fail"))         # 'error' ka koi listener nahi: raise
except ValueError as e:
    print("unhandled error event:", e)                    # Output: unhandled error event: download fail
dl.on("error", lambda e: events.append(f"handled {e}"))
dl.emit("error", ValueError("retry"))
print(events[-1])                                         # Output: handled retry


# ============================================================
# 6. Async Event Bus
# ============================================================

import asyncio
import time

# ------------------------------------------------------------
# 6.1 asyncio.gather (concurrent handlers)
# ------------------------------------------------------------
class AsyncBus:
    def __init__(self):
        self._subs = defaultdict(list)
        self._queue = None
        self._worker = None
        self.processed = []

    def subscribe(self, topic, coro_handler):
        self._subs[topic].append(coro_handler)

    async def publish(self, topic, **payload):            # saare handlers concurrently, publisher intezaar kare
        handlers = self._subs.get(topic, [])
        results = await asyncio.gather(*(h(**payload) for h in handlers), return_exceptions=True)
        return [r if not isinstance(r, Exception) else f"ERR {type(r).__name__}" for r in results]

    # ------------------------------------------------------------
    # 6.2 Queue + background worker (publisher block nahi hota)
    # ------------------------------------------------------------
    def start(self):
        self._queue = asyncio.Queue()
        self._worker = asyncio.create_task(self._run())

    def publish_nowait(self, topic, **payload):           # fire-and-forget: turant return
        self._queue.put_nowait((topic, payload))

    async def _run(self):
        while True:
            topic, payload = await self._queue.get()
            try:
                await self.publish(topic, **payload)
                self.processed.append(topic)
            finally:
                self._queue.task_done()

    async def drain(self):                                # saare queued events khatam hone tak
        await self._queue.join()

    async def stop(self):
        self._worker.cancel()
        try:
            await self._worker
        except asyncio.CancelledError:
            pass

async def demo_async_bus():
    bus = AsyncBus()
    out = []

    async def send_email(order_id):
        await asyncio.sleep(0.05); out.append(f"email {order_id}"); return "email ok"
    async def update_stock(order_id):
        await asyncio.sleep(0.05); out.append(f"stock {order_id}"); return "stock ok"
    async def broken(order_id):
        await asyncio.sleep(0.01); raise ConnectionError("push service down")

    for h in (send_email, update_stock, broken):
        bus.subscribe("order.placed", h)

    # 6.1: concurrent (teeno ek saath: ~0.05s, 0.11s nahi)
    start = time.perf_counter()
    results = await bus.publish("order.placed", order_id=1)
    concurrent_time = time.perf_counter() - start

    # 6.2: queue + worker: publish_nowait turant lautta
    bus.start()
    start = time.perf_counter()
    for i in (2, 3, 4):
        bus.publish_nowait("order.placed", order_id=i)
    publish_time = time.perf_counter() - start            # sirf queue me daala
    before_drain = len(bus.processed)
    await bus.drain()
    await bus.stop()
    return results, concurrent_time < 0.12, publish_time < 0.01, before_drain, bus.processed, sorted(out)

results, fast, nonblocking, before, processed, out = asyncio.run(demo_async_bus())
print(results)                                            # Output: ['email ok', 'stock ok', 'ERR ConnectionError']
print(fast, nonblocking, before)                          # Output: True True 0
print(processed)                                          # Output: ['order.placed', 'order.placed', 'order.placed']
print(out)
# Output: ['email 1', 'email 2', 'email 3', 'email 4', 'stock 1', 'stock 2', 'stock 3', 'stock 4']
# publish_nowait ne turant return kiya (0 event process hua tab tak); baad me worker ne sab handle kiye.
# Publisher aur subscribers ki raftar alag (decoupled in time): yehi Pub-Sub ka bada fayda.


# ============================================================
# 7. Delivery guarantees
# ============================================================

# ------------------------------------------------------------
# 7.1 At-most-once vs at-least-once vs exactly-once
# ------------------------------------------------------------
#   At-most-once  : message 0 ya 1 baar (kho sakta, duplicate nahi). Fire-and-forget, UDP, Redis Pub/Sub (offline subscriber miss).
#   At-least-once : message 1 ya zyada baar (kho nahi, DUPLICATE ho sakta): ack ke baad hi hatao, retry par repeat.
#                   (Kafka/RabbitMQ/SQS default). Consumer ko IDEMPOTENT hona padta.
#   Exactly-once  : sach me ek baar: mushkil/mehenga. Practically = at-least-once + idempotent consumer (dedup).

# ------------------------------------------------------------
# 7.2 Retry + Dead Letter Queue
# ------------------------------------------------------------
# Handler fail ho to retry (limit tak); phir bhi fail to Dead Letter Queue (DLQ): baad me inspect/manual replay.
class ReliableBroker:
    def __init__(self, max_attempts=3):
        self.handlers, self.max_attempts = [], max_attempts
        self.dead_letters, self.delivered, self.attempts_log = [], [], []

    def subscribe(self, handler): self.handlers.append(handler)

    def publish(self, message):
        for h in self.handlers:
            for attempt in range(1, self.max_attempts + 1):
                try:
                    h(message)
                    self.delivered.append((h.__name__, message["id"]))
                    self.attempts_log.append((h.__name__, message["id"], attempt))
                    break
                except Exception as e:
                    if attempt == self.max_attempts:
                        self.dead_letters.append({"handler": h.__name__, "message": message, "error": type(e).__name__})

flaky_calls = {"n": 0}
def flaky_handler(msg):                                  # 2 baar fail, teesri baar chale
    flaky_calls["n"] += 1
    if flaky_calls["n"] < 3:
        raise ConnectionError("temporary")
def always_fails(msg):
    raise ValueError("bad message")
def fine(msg): pass

rb = ReliableBroker(max_attempts=3)
for h in (flaky_handler, always_fails, fine):
    rb.subscribe(h)
rb.publish({"id": "m1", "body": "hello"})
print(rb.attempts_log)                                   # Output: [('flaky_handler', 'm1', 3), ('fine', 'm1', 1)]
print(rb.dead_letters)                                   # Output: [{'handler': 'always_fails', 'message': {'id': 'm1', 'body': 'hello'}, 'error': 'ValueError'}]
# flaky: 3rd attempt par chala. always_fails: 3 koshish ke baad DLQ me (message kho nahi gaya, baad me dekh sakte).

# ------------------------------------------------------------
# 7.3 Idempotent consumer (duplicate se bachav)
# ------------------------------------------------------------
# At-least-once me same message do baar aa sakta (retry, network). Consumer processed message-ids yaad rakhe.
class IdempotentConsumer:
    def __init__(self): self.seen, self.balance = set(), 0
    def handle(self, msg):
        if msg["id"] in self.seen:
            return "duplicate ignored"
        self.balance += msg["amount"]                    # side effect sirf pehli baar
        self.seen.add(msg["id"])                         # (asli me: DB me unique constraint / processed table, same transaction)
        return "applied"

ic = IdempotentConsumer()
msgs = [{"id": "p1", "amount": 100}, {"id": "p2", "amount": 50}, {"id": "p1", "amount": 100}]     # p1 duplicate
print([ic.handle(m) for m in msgs], ic.balance)          # Output: ['applied', 'applied', 'duplicate ignored'] 150
# Bina dedup ke balance 250 (double credit) ho jata. Idempotency key (message id / order id) payments me zaruri.

# ------------------------------------------------------------
# 7.4 Ordering
# ------------------------------------------------------------
# Kai consumers/partitions ho to events ka order guarantee nahi. Ek hi entity (order #5) ke events ek hi partition/
# queue me (partition key = entity id), warna "order.shipped" "order.paid" se pehle process ho sakta.
# Kafka: partition key se per-key ordering. Mitigation: sequence number/version check (purana event ignore).
class OrderView:
    def __init__(self): self.state, self.version = None, 0
    def apply(self, event):
        if event["version"] <= self.version:            # purana/duplicate event ignore
            return "stale ignored"
        self.state, self.version = event["state"], event["version"]
        return f"-> {self.state}"

view = OrderView()
arrival = [{"version": 1, "state": "placed"}, {"version": 3, "state": "shipped"}, {"version": 2, "state": "paid"}]   # order bigda
print([view.apply(e) for e in arrival])                  # Output: ['-> placed', '-> shipped', 'stale ignored']
# version 2 (paid) late aaya: stale (shipped ke baad). Version se naya state hi rakha. (Real: buffer/reorder ya partition.)


# ============================================================
# 8. Event Store aur Replay (event sourcing)
# ============================================================

# Events ko APPEND-ONLY store me rakho (log): naya subscriber/projection purane events REPLAY karke state bana le.
# (Kafka log retention, event sourcing, database WAL.) State = events ka fold.
class EventStore:
    def __init__(self): self._log = []; self._live = []
    def subscribe(self, handler, from_start=False):
        if from_start:
            for seq, e in enumerate(self._log):          # catch-up: purane events replay
                handler(seq, e)
        self._live.append(handler)
    def append(self, event):
        seq = len(self._log)
        self._log.append(event)
        for h in self._live:                             # live subscribers ko turant
            h(seq, event)
        return seq

store = EventStore()
stock = defaultdict(int)

def stock_projection(seq, e):
    if e["type"] == "added": stock[e["item"]] += e["qty"]
    elif e["type"] == "sold": stock[e["item"]] -= e["qty"]

store.subscribe(stock_projection)                        # shuru se live projection
for e in [{"type": "added", "item": "pen", "qty": 10}, {"type": "sold", "item": "pen", "qty": 3},
          {"type": "added", "item": "book", "qty": 5}]:
    store.append(e)
print(dict(stock))                                       # Output: {'pen': 7, 'book': 5}

# Baad me naya subscriber (sales report): purane events bhi replay karke seekhta
sales = defaultdict(int)
def sales_projection(seq, e):
    if e["type"] == "sold": sales[e["item"]] += e["qty"]

store.subscribe(sales_projection, from_start=True)       # replay se bhar gaya
print(dict(sales))                                       # Output: {'pen': 3}
store.append({"type": "sold", "item": "book", "qty": 2})
print(dict(sales), dict(stock))                          # Output: {'pen': 3, 'book': 2} {'pen': 7, 'book': 3}
# Plain bus (purane events nahi rakhta): naya subscriber sirf aage ke events dekhta. Event store: purana bhi replay.
# Bug fix ke baad projection dobara chalao (replay) = time travel (Memento + Command log, file 54, 48).


# ============================================================
# 9. Domain Events + Outbox pattern (transaction ke saath, sqlite asli)
# ============================================================

# Problem: DB me order save kiya aur event publish kiya: DONO atomic nahi. Event pehle publish ho gaya par DB commit
# fail (phantom event), ya commit hua par publish se pehle crash (event kho gaya). Outbox pattern: event ko BHI usi DB
# transaction me ek "outbox" table me likho; commit ke baad alag relay unhe publish kare.
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, total INTEGER)")
conn.execute("CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT, payload TEXT, sent INTEGER DEFAULT 0)")
import json

def place_order(order_id, total, fail=False):
    try:
        with conn:                                        # ek transaction: orders + outbox saath commit/rollback
            conn.execute("INSERT INTO orders VALUES (?, ?)", (order_id, total))
            conn.execute("INSERT INTO outbox (topic, payload) VALUES (?, ?)",
                         ("order.placed", json.dumps({"order_id": order_id, "total": total})))
            if fail:
                raise RuntimeError("commit se pehle crash")
        return "committed"
    except RuntimeError:
        return "rolled back"

class OutboxRelay:                                        # alag process/thread: outbox -> bus
    def __init__(self, bus): self.bus = bus
    def run_once(self):
        rows = conn.execute("SELECT id, topic, payload FROM outbox WHERE sent = 0 ORDER BY id").fetchall()
        for rid, topic, payload in rows:
            self.bus.publish(topic, **json.loads(payload))        # at-least-once: publish ke baad hi sent mark
            conn.execute("UPDATE outbox SET sent = 1 WHERE id = ?", (rid,))
        conn.commit()
        return len(rows)

outbox_bus = EventBus()
received = []
outbox_bus.subscribe("order.placed", lambda topic, order_id, total: received.append((order_id, total)))
relay = OutboxRelay(outbox_bus)

print(place_order(1, 500))                               # Output: committed
print(place_order(2, 900, fail=True))                    # Output: rolled back
print(place_order(3, 250))                               # Output: committed
print(conn.execute("SELECT id FROM orders ORDER BY id").fetchall())          # Output: [(1,), (3,)]
print(relay.run_once(), received)                        # Output: 2 [(1, 500), (3, 250)]
print(relay.run_once(), received)                        # Output: 0 [(1, 500), (3, 250)]     (dobara: kuch pending nahi)
# Order 2 rollback hua: uska event outbox me gaya hi nahi (phantom event nahi). Order 1, 3: DB aur event dono mile.
# Crash relay ke beech: sent=0 wale dobara publish (duplicate ho sakta => consumer idempotent 7.3).

# Domain events (DDD): aggregate event "raise" karta, UnitOfWork commit ke BAAD bus par publish karta:
class Aggregate:
    def __init__(self): self.events = []
    def raise_event(self, e): self.events.append(e)

class UnitOfWork:
    def __init__(self, bus): self.bus, self.aggregates = bus, []
    def commit(self, ok=True):
        if not ok:
            for a in self.aggregates: a.events.clear()   # rollback: events bhi gaye
            return "rolled back, 0 events"
        n = 0
        for a in self.aggregates:                        # commit hua: ab publish
            for e in a.events:
                self.bus.publish(e["topic"], **e["data"]); n += 1
            a.events.clear()
        return f"committed, {n} events published"

d_bus = EventBus(); d_seen = []
d_bus.subscribe("account.opened", lambda topic, owner: d_seen.append(owner))
uow = UnitOfWork(d_bus)
acct = Aggregate(); acct.raise_event({"topic": "account.opened", "data": {"owner": "amit"}}); uow.aggregates.append(acct)
print(uow.commit(ok=False), d_seen)                      # Output: rolled back, 0 events []
acct.raise_event({"topic": "account.opened", "data": {"owner": "riya"}})
print(uow.commit(ok=True), d_seen)                       # Output: committed, 1 events published ['riya']


# ============================================================
# 10. Thread safety, weak subscribers, threading.Event
# ============================================================

import threading, weakref, gc

# --- Thread-safe bus: subscribe/unsubscribe lock, publish copy par iterate ---
class SafeBus:
    def __init__(self):
        self._lock = threading.Lock()
        self._handlers = defaultdict(list)
    def subscribe(self, topic, fn):
        with self._lock:
            self._handlers[topic] = self._handlers[topic] + [fn]       # naya list (copy-on-write)
    def publish(self, topic, *a):
        with self._lock:
            handlers = self._handlers.get(topic, [])                   # snapshot (list replace hoti, mutate nahi)
        for h in handlers:
            h(*a)
        return len(handlers)

sbus = SafeBus()
hits, hit_lock = [], threading.Lock()
def make_handler(i):
    def h(*a):
        with hit_lock: hits.append(i)
    return h
threads = [threading.Thread(target=lambda i=i: sbus.subscribe("t", make_handler(i))) for i in range(8)]
for t in threads: t.start()
for t in threads: t.join()
print(sbus.publish("t"), sorted(hits))                   # Output: 8 [0, 1, 2, 3, 4, 5, 6, 7]

# --- Weak subscribers: subscriber object mare to apne aap hat jaye (memory leak se bachav, file 47) ---
class WeakBus:
    def __init__(self): self._refs = []
    def subscribe(self, bound_method): self._refs.append(weakref.WeakMethod(bound_method))
    def publish(self, *a):
        alive, called = [], 0
        for ref in self._refs:
            fn = ref()
            if fn:
                fn(*a); alive.append(ref); called += 1
        self._refs = alive
        return called

class Listener:
    def __init__(self): self.got = []
    def on_event(self, x): self.got.append(x)

wbus = WeakBus()
l1, l2 = Listener(), Listener()
wbus.subscribe(l1.on_event); wbus.subscribe(l2.on_event)
print(wbus.publish("a"))                                  # Output: 2
del l2; gc.collect()
print(wbus.publish("b"), l1.got)                          # Output: 1 ['a', 'b']        (l2 mara: bus ne hata diya, leak nahi)

# --- threading.Event: ek thread signal de, doosre wait karein (std lib ka simple pub-sub) ---
ready = threading.Event()
order = []
def waiter(name):
    ready.wait(timeout=2)
    order.append(f"{name} woke")
ws = [threading.Thread(target=waiter, args=(n,)) for n in ("w1", "w2")]
for w in ws: w.start()
order.append("publisher: set()")
ready.set()                                               # sab waiting threads ko signal
for w in ws: w.join()
print(sorted(order))                                      # Output: ['publisher: set()', 'w1 woke', 'w2 woke']


# ============================================================
# 11. Real-world examples (Kafka, RabbitMQ, Redis, SNS/SQS, Redux, DOM, Django signals, blinker)
# ============================================================

#   - Message brokers: Apache Kafka (topics, partitions, consumer groups, log retention/replay), RabbitMQ (exchanges:
#     direct/topic/fanout, queues, ack/nack, DLQ), Redis Pub/Sub (at-most-once) / Redis Streams, NATS, MQTT (IoT),
#     Google Pub/Sub, AWS SNS (fan-out) + SQS (queue), Azure Service Bus, ActiveMQ
#   - Microservices: services events publish karti (OrderPlaced), baaki services subscribe: loose coupling,
#     eventual consistency, Saga (file 48), CQRS/event sourcing
#   - Frameworks (in-process): Django signals, blinker (Flask), Spring ApplicationEventPublisher, Guava EventBus,
#     MediatR notifications (.NET), Symfony EventDispatcher, Node EventEmitter, Python pyee, PyPubSub
#   - Frontend: Redux (dispatch(action) -> store -> subscribers), Vuex/Pinia, DOM events (addEventListener,
#     dispatchEvent(new CustomEvent("x"))), RxJS Subject, window.postMessage, BroadcastChannel
#   - Desktop/Games: Qt signals/slots, Unity UnityEvent/messaging, game event managers
#   - Std lib: asyncio.Queue / asyncio.Event / Condition, queue.Queue (producer-consumer), threading.Event/Condition,
#     multiprocessing.Queue, logging (logger -> handlers), signal, atexit, selectors
#   - Cloud/DevOps: webhooks (HTTP pub-sub: GitHub -> your server), CloudWatch Events/EventBridge, S3 event
#     notifications -> Lambda, CI triggers (push event), Kubernetes watches/controllers (reconcile on events)
#   - Data: CDC (Debezium: DB changes -> Kafka), streaming (Flink/Spark Streaming), log shipping
#
# Redis pub/sub (concept):
#   import redis; r = redis.Redis()
#   p = r.pubsub(); p.subscribe("orders")                      # subscriber
#   r.publish("orders", json.dumps({"id": 1}))                 # publisher (alag process me bhi)
#   for msg in p.listen(): ...                                 # offline subscriber ne miss kiya to miss (at-most-once)
# Kafka (concept):
#   producer.send("orders", key=b"order-5", value=...)         # key se partition => per-key ordering
#   consumer = KafkaConsumer("orders", group_id="billing")     # group_id: ek group me message ek hi consumer ko
#   (alag group_id wale sab ko milta: fan-out); offsets se replay/at-least-once
# RabbitMQ topic exchange: routing key "order.placed" ko binding "order.*" / "#" se match (hamara fnmatch jaisa).
# AWS: SNS topic -> SQS queues (fan-out), Lambda subscribers; DLQ redrive.
# Browser: document.dispatchEvent(new CustomEvent("cart:add", {detail: item})); document.addEventListener("cart:add", fn).

# RabbitMQ-style topic matching: "*" = ek word, "#" = zero ya zyada words. Mini matcher:
def amqp_match(pattern, routing_key):
    import re
    regex = "^" + re.escape(pattern).replace(r"\*", r"[^.]+").replace(r"\#", r".*") + "$"
    return re.match(regex, routing_key) is not None

print(amqp_match("order.*", "order.placed"), amqp_match("order.*", "order.item.added"),
      amqp_match("order.#", "order.item.added"), amqp_match("*.placed", "order.placed"))
# Output: True False True True

# Fan-out vs work-queue (do alag patterns):
#   FAN-OUT (pub-sub): ek event SAB subscribers ko (email AUR inventory AUR analytics): `bus.publish`.
#   WORK QUEUE (competing consumers): ek message EK hi worker ko (load balance, 3 workers me se koi ek): task queue (Celery).
import queue as _q
tasks = _q.Queue()
for i in range(6): tasks.put(i)
done_by = defaultdict(list)
def worker(name):
    while True:
        try: item = tasks.get_nowait()
        except _q.Empty: return
        done_by[name].append(item)
        tasks.task_done()
wthreads = [threading.Thread(target=worker, args=(f"w{i}",)) for i in range(3)]
for t in wthreads: t.start()
for t in wthreads: t.join()
print(sorted(x for items in done_by.values() for x in items))      # Output: [0, 1, 2, 3, 4, 5]     (har task ek hi worker ne)
# Fan-out me har subscriber ko har event milta; work-queue me har message ek worker ko.


# ============================================================
# 12. UML diagram
# ============================================================

#   +-----------+  publish(topic, event)  +-----------------------+  deliver  +--------------+
#   | Publisher |------------------------>|   Event Bus / Broker  |---------->|  Subscriber  |
#   +-----------+                         +-----------------------+           +--------------+
#                                         | - subscriptions       |           | + handle(ev) |
#                                         | + subscribe(topic, h) |           +--------------+
#                                         | + unsubscribe(h)      |  <--- subscribe(topic, handler)
#                                         | + publish(topic, ev)  |
#                                         +-----------------------+
#                                         (routing: topic/type match, queue, retry, DLQ, replay)
#
#   Publisher aur Subscriber ek-doosre ko nahi jaante: sirf Bus + Event ka contract.
#
# Mermaid:
mermaid_bus = """
classDiagram
    class Publisher {
        +publish(topic, event)
    }
    class EventBus {
        -subscriptions
        +subscribe(topic, handler)
        +unsubscribe(handler)
        +publish(topic, event)
    }
    class Subscriber {
        +handle(event)
    }
    class Event {
        +topic
        +payload
    }
    Publisher ..> EventBus : publish
    Subscriber ..> EventBus : subscribe
    EventBus ..> Subscriber : deliver
    Publisher ..> Event : creates
"""
print(mermaid_bus.strip().splitlines()[0])                # Output: classDiagram

# Flow:  subscriber.subscribe(topic, handler)  ...  publisher.publish(topic, event) -> bus matches topic ->
#        handler(event) for each subscriber (sync) | queue -> worker (async) | broker -> network consumers


# ============================================================
# 13. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Strong decoupling: publisher aur subscriber ek-doosre ko nahi jaante (naya subscriber = publisher unchanged)
#   2. Open/Closed: naya reaction (loyalty, fraud, Slack) = ek subscribe
#   3. One-to-many aur many-to-many broadcast, topic-based routing/filtering
#   4. Async/queue se publisher block nahi hota, alag raftar (decoupling in time), traffic spikes smooth (buffer)
#   5. Scalability: kai consumers/partitions/machines; alag services independently deploy
#   6. Resilience: ek subscriber down hone par bhi publisher chalta (retry/DLQ/replay)
#   7. Audit/replay: event log se state/projection dobara bana sakte (event sourcing)
#   8. Single Responsibility: core kaam aur side-effects alag
#
# --- Nuksan ---
#   1. Control flow chhupa: "ye kisne chalaya?" debug/trace mushkil ("event spaghetti")
#   2. Order/delivery guarantees nahi (ordering, duplicates, lost events): idempotency, versioning chahiye
#   3. Eventual consistency: turant result nahi (async); read-your-writes problem
#   4. Event loops/cascades (A -> B -> A) aur unexpected side effects
#   5. Error handling/monitoring/DLQ/retry ka extra infrastructure aur complexity
#   6. Event schema evolution (version compatibility), contract tootna
#   7. Memory leaks (lapsed subscribers), thread-safety
#   8. Chhote/simple flow me over-engineering; testing (end-to-end flow dikhna mushkil)
#   9. Transaction boundaries (DB + event atomic nahi: outbox chahiye)
#
# --- Kab USE karein ---
#   [ok] Ek event par kai alag modules react karte (order -> email + stock + analytics + loyalty)
#   [ok] Publisher ko subscribers ke naam/ginti se decouple rakhna (plugins, extensible system)
#   [ok] Async/background processing, spikes buffer, services alag scale/deploy
#   [ok] Microservices communication, audit/event log/replay, real-time updates (UI, notifications)
#   [ok] GUI/game events, framework hooks
#
# --- Kab NAHI karein ---
#   [x] Sirf ek fixed receiver aur turant result chahiye -> seedha method call
#   [x] Strong ordering/transaction consistency zaroori -> direct call/DB transaction/Saga (explicit workflow)
#   [x] Kai objects ke beech rules wali coordination -> Mediator
#   [x] Request-response (jawab chahiye) -> function call/RPC, pub-sub nahi
#   [x] Chhota app jahan flow samajhna aasan chahiye aur 2-3 modules -> seedha calls
#   [x] Debug/traceability bahut zaroori aur team event-driven me comfortable nahi -> explicit orchestration


# ============================================================
# 14. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Event ko command samajhna (event = jo HO CHUKA "OrderPlaced", past tense; command = "PlaceOrder" kisi ko karwana)
#   2. Duplicate delivery ka dhyan nahi (at-least-once me consumer idempotent nahi): double charge
#   3. Order assume karna (kai partition/consumer me order tootta): version/sequence/partition key
#   4. DB commit aur event publish atomic nahi (phantom/lost event): outbox pattern / publish after commit
#   5. Ek subscriber ke error se publish fail ya baaki ruk jana (isolation nahi): try/except + DLQ + logging
#   6. Subscriber ko unsubscribe na karna (leak): weakref/Subscription token
#   7. Event loop (A -> B -> A): guard, design me cycle hatao
#   8. Event me mutable/bahut bada data (shared state): immutable, chhota; ya reference + fetch
#   9. Event schema badal diya bina version ke (purane consumers tootte): versioned/backward-compatible events
#  10. Sync heavy handler publisher ko block kare: queue/async/background worker
#  11. Request-response ko pub-sub se karna (jawab ka intezaar): RPC/direct call
#  12. Observer, Pub-Sub, Mediator ko ek samajhna; sab kuch event bana dena ("event-driven spaghetti")
#
# Interview Q&A:
#   Q1. Pub-Sub / Event Bus pattern kya hai?
#       A: Publishers events ek bus/broker par publish karte, subscribers topics subscribe karte; dono ek-doosre ko nahi
#          jaante: strong decoupling, one-to-many/many-to-many, aksar async.
#
#   Q2. Observer aur Pub-Sub me farak?
#       A: Observer me subject observers ki list rakhta (seedha jaanta). Pub-Sub me beech me broker/topic: publisher aur
#          subscriber ek-doosre ko nahi jaante; zyada decoupled, async/distributed, topic filtering.
#
#   Q3. Pub-Sub aur Mediator me farak?
#       A: Mediator rules wala central coordinator (colleagues use jaante, interaction logic mediator me). Event Bus
#          sirf routing karta, logic subscribers me; publisher-subscriber ek-doosre ko nahi jaante.
#
#   Q4. Delivery guarantees (at-most-once, at-least-once, exactly-once)?
#       A: At-most-once: kho sakta, duplicate nahi. At-least-once: kho nahi, duplicate ho sakta (ack+retry). Exactly-once:
#          practically at-least-once + idempotent consumer.
#
#   Q5. Idempotent consumer kya hai, kyun?
#       A: Same message dobara process karne par bhi side effect ek hi baar (message id track/unique constraint):
#          at-least-once me duplicate se bachav.
#
#   Q6. Dead Letter Queue kya hai?
#       A: Jo message baar-baar process nahi ho paya (retry limit ke baad) use alag queue me daalna: inspect/replay,
#          main flow na ruke.
#
#   Q7. Outbox pattern kyun?
#       A: DB write aur event publish atomic nahi hote; event ko usi DB transaction me outbox table me likho, alag
#          relay publish kare: na phantom event na lost event.
#
#   Q8. Event aur Command me farak?
#       A: Event = jo ho chuka (past tense, OrderPlaced), kai subscribers, publisher ko parwah nahi. Command = kisi se kaam
#          karwane ki request (PlaceOrder), ek handler, success/fail jawab.
#
#   Q9. Event sourcing aur replay?
#       A: State ko events ke append-only log se banana; naya projection purane events replay karke state bana leta.
#
#   Q10. Ordering kaise guarantee karte hain?
#        A: Partition key (entity id) se ek entity ke events ek hi partition/consumer me; sequence/version check;
#           global ordering mehengi hoti.
#
#   Q11. Real-world examples?
#        A: Kafka, RabbitMQ, SNS/SQS, Redis Pub/Sub, Django signals, blinker, Redux, DOM events, webhooks,
#           CloudWatch/EventBridge.
#
#   Q12. Event Bus ke nuksan?
#        A: Control flow chhupa (debug mushkil), ordering/duplicates, eventual consistency, schema evolution, loops, leaks,
#           transaction atomicity (outbox).


# ============================================================
# Quick Comparison
# ============================================================

# Event Bus / Pub-Sub -> broker ke beech, publisher-subscriber ek-doosre ko nahi jaante (topic routing, async)
# Observer            -> subject seedha observers ko (one-to-many, in-process)
# Mediator            -> rules wala central coordinator (many-to-many)
# Event Emitter       -> object ka apna chhota bus (on/once/off/emit)
# Message Queue       -> work queue: ek message ek worker (Celery)
# Event Sourcing      -> events ka append-only log + replay
# Command             -> kaam karwane ki request (ek handler); Event -> jo ho chuka (kai subscribers)
#
# Event Bus = "radio station: frequency par broadcast, sunne wale tune karein"


# ============================================================
# Quick Revision
# ============================================================

# Event Bus / Pub-Sub
#     -> publisher event bus par publish, subscriber topic/type subscribe; ek-doosre ko nahi jaante
#
# Participants
#     -> Event, Publisher, Event Bus/Broker, Subscriber, Topic
#
# Python
#     -> dict/list of handlers + fnmatch wildcard, typed events (frozen dataclass + MRO), EventEmitter (on/once/off/emit),
#        asyncio.gather / Queue + worker, weakref, threading.Event, queue.Queue
#
# Reliability
#     -> at-most/at-least/exactly-once; retry + DLQ; idempotent consumer; version/partition key for ordering
#
# Patterns saath
#     -> Outbox (DB + event atomic), Event Store + replay (event sourcing), Domain Events (publish after commit)
#
# Dhyan
#     -> duplicates, ordering, error isolation, event loops, leaks, control flow chhupa, schema versioning
#
# Real-world
#     -> Kafka/RabbitMQ/SNS-SQS/Redis, Django signals/blinker, Redux/DOM, webhooks, EventBridge
#
# vs Observer / Mediator
#     -> broker-based decoupled vs seedha subject vs rules coordinator
#
# Principles
#     -> OCP, SRP, loose coupling, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Event Bus      -> "RADIO STATION: BROADCAST, TUNE KARO (SUBSCRIBE)"
# Publisher      -> "BOLTA HAI, SUNNE WALE KA NAAM NAHI JAANTA"
# Subscriber     -> "SUNTA HAI, BOLNE WALE KA NAAM NAHI JAANTA"
# Event          -> "JO HO CHUKA (PAST TENSE: OrderPlaced)"
# At-least-once  -> "DUPLICATE AA SAKTA: IDEMPOTENT BANO"
# DLQ            -> "FAIL MESSAGE KA ALAG DABBA"
# Outbox         -> "DB + EVENT EK TRANSACTION ME"
# vs Observer    -> "BEECH ME BROKER vs SEEDHA SUBJECT"
