# Structural Pattern: Facade

# Intent (maqsad):
#   Provide a UNIFIED, SIMPLE interface to a set of interfaces in a subsystem. Facade defines a
#   higher-level interface that makes the subsystem easier to use.
#   Matlab: Andar 5-10 complex classes hain jinhe sahi order me chalana padta hai. Un sab ke upar
#   ek chhoti si class (facade) rakh do jisme 1-2 simple methods hon: client sirf wahi bulaye.
#
# Real life: Restaurant ka waiter. Aap kitchen, chef, bartender, cashier se alag alag baat nahi karte.
# Waiter se bolte ho "ek thali", wo andar sab coordinate karta hai. Ya: car ka ignition button
# (andar fuel pump, starter, spark, ECU sab chalte hain), ya "Hey Google, good night" (lights, AC, alarm).
#
# Facade = kai classes ke upar SIMPLE interface (subsystem chhupta nahi, bas aasaan raasta milta hai).
# Adapter = ek class ka interface BADALTA hai. Mediator = andar ke objects ke beech baat-cheet sambhalta hai.

'''
  1. Intent aur Problem (complex subsystem, client sab jaane)
  2. Structure (Facade, Subsystem classes, Client)
  3. Implementation (ek class jo kai classes ko coordinate kare)
     3.1 Home theater example
     3.2 Order processing example (business logic ka flow)
     3.3 Facade subsystem ko lock nahi karta
     3.4 Kai facades / layered facade
  4. Facade vs Adapter (poora farak)
  5. Real-world examples
     5.1 requests library (HTTP ka facade)
     5.2 subprocess.run (Popen ka facade, asli chalega)
     5.3 shutil (file operations ka facade, asli chalega)
     5.4 SDK wrappers, service layer
     5.5 Aur jagah
  6. Pythonic tareeke (function, module, context manager)
  7. UML diagram
  8. Fayde-Nuksan, kab use karein / kab nahi
  9. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: client ko poora subsystem aur uska sahi order pata hona chahiye ---
# Movie dekhne ke liye: lights dim, projector on, screen niche, amplifier on, volume set, player play.

class Lights:
    def dim(self, level): return f"lights dimmed to {level}%"
    def on(self): return "lights on"

class Projector:
    def on(self): return "projector on"
    def set_input(self, src): return f"projector input={src}"
    def off(self): return "projector off"

class Amplifier:
    def on(self): return "amp on"
    def set_volume(self, v): return f"amp volume={v}"
    def off(self): return "amp off"

class StreamingPlayer:
    def on(self): return "player on"
    def play(self, movie): return f"playing '{movie}'"
    def stop(self): return "player stopped"
    def off(self): return "player off"

def watch_movie_bad(movie):
    # Client ko saari classes, unke methods aur SAHI ORDER pata hona chahiye
    lights, proj, amp, player = Lights(), Projector(), Amplifier(), StreamingPlayer()
    steps = [
        lights.dim(10),
        proj.on(),
        proj.set_input("streaming"),
        amp.on(),
        amp.set_volume(7),
        player.on(),
        player.play(movie),
    ]
    return steps

print(len(watch_movie_bad("Inception")))           # Output: 7
# Ye 7-step recipe har us jagah copy-paste jahan movie chalani hai. Band karne ka alag 5-step recipe.

# NUKSAN:
# 1. Client subsystem ki 4+ classes se tightly coupled (kisi ka naam/method badla to client tuta)
# 2. Order ka gyaan har jagah (projector pehle on ya amp? galat order = bug)
# 3. Code duplication: wahi sequence kai jagah
# 4. Subsystem complex hai to naye developer ko seekhne me der
# 5. Testing mushkil (har test me 4 objects setup)
#
# Chahiye: ek simple interface: watch_movie("Inception"), end_movie(). Andar ka jhamela facade sambhale.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Subsystem classes : asli kaam karne wali classes (Lights, Projector, Amplifier, Player).
#                       Inhe Facade ka pata NAHI hota (wo independent hain).
#   Facade            : subsystem ko jaanta hai, client ki zarurat ke hisaab se simple methods deta hai,
#                       andar sahi order me subsystem ko call karta hai.
#   Client            : Facade se baat karta hai (zyadatar). Zarurat ho to subsystem se seedha bhi.
#
# Flow:  Client -> facade.watch_movie() -> lights.dim(); projector.on(); amp.on(); player.play() ...
#
# Facade = "kuch nahi karta, sirf coordinate karta hai" (andar ke objects kaam karte hain).


# ============================================================
# 3. Implementation
# ============================================================

# ------------------------------------------------------------
# 3.1 Home theater example
# ------------------------------------------------------------

class HomeTheaterFacade:
    def __init__(self, lights=None, projector=None, amp=None, player=None):
        # subsystem inject (DI, file 33): test me fake daal sakte hain
        self.lights = lights or Lights()
        self.projector = projector or Projector()
        self.amp = amp or Amplifier()
        self.player = player or StreamingPlayer()

    def watch_movie(self, movie):
        return [
            self.lights.dim(10),
            self.projector.on(),
            self.projector.set_input("streaming"),
            self.amp.on(),
            self.amp.set_volume(7),
            self.player.on(),
            self.player.play(movie),
        ]

    def end_movie(self):
        return [
            self.player.stop(),
            self.player.off(),
            self.amp.off(),
            self.projector.off(),
            self.lights.on(),
        ]

theater = HomeTheaterFacade()
for step in theater.watch_movie("Inception"):
    print(step)
# Output:
# lights dimmed to 10%
# projector on
# projector input=streaming
# amp on
# amp volume=7
# player on
# playing 'Inception'

print(theater.end_movie())
# Output: ['player stopped', 'player off', 'amp off', 'projector off', 'lights on']

# Client ne sirf watch_movie("Inception") bola. Order, volume, input: sab facade me ek jagah.
# Order badalna ho (amp pehle) to sirf facade badlo, saare clients safe.

# ------------------------------------------------------------
# 3.2 Order processing example (business logic ka flow)
# ------------------------------------------------------------
# E-commerce me order dena = inventory check, payment, shipping label, email: 4 subsystems.

class Inventory:
    def __init__(self):
        self.stock = {"book": 3, "pen": 0}
    def check(self, item, qty):
        return self.stock.get(item, 0) >= qty
    def reserve(self, item, qty):
        self.stock[item] -= qty

class PaymentService:
    def charge(self, user, amount):
        if amount > 1000:
            raise RuntimeError("card declined (limit 1000)")
        return f"txn-{user}-{amount}"

class Shipping:
    def create_label(self, user, item):
        return f"LABEL[{user}:{item}]"

class Notifier:
    def __init__(self):
        self.sent = []
    def email(self, user, text):
        self.sent.append((user, text))

class OrderFacade:
    def __init__(self):
        self.inventory = Inventory()
        self.payment = PaymentService()
        self.shipping = Shipping()
        self.notifier = Notifier()

    def place_order(self, user, item, qty, price):
        # ek call me poora flow, sahi order, error handling ek jagah
        if not self.inventory.check(item, qty):
            return f"FAILED: {item} out of stock"
        try:
            txn = self.payment.charge(user, price * qty)
        except RuntimeError as e:
            return f"FAILED: {e}"
        self.inventory.reserve(item, qty)
        label = self.shipping.create_label(user, item)
        self.notifier.email(user, f"order confirmed ({txn})")
        return f"OK: {txn}, {label}"

shop = OrderFacade()
print(shop.place_order("amit", "book", 2, 300))     # Output: OK: txn-amit-600, LABEL[amit:book]
print(shop.place_order("amit", "pen", 1, 10))       # Output: FAILED: pen out of stock
print(shop.place_order("amit", "book", 1, 5000))    # Output: FAILED: card declined (limit 1000)
print(shop.inventory.stock["book"], shop.notifier.sent)
# Output: 1 [('amit', 'order confirmed (txn-amit-600)')]

# Dhyan: payment fail hua to inventory reserve nahi hua (order sahi rakha). Ye flow-knowledge facade ke paas hai.
# (Isi ko aksar "service layer" / "application service" bhi kehte hain.)

# ------------------------------------------------------------
# 3.3 Facade subsystem ko lock nahi karta
# ------------------------------------------------------------
# Facade sirf ek AASAAN raasta hai. Advanced client chahe to subsystem se seedha baat kare.
# (Facade subsystem ko "band" nahi karta; ye uski khaasiyat hai.)

amp = theater.amp                                   # subsystem tak seedha pahunch
print(amp.set_volume(11))                           # Output: amp volume=11
# Facade ne "volume=7 default" diya, par jise 11 chahiye wo amp se seedha le sakta hai.
# Agar subsystem ko ban hi karna ho to alag module/private naam (_amp) ya package ka __all__ me na rakhna.

# Subsystem facade ke bina bhi independent kaam karta hai:
print(Lights().on())                                # Output: lights on

# Test: facade ko fake subsystem do (DI se)
class FakeAmp:
    def __init__(self): self.calls = []
    def on(self): self.calls.append("on"); return "fake amp on"
    def set_volume(self, v): self.calls.append(f"vol{v}"); return f"fake vol {v}"
    def off(self): self.calls.append("off"); return "fake amp off"

fake = FakeAmp()
test_theater = HomeTheaterFacade(amp=fake)
test_theater.watch_movie("Test")
print(fake.calls)                                   # Output: ['on', 'vol7']

# ------------------------------------------------------------
# 3.4 Kai facades / layered facade
# ------------------------------------------------------------
# Bada subsystem ho to ek God-facade (sab kuch) mat banao. Alag-alag use-case ke liye alag facades,
# aur zarurat ho to ek facade doosre facade ko use kare (layers).

class AudioFacade:                                  # sirf audio ka simple interface
    def __init__(self, amp): self.amp = amp
    def party_mode(self):
        return [self.amp.on(), self.amp.set_volume(10)]

class VideoFacade:                                  # sirf video ka simple interface
    def __init__(self, projector, lights):
        self.projector, self.lights = projector, lights
    def cinema_mode(self):
        return [self.lights.dim(10), self.projector.on()]

class EntertainmentFacade:                          # upar ki layer: dono facades ko jodta hai
    def __init__(self):
        amp, proj, lights = Amplifier(), Projector(), Lights()
        self.audio = AudioFacade(amp)
        self.video = VideoFacade(proj, lights)
    def movie_night(self):
        return self.video.cinema_mode() + self.audio.party_mode()

print(EntertainmentFacade().movie_night())
# Output: ['lights dimmed to 10%', 'projector on', 'amp on', 'amp volume=10']
# Har facade chhota aur ek hi maqsad ka (SRP). Sab kuch ek class me thoos diya to wo "God object" ban jata hai.


# ============================================================
# 4. Facade vs Adapter (poora farak)
# ============================================================

# | Point              | Facade                                   | Adapter                                      |
# |--------------------|------------------------------------------|----------------------------------------------|
# | Maqsad             | SIMPLE karna (aasan raasta)              | COMPATIBLE banana (interface badalna)        |
# | Kitni classes      | KAI classes (subsystem)                  | Aam taur par EK class (adaptee)              |
# | Interface          | NAYA, chhota, simple interface banata hai| CLIENT ka expected (maujooda) interface deta |
# | Kisne interface tay| Facade ka designer (naya)                | Client ne pehle se tay kiya hua (Target)     |
# | Subsystem ko pata  | Nahi (independent)                       | Nahi (adaptee independent)                   |
# | Kab banta hai      | Design me (complexity chhupane ko)       | Aksar BAAD me (integration ke time)          |
# | Original access    | Chhodta hai (seedha bhi use ho sakta)    | Adapter ke bina adaptee client ke kaam ka nahi|
# | Real life          | Waiter / ignition button                 | Travel plug adapter                          |
#
# Ek line: Facade = "bahut sare ko ek aasan darwaza". Adapter = "ek cheez ka plug badlo".

# --- Side by side code ---
# Adapter: EK class, naya interface jo CLIENT ne maanga hai
class OldThermometer:
    def read_fahrenheit(self): return 98.6

class ThermometerAdapter:                           # Target: read_celsius() (client ka chahiya interface)
    def __init__(self, t): self.t = t
    def read_celsius(self):
        return round((self.t.read_fahrenheit() - 32) * 5 / 9, 1)

print(ThermometerAdapter(OldThermometer()).read_celsius())     # Output: 37.0

# Facade: KAI classes, naya simple interface (jo kisi ne pehle se tay nahi kiya tha)
class Heater:
    def start(self): return "heater on"
class Fan:
    def start(self): return "fan on"
class Sensor:
    def read(self): return 22

class ClimateFacade:                                # naya interface: make_comfortable()
    def __init__(self):
        self.heater, self.fan, self.sensor = Heater(), Fan(), Sensor()
    def make_comfortable(self):
        steps = [self.fan.start()]
        if self.sensor.read() < 25:
            steps.append(self.heater.start())
        return steps

print(ClimateFacade().make_comfortable())           # Output: ['fan on', 'heater on']

# Aksar saath: Facade ke andar ek subsystem class asal me ek Adapter hoti hai
# (jaise OrderFacade ke andar PaymentService vendor SDK ka adapter ho sakta hai).


# ============================================================
# 5. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 5.1 requests library (HTTP ka facade)
# ------------------------------------------------------------
# requests.get(url) ke andar: Session banana, Request object, PreparedRequest, HTTPAdapter,
# urllib3 PoolManager, connection, SSL, redirects, cookies, encoding, response parsing...
# Standard library me wahi kaam (urllib.request) lamba hai:
#
#   # Bina facade (urllib):
#   import urllib.request, json
#   req = urllib.request.Request(url, headers={"Accept": "application/json"})
#   with urllib.request.urlopen(req, timeout=5) as resp:
#       data = json.loads(resp.read().decode("utf-8"))
#
#   # Facade (requests):
#   import requests
#   data = requests.get(url, headers={"Accept": "application/json"}, timeout=5).json()
#
# Internet ki zarurat se yahan mini version (sirf structure dikhane ko):

class _Transport:
    def send(self, method, url, headers): return b'{"ok": true}'
class _Encoder:
    def decode(self, raw): return raw.decode("utf-8")
class _JsonParser:
    def parse(self, text):
        import json
        return json.loads(text)

class MiniRequests:                                 # Facade
    def __init__(self):
        self._t, self._e, self._p = _Transport(), _Encoder(), _JsonParser()

    def get_json(self, url, headers=None):
        raw = self._t.send("GET", url, headers or {})
        return self._p.parse(self._e.decode(raw))

print(MiniRequests().get_json("https://example.com/api"))     # Output: {'ok': True}

# ------------------------------------------------------------
# 5.2 subprocess.run (Popen ka facade, ASLI chalega)
# ------------------------------------------------------------
# subprocess.run() ek facade hai: Popen banana, communicate(), wait(), timeout handle, returncode,
# stdout/stderr collect: sab ek call me. Popen (andar ka subsystem) tak aap seedha bhi ja sakte ho.
import subprocess
import sys

result = subprocess.run([sys.executable, "-c", "print('hello from child')"],
                        capture_output=True, text=True, timeout=10)
print(repr(result.stdout), result.returncode)       # Output: 'hello from child\n' 0

# Wahi kaam Popen se (facade ke bina, zyada steps):
p = subprocess.Popen([sys.executable, "-c", "print('hello from child')"],
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
out, err = p.communicate(timeout=10)
print(repr(out), p.returncode)                      # Output: 'hello from child\n' 0

# check=True: error par exception (facade ka extra convenience)
try:
    subprocess.run([sys.executable, "-c", "import sys; sys.exit(3)"], check=True)
except subprocess.CalledProcessError as e:
    print("exit code", e.returncode)                # Output: exit code 3

# ------------------------------------------------------------
# 5.3 shutil (file operations ka facade, ASLI chalega)
# ------------------------------------------------------------
# shutil.copytree / make_archive / rmtree: andar os.walk, open, read/write chunks, mkdir, chmod,
# zipfile/tarfile, error handling. Ek line me.
import shutil
import tempfile
import os

root = tempfile.mkdtemp()
src = os.path.join(root, "project")
os.makedirs(os.path.join(src, "docs"))
for name, text in [("a.txt", "A"), ("docs/b.txt", "B")]:
    with open(os.path.join(src, name), "w") as f:
        f.write(text)

dst = os.path.join(root, "backup")
shutil.copytree(src, dst)                           # poora folder tree copy (recursive)
print(sorted(os.listdir(dst)))                      # Output: ['a.txt', 'docs']

archive = shutil.make_archive(os.path.join(root, "backup_zip"), "zip", dst)   # zip bana diya
print(os.path.basename(archive))                    # Output: backup_zip.zip

shutil.unpack_archive(archive, os.path.join(root, "restored"))                # zip khol diya
print(sorted(os.listdir(os.path.join(root, "restored"))))     # Output: ['a.txt', 'docs']

shutil.rmtree(root)                                 # poora tree delete
print(os.path.exists(root))                         # Output: False
# Bina shutil ke ye sab zipfile + os.walk + open + loops se manually likhna padta.
# Dhyan: shutil khud ek facade hai, andar ke os, zipfile, tarfile modules seedha use karna bhi allowed hai.

# ------------------------------------------------------------
# 5.4 SDK wrappers, service layer
# ------------------------------------------------------------
# SDK wrappers: cloud SDK me upload ke liye client banana, region, credentials, bucket, multipart, retry...
# Apni team ek `Storage.upload(path)` facade deti hai, andar boto3 ki 10 steps.
#
# Service layer (Django/Flask/Spring): views/controllers seedhe 5 repositories/models nahi bulate,
# `OrderService.place_order()` (facade) bulate hain. Controller patla, business flow ek jagah.
# (Upar 3.2 OrderFacade ye hi hai.)
#
# Mini: cloud SDK ka facade
class _Auth:
    def token(self): return "tok123"
class _Bucket:
    def put(self, key, data, token): return f"stored {key} ({len(data)}B) with {token}"
class _Retry:
    def run(self, fn):
        for _ in range(3):
            try:
                return fn()
            except IOError:
                continue
        raise IOError("upload failed")

class Storage:                                      # Facade: sirf upload()
    def __init__(self):
        self._auth, self._bucket, self._retry = _Auth(), _Bucket(), _Retry()

    def upload(self, key, data: bytes):
        token = self._auth.token()
        return self._retry.run(lambda: self._bucket.put(key, data, token))

print(Storage().upload("report.pdf", b"x" * 1024))  # Output: stored report.pdf (1024B) with tok123

# ------------------------------------------------------------
# 5.5 Aur jagah jahan Facade dikhta hai
# ------------------------------------------------------------
#   - Python std lib: subprocess.run, shutil, pathlib.Path (os.path ka facade), json.load/dumps,
#                     logging.basicConfig, urllib.request.urlopen, sqlite3.connect (module-level convenience),
#                     datetime.strptime
#   - Libraries: requests, pandas.read_csv (parser+type inference+IO ka facade), matplotlib.pyplot,
#                scikit-learn (fit/predict ka simple interface), sh, rich.print
#   - Frameworks: Django ORM (SQL ka facade), Flask (WSGI ka facade), SQLAlchemy Session
#   - Java: JDBC DriverManager convenience, Spring JdbcTemplate, SLF4J (logging facade)
#   - Systems: compilers (gcc: preprocessor + compiler + assembler + linker ek command), `git pull` (fetch+merge)
#   - Real life: waiter, ignition button, one-click "checkout", smart-home "good night" scene
#   - Architecture: API Gateway / BFF (Backend-for-Frontend) = microservices ke upar facade
#
# Pathlib bhi ek facade (os.path + open + glob + shutil functions ek object me):
from pathlib import Path
tmp = Path(tempfile.mkdtemp())
(tmp / "n.txt").write_text("namaste")                # open + write + close
print((tmp / "n.txt").read_text(), (tmp / "n.txt").suffix, (tmp / "n.txt").exists())   # Output: namaste .txt True
shutil.rmtree(tmp)


# ============================================================
# 6. Pythonic tareeke
# ============================================================

# Python me facade hamesha class nahi hona chahiye: function, module, ya context manager bhi facade ho sakte hain.

# ------------------------------------------------------------
# 6.1 Function as facade
# ------------------------------------------------------------
def quick_report(data):                             # ek function jo kai steps chhupata hai
    cleaned = [x for x in data if x is not None]
    total = sum(cleaned)
    avg = total / len(cleaned)
    return {"count": len(cleaned), "total": total, "avg": round(avg, 2)}

print(quick_report([10, None, 20, 30]))             # Output: {'count': 3, 'total': 60, 'avg': 20.0}

# ------------------------------------------------------------
# 6.2 Module as facade
# ------------------------------------------------------------
# Package ka __init__.py chhoti public API expose karta hai, andar ke sub-modules chhupe rehte hain:
#
#   mylib/__init__.py:
#       from ._parser import parse
#       from ._validator import validate
#       from ._exporter import export
#       __all__ = ["parse", "validate", "export"]       # public interface
#
#   user ka code:  from mylib import parse, export     (sub-modules ka naam bhi nahi jaanta)
# (Module pattern, file 42, me detail.)

# ------------------------------------------------------------
# 6.3 Context manager facade (setup + cleanup chhupana)
# ------------------------------------------------------------
from contextlib import contextmanager

@contextmanager
def database_session(url):
    conn = f"connected({url})"                      # connect
    tx = "begin"                                    # transaction shuru
    log = [conn, tx]
    try:
        yield log                                   # client kaam kare
        log.append("commit")
    except Exception:
        log.append("rollback")
        raise
    finally:
        log.append("close")                         # cleanup

with database_session("db://x") as s:
    s.append("insert row")
print(s)                                            # Output: ['connected(db://x)', 'begin', 'insert row', 'commit', 'close']

try:
    with database_session("db://x") as s2:
        raise ValueError("oops")
except ValueError:
    pass
print(s2)                                           # Output: ['connected(db://x)', 'begin', 'rollback', 'close']
# Client ne connect/begin/commit/rollback/close nahi likha: sab `with` ke peeche (facade).


# ============================================================
# 7. UML diagram
# ============================================================

#      +----------+           +----------------------+
#      |  Client  |---------->|       Facade         |
#      +----------+           +----------------------+
#                             | + operation()        |
#                             +----------------------+
#                                 |     |     |
#                  +--------------+     |     +--------------+
#                  v                    v                    v
#           +-------------+      +-------------+      +-------------+
#           | SubsystemA  |      | SubsystemB  |      | SubsystemC  |
#           +-------------+      +-------------+      +-------------+
#           | + a1() a2() |      | + b1() b2() |      | + c1() c2() |
#           +-------------+      +-------------+      +-------------+
#
#      (Client chahe to Subsystem se seedha bhi baat kar sakta hai: dotted line)
#
# Mermaid:
mermaid_facade = """
classDiagram
    class Facade {
        +operation()
    }
    class SubsystemA {
        +a1()
        +a2()
    }
    class SubsystemB {
        +b1()
        +b2()
    }
    class SubsystemC {
        +c1()
        +c2()
    }
    class Client
    Client ..> Facade : uses
    Facade --> SubsystemA
    Facade --> SubsystemB
    Facade --> SubsystemC
"""
print(mermaid_facade.strip().splitlines()[0])       # Output: classDiagram

# Flow:  Client -> facade.operation() -> subsystemA.a1(); subsystemB.b1(); subsystemC.c1()  (sahi order)


# ============================================================
# 8. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Simple interface: client ko subsystem ki complexity nahi dikhti
#   2. Loose coupling: client 1 facade se juda, 10 classes se nahi (subsystem badle to sirf facade badlo)
#   3. Code duplication kam: sequence/flow ek jagah
#   4. Layering: subsystem ko layers me baantna aasan (Facade = layer ka entry point)
#   5. Naye developer ke liye aasan shuruat (documentation jaisa)
#   6. Testing: subsystem fake karke facade test, ya facade fake karke client test
#   7. Subsystem ko freedom: andar badlo, bahar ka interface wahi
#
# --- Nuksan ---
#   1. God object ban sakta hai (sab kuch facade me thoos diya)
#   2. Ek aur layer: simple kaam ke liye extra indirection
#   3. Advanced features ka access chhoot sakta hai (facade sirf common cases expose karta hai)
#   4. Facade subsystem ko lock nahi karta: log bypass karke seedha use karte hain (coupling wapas)
#   5. Facade badalte subsystem ke saath sync me rakhna padta hai (maintenance)
#   6. Facade me business logic bharte jana (dheere dheere fat facade)
#
# --- Kab USE karein ---
#   [ok] Subsystem complex hai aur zyadatar clients ko sirf common kaam chahiye
#   [ok] Client ko kai classes ke sahi order ka gyaan nahi dena
#   [ok] Layered architecture: har layer ka ek entry point
#   [ok] Legacy/complex library ke upar saaf API (apni team ke liye)
#   [ok] Microservices ke upar API gateway / BFF
#
# --- Kab NAHI karein ---
#   [x] Subsystem pehle se simple hai (ek-do class): facade bekar layer
#   [x] Client ko poora fine-grained control chahiye har step par
#   [x] Interface badalna hai (ek class ko doosre interface me) -> Adapter
#   [x] Behaviour jodna hai same interface par -> Decorator
#   [x] Andar ke objects ke beech aapas ki baat-cheet coordinate karni hai -> Mediator
#   [x] Facade me saara business logic bharna (ek God class): behtar kai chhote facades / domain services


# ============================================================
# 9. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Facade, Adapter aur Mediator ko ek samajhna
#   2. Facade ko God object bana dena (sab kuch ek class me): use-case ke hisaab se chhote facades
#   3. Facade me business rules/zyada logic bharna (facade coordinate kare, domain logic domain me)
#   4. Subsystem classes ko Facade ka pata hona (subsystem facade par depend na kare, ulta nahi)
#   5. Facade ko subsystem ka replacement samajhna (subsystem ko seedha use karna bhi allowed hai)
#   6. Facade me subsystem ke saare methods hubahu forward karna (ye simple nahi, bas wrapper hai)
#   7. Facade ke andar hi subsystem ke objects `new` karna (DI se do, test aasan hoga)
#   8. Facade ke errors ko swallow karna (error translate/propagate karo)
#   9. Bahut chhote subsystem ke liye facade (over-engineering)
#   10. Facade ko global singleton bana dena (zaruri nahi, aksar stateless ya DI se)
#
# Interview Q&A:
#   Q1. Facade pattern kya hai?
#       A: Kai classes wale complex subsystem ke liye ek simple, unified interface dena.
#
#   Q2. Facade aur Adapter me farak?
#       A: Facade kai classes ke upar naya simple interface banata hai (simplify). Adapter ek class ka
#          interface client ke expected interface me badalta hai (compatibility).
#
#   Q3. Facade aur Mediator me farak?
#       A: Facade ek-taraf: client -> facade -> subsystem (subsystem ko facade ka pata nahi). Mediator
#          do-taraf: colleague objects mediator ke through aapas me baat karte hain (colleagues ko mediator ka pata hai).
#
#   Q4. Facade aur Proxy me farak?
#       A: Proxy ek hi object ke SAME interface par access control/lazy karta hai. Facade kai objects ke
#          upar NAYA simple interface deta hai.
#
#   Q5. Kya Facade subsystem ko chhupa deta hai?
#       A: Zaruri nahi. Facade ek aasan raasta hai; advanced client subsystem se seedha bhi baat kar sakta hai.
#
#   Q6. Facade ka God object problem?
#       A: Sab kuch ek facade me daalne se wo bahut bada ho jata hai. Use-case ke hisaab se chhote facades
#          ya layered facades banao.
#
#   Q7. Real-world examples?
#       A: requests, subprocess.run, shutil, pathlib, pandas.read_csv, Django ORM, SLF4J, service layer,
#          API gateway / BFF, compiler driver (gcc).
#
#   Q8. Facade aur Service Layer me rishta?
#       A: Application service layer aksar Facade hi hota hai: controllers ke liye ek simple interface,
#          andar repositories/domain objects ko coordinate karta hai.
#
#   Q9. Facade SOLID ka kaun sa principle follow karta hai?
#       A: SRP (complexity chhupane ka kaam alag), DIP (client concrete subsystem ki jagah facade par),
#          Law of Demeter / Principle of Least Knowledge (client sirf facade se baat kare).
#
#   Q10. Facade ko test kaise karte hain?
#        A: Subsystem ko constructor se inject karke fake daalo, aur verify karo ki sahi order me call hue.
#
#   Q11. Kai facades kab?
#        A: Jab subsystem bada ho aur alag use-cases hon (audio, video, billing): har ka chhota facade.
#
#   Q12. Python me facade ke simple roop?
#        A: Function, module (__init__.py ki public API), context manager.


# ============================================================
# Quick Comparison
# ============================================================

# Facade   -> kai classes ke upar SIMPLE interface (aasan raasta)
# Adapter  -> ek class ka interface BADLO (compatible)
# Decorator-> same interface, behaviour JODO
# Proxy    -> same interface, access CONTROL
# Mediator -> andar ke objects ki aapasi baat-cheet (do-taraf)
#
# Facade = "waiter": aap kitchen se baat nahi karte


# ============================================================
# Quick Revision
# ============================================================

# Facade
#     -> complex subsystem ke liye simple, unified interface
#
# Participants
#     -> Facade, Subsystem classes, Client
#
# Python
#     -> class, function, module (__init__ public API), context manager
#
# Dhyan
#     -> God object mat banao, subsystem ko lock nahi karta, DI se subsystem lo
#
# Real-world
#     -> requests, subprocess.run, shutil, pathlib, pandas.read_csv, service layer, API gateway
#
# vs Adapter
#     -> kai classes simple karna vs ek class ka interface badalna
#
# Principles
#     -> SRP, Law of Demeter, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Facade         -> "KAI KE UPAR EK AASAN DARWAZA"
# Waiter         -> "KITCHEN SE BAAT NAHI, WAITER SE"
# Adapter        -> "ADAPTER = PLUG CONVERTER (EK CLASS)"
# God facade     -> "SAB KUCH ME DAAL DIYA = MUSIBAT"
# Subsystem      -> "FACADE KO NAHI JAANTA"
# Lock nahi      -> "SEEDHA RAASTA BHI KHULA HAI"
# Python         -> "FUNCTION / MODULE / WITH = FACADE"
# Law of Demeter -> "SIRF DOST SE BAAT KARO"
