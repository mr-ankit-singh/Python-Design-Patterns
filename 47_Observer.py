# Behavioral Pattern: Observer (Publish-Subscribe)

# Intent (maqsad):
#   Define a ONE-TO-MANY dependency between objects so that when ONE object (subject) changes state,
#   ALL its dependents (observers) are NOTIFIED and updated AUTOMATICALLY.
#   Matlab: Ek cheez (Subject) badle to jo log us me dilchaspi rakhte hain (Observers) unhe apne aap khabar mil jaye.
#   Subject ko pata nahi observers kaun hain (sirf "update()" bula deta hai); observers jab chahein judein/hatein.
#
# Real life: YouTube channel. Subscribe karo, naya video aaye to notification aa jata hai. Channel ko nahi
# pata ki tum kaun ho ya kya karoge; bas "naya video" bol deta hai. Unsubscribe karo to notification band.
# Ya: akhbar ki subscription, stock price alerts, WhatsApp group (message sab ko), Excel (cell badle to formula).
#
# Observer = ek se kai (one-to-many) notification, subject ko observers ke naam nahi pata.
# Mediator = kai objects ke beech central coordinator (many-to-many). Pub-Sub/Event Bus = Observer ka bada roop
# (beech me broker/topic), publisher aur subscriber ek-doosre ko bhi nahi jaante (file 59).

'''
  1. Intent aur Problem (polling / hard-coded notification)
  2. Structure (Subject, Observer, ConcreteSubject, ConcreteObserver)
  3. Subject (Observable) + Observer (classic)
     3.1 Weather station example
     3.2 Subscribe / unsubscribe runtime pe
  4. Pull vs Push model
  5. Callbacks / signals / event emitter (Pythonic)
     5.1 Callback list (function observers)
     5.2 Event emitter (@on decorator, off, once)
     5.3 Signal (blinker jaisa, sender filter)
     5.4 Observable attribute (property / descriptor se auto notify)
  6. weakref ke saath (memory leaks se bachna)
  7. Async observers
  8. Pitfalls (exception, notify ke dauran badlav, infinite loop, order)
  9. Real-world examples
     9.1 logging (Logger -> Handlers, asli)
     9.2 concurrent.futures.Future callbacks (asli)
     9.3 Django signals (mini)
     9.4 blinker, tkinter, Qt signals/slots
     9.5 Reactive UI (Observable + computed)
     9.6 Stock alerts, notifications
     9.7 Aur jagah
  10. UML diagram
  11. Fayde-Nuksan, kab use karein / kab nahi
  12. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem 1: polling (baar-baar puchna) ---
# Display ko temperature chahiye. Wo har second sensor se puchta rehta hai: "badla kya?" Zyadatar baar jawab "nahi".
class SensorBad:
    def __init__(self): self.temp = 20

class DisplayPolling:
    def __init__(self, sensor): self.sensor, self.last, self.polls = sensor, None, 0
    def poll(self):
        self.polls += 1                              # har baar puchna (resource barbaad)
        if self.sensor.temp != self.last:
            self.last = self.sensor.temp
            return f"temp changed to {self.last}"
        return None

sensor = SensorBad()
disp = DisplayPolling(sensor)
results = [disp.poll(), disp.poll(), disp.poll()]
print(results, disp.polls)                           # Output: ['temp changed to 20', None, None] 3
# 3 baar pucha, badlav ek hi baar tha. Aur badlav ke turant baad bhi jab tak next poll na ho, pata nahi chalta (delay).

# --- Problem 2: subject ko saare dependents ke naam hard-code ---
class WeatherBad:
    def __init__(self, display, alarm, logger):
        self.display, self.alarm, self.logger = display, alarm, logger     # sab ke naam pata
    def set_temp(self, t):
        self.display.show(t)                         # har naya dependent = ye class badlo
        self.alarm.check(t)
        self.logger.log(t)

# NUKSAN:
# 1. Polling: bekaar load aur late update
# 2. Tight coupling: subject har dependent ko naam se jaanta (naya dependent = subject modify, OCP toota)
# 3. Dependents runtime pe judna/hatna mushkil
# 4. Ek-ek object ko manually khabar dena bhool sakte ho
#
# Chahiye: dependents khud "subscribe" karein; subject sirf "badlav hua" announce kare, kisi ka naam jaane bina.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Subject (Observable)   : observers ki list rakhta hai; attach(), detach(), notify() deta hai
#   Observer               : interface jisme update() hai
#   ConcreteSubject        : asli state rakhta hai; state badalne par notify() bulata hai
#   ConcreteObserver       : update() me apna kaam karta hai (display, alert, log)
#
# Flow:  observer.attach(subject) -> subject.state badla -> subject.notify() -> har observer.update()
#
# Kuncha: Subject ko sirf Observer ka INTERFACE pata hai (loose coupling). Observers runtime pe judte/hatte hain.


# ============================================================
# 3. Subject (Observable) + Observer (classic)
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Weather station example
# ------------------------------------------------------------
class Observer(ABC):
    @abstractmethod
    def update(self, subject) -> None: ...

class Subject:
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:          # duplicate se bachao
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self):
        for observer in list(self._observers):       # copy par loop (notify ke dauran badlav safe, section 8)
            observer.update(self)

class WeatherStation(Subject):                       # ConcreteSubject
    def __init__(self):
        super().__init__()
        self._temp = 0

    @property
    def temp(self): return self._temp

    def set_temp(self, t):
        self._temp = t
        self.notify()                                # state badli: sab ko khabar

class Display(Observer):                             # ConcreteObservers
    def __init__(self): self.history = []
    def update(self, subject):
        self.history.append(f"Display: temp={subject.temp}")

class AlertSystem(Observer):
    def __init__(self, limit): self.limit, self.alerts = limit, []
    def update(self, subject):
        if subject.temp > self.limit:
            self.alerts.append(f"ALERT: {subject.temp} too hot")

class Logger(Observer):
    def __init__(self): self.lines = []
    def update(self, subject):
        self.lines.append(f"log {subject.temp}")

station = WeatherStation()
display, alert, logger = Display(), AlertSystem(40), Logger()
for obs in (display, alert, logger):
    station.attach(obs)

station.set_temp(25)
station.set_temp(45)
print(display.history)                               # Output: ['Display: temp=25', 'Display: temp=45']
print(alert.alerts)                                  # Output: ['ALERT: 45 too hot']
print(logger.lines)                                  # Output: ['log 25', 'log 45']
# station ko pata hi nahi Display/Alert/Logger kaun hain. Teeno ko khud-ba-khud khabar mili.

# ------------------------------------------------------------
# 3.2 Subscribe / unsubscribe runtime pe
# ------------------------------------------------------------
station.detach(alert)                                # alert ne unsubscribe kiya
station.set_temp(50)
print(alert.alerts)                                  # Output: ['ALERT: 45 too hot']       (50 par naya alert nahi aaya)
print(display.history[-1])                           # Output: Display: temp=50

class NightMode(Observer):                           # naya observer: kuch nahi badla
    def __init__(self): self.seen = 0
    def update(self, subject): self.seen += 1

night = NightMode()
station.attach(night)
station.attach(night)                                # duplicate attach: ignore
station.set_temp(10)
print(night.seen)                                    # Output: 1
# Naya observer = nayi class + attach(). WeatherStation modify nahi hua (Open/Closed).


# ============================================================
# 4. Pull vs Push model
# ============================================================

# PUSH: subject notify ke saath data BHEJ deta hai (observer ko jo chahiye wo argument me).
#       Fayda: observer ko subject se puchna nahi padta. Nuksan: subject ko pata hona chahiye kya bhejna (sabko
#       ek hi data), kuch observers ko extra/bekaar data.
# PULL: subject sirf "badlav hua" batata (aur khud ko pass karta); observer jo chahiye wo subject se KHEENCH leta.
#       Fayda: observer apna chahiye data lega, subject simple. Nuksan: observer ko subject ka interface pata hona.

class PushSubject:
    def __init__(self): self._subs = []
    def subscribe(self, fn): self._subs.append(fn)
    def publish(self, temp, humidity):               # data push
        for fn in self._subs:
            fn(temp, humidity)

push = PushSubject()
got = []
push.subscribe(lambda temp, humidity: got.append(f"push got temp={temp} hum={humidity}"))
push.subscribe(lambda temp, humidity: got.append(f"push display only temp={temp}"))   # humidity chahiye hi nahi tha
push.publish(30, 65)
print(got)                                           # Output: ['push got temp=30 hum=65', 'push display only temp=30']

class PullSubject:
    def __init__(self):
        self._subs, self.temp, self.humidity, self.pressure = [], 0, 0, 0
    def subscribe(self, fn): self._subs.append(fn)
    def set(self, temp, humidity, pressure):
        self.temp, self.humidity, self.pressure = temp, humidity, pressure
        for fn in self._subs:
            fn(self)                                 # subject khud ko bhejta (pull)

pull = PullSubject()
got2 = []
pull.subscribe(lambda s: got2.append(f"pull wants temp only: {s.temp}"))                 # sirf jo chahiye
pull.subscribe(lambda s: got2.append(f"pull wants pressure: {s.pressure}"))              # doosra alag cheez
pull.set(30, 65, 1013)
print(got2)                                          # Output: ['pull wants temp only: 30', 'pull wants pressure: 1013']

# Aam taur par: bahut fields/alag-alag observers -> Pull. Chhota fixed data (event payload) -> Push
# (events me aksar immutable event object push hota: ek dataclass, dono ka fayda).
from dataclasses import dataclass

@dataclass(frozen=True)
class TempChanged:                                   # event object (push, par ek hi object me poora data)
    old: float
    new: float

evt_subs = []
evt_subs.append(lambda e: f"{e.old} -> {e.new}")
print([fn(TempChanged(20, 25)) for fn in evt_subs])  # Output: ['20 -> 25']


# ============================================================
# 5. Callbacks / signals / event emitter (Pythonic)
# ============================================================

# Python me Observer ke liye alag Observer class zaroori nahi: callable (function/method/lambda) hi observer ho sakta.

# ------------------------------------------------------------
# 5.1 Callback list (function observers)
# ------------------------------------------------------------
class Button:
    def __init__(self):
        self._on_click = []                          # callbacks ki list
    def on_click(self, fn):
        self._on_click.append(fn)
    def click(self):
        for fn in self._on_click:
            fn()

clicks = []
btn = Button()
btn.on_click(lambda: clicks.append("handler 1"))
btn.on_click(lambda: clicks.append("handler 2"))
btn.click()
print(clicks)                                        # Output: ['handler 1', 'handler 2']

# ------------------------------------------------------------
# 5.2 Event emitter (@on decorator, off, once)
# ------------------------------------------------------------
class EventEmitter:
    def __init__(self):
        self._handlers = {}                          # event naam -> handlers

    def on(self, event, handler=None):               # direct ya decorator dono
        def register(fn):
            self._handlers.setdefault(event, []).append(fn)
            return fn
        return register(handler) if handler else register

    def off(self, event, handler):
        handlers = self._handlers.get(event, [])
        if handler in handlers:
            handlers.remove(handler)

    def once(self, event, handler):
        def wrapper(*a, **k):
            self.off(event, wrapper)                 # pehli baar chalte hi hata do
            return handler(*a, **k)
        self.on(event, wrapper)
        return wrapper

    def emit(self, event, *args, **kwargs):
        return [h(*args, **kwargs) for h in list(self._handlers.get(event, []))]

emitter = EventEmitter()

@emitter.on("user_created")
def send_welcome(name): return f"welcome {name}"

@emitter.on("user_created")
def log_signup(name): return f"logged {name}"

print(emitter.emit("user_created", "Amit"))          # Output: ['welcome Amit', 'logged Amit']
print(emitter.emit("nobody_listens"))                # Output: []

emitter.once("user_created", lambda name: f"first-user bonus for {name}")
print(emitter.emit("user_created", "Riya"))          # Output: ['welcome Riya', 'logged Riya', 'first-user bonus for Riya']
print(emitter.emit("user_created", "Karan"))         # Output: ['welcome Karan', 'logged Karan']       (once sirf ek baar)

emitter.off("user_created", log_signup)
print(emitter.emit("user_created", "Sana"))          # Output: ['welcome Sana']
# Node.js EventEmitter jaisa: on / off / once / emit.

# ------------------------------------------------------------
# 5.3 Signal (blinker jaisa, sender filter)
# ------------------------------------------------------------
# Signal: koi bhi receiver connect kar sake, sender-specific bhi (sirf us sender ke events).
class Signal:
    ANY = object()

    def __init__(self, name):
        self.name = name
        self._receivers = []                         # (receiver, sender filter)

    def connect(self, receiver, sender=ANY):
        self._receivers.append((receiver, sender))
        return receiver

    def disconnect(self, receiver):
        self._receivers = [(r, s) for r, s in self._receivers if r is not receiver]

    def send(self, sender, **kwargs):
        results = []
        for receiver, wanted in list(self._receivers):
            if wanted is Signal.ANY or wanted is sender:
                results.append((receiver.__name__, receiver(sender, **kwargs)))
        return results

order_paid = Signal("order_paid")

class Shop:
    def __init__(self, name): self.name = name

shop_a, shop_b = Shop("A"), Shop("B")

def notify_accounts(sender, **kw): return f"accounts: {sender.name} got Rs{kw['amount']}"
def notify_shop_a_only(sender, **kw): return f"shop A bonus on Rs{kw['amount']}"

order_paid.connect(notify_accounts)                  # kisi bhi sender ke liye
order_paid.connect(notify_shop_a_only, sender=shop_a)   # sirf shop A ke liye

print(order_paid.send(shop_a, amount=500))
# Output: [('notify_accounts', 'accounts: A got Rs500'), ('notify_shop_a_only', 'shop A bonus on Rs500')]
print(order_paid.send(shop_b, amount=200))
# Output: [('notify_accounts', 'accounts: B got Rs200')]
# Django signals aur blinker isi tarah kaam karte hain (9.3, 9.4).

# ------------------------------------------------------------
# 5.4 Observable attribute (property / descriptor se auto notify)
# ------------------------------------------------------------
# Attribute badalte hi apne aap notify: `obj.price = 10` likha, observers ko khabar.
class Observed:                                      # descriptor: attribute ka watch
    def __set_name__(self, owner, name):
        self.name = "_" + name
        self.public = name

    def __get__(self, obj, owner=None):
        return self if obj is None else getattr(obj, self.name, None)

    def __set__(self, obj, value):
        old = getattr(obj, self.name, None)
        setattr(obj, self.name, value)
        if old != value:                             # sirf asli badlav par
            for cb in obj.__dict__.setdefault("_watchers", []):
                cb(self.public, old, value)

class Product:
    price = Observed()
    stock = Observed()
    def watch(self, cb):
        self.__dict__.setdefault("_watchers", []).append(cb)

changes = []
prod = Product()
prod.watch(lambda field, old, new: changes.append(f"{field}: {old} -> {new}"))
prod.price = 100
prod.price = 100                                     # wahi value: notify nahi
prod.price = 90
prod.stock = 5
print(changes)                                       # Output: ['price: None -> 100', 'price: 100 -> 90', 'stock: None -> 5']


# ============================================================
# 6. weakref ke saath (memory leaks se bachna)
# ============================================================

# Problem: Subject ke paas observers ke STRONG reference hote hain. Observer ko `del` kar do to bhi wo zinda
# (Subject ki list me hai) aur notifications leta rehta hai: "lapsed listener" memory leak.
import gc
import weakref

class LeakySubject:
    def __init__(self): self._obs = []
    def subscribe(self, fn): self._obs.append(fn)
    def fire(self): [fn() for fn in list(self._obs)]
    def count(self): return len(self._obs)

class Widget:
    calls = 0
    def on_event(self): Widget.calls += 1

leaky = LeakySubject()
w = Widget()
leaky.subscribe(w.on_event)                          # bound method = strong reference (w ko zinda rakhta)
del w                                                # user ne widget chhod diya
gc.collect()
leaky.fire()
print(Widget.calls, leaky.count())                   # Output: 1 1      (widget "mara hua" par ab bhi chal raha: LEAK)

# Fix: WeakMethod (bound method ka weak reference) / weakref.ref (function ke liye)
class WeakSubject:
    def __init__(self): self._refs = []
    def subscribe(self, fn):
        if hasattr(fn, "__self__"):                  # bound method: WeakMethod
            self._refs.append(weakref.WeakMethod(fn))
        else:                                        # plain function: normal weakref
            self._refs.append(weakref.ref(fn))
    def fire(self):
        alive = []
        for ref in self._refs:
            fn = ref()                               # None agar object mar chuka
            if fn is not None:
                fn()
                alive.append(ref)
        self._refs = alive                           # mare hue observers ko list se hata do
    def count(self): return len(self._refs)

Widget.calls = 0
weak = WeakSubject()
w2 = Widget()
weak.subscribe(w2.on_event)
weak.fire()
print(Widget.calls, weak.count())                    # Output: 1 1      (zinda widget ko mila)
del w2
gc.collect()
weak.fire()
print(Widget.calls, weak.count())                    # Output: 1 0      (widget mara to notification nahi gayi, list saaf)

# Dhyan: lambda/closure ka weak reference turant mar jata (kisi ke paas strong ref nahi). Weak subscription ke liye
# observer kisi aur ke paas zinda rehna chahiye. Alternative: subscribe ek "token/handle" de, jise `unsubscribe`
# karne ki zimmedari observer ki ho (ya `with` block se).

class Subscription:                                  # token + context manager
    def __init__(self, emitter, event, fn):
        self.emitter, self.event, self.fn = emitter, event, fn
        emitter.on(event, fn)
    def cancel(self): self.emitter.off(self.event, self.fn)
    def __enter__(self): return self
    def __exit__(self, *exc): self.cancel()

em2 = EventEmitter()
seen = []
with Subscription(em2, "tick", lambda: seen.append("tick")):
    em2.emit("tick")
em2.emit("tick")                                     # block ke baad unsubscribe ho chuka
print(seen)                                          # Output: ['tick']

# weakref.WeakSet bhi: observers ka set jo apne aap saaf ho jata (functions/objects ke liye jo hashable ho).
ws = weakref.WeakSet()
class Obs: pass
o1, o2 = Obs(), Obs()
ws.add(o1); ws.add(o2)
print(len(ws))                                       # Output: 2
del o1; gc.collect()
print(len(ws))                                       # Output: 1


# ============================================================
# 7. Async observers
# ============================================================

# Observers async (network/IO) ho sakte hain. Sequential await karne se dheema; asyncio.gather se concurrent.
import asyncio
import time

class AsyncSubject:
    def __init__(self): self._subs = []
    def subscribe(self, coro_fn): self._subs.append(coro_fn)

    async def notify(self, event):
        # concurrent; ek fail ho to baaki na rukein (return_exceptions=True)
        return await asyncio.gather(*(fn(event) for fn in self._subs), return_exceptions=True)

async def send_email(evt):
    await asyncio.sleep(0.05)                        # network ka naqli intezaar
    return f"email:{evt}"

async def send_sms(evt):
    await asyncio.sleep(0.05)
    return f"sms:{evt}"

async def push_broken(evt):
    await asyncio.sleep(0.01)
    raise ConnectionError("push service down")

async def demo_async():
    subject = AsyncSubject()
    for fn in (send_email, send_sms, push_broken):
        subject.subscribe(fn)
    start = time.perf_counter()
    results = await subject.notify("order-7")
    elapsed = time.perf_counter() - start
    return results, elapsed

results, elapsed = asyncio.run(demo_async())
print([r if isinstance(r, str) else type(r).__name__ for r in results])
# Output: ['email:order-7', 'sms:order-7', 'ConnectionError']
print(elapsed < 0.12)                                # Output: True      (teen alag-alag intezaar saath: ~0.05s, 0.11s nahi)
# Ek observer fail hua (push), baaki dono ka kaam ho gaya. Sequential hota to 0.05 + 0.05 + 0.01 lagta.

# Producer-consumer (asyncio.Queue) bhi observer jaisa: event queue me, consumers apni raftar se leen.
async def queue_demo():
    q = asyncio.Queue()
    out = []
    async def consumer(name):
        while True:
            item = await q.get()
            if item is None:
                q.task_done(); break
            out.append(f"{name} got {item}")
            q.task_done()
    task = asyncio.create_task(consumer("c1"))
    for i in range(3):
        await q.put(i)
    await q.put(None)
    await task
    return out

print(asyncio.run(queue_demo()))                     # Output: ['c1 got 0', 'c1 got 1', 'c1 got 2']
# Async/threads me notify ko queue ke through karna: publisher block nahi hota (decoupling aur zyada).


# ============================================================
# 8. Pitfalls (exception, notify ke dauran badlav, infinite loop, order)
# ============================================================

# --- 8.1 Ek observer me exception: baaki ko notification nahi mili ---
class FragileSubject:
    def __init__(self): self._obs = []
    def subscribe(self, fn): self._obs.append(fn)
    def fire(self, x): return [fn(x) for fn in self._obs]          # exception aayi to poora fire ruk jata

fragile = FragileSubject()
log8 = []
fragile.subscribe(lambda x: log8.append(f"A got {x}"))
fragile.subscribe(lambda x: 1 / 0)                                 # bug wala observer
fragile.subscribe(lambda x: log8.append(f"C got {x}"))
try:
    fragile.fire(1)
except ZeroDivisionError:
    print("fire fata:", log8)                        # Output: fire fata: ['A got 1']      (C ko khabar hi nahi mili!)

class SafeSubject(FragileSubject):
    def fire(self, x):
        errors = []
        for fn in list(self._obs):
            try:
                fn(x)
            except Exception as e:                   # ek ka error doosron ko na roke
                errors.append(type(e).__name__)
        return errors

safe = SafeSubject()
log8b = []
safe.subscribe(lambda x: log8b.append(f"A got {x}"))
safe.subscribe(lambda x: 1 / 0)
safe.subscribe(lambda x: log8b.append(f"C got {x}"))
print(safe.fire(1), log8b)                           # Output: ['ZeroDivisionError'] ['A got 1', 'C got 1']
# Error ko chhupana nahi: log karo (logging.exception) ya collect karke bahar bhejo.

# --- 8.2 Notify ke dauran subscribe/unsubscribe ---
class Counter(Subject):
    def bump(self): self.notify()

class OneShot(Observer):                             # update ke andar khud ko hata deta
    def __init__(self, subject, name): self.subject, self.name, self.fired = subject, name, False
    def update(self, subject):
        self.fired = True
        self.subject.detach(self)

c = Counter()
a, b = OneShot(c, "a"), OneShot(c, "b")
c.attach(a); c.attach(b)
c.bump()
print(a.fired, b.fired)                              # Output: True True     (Subject.notify list ki COPY par loop karta: dono chale)
# Agar loop original list par hota (for o in self._observers) to a ke hatte hi list khisak jati aur b skip ho jata.

# --- 8.3 Infinite loop (observer subject ko wapas badal de) ---
class Thermo(Subject):
    def __init__(self): super().__init__(); self.t, self._notifying = 0, False
    def set_t(self, v):
        self.t = v
        if self._notifying:                          # guard: notify ke dauran nested notify roko
            return
        self._notifying = True
        try:
            self.notify()
        finally:
            self._notifying = False

class Clamper(Observer):                             # 100 se upar to wapas 100 kar de (subject ko badalta)
    def update(self, subject):
        if subject.t > 100:
            subject.set_t(100)                       # bina guard ke yahan se wapas notify -> recursion

th = Thermo()
th.attach(Clamper())
th.set_t(150)
print(th.t)                                          # Output: 100      (guard ki wajah se loop nahi hua)

# --- 8.4 Order: observers ka notify order ki guarantee nahi samajhni chahiye ---
# List me attach ka order chalta hai, par design me observers ke beech dependency (A ko B ke baad) mat rakho.
# Order zaroori ho to: priority wala emitter, ya Chain of Responsibility / Pipeline (file 52).

# --- 8.5 Sync notify publisher ko block karta hai ---
# Dheema observer = set_temp() dheema. Heavy kaam: thread/queue/async me bhejo (7).


# ============================================================
# 9. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 9.1 logging (Logger -> Handlers, ASLI)
# ------------------------------------------------------------
# Logger (subject) ek log record banata, uske saare Handlers (observers) ko deta: ek console, ek file, ek memory.
import logging
import io

buf_a, buf_b = io.StringIO(), io.StringIO()
lg = logging.getLogger("observer-demo")
lg.setLevel(logging.INFO)
lg.propagate = False
ha = logging.StreamHandler(buf_a); ha.setFormatter(logging.Formatter("A> %(message)s"))
hb = logging.StreamHandler(buf_b); hb.setFormatter(logging.Formatter("B> [%(levelname)s] %(message)s"))
lg.addHandler(ha); lg.addHandler(hb)                 # attach
lg.info("deploy started")
lg.removeHandler(hb)                                 # detach
lg.warning("disk 90%")
print(buf_a.getvalue().splitlines())                 # Output: ['A> deploy started', 'A> disk 90%']
print(buf_b.getvalue().splitlines())                 # Output: ['B> [INFO] deploy started']

# ------------------------------------------------------------
# 9.2 concurrent.futures.Future callbacks (ASLI)
# ------------------------------------------------------------
from concurrent.futures import Future

fut = Future()
fut.add_done_callback(lambda f: print("callback 1:", f.result()))      # observers
fut.add_done_callback(lambda f: print("callback 2:", f.result() * 2))
print("result abhi set nahi hua")                    # Output: result abhi set nahi hua
fut.set_result(21)                                   # state badli -> callbacks chale
# Output:
# callback 1: 21
# callback 2: 42
# (asyncio.Future.add_done_callback, threading.Timer, atexit.register, signal.signal bhi isi tarah ke hooks hain.)

# ------------------------------------------------------------
# 9.3 Django signals (mini)
# ------------------------------------------------------------
# Django: post_save, pre_delete, request_started... `@receiver(post_save, sender=User)`.
# Model.save() ke baad post_save signal bhejta hai, receivers apna kaam karte hain. Mini version (5.3 ka Signal):
post_save = Signal("post_save")

class Model:
    def save(self):
        # ... DB me save ...
        return post_save.send(type(self), instance=self)

class UserModel(Model):
    def __init__(self, name): self.name = name
class OrderModel(Model):
    pass

def receiver(signal, sender=Signal.ANY):             # @receiver decorator
    def deco(fn):
        signal.connect(fn, sender=sender)
        return fn
    return deco

@receiver(post_save, sender=UserModel)
def create_profile(sender, instance, **kw): return f"profile created for {instance.name}"

@receiver(post_save)                                 # har model ke liye
def audit(sender, instance, **kw): return f"audit: {sender.__name__} saved"

# send(type(self)) me sender CLASS hai, aur connect(sender=UserModel) me bhi wahi class: isliye create_profile
# sirf UserModel ke save par chala, audit har model ke save par.
print(UserModel("Amit").save())
# Output: [('create_profile', 'profile created for Amit'), ('audit', 'audit: UserModel saved')]
print([name for name, _ in OrderModel().save()])
# Output: ['audit']                  (OrderModel par profile receiver nahi chala: sender filter)
# Model (subject) ko pata hi nahi profile/audit kaun hain. Naya receiver = ek function + connect (decoupled).
# Django ka dhyan: signals me heavy kaam/DB writes (hidden side effects, debug mushkil). Bahut zyada signals =
# "spaghetti"; explicit service call kai baar behtar.

# ------------------------------------------------------------
# 9.4 blinker, tkinter, Qt signals/slots
# ------------------------------------------------------------
# blinker (Flask ka signal library):
#   from blinker import signal
#   order_paid = signal("order-paid")
#   @order_paid.connect
#   def notify(sender, **kw): ...
#   order_paid.send(shop, amount=500)
#   (weak references default: observers mar jayein to apne aap hat jate; strong=`connect(fn, weak=False)`.)
#
# tkinter (GUI events = Observer):
#   button = tk.Button(root, text="OK", command=on_ok)      # command callback
#   entry.bind("<Return>", on_enter)                         # event -> handler
#   var = tk.StringVar(); var.trace_add("write", on_change)  # variable badle to callback (Observable!)
#   root.after(1000, tick)                                   # timer callback
#
# Qt: signal/slot: `button.clicked.connect(self.on_click)` (sender ko receiver ka pata nahi).
# JavaScript: element.addEventListener("click", handler), RxJS Observable, Node EventEmitter.
# Java: PropertyChangeListener, Observable (deprecated), Android LiveData/Listeners.

# ------------------------------------------------------------
# 9.5 Reactive UI (Observable + computed)
# ------------------------------------------------------------
# Excel jaisa: cell A1 badle to usse bane formulas khud update. React/Vue/Svelte/RxJS ka bunyadi idea.
class Observable:
    def __init__(self, value):
        self._value, self._subs = value, []
    @property
    def value(self): return self._value
    @value.setter
    def value(self, new):
        if new != self._value:
            self._value = new
            for fn in list(self._subs):
                fn(new)
    def subscribe(self, fn):
        self._subs.append(fn)

class Computed(Observable):                          # dusre Observables se bana, unke badalne par khud badalta
    def __init__(self, fn, *deps):
        super().__init__(fn(*(d.value for d in deps)))
        for d in deps:
            d.subscribe(lambda _v: setattr(self, "value", fn(*(x.value for x in deps))))

price, qty = Observable(100), Observable(2)
total = Computed(lambda p, q: p * q, price, qty)
seen_totals = []
total.subscribe(seen_totals.append)

print(total.value)                                   # Output: 200
qty.value = 3
price.value = 120
print(total.value, seen_totals)                      # Output: 360 [300, 360]
price.value = 120                                    # same value: koi update nahi
print(seen_totals)                                   # Output: [300, 360]
# Dependency chain automatic: price/qty badla to total, aur total par subscribe karne walon ko khabar.

# ------------------------------------------------------------
# 9.6 Stock alerts, notifications
# ------------------------------------------------------------
# Har observer apni shart (symbol/threshold) ke saath: subject sab ko deta, observer filter kare.
class StockTicker:
    def __init__(self): self._subs = []
    def subscribe(self, symbol, predicate, callback):
        self._subs.append((symbol, predicate, callback))
    def update_price(self, symbol, price):
        for sym, pred, cb in self._subs:
            if sym == symbol and pred(price):
                cb(symbol, price)

ticker = StockTicker()
alerts = []
ticker.subscribe("TCS", lambda p: p > 4000, lambda s, p: alerts.append(f"{s} crossed 4000 at {p}"))
ticker.subscribe("TCS", lambda p: p < 3500, lambda s, p: alerts.append(f"{s} fell below 3500 at {p}"))
ticker.subscribe("INFY", lambda p: p > 1800, lambda s, p: alerts.append(f"{s} above 1800"))
for sym, pr in [("TCS", 3900), ("TCS", 4100), ("INFY", 1500), ("TCS", 3400), ("INFY", 1900)]:
    ticker.update_price(sym, pr)
print(alerts)
# Output: ['TCS crossed 4000 at 4100', 'TCS fell below 3500 at 3400', 'INFY above 1800']

# ------------------------------------------------------------
# 9.7 Aur jagah jahan Observer dikhta hai
# ------------------------------------------------------------
#   - Python std lib: logging handlers, Future.add_done_callback, atexit, signal, threading.Event,
#                     asyncio callbacks/events, tkinter command/bind/trace, weakref.finalize (object marne par callback)
#   - Frameworks: Django signals, blinker (Flask), Qt signals/slots, Kivy properties, PyQt, Scrapy signals,
#                 SQLAlchemy events (before_insert...), pytest hooks (pluggy)
#   - Frontend: DOM addEventListener, React state/hooks, Vue reactivity, RxJS, Redux subscribe
#   - Messaging: Kafka/RabbitMQ/Redis pub-sub, MQTT (IoT), WebSockets, Server-Sent Events, webhooks
#   - Systems: file watchers (watchdog), OS notifications, GPIO interrupts
#   - Data: reactive streams (RxPY), spreadsheet formulas, database triggers
#   - Java: PropertyChangeListener, Observable, Android LiveData, Spring ApplicationEvent
#
# weakref.finalize (asli): object marne par callback (Observer ka ek roop)
fin_log = []
class Resource: pass
res = Resource()
weakref.finalize(res, fin_log.append, "resource cleaned")
del res
gc.collect()
print(fin_log)                                       # Output: ['resource cleaned']


# ============================================================
# 10. UML diagram
# ============================================================

#      +-------------------------+            +--------------------+
#      |        Subject          |<>--------->|  <<interface>>     |
#      +-------------------------+ observers  |  Observer          |
#      | - observers: list       |  (0..*)    +--------------------+
#      | + attach(o) detach(o)   |            | + update(subject)  |
#      | + notify()              |            +--------------------+
#      |    for o in observers:  |                      ^
#      |        o.update(self)   |            +---------+---------+
#      +-------------------------+     +----------------+  +----------------+
#                 ^                    | ConcreteObsA   |  | ConcreteObsB   |
#                 |                    +----------------+  +----------------+
#      +-------------------------+     | + update()     |  | + update()     |
#      |    ConcreteSubject      |     +----------------+  +----------------+
#      +-------------------------+
#      | - state                 |
#      | + getState() setState() |   (setState -> notify())
#      +-------------------------+
#
# Mermaid:
mermaid_observer = """
classDiagram
    class Subject {
        -observers: Observer[]
        +attach(o)
        +detach(o)
        +notify()
    }
    class Observer {
        <<interface>>
        +update(subject)
    }
    class ConcreteSubject {
        -state
        +getState()
        +setState()
    }
    class ConcreteObserverA {
        +update(subject)
    }
    class ConcreteObserverB {
        +update(subject)
    }
    Subject o--> "0..*" Observer : notifies
    Subject <|-- ConcreteSubject
    Observer <|.. ConcreteObserverA
    Observer <|.. ConcreteObserverB
"""
print(mermaid_observer.strip().splitlines()[0])      # Output: classDiagram

# Flow:  observer.attach() -> subject.setState() -> subject.notify() -> har observer.update(subject)
#        (pull: observer subject.getState() bulata | push: data notify ke saath aata)


# ============================================================
# 11. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Loose coupling: subject ko observers ke concrete type/naam nahi pata (sirf interface/callable)
#   2. Open/Closed: naya observer = naya class/function + subscribe, subject untouched
#   3. Runtime pe subscribe/unsubscribe (dynamic relationships)
#   4. Polling nahi: badlav par turant khabar (efficient, real-time)
#   5. Broadcast: ek event, kai dependents
#   6. Python me halka: callbacks/functions/emitter
#
# --- Nuksan ---
#   1. Unexpected updates / cascades: ek badlav se chain me kai updates (debug mushkil, "spaghetti")
#   2. Memory leaks (lapsed listener): observer unsubscribe na ho to zinda (weakref se bachav)
#   3. Notification order ki guarantee nahi (aur dependencies observers ke beech nahi honi chahiye)
#   4. Exception handling: ek observer ka error baaki ko rok sakta
#   5. Infinite loops (observer subject ko badal de)
#   6. Sync notify publisher ko block karta, dheema observer sabko dheema
#   7. Threading: concurrent subscribe/notify (lock, copy-on-iterate)
#   8. Testing/debug: "ye kisne chalaya?" (hidden control flow)
#
# --- Kab USE karein ---
#   [ok] Ek object ke badlav par kai dusre objects update hone hain aur unki ginti/identity pehle se tay nahi
#   [ok] Subject ko dependents se decouple rakhna (UI/model, domain events, plugins)
#   [ok] Event-driven design (GUI, signals, notifications, webhooks)
#   [ok] Real-time updates (price alerts, live dashboards), reactive values
#
# --- Kab NAHI karein ---
#   [x] Sirf ek fixed dependent hai -> seedha method call
#   [x] Kai objects ke beech many-to-many complex coordination -> Mediator
#   [x] Order/guarantee/transaction chahiye -> explicit calls / Chain of Responsibility / Pipeline
#   [x] Publisher aur subscriber alag processes/services me, broker chahiye -> Event Bus/Pub-Sub (file 59)
#   [x] Heavy/blocking kaam sync observer me -> queue/async/background job
#   [x] Control flow ko explicit rakhna zaroori (debug/readability) -> signals se bacho


# ============================================================
# 12. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Observer unsubscribe na karna (memory leak): detach/weakref/context manager
#   2. notify ke dauran original list par loop (observer khud ko hataye to doosra skip): copy par loop
#   3. Ek observer ki exception se baaki ko khabar na milna: try/except + logging
#   4. Observer me subject ko wapas badalna bina guard (infinite loop / recursion)
#   5. Observers ke beech order/dependency maan lena
#   6. Heavy/blocking kaam sync observer me (publisher dheema): async/queue
#   7. Pull/push confuse (push me bekaar data, pull me tight coupling)
#   8. Duplicate subscribe (ek observer do baar notify): set/check
#   9. Observer ko "mutable shared state" ke saath thread-safe na banana
#   10. Observer aur Mediator/Pub-Sub/Event Bus ko ek samajhna
#   11. Lambda ka weak reference (turant mar jata): zinda reference rakho
#   12. Bahut saare signals se hidden control flow (code samajhna mushkil): zaruri jagah hi use
#
# Interview Q&A:
#   Q1. Observer pattern kya hai?
#       A: One-to-many dependency: subject ki state badle to uske saare observers ko apne aap notification
#          milti hai, subject ko unke concrete class pata kiye bina.
#
#   Q2. Observer kab use karte hain?
#       A: Jab ek object ke badlav par kai dusre objects ko update karna ho aur unki ginti runtime pe badalti ho:
#          GUI events, notifications, price alerts, domain events, reactive UI.
#
#   Q3. Pull vs Push model?
#       A: Push: subject data notify ke saath bhejta. Pull: subject sirf khabar (aur khud ko) deta, observer jo
#          chahiye subject se khinchta. Aam taur par event object push, alag-alag zarurat par pull.
#
#   Q4. Observer aur Pub-Sub (Event Bus) me farak?
#       A: Observer me observers subject ko seedha subscribe (subject ko observers ka reference pata). Pub-Sub me
#          beech me broker/topic: publisher aur subscriber ek-doosre ko nahi jaante (zyada decoupled, async,
#          distributed ho sakta).
#
#   Q5. Observer aur Mediator me farak?
#       A: Observer: one-to-many broadcast, subject ke observers. Mediator: kai objects ke beech central coordinator
#          (many-to-many), objects ek-doosre se seedha baat nahi karte.
#
#   Q6. Observer aur Strategy/Callbacks me farak?
#       A: Callback ek function pass karna; Observer kai callbacks ki list ko ek event par notify karna.
#          Strategy ek algorithm swap karna.
#
#   Q7. Memory leak (lapsed listener) kaise bachayein?
#       A: Unsubscribe (detach), weakref (WeakMethod/WeakSet), context manager subscription, ya
#          weakref-based signal libraries (blinker default).
#
#   Q8. Python me Observer ke tareeke?
#       A: Callback list, EventEmitter, Signal (blinker/Django), property setter/descriptor, asyncio events/queues,
#          reactive libraries (RxPY).
#
#   Q9. Observer ke nuksan?
#       A: Cascading updates, order guarantee nahi, exceptions, memory leaks, infinite loops, debug mushkil,
#          sync notify block karta.
#
#   Q10. Real-world examples?
#        A: logging handlers, Future.add_done_callback, Django signals, blinker, tkinter/Qt, DOM events,
#           React/Vue reactivity, Kafka/pub-sub.
#
#   Q11. Async observers kaise?
#        A: asyncio.gather(...) se concurrent (return_exceptions=True), ya asyncio.Queue / background tasks.
#
#   Q12. Observer SOLID ka kaun sa principle follow karta hai?
#        A: OCP (naya observer bina subject badle), DIP (subject Observer abstraction par), SRP (notification
#           mechanism alag).


# ============================================================
# Quick Comparison
# ============================================================

# Observer   -> one-to-many notify (subject -> observers), subject ko observers ka reference
# Pub-Sub    -> broker/topic ke beech, publisher-subscriber ek-doosre ko nahi jaante (file 59)
# Mediator   -> many-to-many central coordinator (colleagues seedha baat nahi karte, file 53)
# Callback   -> ek function pass karna (Observer ka sabse chhota roop)
# Command    -> request ko object (queue/undo, file 48)
# Strategy   -> algorithm swap (file 46)
# Chain of Responsibility -> ek handler hi handle kare / pipeline (file 52)
#
# Observer = "YouTube subscribe: naya video aaya to notification"


# ============================================================
# Quick Revision
# ============================================================

# Observer
#     -> subject badle, saare observers ko automatic notify (one-to-many)
#
# Participants
#     -> Subject, Observer, ConcreteSubject, ConcreteObserver
#
# Push vs Pull
#     -> data bhejo vs khud khincho (event object push)
#
# Python
#     -> callbacks list, EventEmitter (on/off/once/emit), Signal (sender filter), descriptor/property,
#        asyncio.gather, weakref (WeakMethod/WeakSet)
#
# Dhyan
#     -> unsubscribe/weakref (leak), copy par loop, exception isolation, infinite loop guard, order, sync block
#
# Real-world
#     -> logging handlers, Future callbacks, Django signals/blinker, tkinter/Qt, DOM events, reactive UI
#
# vs Pub-Sub / Mediator
#     -> direct subscribe vs broker vs many-to-many coordinator
#
# Principles
#     -> OCP, DIP, loose coupling


# ============================================================
# Easy Memory Trick
# ============================================================

# Observer       -> "YOUTUBE SUBSCRIBE: NAYA VIDEO, NOTIFICATION"
# Subject        -> "ANNOUNCE KARTA HAI, KISI KA NAAM NAHI JAANTA"
# Push vs Pull   -> "BHEJO vs KHINCHO"
# Leak           -> "UNSUBSCRIBE YA weakref"
# notify loop    -> "COPY PAR LOOP"
# Exception      -> "EK KA ERROR, DOOSRON KO NA ROKE"
# Observer vs Pub-Sub -> "SEEDHA SUBSCRIBE vs BROKER KE BEECH"
# Python         -> "CALLBACK / SIGNAL / EMITTER"
