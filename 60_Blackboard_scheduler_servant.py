# Behavioral Patterns (overview): Blackboard, Scheduler, Servant

# Intent (maqsad) - teeno ek line me:
#   BLACKBOARD : Kai alag-alag "specialist" (knowledge sources) ek SHARED board (blackboard) par apna-apna kaam karte
#                hain jab unke kaam ka data board par aa jaye; koi fixed algorithm/order nahi, controller dekhta hai
#                kaun ab contribute kar sakta. Matlab: "specialists ki team ek whiteboard ke saamne, jise jo kaam dikhe
#                wo karke likh deta, aur dheere dheere hal nikalta."
#   SCHEDULER  : Kaam (tasks) KAB aur KIS ORDER me chalenge ye ek alag object (scheduler) tay karta hai (time, priority,
#                round-robin, recurring), task khud nahi jaante kab chalenge. Matlab: "traffic police / alarm clock".
#   SERVANT    : Ek helper object jo objects ke GROUP ko ek common kaam (service) deta hai, bina har class me wo kaam jodne
#                ke (jab sabme wahi interface ho). Matlab: "ek hi mazdoor/plumber society ke sab flats ka kaam karta".
#
# Ye teeno GoF ke 23 me nahi (overview level, ⭐⭐). Blackboard AI/speech/signal interpretation me, Scheduler OS/jobs/
# event loops me, Servant utility/helper design me aate. Pehle teeno ek-ek ke Python demo, phir comparison.

'''
  1. Blackboard
     1.1 Intent aur Problem (koi fixed algorithm nahi)
     1.2 Structure (Blackboard, KnowledgeSource, Controller)
     1.3 Implementation (sensor readings interpret)
     1.4 Naya specialist (extensibility), real-world, fayde-nuksan
  2. Scheduler
     2.1 Intent aur Problem (kaam kab chale: hard-coded sleep/loops)
     2.2 Structure (Task, Scheduler, Policy)
     2.3 Time-based scheduler (heapq, recurring, cancel)
     2.4 Priority scheduler (tie-break)
     2.5 Cooperative round-robin (generators)
     2.6 CPU scheduling simulation (round robin, quantum)
     2.7 Std lib: sched, threading.Timer, asyncio.call_later (asli), cron/APScheduler/Celery beat
     2.8 Pitfalls, fayde-nuksan
  3. Servant
     3.1 Intent aur Problem (har class me duplicate helper)
     3.2 Structure (Servant, Serviced objects, interface)
     3.3 Implementation (Protocol + servant), Python: functions, singledispatch
     3.4 Servant vs Utility class vs Mixin vs Visitor vs Strategy vs Facade
     3.5 Real-world, pitfalls, fayde-nuksan
  4. Teeno ka comparison
  5. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Blackboard
# ============================================================

# ------------------------------------------------------------
# 1.1 Intent aur Problem (koi fixed algorithm nahi)
# ------------------------------------------------------------
# Kuch problems ka seedha, ek-line algorithm nahi hota: speech recognition (awaaz -> shabd -> vaakya -> matlab),
# image/radar interpretation, medical diagnosis, planning, sensor fusion. Alag-alag expertise (specialists) hain,
# aur "kaun kab kaam kare" data par depend karta (opportunistic). Fixed pipeline (A -> B -> C) tab tootti jab input
# alag ho ya kuch step skip/repeat karna ho.

def interpret_pipeline_bad(raw):                      # fixed pipeline: order aur steps hard-coded
    tokens = raw.split()
    readings = dict(t.split(":") for t in tokens)
    temp_c = round((float(readings["temp"].rstrip("F")) - 32) * 5 / 9, 1)
    humidity = float(readings["hum"].rstrip("%"))
    return {"temp_c": temp_c, "humidity": humidity}

print(interpret_pipeline_bad("temp:72F hum:40%"))     # Output: {'temp_c': 22.2, 'humidity': 40.0}
# NUKSAN: naya step (alert/comfort) = pipeline function badlo; koi step optional/conditional ho to if-elif;
# specialists (parsing, units, alerts) alag teams/modules ho to ek hi function me ghusna; input alag format to dead-end.

# ------------------------------------------------------------
# 1.2 Structure (participants)
# ------------------------------------------------------------
#   Blackboard        : shared data store (current best hal, partial results)
#   KnowledgeSource   : ek specialist: can_contribute(blackboard) (kya mere kaam ka data aa gaya?) + contribute(...)
#   Controller        : loop: dekhe kaun-kaun contribute kar sakta, ek ko chune (priority), chalaye; jab koi na kar sake
#                       (ya goal mil jaye) ruk jaye
#
# Flow:  blackboard par raw data -> controller: ready sources? -> ek chuna, usne board par naya data likha ->
#        wo naye data se doosre sources ready ho gaye -> ... -> board par final hal
#
# Kuncha: Specialists ek-doosre ko NAHI jaante (sirf board ke data se judte). Order data decide karta (opportunistic).

# ------------------------------------------------------------
# 1.3 Implementation (sensor readings interpret)
# ------------------------------------------------------------
from abc import ABC, abstractmethod

class Blackboard:
    def __init__(self, **initial):
        self.data = dict(initial)
        self.trace = []                                # kis specialist ne kab kya kiya

class KnowledgeSource(ABC):
    priority = 0
    @abstractmethod
    def can_contribute(self, bb: Blackboard) -> bool: ...
    @abstractmethod
    def contribute(self, bb: Blackboard) -> None: ...
    @property
    def name(self): return type(self).__name__

class TextSplitter(KnowledgeSource):
    def can_contribute(self, bb): return "raw" in bb.data and "tokens" not in bb.data
    def contribute(self, bb): bb.data["tokens"] = bb.data["raw"].split()

class ReadingParser(KnowledgeSource):
    def can_contribute(self, bb): return "tokens" in bb.data and "readings" not in bb.data
    def contribute(self, bb):
        bb.data["readings"] = dict(t.split(":") for t in bb.data["tokens"] if ":" in t)

class UnitNormalizer(KnowledgeSource):
    def can_contribute(self, bb): return "readings" in bb.data and "normalized" not in bb.data
    def contribute(self, bb):
        r = bb.data["readings"]
        bb.data["normalized"] = {
            "temp_c": round((float(r["temp"].rstrip("F")) - 32) * 5 / 9, 1),
            "humidity": float(r["hum"].rstrip("%")),
        }

class AlertGenerator(KnowledgeSource):
    priority = 5                                       # ready hone par pehle chale
    def can_contribute(self, bb): return "normalized" in bb.data and "alerts" not in bb.data
    def contribute(self, bb):
        n, alerts = bb.data["normalized"], []
        if n["temp_c"] > 30: alerts.append("hot")
        if n["humidity"] < 30: alerts.append("dry")
        bb.data["alerts"] = alerts

class Controller:
    def __init__(self, sources): self.sources = list(sources)
    def run(self, bb, max_steps=50):
        for _ in range(max_steps):                     # guard: infinite loop se bachav
            ready = [ks for ks in self.sources if ks.can_contribute(bb)]
            if not ready:
                break                                  # koi aur contribute nahi kar sakta: ruk jao
            chosen = max(ready, key=lambda ks: ks.priority)
            chosen.contribute(bb)
            bb.trace.append(chosen.name)
        return bb

# Sources ko ULTE/random order me daala: order ka koi matlab nahi (data decide karega)
sources = [AlertGenerator(), UnitNormalizer(), ReadingParser(), TextSplitter()]
bb1 = Controller(sources).run(Blackboard(raw="temp:72F hum:40%"))
print(bb1.trace)                                       # Output: ['TextSplitter', 'ReadingParser', 'UnitNormalizer', 'AlertGenerator']
print(bb1.data["normalized"], bb1.data["alerts"])      # Output: {'temp_c': 22.2, 'humidity': 40.0} []

bb2 = Controller(sources).run(Blackboard(raw="temp:104F hum:20%"))
print(bb2.data["normalized"], bb2.data["alerts"])      # Output: {'temp_c': 40.0, 'humidity': 20.0} ['hot', 'dry']

# Input alag jagah se shuru: raw ki jagah tokens pehle se hain => TextSplitter ki zarurat hi nahi (opportunistic)
bb3 = Controller(sources).run(Blackboard(tokens=["temp:50F", "hum:55%"]))
print(bb3.trace)                                       # Output: ['ReadingParser', 'UnitNormalizer', 'AlertGenerator']
print(bb3.data["normalized"])                          # Output: {'temp_c': 10.0, 'humidity': 55.0}
# Fixed pipeline me ye 3rd case (tokens se shuru) alag function banata. Yahan same sources, controller ne data dekh ke chuna.

# ------------------------------------------------------------
# 1.4 Naya specialist (extensibility), real-world, fayde-nuksan
# ------------------------------------------------------------
class ComfortIndex(KnowledgeSource):                  # naya specialist: koi purani class nahi badli
    def can_contribute(self, bb): return "normalized" in bb.data and "comfort" not in bb.data
    def contribute(self, bb):
        n = bb.data["normalized"]
        bb.data["comfort"] = "comfortable" if 18 <= n["temp_c"] <= 26 and 30 <= n["humidity"] <= 60 else "uncomfortable"

sources.append(ComfortIndex())
bb4 = Controller(sources).run(Blackboard(raw="temp:72F hum:40%"))
print(bb4.data["comfort"], bb4.trace[-2:])             # Output: comfortable ['AlertGenerator', 'ComfortIndex']
bb5 = Controller(sources).run(Blackboard(raw="temp:104F hum:20%"))
print(bb5.data["comfort"], bb5.data["alerts"])         # Output: uncomfortable ['hot', 'dry']

# Real-world (Blackboard):
#   - Hearsay-II (speech understanding, original blackboard system): acoustic, phonetic, word, syntax specialists
#   - Sensor fusion / radar-sonar interpretation, medical diagnosis expert systems, planning/scheduling AI
#   - Compilers (multi-pass analyses ek shared symbol table/AST par), IDE language servers (many analyzers, shared model)
#   - Multi-agent systems, game AI (shared world model), collaborative problem solving, MLOps feature stores
#   - Apache UIMA, GATE (NLP pipelines: annotators ek shared document/CAS par), Spark ML pipelines (shared DataFrame)
#   - Wikipedia/Wiki-jaisa collaborative edit (log + many editors)
# Fayde: modular specialists (alag teams), naye specialist aasan, partial/uncertain data par kaam (opportunistic),
#        fixed order ki zarurat nahi. Nuksan: control flow samajhna mushkil (kaun kab), debugging/testing (nondeterminism),
#        board concurrency (locks), controller ki strategy tay karna mushkil, simple problems me over-engineering.
# Kab nahi: seedha deterministic algorithm/pipeline ho (use pipeline/Chain). Blackboard sirf jab order data par depend karta.


# ============================================================
# 2. Scheduler
# ============================================================

# ------------------------------------------------------------
# 2.1 Intent aur Problem (kaam kab chale: hard-coded sleep/loops)
# ------------------------------------------------------------
import time

def run_forever_bad():                                # har kaam ka apna while + sleep (ek hi thread me ghalat order)
    log = []
    for tick in range(1, 7):
        if tick % 2 == 0: log.append(f"t={tick} ping")           # har 2 par
        if tick == 5: log.append(f"t={tick} backup")             # 5 par ek baar
    return log

print(run_forever_bad())                              # Output: ['t=2 ping', 't=4 ping', 't=5 backup', 't=6 ping']
# NUKSAN: har naya kaam = loop me aur `if` (timing logic task ke saath ghula-mila), cancel/priority/recurring jodna
# mushkil, kaam lamba chala to baaki ruk jate, task ko "kab" ka gyaan hona (SRP toota), alag-alag timing policy testable nahi.
#
# Chahiye: task sirf "kya karna hai"; "kab/kis order" ek Scheduler decide kare (time, priority, repeat, cancel).

# ------------------------------------------------------------
# 2.2 Structure (participants)
# ------------------------------------------------------------
#   Task        : kaam (callable) + metadata (kab, priority, repeat)
#   Scheduler   : tasks ki queue (heap/list) rakhta, policy ke hisaab se agla task chunta aur chalata
#   Policy      : tay karti kaun agla (time order, priority, round-robin, fair share, deadline)
#   Clock       : (testing ke liye) waqt ka source: real clock ya naqli (fake) clock
#
# Flow:  scheduler.schedule(task, when/priority) ... scheduler.run() -> policy se agla task -> task chalao -> (repeat? reschedule)
# Kuncha: Task ko "kab" ka pata nahi. Scheduler policy badal sakta (Strategy). Naya task = schedule() call.

# ------------------------------------------------------------
# 2.3 Time-based scheduler (heapq, recurring, cancel)
# ------------------------------------------------------------
import heapq
import itertools

class TimerScheduler:
    def __init__(self):
        self.now = 0.0
        self._heap = []                                # (time, seq, task_id)
        self._seq = itertools.count()
        self._tasks = {}                               # task_id -> (fn, every)
        self._ids = itertools.count(1)

    def schedule(self, delay, fn, every=None):
        tid = next(self._ids)
        self._tasks[tid] = (fn, every)
        heapq.heappush(self._heap, (self.now + delay, next(self._seq), tid))
        return tid

    def cancel(self, tid):
        self._tasks.pop(tid, None)                     # lazily: heap me entry rahegi, run me skip

    def run_until(self, t_end):
        while self._heap and self._heap[0][0] <= t_end:
            when, _, tid = heapq.heappop(self._heap)
            if tid not in self._tasks:                 # cancelled
                continue
            self.now = when                            # fake clock aage
            fn, every = self._tasks[tid]
            fn(when)
            if every:                                  # recurring: agla run schedule
                heapq.heappush(self._heap, (when + every, next(self._seq), tid))
            else:
                del self._tasks[tid]
        self.now = max(self.now, t_end)

log = []
sched = TimerScheduler()
ping_id = sched.schedule(2, lambda t: log.append(f"t={t:g} ping"), every=2)
sched.schedule(5, lambda t: log.append(f"t={t:g} backup"))
sched.run_until(6)
print(log)                                             # Output: ['t=2 ping', 't=4 ping', 't=5 backup', 't=6 ping']
sched.cancel(ping_id)                                  # ping band
sched.schedule(2, lambda t: log.append(f"t={t:g} report"))      # abhi (t=6) se 2 baad = 8
sched.run_until(12)
print(log[4:])                                         # Output: ['t=8 report']       (ping cancel: 8, 10 par nahi chala)
print(sched.now)                                       # Output: 12.0
# Tasks me "kab" ka koi code nahi. recurring/cancel/delay scheduler ka kaam. Fake clock se test deterministic (sleep nahi).

# ------------------------------------------------------------
# 2.4 Priority scheduler (tie-break)
# ------------------------------------------------------------
class PriorityScheduler:
    def __init__(self):
        self._heap, self._seq = [], itertools.count()
    def add(self, priority, name):                     # chhota number = zyada priority
        heapq.heappush(self._heap, (priority, next(self._seq), name))   # seq: barabar priority me FIFO
    def run(self):
        order = []
        while self._heap:
            _, _, name = heapq.heappop(self._heap)
            order.append(name)
        return order

ps = PriorityScheduler()
for prio, name in [(5, "email"), (1, "payment"), (9, "log"), (1, "alert"), (5, "report")]:
    ps.add(prio, name)
print(ps.run())                                        # Output: ['payment', 'alert', 'email', 'report', 'log']
# payment/alert (priority 1) pehle, apas me jis order me aaye (FIFO). Starvation ka dhyan: low priority kabhi na chale
# to "aging" (intezaar karte-karte priority badhao).

# Aging: intezaar se priority behtar
class AgingScheduler:
    def __init__(self): self.tasks = []                # [priority, name, waited]
    def add(self, priority, name): self.tasks.append([priority, name, 0])
    def pick(self):
        best = min(self.tasks, key=lambda t: t[0] - t[2])    # effective priority = priority - waited
        self.tasks.remove(best)
        for t in self.tasks: t[2] += 1                  # baaki ka intezaar badha
        return best[1]

ag = AgingScheduler()
ag.add(1, "high1"); ag.add(1, "high2"); ag.add(1, "high3"); ag.add(3, "low")
print([ag.pick() for _ in range(4)])                   # Output: ['high1', 'high2', 'high3', 'low']

# ------------------------------------------------------------
# 2.5 Cooperative round-robin (generators)
# ------------------------------------------------------------
# Tasks generators: `yield` par control scheduler ko wapas (cooperative multitasking): asyncio ka bunyadi idea.
class RoundRobin:
    def __init__(self): self.tasks = []
    def spawn(self, gen): self.tasks.append(gen)
    def run(self):
        while self.tasks:
            task = self.tasks.pop(0)
            try:
                next(task)                              # ek step chalao (yield tak)
                self.tasks.append(task)                 # abhi baaki hai: line ke peeche
            except StopIteration:
                pass                                    # khatam

trace = []
def job(name, steps):
    for i in range(1, steps + 1):
        trace.append(f"{name}{i}")
        yield                                           # control wapas: doosre ko mauka

rr = RoundRobin()
rr.spawn(job("A", 3)); rr.spawn(job("B", 2)); rr.spawn(job("C", 4))
rr.run()
print(trace)                                           # Output: ['A1', 'B1', 'C1', 'A2', 'B2', 'C2', 'A3', 'C3', 'C4']
# Teen tasks interleave hue (ek thread me). B khatam hone ke baad A, C chalte rahe. Ek task `yield` na kare to baaki ruk jate
# (cooperative ki kamzori: blocking call event loop ko roke): isliye asyncio me `await`.

# Waqt ke saath: task `yield n` kare ("n unit baad jagana"): scheduler heap se
class SleepScheduler:
    def __init__(self): self.now, self._heap, self._seq = 0, [], itertools.count()
    def spawn(self, gen): heapq.heappush(self._heap, (0, next(self._seq), gen))
    def run(self):
        while self._heap:
            when, _, gen = heapq.heappop(self._heap)
            self.now = when
            try:
                delay = next(gen)                       # task batata kitna sona
                heapq.heappush(self._heap, (self.now + delay, next(self._seq), gen))
            except StopIteration:
                pass

events = []
def sleeper(name, delays):
    for d in delays:
        events.append(f"{name}@{ss.now}")
        yield d                                         # d unit so jao
ss = SleepScheduler()
ss.spawn(sleeper("fast", [1, 1, 1])); ss.spawn(sleeper("slow", [2.5]))
ss.run()
print(events)                                          # Output: ['fast@0', 'slow@0', 'fast@1', 'fast@2', 'slow@2.5']
# asyncio.sleep jaisa: event loop ek heap se "kab jagana" tay karta, ek thread me hazaaron tasks.

# ------------------------------------------------------------
# 2.6 CPU scheduling simulation (round robin, quantum)
# ------------------------------------------------------------
# OS scheduler: processes ko CPU ke time-slice (quantum) do. Round robin: har ko quantum, phir line ke peeche.
def round_robin(processes, quantum):
    queue = list(processes)                             # [(name, remaining)]
    clock, slices, done_at = 0, [], {}
    while queue:
        name, remaining = queue.pop(0)
        run = min(quantum, remaining)
        clock += run
        slices.append((name, run))
        if remaining - run > 0:
            queue.append((name, remaining - run))
        else:
            done_at[name] = clock
    return slices, done_at

slices, done_at = round_robin([("P1", 5), ("P2", 3), ("P3", 1)], quantum=2)
print(slices)                                          # Output: [('P1', 2), ('P2', 2), ('P3', 1), ('P1', 2), ('P2', 1), ('P1', 1)]
print(done_at, round(sum(done_at.values()) / len(done_at), 2))     # Output: {'P3': 5, 'P2': 8, 'P1': 9} 7.33
# Chhota quantum = responsive par context-switch zyada. Bada = FIFO jaisa. (Linux CFS, priority/MLFQ policies.)

# ------------------------------------------------------------
# 2.7 Std lib: sched, threading.Timer, asyncio.call_later (asli), cron/APScheduler/Celery beat
# ------------------------------------------------------------
import asyncio
import threading

# (a) asyncio.call_later (asli): event loop ek scheduler hai
async def call_later_demo():
    loop = asyncio.get_running_loop()
    fired = []
    loop.call_later(0.04, fired.append, "third (0.04s)")
    loop.call_later(0.01, fired.append, "first (0.01s)")
    loop.call_later(0.02, fired.append, "second (0.02s)")
    handle = loop.call_later(0.015, fired.append, "cancelled")
    handle.cancel()
    await asyncio.sleep(0.08)
    return fired

print(asyncio.run(call_later_demo()))                  # Output: ['first (0.01s)', 'second (0.02s)', 'third (0.04s)']

# (b) threading.Timer (asli): delay ke baad ek baar, cancel ho sakta
fired_t, done = [], threading.Event()
t1 = threading.Timer(0.02, lambda: (fired_t.append("t1 fired"), done.set()))
t2 = threading.Timer(0.5, lambda: fired_t.append("t2 fired"))
t1.start(); t2.start()
t2.cancel()                                            # t2 ko chalne se pehle roka
done.wait(timeout=2)
t1.join()
print(fired_t)                                         # Output: ['t1 fired']

# (c) sched.scheduler (std lib), file 48: enter(delay, priority, fn); run().
import sched
fake = [0.0]
s = sched.scheduler(timefunc=lambda: fake[0], delayfunc=lambda d: fake.__setitem__(0, fake[0] + d))
out = []
s.enter(3, 1, out.append, ("c",)); s.enter(1, 1, out.append, ("a",)); s.enter(1, 0, out.append, ("a-high-prio",))
s.run()
print(out)                                             # Output: ['a-high-prio', 'a', 'c']      (time, phir priority)

# Real-world (Scheduler):
#   - OS: process/thread scheduler (Linux CFS), I/O scheduler, interrupt handling
#   - Event loops: asyncio, Node.js libuv (timers phase), browser event loop (setTimeout, requestAnimationFrame)
#   - Jobs: cron (Unix), Windows Task Scheduler, Kubernetes CronJob, Celery beat, APScheduler, Airflow (DAG scheduler),
#           Quartz (Java), Sidekiq/Resque (Ruby), AWS EventBridge schedules
#   - Thread/process pools (ThreadPoolExecutor: queue + workers), game loops (update tick), UI frame scheduling
#   - Network: packet schedulers (QoS), load balancers (round-robin), rate limiters/token bucket
#   - Cron expression "*/15 9-17 * * 1-5" = scheduling DSL (Interpreter, file 56)
# Fayde: timing/policy ek jagah (SRP), tasks simple, priority/recurring/cancel/retry centralized, test (fake clock).
# Nuksan: scheduler bottleneck/single point of failure, starvation/priority inversion, missed deadlines/drift,
#         clock skew/timezone/DST (cron), overlapping runs (task lamba chala to agla kab?), thread-safety, durability
#         (restart par scheduled tasks gayab: persist karo).

# ------------------------------------------------------------
# 2.8 Pitfalls
# ------------------------------------------------------------
# --- Overlapping runs: har 1 sec ka task 3 sec chala to? (skip / queue / parallel: policy tay karo)
# --- Cancel: heap me se hatana O(n): lazy cancel (tid set se check) jaisa 2.3
# --- Starvation: low priority kabhi nahi chalta: aging (2.4)
# --- Blocking task cooperative scheduler/event loop ko ruka deta: await/yield, ya alag thread/process
# --- Drift: `sleep(1)` loop me kaam ka time jod kar waqt khisakta: next_run = start + n*interval (absolute) rakho
# --- Timezone/DST: cron par UTC use karo ya tz-aware library
# --- Persistence: restart par pending jobs kho jate (DB-backed scheduler: Celery beat/Quartz JDBC)
# --- Test: real sleep nahi, fake clock (2.3)

# Drift demo: relative sleep vs absolute schedule
def drift_demo():
    work = 0.3; interval = 1.0
    relative_runs, t = [], 0.0
    for _ in range(4):
        relative_runs.append(round(t, 1))
        t += work + interval                           # kaam + sleep(interval): 1.3 ka gap
    absolute_runs = [round(i * interval, 1) for i in range(4)]       # har run start + n*interval
    return relative_runs, absolute_runs
print(drift_demo())                                    # Output: ([0.0, 1.3, 2.6, 3.9], [0.0, 1.0, 2.0, 3.0])


# ============================================================
# 3. Servant
# ============================================================

# ------------------------------------------------------------
# 3.1 Intent aur Problem (har class me duplicate helper)
# ------------------------------------------------------------
# Kai alag-alag classes (Circle, Rectangle, Sprite) ko wahi common service chahiye (move_to, distance, serialize),
# par unme common base class nahi (ya base me bhaari kaam nahi daalna). Har class me wahi code copy?
class CircleBad:
    def __init__(self, x, y): self.x, self.y = x, y
    def move_to(self, nx, ny): self.x, self.y = nx, ny                  # copy 1
    def distance_to(self, other): return round(((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5, 2)     # copy 1

class SpriteBad:
    def __init__(self, x, y): self.x, self.y = x, y
    def move_to(self, nx, ny): self.x, self.y = nx, ny                  # copy 2
    def distance_to(self, other): return round(((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5, 2)     # copy 2

print(CircleBad(0, 0).distance_to(SpriteBad(3, 4)))    # Output: 5.0
# NUKSAN: duplicate code (bug fix kai jagah), har nayi class me phir copy, classes common base me bandhna ho to inheritance
# ka bojh (aur multiple inheritance ke jhamele), service ka logic objects ke andar bikhra.
# Chahiye: ek Servant (helper) jo kisi bhi "kaam ke layak" object par service chalaye, jab tak wo ek chhota interface
# (get/set position) deta ho.

# ------------------------------------------------------------
# 3.2 Structure (participants)
# ------------------------------------------------------------
#   Serviced interface : chhota contract (get_position(), set_position(x, y)) jo objects implement karte
#   Serviced objects   : Circle, Rectangle, Sprite (apna kaam, service ka code nahi)
#   Servant            : helper jo interface ke through objects par service chalata (move_to, distance, align)
#   Client             : servant ko object deta
#
# Flow:  client -> servant.move_to(obj, x, y) -> obj.set_position(x, y) (interface ke through)
# Kuncha: servant objects ko jaanta nahi, sirf interface. Objects servant ko nahi jaante. Servant aksar stateless.

# ------------------------------------------------------------
# 3.3 Implementation (Protocol + servant), Python: functions, singledispatch
# ------------------------------------------------------------
from typing import Protocol

class Positioned(Protocol):                              # Serviced interface (structural: inherit nahi)
    def get_position(self) -> tuple: ...
    def set_position(self, x: float, y: float) -> None: ...

class Circle:                                            # koi common base nahi
    def __init__(self, x, y, r): self._pos, self.r = (x, y), r
    def get_position(self): return self._pos
    def set_position(self, x, y): self._pos = (x, y)

class Rectangle:
    def __init__(self, x, y, w, h): self._pos, self.w, self.h = (x, y), w, h
    def get_position(self): return self._pos
    def set_position(self, x, y): self._pos = (x, y)

class Sprite:
    def __init__(self, x, y, image): self.x, self.y, self.image = x, y, image
    def get_position(self): return (self.x, self.y)
    def set_position(self, x, y): self.x, self.y = x, y

class MoveServant:                                       # Servant (stateless)
    @staticmethod
    def move_by(obj: Positioned, dx, dy):
        x, y = obj.get_position()
        obj.set_position(x + dx, y + dy)

    @staticmethod
    def move_to(obj: Positioned, x, y):
        obj.set_position(x, y)

    @staticmethod
    def distance(a: Positioned, b: Positioned):
        (ax, ay), (bx, by) = a.get_position(), b.get_position()
        return round(((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5, 2)

    @staticmethod
    def align_all(objs, x):                              # group par service: sabko ek x par
        for o in objs:
            _, y = o.get_position()
            o.set_position(x, y)

c, r, s = Circle(0, 0, 5), Rectangle(10, 10, 4, 3), Sprite(3, 4, "hero.png")
MoveServant.move_by(c, 3, 4)
MoveServant.move_to(r, 1, 1)
print(c.get_position(), r.get_position(), MoveServant.distance(c, Circle(0, 0, 1)))   # Output: (3, 4) (1, 1) 5.0
MoveServant.align_all([c, r, s], 7)
print(c.get_position(), r.get_position(), s.get_position())                          # Output: (7, 4) (7, 1) (7, 4)
# Circle, Rectangle, Sprite me move/distance/align ka koi code nahi. Teen alag classes (alag base), ek servant.
# Naya servant (SerializeServant, AnimateServant): shapes badle bina.

# Python: servant aksar sirf FUNCTIONS (module-level), class zaruri nahi:
def move_by(obj, dx, dy):
    x, y = obj.get_position()
    obj.set_position(x + dx, y + dy)

def bounding_box(shapes):
    xs = [s.get_position()[0] for s in shapes]
    ys = [s.get_position()[1] for s in shapes]
    return (min(xs), min(ys), max(xs), max(ys))

move_by(s, 1, 1)
print(bounding_box([c, r, s]))                           # Output: (7, 1, 8, 5)
# Duck typing: jis object me get_position/set_position hai, function chalega (Protocol sirf type-checker ke liye).

# Type-wise alag behaviour chahiye to singledispatch servant:
from functools import singledispatch

@singledispatch
def area(shape): raise TypeError(f"{type(shape).__name__} support nahi")
@area.register
def _(shape: Circle): return round(3.14159 * shape.r ** 2, 2)
@area.register
def _(shape: Rectangle): return shape.w * shape.h

print([area(x) for x in (Circle(0, 0, 2), Rectangle(0, 0, 3, 4))])      # Output: [12.57, 12]
# Servant + Visitor ka mel: type ke hisaab se alag servant function (file 55).

# ------------------------------------------------------------
# 3.4 Servant vs Utility class vs Mixin vs Visitor vs Strategy vs Facade
# ------------------------------------------------------------
# | Point            | Servant                              | Utility/static helper        | Mixin                         | Visitor                        | Facade                    |
# |------------------|--------------------------------------|------------------------------|-------------------------------|--------------------------------|---------------------------|
# | Maqsad           | Objects ke group ko common service   | Generic helper functions     | Behaviour class me mix        | Type-wise operation bahar se   | Subsystem simple          |
# | Objects ka interface | Chhota common interface chahiye  | Koi bhi (arguments)          | Host ke attributes par        | accept() + visit_x             | n/a                       |
# | Objects ko pata  | Servant ko nahi jaante               | n/a                          | Mixin ko jaante (inherit)     | accept() jaante                | Nahi                      |
# | Coupling         | Interface se (kam)                   | Kam                          | Inheritance (zyada)           | Medium                         | Kam                       |
# | Type-wise logic  | Nahi (ek interface par ek kaam)      | Nahi                         | Nahi                          | Haan                           | Nahi                      |
# | Python me        | Function/class with staticmethod     | math, shutil functions       | class Mixin                   | singledispatch / NodeVisitor   | module/class              |
#
# Ek line: Servant = "ek mazdoor jo society ke sab flats ka kaam kare (flat ko mazdoor ka pata nahi)". Utility = generic
# helper; Servant = ek khaas interface wale objects ke liye helper. Mixin = behaviour class ke andar mix.
#
# Python me Servant lagbhag "free function + duck typing": len(x), sorted(x), copy.copy(x), json.dumps(x) sab kisi bhi
# compatible object ki "service" dete: unme se kisi class ko inka pata nahi.

# ------------------------------------------------------------
# 3.5 Real-world, pitfalls, fayde-nuksan
# ------------------------------------------------------------
# Real-world (Servant):
#   - Python builtins: len(), sorted(), min/max(key=), sum(), reversed(), copy.copy/deepcopy(), json.dumps(), str(), print():
#     kisi bhi compatible (protocol wale) object ki service (__len__, __iter__, __lt__, __repr__)
#   - std lib: shutil (paths par), os.path, math, statistics, itertools, functools, operator, sorted/heapq
#   - Java: Collections/Arrays utility (sort, reverse: List par), Files (Path par), Spring *Utils; JS: Object.keys, Array.from
#   - Game/UI: MovementSystem/CollisionSystem (ECS): components par service (entities me logic nahi: servant jaisa)
#   - Services layer: Notification service jo kisi bhi "Notifiable" (email/phone wale) object ko notify kare
#   - Serialization/validation/export helpers jo "Serializable" interface wale objects par
# Fayde: duplicate code nahi, objects haldke, naya service nayi servant, interface par based (loose coupling), stateless
#        (thread-safe, testable). Nuksan: objects ko interface implement karna padta (get/set), servant ko object ke
#        andar ka access nahi (encapsulation ke bahar kaam limited), anemic domain model (logic objects me nahi),
#        servant "God utility" ban sakta, state wala servant shared ho to dikkat, naya object type alag behaviour chahe to
#        servant me if (isinstance) -> Visitor/singledispatch.
# Kab: ek hi service kai unrelated classes ko, aur common chhota interface bana sakte. Kab nahi: logic object ka
#      core behaviour hai (andar rakho: OOP), ya sirf ek class ko chahiye (uski apni method).

# Anemic domain model ka jaal: servant me saara logic, objects sirf data (OOP ka maqsad kam). Core domain logic objects me
# (Account.withdraw) rakho; generic cross-cutting service (distance, serialize, export) servant me.
class Account:
    def __init__(self, balance): self.balance = balance
    def withdraw(self, amt):                              # core rule object ke andar (invariant)
        if amt > self.balance: raise ValueError("insufficient funds")
        self.balance -= amt

acct = Account(100); acct.withdraw(30)
print(acct.balance)                                      # Output: 70


# ============================================================
# 4. Teeno ka comparison
# ============================================================

# | Point            | Blackboard                             | Scheduler                             | Servant                                |
# |------------------|----------------------------------------|---------------------------------------|----------------------------------------|
# | Sawaal           | Kaun specialist ab kaam kare (data se)?| Kaam KAB aur KIS ORDER me?            | Common kaam objects ke group ko kaise? |
# | Control          | Controller (data/priority)             | Scheduler (time/priority/policy)      | Client (servant ko object deta)        |
# | Shared           | Board (shared state)                   | Task queue                            | Kuch nahi (stateless)                  |
# | Components       | Specialists (ek-doosre ko nahi jaante) | Tasks (kab ka pata nahi)              | Objects (servant ko nahi jaante)       |
# | Order            | Data decide karta (opportunistic)      | Policy decide karti                   | Client decide karta                    |
# | Example          | Speech/sensor interpretation, UIMA     | OS scheduler, asyncio, cron           | len/sorted, MovementSystem, utilities  |
# | Doosre pattern se| Pipeline/Chain (fixed order), Observer | Strategy (policy), Command (task)     | Utility/Mixin/Visitor                  |
#
# Ek line: Blackboard = "whiteboard par specialists ki team". Scheduler = "alarm clock + traffic police".
# Servant = "society ka mazdoor jo sab flats ka kaam kare".
#
# Teeno dusre patterns se jude: Scheduler tasks Command hote (file 48), policy Strategy (file 46); Blackboard sources
# Observer jaise board ke badlav par react (file 47/59) ya Chain (file 52); Servant Visitor/Strategy/Utility ke kareeb.


# ============================================================
# 5. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Blackboard ko fixed pipeline ke liye lagana (order pata ho to Chain/Pipeline simple hai)
#   2. Blackboard controller me infinite loop (koi source board badalta rahe): max_steps/termination condition
#   3. Blackboard par concurrent access bina lock (race): lock/versioning
#   4. Scheduler me real sleep se test (slow/flaky): fake clock inject
#   5. Relative sleep se periodic job (drift): absolute next_run = start + n*interval
#   6. Overlapping runs ki policy na tay karna (lamba task chala to agla?): skip/queue/parallel decide karo
#   7. Priority scheduler me starvation (low priority kabhi nahi): aging
#   8. Blocking task cooperative scheduler/event loop me (sab ruk jate): await/yield ya alag thread
#   9. Scheduled jobs persist na karna (restart par kho jaye) ya timezone/DST bhoolna
#  10. Servant me state rakhna aur share karna (thread-safety)
#  11. Servant ko God utility banana / anemic domain model (core logic bhi servant me)
#  12. Servant ke andar `isinstance` ka chain (type-wise logic: Visitor/singledispatch)
#
# Interview Q&A:
#   Q1. Blackboard pattern kya hai? Kab?
#       A: Shared board par independent specialists apna kaam karte jab unke kaam ka data aa jaye; controller tay karta kaun
#          agla. Jab koi fixed algorithm nahi (speech/signal interpretation, AI planning, sensor fusion).
#
#   Q2. Blackboard aur pipeline (Chain) me farak?
#       A: Pipeline me order fix (A -> B -> C). Blackboard me order data/opportunistic, specialists ek-doosre ko nahi jaante,
#          kuch skip ya repeat ho sakta.
#
#   Q3. Scheduler pattern kya hai?
#       A: Tasks kab/kis order me chalenge ye ek scheduler tay karta (time, priority, round-robin, recurring, cancel);
#          tasks sirf "kya karna" jaante.
#
#   Q4. Scheduler aur Strategy/Command ka rishta?
#       A: Task = Command (callable + args). Scheduling policy = Strategy (priority/FIFO/round-robin swap).
#
#   Q5. Cooperative vs preemptive scheduling?
#       A: Cooperative: task khud control chhodta (yield/await): asyncio, generators; ek blocking task sab rok sakta.
#          Preemptive: OS/runtime zabardasti time-slice (threads, OS processes): fair par context-switch aur race.
#
#   Q6. Starvation aur aging?
#       A: Low priority task kabhi nahi chalta (high priority aate rehte). Aging: intezaar ke saath priority badhao.
#
#   Q7. Periodic job me drift kya hai?
#       A: Relative sleep (kaam + sleep) se waqt khisakta. Absolute schedule (start + n*interval) se rokna.
#
#   Q8. Servant pattern kya hai?
#       A: Ek helper (servant) jo ek common interface wale objects ke group ko service deta (move, serialize, distance)
#          bina har class me wo code daale. Objects servant ko nahi jaante.
#
#   Q9. Servant aur Utility class me farak?
#       A: Utility generic functions (koi bhi arguments). Servant ek khaas chhote interface (Protocol) wale objects ke
#          liye service; objects ko interface implement karna hota.
#
#   Q10. Servant aur Mixin/Visitor me farak?
#        A: Mixin behaviour class ke andar (inheritance). Visitor type-wise alag operation (accept/visit). Servant ek
#           interface par ek common service, objects me kuch jodta nahi.
#
#   Q11. Python me Servant kaise?
#        A: Module-level functions + duck typing/Protocol: len(), sorted(), copy.copy(), json.dumps(); ya static methods wali
#           class; type-wise ke liye functools.singledispatch.
#
#   Q12. Teeno ke real-world?
#        A: Blackboard: Hearsay-II, UIMA/GATE, sensor fusion. Scheduler: OS scheduler, asyncio, cron/Celery beat/Airflow.
#           Servant: Python builtins (len/sorted), java.util.Collections, ECS systems.


# ============================================================
# Quick Comparison
# ============================================================

# Blackboard -> shared board + specialists + controller (order data se, opportunistic)
# Scheduler  -> tasks ki queue + policy (kab aur kis order)
# Servant    -> stateless helper jo interface wale objects ke group ko service de
# Pipeline/Chain -> fixed order (Blackboard ka ulta)
# Strategy   -> Scheduler ki policy swap
# Command    -> Scheduler ka task
# Visitor    -> type-wise operation (Servant ka type-wise bhai)
#
# Blackboard = "whiteboard par specialists" | Scheduler = "alarm clock" | Servant = "society ka mazdoor"


# ============================================================
# Quick Revision
# ============================================================

# Blackboard
#     -> shared board + KnowledgeSources (can_contribute/contribute) + Controller loop; order data decide kare
#
# Scheduler
#     -> task queue (heapq) + policy (time/priority/round-robin); recurring, cancel, aging, fake clock; generators/
#        asyncio.call_later/sched/threading.Timer
#
# Servant
#     -> stateless helper + chhota interface (Protocol); Python me functions + duck typing/singledispatch
#
# Dhyan
#     -> Blackboard termination/concurrency; Scheduler drift/starvation/overlap/persist/timezone; Servant anemic model,
#        state share mat karo
#
# Real-world
#     -> Hearsay-II, UIMA; OS/asyncio/cron/Celery/Airflow; len/sorted/Collections/ECS systems
#
# Relation
#     -> Scheduler = Command + Strategy; Blackboard ~ Observer/Chain; Servant ~ Utility/Visitor


# ============================================================
# Easy Memory Trick
# ============================================================

# Blackboard  -> "WHITEBOARD PAR SPECIALISTS KI TEAM"
# Scheduler   -> "ALARM CLOCK + TRAFFIC POLICE"
# Servant     -> "SOCIETY KA MAZDOOR (SAB FLATS KA KAAM)"
# Blackboard  -> "ORDER DATA DECIDE KARE"
# Scheduler   -> "TASK KO 'KAB' KA PATA NAHI"
# Servant     -> "OBJECT KO SERVANT KA PATA NAHI"
# Drift       -> "ABSOLUTE SCHEDULE: start + n*interval"
# Starvation  -> "AGING SE BACHAO"
