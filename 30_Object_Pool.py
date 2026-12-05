# Creational Pattern: Object Pool (extra)

# Intent (maqsad):
#   Keep a set of initialized, ready-to-use objects (a POOL) instead of creating and destroying
#   them on demand. Client pool se object UDHAAR leta hai, kaam karta hai, aur WAPAS kar deta hai.
#   Matlab: Mehenge objects (DB connection, thread, socket) baar baar banane/todne ke bajaye
#   pehle se kuch bana ke rakho aur REUSE karo.
#
# Real life: Library / cycle-sharing / hotel ke taxi. Taxi har customer ke liye nayi nahi banti;
# stand par kuch taxis hoti hain, customer leta hai, chhodta hai, agla customer wahi taxi leta hai.
#
# Prototype = clone karke naya banao.
# Object Pool = naya banao hi mat, purana wapas lo (reuse).
# (GoF ke 23 patterns me nahi hai, par bahut zaruri aur practical hai.)

'''
  1. Intent aur Problem (mehenge object baar baar banana)
  2. Structure (Pool, Reusable, Client)
  3. Implementation: basic pool
     3.1 acquire() aur release()
     3.2 Pool khali / limit (max size)
     3.3 Timeout ke saath wait (queue)
  4. Context manager (with block) se auto-release
  5. Implementation with queue.Queue (thread-safe)
     5.1 Threads ke saath asli test
     5.2 Object ko reset karna (release pe saaf karna)
     5.3 Unhealthy object hataana (validation)
  6. Real-world examples
     6.1 DB connection pool (sqlite par asli)
     6.2 Thread pool (ThreadPoolExecutor)
     6.3 HTTP session pool (requests.Session / urllib3)
     6.4 Aur jagah
  7. Aur variations
     7.1 Game object pool (bullets enable/disable)
     7.2 Lazy pool (zarurat pe banao, max tak)
     7.3 Kab Pool, kab nahi
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

import time

# --- Problem: har request pe naya DB connection ---
class SlowConnectionBad:
    created = 0

    def __init__(self):
        SlowConnectionBad.created += 1
        time.sleep(0.02)                  # handshake, auth, TLS (connect karna mehenga hai) ka naqli roop

    def query(self, sql):
        return f"result of {sql}"

    def close(self):
        pass

def handle_request_bad(n):
    conn = SlowConnectionBad()            # har request pe naya
    try:
        return conn.query(f"SELECT {n}")
    finally:
        conn.close()                      # aur phir fek do

start = time.perf_counter()
for i in range(10):
    handle_request_bad(i)
bad_time = time.perf_counter() - start
print(SlowConnectionBad.created)          # Output: 10
print(bad_time > 0.19)                    # Output: True     (10 x 0.02s = 0.2s sirf connect karne me)

# NUKSAN:
# 1. Har request pe mehenga setup (connect, handshake) aur phir destroy: time barbaad
# 2. Bahut saari concurrent requests -> bahut saare connections -> server/DB overload
#    (DB ke max connections ki limit hoti hai, jaise 100)
# 3. Limit nahi: 10,000 requests = 10,000 connections khulne ki koshish
# 4. Garbage collection ka bojh (baar baar bante-tootte objects)
#
# Chahiye: kuch connections EK BAAR banao, requests unhe udhaar lein aur wapas kar dein.
#          Total connections ki ek upper limit bhi mil jaye.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Reusable (Resource) : mehenga object (Connection, Thread, Socket, Buffer)
#   ObjectPool          : ready objects ka collection; acquire() aur release() deta hai
#   Client              : pool se acquire karta hai, use karta hai, release karta hai
#
# Flow:
#   Client -> pool.acquire() -> (idle object mila ya naya bana ya wait) -> use -> pool.release(obj)
#
# Pool ki zimmedari:
#   - objects ki max limit rakhna
#   - idle objects ko wapas dena (reuse)
#   - zarurat pade to naya banana (limit tak) ya wait karna
#   - (acha pool) release pe object reset karna, kharab object hataana


# ============================================================
# 3. Implementation: basic pool
# ============================================================

# ------------------------------------------------------------
# 3.1 acquire() aur release()
# ------------------------------------------------------------

class Connection:
    _next_id = 1

    def __init__(self):
        self.id = Connection._next_id
        Connection._next_id += 1
        self.queries = 0

    def query(self, sql):
        self.queries += 1
        return f"conn#{self.id}: {sql}"

    def __repr__(self):
        return f"Connection#{self.id}(queries={self.queries})"

class SimplePool:
    def __init__(self, factory, size):
        self._idle = [factory() for _ in range(size)]    # pehle se bana ke rakho (eager)
        self._in_use = []

    def acquire(self):
        if not self._idle:
            raise RuntimeError("Pool khali hai (saare objects use me)")
        obj = self._idle.pop()
        self._in_use.append(obj)
        return obj

    def release(self, obj):
        self._in_use.remove(obj)
        self._idle.append(obj)

    @property
    def stats(self):
        return f"idle={len(self._idle)}, in_use={len(self._in_use)}"

pool = SimplePool(Connection, size=2)
print(pool.stats)                         # Output: idle=2, in_use=0

c1 = pool.acquire()
print(c1.query("SELECT 1"))               # Output: conn#2: SELECT 1
print(pool.stats)                         # Output: idle=1, in_use=1

pool.release(c1)
print(pool.stats)                         # Output: idle=2, in_use=0

c2 = pool.acquire()                       # wahi purana object wapas (reuse!)
print(c2 is c1, c2.query("SELECT 2"))     # Output: True conn#2: SELECT 2
print(c2)                                 # Output: Connection#2(queries=2)

# Dekho: c2 NAYA object nahi tha, wahi purana c1 tha (queries count 2 tak pahunch gaya).
# Object banane ka kharcha sirf shuru me 2 baar hua, uske baad hazaaron acquire/release me zero.

# ------------------------------------------------------------
# 3.2 Pool khali / limit (max size)
# ------------------------------------------------------------
a = pool.acquire()                        # c2 abhi bhi liya hua hai, a doosra object
try:
    pool.acquire()                        # teesra maanga, par pool me sirf 2 the
except RuntimeError as e:
    print(e)                              # Output: Pool khali hai (saare objects use me)
pool.release(a)
pool.release(c2)
print(pool.stats)                         # Output: idle=2, in_use=0

# Ek galti jo pool me hoti hai: release ek hi object ko 2 baar karna
try:
    pool.release(a)                       # a to pehle hi wapas diya hua hai
except ValueError:
    print("double release pakda gaya")    # Output: double release pakda gaya

# ------------------------------------------------------------
# 3.3 Timeout ke saath wait (queue)
# ------------------------------------------------------------
# Pool khali ho to exception ki jagah thoda wait karna behtar hai (koi aur release kar dega).
# Iske liye queue.Queue sabse achha hai (section 5): get(timeout=...) built-in hai.


# ============================================================
# 4. Context manager (with block) se auto-release
# ============================================================

# Sabse badi galti: release bhool jana (leak: pool dheere dheere khali ho jata hai).
# Python ka `with` isse bachata hai: block khatam hote hi (error ho tab bhi) release ho jata hai.

from contextlib import contextmanager

class ManagedPool(SimplePool):
    @contextmanager
    def connection(self):
        obj = self.acquire()
        try:
            yield obj
        finally:
            self.release(obj)               # exception aaye tab bhi chalega

mp = ManagedPool(Connection, size=1)
with mp.connection() as conn:
    print(conn.query("SELECT 1"))           # Output: conn#3: SELECT 1
    print(mp.stats)                         # Output: idle=0, in_use=1
print(mp.stats)                             # Output: idle=1, in_use=0    (apne aap wapas)

# Error aaye tab bhi release:
try:
    with mp.connection() as conn:
        raise ValueError("kuch toot gaya")
except ValueError:
    pass
print(mp.stats)                             # Output: idle=1, in_use=0    (leak nahi hua)

# Hamesha `with pool.connection() as c:` use karo, acquire/release haath se mat likho.


# ============================================================
# 5. Implementation with queue.Queue (thread-safe)
# ============================================================

# Upar wala SimplePool multi-thread me safe nahi (do threads ek saath pop kar sakte hain).
# queue.Queue pehle se thread-safe hai, aur blocking + timeout bhi deta hai.

import queue
import threading

class ThreadSafePool:
    def __init__(self, factory, size, reset=None, is_healthy=None):
        self._factory = factory
        self._reset = reset                       # release pe object saaf karne ka function
        self._is_healthy = is_healthy             # object theek hai ya nahi
        self._size = size
        self._q = queue.Queue(maxsize=size)
        for _ in range(size):
            self._q.put(factory())

    def acquire(self, timeout=None):
        try:
            obj = self._q.get(timeout=timeout)    # khali hai to wait, timeout pe Empty
        except queue.Empty:
            raise TimeoutError(f"{timeout}s me koi object khali nahi hua") from None
        if self._is_healthy and not self._is_healthy(obj):
            obj = self._factory()                 # kharab tha, naya bana ke do (5.3)
        return obj

    def release(self, obj):
        if self._reset:
            self._reset(obj)                      # agle user ke liye saaf (5.2)
        self._q.put(obj)

    @contextmanager
    def using(self, timeout=None):
        obj = self.acquire(timeout)
        try:
            yield obj
        finally:
            self.release(obj)

    @property
    def idle(self):
        return self._q.qsize()

# --- Timeout: pool khali ho to wait fir TimeoutError ---
tp = ThreadSafePool(Connection, size=1)
held = tp.acquire()                               # akela object le liya
start = time.perf_counter()
try:
    tp.acquire(timeout=0.1)                       # doosre ko 0.1s wait, phir fail
except TimeoutError as e:
    waited = time.perf_counter() - start
    print(e)                                      # Output: 0.1s me koi object khali nahi hua
    print(0.09 < waited < 0.5)                    # Output: True
tp.release(held)

# ------------------------------------------------------------
# 5.1 Threads ke saath asli test
# ------------------------------------------------------------
# 3 connections ka pool, 12 threads. Har thread ek connection leta hai, thoda kaam karta hai,
# wapas karta hai. Sab 12 kaam ho jayenge, par KABHI 3 se zyada connection ek saath nahi chalenge.

class TrackedConnection:
    created = 0
    lock = threading.Lock()

    def __init__(self):
        with TrackedConnection.lock:
            TrackedConnection.created += 1
            self.id = TrackedConnection.created

active = 0
max_active = 0
counter_lock = threading.Lock()
used_ids = set()

def worker(pool):
    global active, max_active
    with pool.using() as conn:
        with counter_lock:
            active += 1
            max_active = max(max_active, active)
            used_ids.add(conn.id)
        time.sleep(0.02)                          # kaam
        with counter_lock:
            active -= 1

pool3 = ThreadSafePool(TrackedConnection, size=3)
threads = [threading.Thread(target=worker, args=(pool3,)) for _ in range(12)]
for t in threads: t.start()
for t in threads: t.join()

print(TrackedConnection.created)                  # Output: 3    (12 kaam, par connection sirf 3 bane)
print(max_active <= 3)                            # Output: True (kabhi 3 se zyada ek saath nahi)
print(sorted(used_ids))                           # Output: [1, 2, 3]
print(pool3.idle)                                 # Output: 3    (sab wapas)

# ------------------------------------------------------------
# 5.2 Object ko reset karna (release pe saaf karna)
# ------------------------------------------------------------
# Pool ka sabse bada khatra: purane user ka state agle user ko dikh jaye (data leak / bug).
# Isliye release pe object reset karo.

class Buffer:
    def __init__(self):
        self.data = []
        self.owner = None

def reset_buffer(b):
    b.data.clear()
    b.owner = None

bp = ThreadSafePool(Buffer, size=1, reset=reset_buffer)
with bp.using() as buf:
    buf.owner = "Amit"
    buf.data.append("secret")
with bp.using() as buf2:
    print(buf2.owner, buf2.data)                  # Output: None []    (Amit ka kuch nahi dikh raha)

# Reset ke bina:
bp_bad = ThreadSafePool(Buffer, size=1)
with bp_bad.using() as buf:
    buf.owner = "Amit"
    buf.data.append("secret")
with bp_bad.using() as buf2:
    print(buf2.owner, buf2.data)                  # Output: Amit ['secret']    (LEAK!)

# ------------------------------------------------------------
# 5.3 Unhealthy object hataana (validation)
# ------------------------------------------------------------
# Connection pada pada toot sakta hai (DB restart, timeout). Pool ko pata hona chahiye.

class FlakyConn:
    count = 0
    def __init__(self):
        FlakyConn.count += 1
        self.id = FlakyConn.count
        self.alive = True

fp = ThreadSafePool(FlakyConn, size=1, is_healthy=lambda c: c.alive)
with fp.using() as c:
    print("pehla:", c.id)                         # Output: pehla: 1
    c.alive = False                               # connection toot gaya

with fp.using() as c:
    print("doosra:", c.id, c.alive)               # Output: doosra: 2 True    (kharab hata ke naya diya)
# (Real pools: SQLAlchemy pool_pre_ping=True, pool_recycle=3600)


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 DB connection pool (sqlite par ASLI)
# ------------------------------------------------------------
import sqlite3
import os
import tempfile

class SQLitePool:
    def __init__(self, path, size):
        self._pool = ThreadSafePool(
            lambda: sqlite3.connect(path, check_same_thread=False),
            size=size,
        )

    def using(self, timeout=None):
        return self._pool.using(timeout)

db_path = os.path.join(tempfile.mkdtemp(), "demo.db")
setup = sqlite3.connect(db_path)
setup.execute("CREATE TABLE counters (n INTEGER)")
setup.commit()
setup.close()

dbpool = SQLitePool(db_path, size=2)

def insert_row(i):
    with dbpool.using() as conn:
        conn.execute("INSERT INTO counters VALUES (?)", (i,))
        conn.commit()

ts = [threading.Thread(target=insert_row, args=(i,)) for i in range(6)]
for t in ts: t.start()
for t in ts: t.join()

with dbpool.using() as conn:
    print(conn.execute("SELECT COUNT(*) FROM counters").fetchone()[0])   # Output: 6
# 6 inserts, sirf 2 connections. Real libraries:
#   SQLAlchemy: create_engine(url, pool_size=5, max_overflow=10, pool_pre_ping=True)
#   psycopg2.pool.ThreadedConnectionPool, Django CONN_MAX_AGE / persistent connections, pgbouncer

# ------------------------------------------------------------
# 6.2 Thread pool (ThreadPoolExecutor)
# ------------------------------------------------------------
# Thread banana mehenga hai. ThreadPoolExecutor kuch threads banata hai aur tasks me reuse karta hai.
from concurrent.futures import ThreadPoolExecutor

thread_names = set()

def task(n):
    thread_names.add(threading.current_thread().name)
    time.sleep(0.01)
    return n * n

with ThreadPoolExecutor(max_workers=3) as ex:
    results = list(ex.map(task, range(10)))

print(results)                                    # Output: [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]
print(len(thread_names) <= 3)                     # Output: True    (10 tasks, par threads 3 se zyada nahi)
# Tasks = clients, Threads = pooled objects. Naya thread har task ke liye nahi banta.
# (Java ExecutorService, Python multiprocessing.Pool, asyncio semaphores bhi isi family me.)

# ------------------------------------------------------------
# 6.3 HTTP session pool (requests.Session / urllib3)
# ------------------------------------------------------------
# Har request pe naya TCP + TLS connection mehenga hai. Session/urllib3.PoolManager connections
# ko pool me rakh ke keep-alive se reuse karta hai.
#
#   import requests
#   s = requests.Session()                        # andar urllib3 ka connection pool
#   for url in urls:
#       s.get(url)                                # same host par connection reuse (tez)
#   vs
#   for url in urls:
#       requests.get(url)                         # har baar naya connection (dheema)
#
#   Adapter se pool size: HTTPAdapter(pool_connections=10, pool_maxsize=20)
#   httpx.Client(limits=httpx.Limits(max_connections=100)), aiohttp.TCPConnector(limit=100)
#
# (Internet ki zarurat hone se yahan sirf code comment me hai; mock niche.)

class MockHTTPClient:
    connections_opened = 0

    def __init__(self):
        MockHTTPClient.connections_opened += 1    # TCP+TLS handshake
        self._open = True

    def get(self, url):
        return f"200 {url}"

http_pool = ThreadSafePool(MockHTTPClient, size=2)
for url in ["/a", "/b", "/c", "/d", "/e"]:
    with http_pool.using() as client:
        client.get(url)
print(MockHTTPClient.connections_opened)          # Output: 2    (5 requests, sirf 2 connection)

# ------------------------------------------------------------
# 6.4 Aur jagah jahan Object Pool dikhta hai
# ------------------------------------------------------------
#   - DB connection pools: SQLAlchemy, HikariCP (Java), pgbouncer, Django persistent connections
#   - Thread pools: ThreadPoolExecutor, Java ExecutorService, .NET ThreadPool
#   - Process pools: multiprocessing.Pool, ProcessPoolExecutor, gunicorn workers
#   - HTTP/socket pools: requests.Session, urllib3.PoolManager, httpx, aiohttp
#   - Game engines: bullets, particles, enemies (instantiate/destroy ki jagah enable/disable)
#   - Memory buffers: bytearray pools, Netty ByteBuf pool, GPU memory pools
#   - Worker / browser pools: Selenium/Playwright browser instances
#   - Python internals: small int cache, string interning, free lists (reuse ka idea)


# ============================================================
# 7. Pythonic tareeke
# ============================================================

# ------------------------------------------------------------
# 7.1 Game object pool (bullets enable/disable)
# ------------------------------------------------------------
# Game me bullets hazaaron bante/mitte hain. Naya banane ki jagah "active" flag on/off karte hain.

class Bullet:
    def __init__(self):
        self.active = False
        self.x = 0

class BulletPool:
    def __init__(self, size):
        self.bullets = [Bullet() for _ in range(size)]

    def spawn(self, x):
        for b in self.bullets:
            if not b.active:                      # pehla khali bullet
                b.active, b.x = True, x
                return b
        return None                               # pool full: spawn nahi hoga (limit)

    def despawn(self, b):
        b.active = False

bpool = BulletPool(2)
s1 = bpool.spawn(10)
s2 = bpool.spawn(20)
print(bpool.spawn(30))                            # Output: None     (pool full)
bpool.despawn(s1)
s3 = bpool.spawn(30)
print(s3 is s1, s3.x)                             # Output: True 30  (purana bullet reuse)

# ------------------------------------------------------------
# 7.2 Lazy pool: zarurat pe banao (max tak), eager nahi
# ------------------------------------------------------------
# Upar ke pool shuru me saare object bana lete the (eager). Kai baar lazy behtar: pehle idle
# dekho, nahi to naya banao (limit tak), warna wait.

class LazyPool:
    def __init__(self, factory, max_size):
        self._factory = factory
        self._max = max_size
        self._created = 0
        self._idle = queue.LifoQueue()
        self._lock = threading.Lock()

    def acquire(self, timeout=None):
        try:
            return self._idle.get_nowait()        # idle mila to wahi
        except queue.Empty:
            pass
        with self._lock:
            if self._created < self._max:         # limit se kam hai to naya
                self._created += 1
                return self._factory()
        return self._idle.get(timeout=timeout)    # limit pahunch gayi: wait

    def release(self, obj):
        self._idle.put(obj)

    @property
    def created(self):
        return self._created

lp = LazyPool(Connection, max_size=3)
print(lp.created)                                 # Output: 0    (shuru me kuch nahi bana)
x = lp.acquire()
lp.release(x)
y = lp.acquire()                                  # idle tha, naya nahi bana
print(lp.created, x is y)                         # Output: 1 True
z = lp.acquire()                                  # y abhi use me, to naya
print(lp.created)                                 # Output: 2

# ------------------------------------------------------------
# 7.3 Kab Pool, kab nahi?
# ------------------------------------------------------------
#   Pool: object banana MEHENGA ho (network, disk, thread) aur baar baar chahiye
#         ya limit lagani ho (max connections)
#   Pool nahi: object sasta (list, dict, chhoti class). Python ka allocator already tez hai,
#              pool code zyada complex aur bug wala ho sakta hai (stale state, leaks).


# ============================================================
# 8. UML diagram
# ============================================================

#   +----------+   acquire()   +--------------------+   manages   +-----------------+
#   |  Client  |-------------->|    ObjectPool      |------------>|  Reusable       |
#   +----------+   release()   +--------------------+             +-----------------+
#   | work()   |<--------------| - idle: Queue      |             | + operation()   |
#   +----------+               | - max_size         |             | + reset()       |
#                              | + acquire()        |             +-----------------+
#                              | + release(obj)     |
#                              +--------------------+
#
# Mermaid:
mermaid_pool = """
classDiagram
    class ObjectPool {
        -idle: Queue
        -max_size: int
        +acquire(timeout) Reusable
        +release(obj)
    }
    class Reusable {
        +operation()
        +reset()
    }
    class Client
    ObjectPool o--> Reusable : manages
    Client ..> ObjectPool : acquire / release
"""
print(mermaid_pool.strip().splitlines()[0])       # Output: classDiagram

# Flow:  Client -> pool.acquire()        (idle object ya wait)
#        Client -> obj.operation()       (kaam)
#        Client -> pool.release(obj)     (reset hoke wapas queue me)
#        (with pool.using() as obj: ye teeno apne aap)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Performance: mehenga setup baar baar nahi (connect/handshake ek baar)
#   2. Resource limit: max connections/threads (server overload se bachav)
#   3. Predictable memory: hazaaron create/destroy nahi (GC pressure kam)
#   4. Latency stable: acquire fast (idle object ready)
#   5. Backpressure: pool khali to client wait karta hai (traffic control)
#
# --- Nuksan ---
#   1. Complexity: acquire/release, timeout, thread-safety, health check
#   2. Stale state: reset na karo to purane user ka data agle ko dikhta hai (bug + security)
#   3. Leaks: release bhool gaye to pool dheere dheere khali (with / try-finally zaruri)
#   4. Idle objects memory/connections khaate hain (kuch use na ho tab bhi)
#   5. Kharab/expire objects (toota connection) pakadne ke liye validation chahiye
#   6. Deadlock ka darr: ek thread kai object ek saath maange aur pool chhota ho
#   7. Chhote/sasta objects ke liye ulta slow aur complex
#
# --- Kab USE karein ---
#   [ok] Object banana mehenga (DB/network connection, thread, process, browser)
#   [ok] Bahut saare clients, par ek saath limited resources (max connections)
#   [ok] Objects baar baar chahiye aur short time ke liye
#   [ok] Resource ki upper limit lagani hai
#
# --- Kab NAHI karein ---
#   [x] Object sasta (list, dataclass, chhota object): seedha banao
#   [x] Object me bahut state/identity hai jo reset karna mushkil hai
#   [x] Kam traffic, ek-do baar use: pool ka fayda nahi
#   [x] Object long-lived aur ek hi jagah use (singleton/DI kaafi)
#   [x] Bina library ke apna pool likhna (SQLAlchemy/urllib3/ThreadPoolExecutor already hain)


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. release() bhool jana (leak): hamesha with / try-finally
#   2. release ke baad object use karte rehna (doosre ke saath share ho jata hai)
#   3. Double release (ek object do baar wapas): pool me duplicate
#   4. Reset na karna: purane user ka state/data agle ko mil jata hai
#   5. Thread-unsafe list pe pool (SimplePool multi-thread me race): queue.Queue use karo
#   6. Pool bahut bada ya bahut chhota rakhna (DB ke max_connections se zyada, ya bottleneck)
#   7. Toote hue connection ko wapas pool me daal dena (validation / pre_ping chahiye)
#   8. Pool khali hone pe hamesha forever wait (timeout rakho)
#   9. Sasta object ka pool bana dena (premature optimization)
#   10. Har module me apna alag pool (resource limit bekaar): ek shared pool (composition root)
#
# Interview Q&A:
#   Q1. Object Pool pattern kya hai?
#       A: Mehenge objects ko pehle se bana ke pool me rakhna aur clients ko udhaar dena (acquire),
#          kaam ke baad wapas (release), taaki baar baar create/destroy na ho.
#
#   Q2. Kab use karte hain?
#       A: Jab object banana mehenga ho (DB connection, thread, socket) aur resource limit lagani ho.
#
#   Q3. Object Pool aur Singleton me farak?
#       A: Singleton me ek hi instance sab share karte hain. Pool me kai instances hain, har ek ek
#          time par ek client ke paas hota hai (exclusive), phir wapas.
#
#   Q4. Object Pool aur Flyweight me farak?
#       A: Flyweight me object ek saath kai jagah SHARE hota hai (immutable, intrinsic state).
#          Pool me object ek time pe ek hi client use karta hai (mutable, exclusive).
#
#   Q5. Object Pool aur Prototype me farak?
#       A: Prototype clone se naya banata hai. Pool naya banata hi nahi, purana reuse karta hai.
#
#   Q6. Pool ko thread-safe kaise banate hain?
#       A: queue.Queue (internal lock + blocking get) ya threading.Lock/Semaphore.
#
#   Q7. Pool khali ho to kya karein?
#       A: Wait (timeout ke saath), naya banana (max limit tak), ya error. Design par depend.
#
#   Q8. Reset kyun zaruri?
#       A: Object ke andar purane user ka state reh jata hai; agle user ko mil jaye to bug aur security
#          problem. Release pe reset/clean karo.
#
#   Q9. Real-world examples?
#       A: SQLAlchemy/HikariCP connection pools, ThreadPoolExecutor, requests.Session/urllib3,
#          game bullet pools, multiprocessing.Pool.
#
#   Q10. Context manager kyun?
#        A: Release guarantee (exception pe bhi), leak se bachav.
#
#   Q11. DB pool me pool_size aur max_overflow?
#        A: pool_size = hamesha rakhe jaane wale connections; max_overflow = extra temporary connections
#           (peak pe), baad me band.
#
#   Q12. Python me pool ke bina kya hota hai (memory)?
#        A: Python objects sasta hain, to chhote objects ka pool aksar nuksan. Pool sirf mehenge resources ke liye.


# ============================================================
# Quick Comparison
# ============================================================

# Singleton    -> ek hi instance, sab share
# Prototype    -> existing CLONE karke naya
# Object Pool  -> N instances, udhaar lo / wapas karo (EXCLUSIVE, REUSE)
# Flyweight    -> ek immutable object, kai jagah SHARE
# Factory      -> naya banata hai (reuse nahi)
#
# Pool = naya banao hi mat, purana wapas lo


# ============================================================
# Quick Revision
# ============================================================

# Object Pool
#     -> mehenge objects pehle se bana ke rakho, udhaar do, wapas lo, reuse karo
#
# Participants
#     -> Pool, Reusable object, Client
#
# Python
#     -> queue.Queue (thread-safe) + contextmanager (with pool.using() as obj)
#
# Dhyan
#     -> release guarantee, reset on release, health check, timeout, max size
#
# Real-world
#     -> DB connection pool, ThreadPoolExecutor, requests.Session, game bullet pools
#
# vs Singleton
#     -> kai exclusive instances vs ek shared instance
#
# Principles
#     -> resource management, SRP (lifecycle pool sambhale)


# ============================================================
# Easy Memory Trick
# ============================================================

# Object Pool   -> "UDHAAR LO, WAPAS DO"
# Singleton     -> "EK HI, SAB SHARE"
# Pool khali    -> "WAIT, NAYA (LIMIT TAK), YA ERROR"
# with          -> "RELEASE AUTO, LEAK NAHI"
# Reset         -> "WAPAS KARTE WAQT SAAF KARO"
# Python        -> "queue.Queue + contextmanager"
# Sasta object  -> "POOL MAT BANAO"
