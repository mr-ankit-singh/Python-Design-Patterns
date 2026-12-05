# Structural Pattern: Bridge

# Intent (maqsad):
#   Decouple an ABSTRACTION from its IMPLEMENTATION so that the two can VARY INDEPENDENTLY.
#   Matlab: Jab class ke do alag-alag "dimensions" hon (kya cheez + kaise karna), to unhe inheritance se
#   mat jodo (M x N classes). Dono ko alag hierarchies me rakho aur composition se jodo (M + N classes).
#
# Real life: TV remote. Remote (abstraction: basic / advanced) aur TV (implementation: Sony / Samsung / LG).
# Koi bhi remote koi bhi TV chala sakta hai. Naya remote model ya naya TV brand: ek class add, baaki safe.
# Ya: shapes (circle, square) + colors (red, blue); notification (alert, reminder) + channel (email, SMS).
#
# Bridge = PEHLE se design (do dimensions alag rakho). Adapter = BAAD me (jo pehle se alag bane unhe jodo).
# Strategy = ek hi class ka behaviour swap (algorithm). Bridge me poori hierarchy (abstraction) swap hoti implementor se.

'''
  1. Intent aur Problem (class explosion: M x N)
  2. Structure (Abstraction, RefinedAbstraction, Implementor, ConcreteImplementor)
  3. Abstraction + Implementor hierarchies
     3.1 Shapes + Renderers
     3.2 Device + Remote
     3.3 Notification type + Channel
     3.4 Runtime pe implementor badalna
  4. Bridge vs Adapter vs Strategy
  5. Real-world examples
     5.1 Device + remote (upar), shapes + renderers (upar)
     5.2 DB dialects (SQLAlchemy jaisa)
     5.3 Logging (Logger + Handler, asli)
     5.4 Cross-platform GUI (Window + OS backend)
     5.5 Aur jagah
  6. Pythonic tareeke (Protocol, callable, dependency injection)
  7. UML diagram
  8. Fayde-Nuksan, kab use karein / kab nahi
  9. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: do dimensions inheritance se jodna = class explosion ---
# Shapes: Circle, Square. Rendering: Vector, Raster. Har combination ke liye alag class?
#   VectorCircle, RasterCircle, VectorSquare, RasterSquare   (2 x 2 = 4)
# Naya shape (Triangle) = 2 nayi classes. Naya renderer (OpenGL) = har shape ke liye nayi class.
# 5 shapes x 4 renderers = 20 classes. 10 x 10 = 100 classes!

class VectorCircleBad:
    def draw(self): return "Circle as vector lines"
class RasterCircleBad:
    def draw(self): return "Circle as raster pixels"
class VectorSquareBad:
    def draw(self): return "Square as vector lines"
class RasterSquareBad:
    def draw(self): return "Square as raster pixels"
# ... Triangle: VectorTriangleBad, RasterTriangleBad ...
# ... OpenGL renderer: OpenGLCircleBad, OpenGLSquareBad, OpenGLTriangleBad ...

print(VectorCircleBad().draw())                     # Output: Circle as vector lines

# NUKSAN:
# 1. Class explosion: M shapes x N renderers = M*N classes (maintain karna namumkin)
# 2. Duplicate code: "vector rendering ka logic" har shape ki class me copy
# 3. Naya shape ya naya renderer = bahut saari nayi classes (OCP toota)
# 4. Compile/definition time par combination fix: runtime pe renderer badal nahi sakte
# 5. Dono dimensions ek hi inheritance tree me ghus gaye (SRP/tight coupling)
#
# Chahiye: Shape hierarchy alag, Renderer hierarchy alag. Shape ke paas ek renderer ka reference (bridge).
#          Total classes M + N, aur combination runtime pe.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Abstraction        : high-level control (Shape). Implementor ka reference rakhta hai (yehi "bridge" hai).
#   RefinedAbstraction : Abstraction ke variants (Circle, Square).
#   Implementor        : low-level operations ka interface (Renderer: render_circle, render_square ya
#                        generic draw_line/draw_circle). Abstraction ke interface se alag ho sakta hai.
#   ConcreteImplementor: Implementor ke asli roop (VectorRenderer, RasterRenderer).
#   Client             : Abstraction + Implementor ko jodta hai (aksar constructor se).
#
# Flow:  client -> Circle(renderer).draw() -> renderer.draw_circle(...)  (abstraction implementor ko delegate)
#
# Kuncha: Abstraction HAS-A Implementor (composition). "Bridge" = wo composition ka reference.
#         Dono hierarchies independently badh sakti hain.


# ============================================================
# 3. Abstraction + Implementor hierarchies
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Shapes + Renderers
# ------------------------------------------------------------

class Renderer(ABC):                                # Implementor: low-level drawing primitives
    @abstractmethod
    def draw_circle(self, x, y, r) -> str: ...
    @abstractmethod
    def draw_rect(self, x, y, w, h) -> str: ...

class VectorRenderer(Renderer):                     # ConcreteImplementor
    def draw_circle(self, x, y, r): return f"vector circle at ({x},{y}) r={r}"
    def draw_rect(self, x, y, w, h): return f"vector rect at ({x},{y}) {w}x{h}"

class RasterRenderer(Renderer):
    def draw_circle(self, x, y, r): return f"raster circle at ({x},{y}) r={r} px"
    def draw_rect(self, x, y, w, h): return f"raster rect at ({x},{y}) {w}x{h} px"

class Shape(ABC):                                   # Abstraction
    def __init__(self, renderer: Renderer):
        self.renderer = renderer                    # <- BRIDGE (composition)

    @abstractmethod
    def draw(self) -> str: ...

    @abstractmethod
    def resize(self, factor): ...

class Circle(Shape):                                # RefinedAbstraction
    def __init__(self, renderer, x, y, r):
        super().__init__(renderer)
        self.x, self.y, self.r = x, y, r

    def draw(self): return self.renderer.draw_circle(self.x, self.y, self.r)
    def resize(self, factor): self.r *= factor

class Rectangle(Shape):
    def __init__(self, renderer, x, y, w, h):
        super().__init__(renderer)
        self.x, self.y, self.w, self.h = x, y, w, h

    def draw(self): return self.renderer.draw_rect(self.x, self.y, self.w, self.h)
    def resize(self, factor): self.w *= factor; self.h *= factor

vector, raster = VectorRenderer(), RasterRenderer()

print(Circle(vector, 5, 5, 10).draw())              # Output: vector circle at (5,5) r=10
print(Circle(raster, 5, 5, 10).draw())              # Output: raster circle at (5,5) r=10 px
print(Rectangle(vector, 0, 0, 4, 3).draw())         # Output: vector rect at (0,0) 4x3
print(Rectangle(raster, 0, 0, 4, 3).draw())         # Output: raster rect at (0,0) 4x3 px

c = Circle(vector, 1, 1, 2)
c.resize(3)
print(c.draw())                                     # Output: vector circle at (1,1) r=6

# 2 shapes + 2 renderers = 4 classes (2 + 2), combinations 4. Pehle ki tarah 2x2 nahi, 2+2.
# Naya shape (Triangle) = EK class, saare renderers ke saath chalega.
# Naya renderer (OpenGL) = EK class, saare shapes ke saath chalega.

class OpenGLRenderer(Renderer):                     # naya implementor
    def draw_circle(self, x, y, r): return f"GL circle ({x},{y}) r={r}"
    def draw_rect(self, x, y, w, h): return f"GL rect ({x},{y}) {w}x{h}"

print(Circle(OpenGLRenderer(), 0, 0, 1).draw())     # Output: GL circle (0,0) r=1
print(Rectangle(OpenGLRenderer(), 0, 0, 2, 2).draw())    # Output: GL rect (0,0) 2x2
# Shape classes me ek line nahi badli.

# ------------------------------------------------------------
# 3.2 Device + Remote
# ------------------------------------------------------------
# Remote (Abstraction): kaam ka high-level control. Device (Implementor): hardware ke low-level commands.

class Device(ABC):                                  # Implementor
    @abstractmethod
    def is_on(self) -> bool: ...
    @abstractmethod
    def power(self, on: bool): ...
    @abstractmethod
    def volume(self) -> int: ...
    @abstractmethod
    def set_volume(self, v: int): ...

class TV(Device):
    def __init__(self): self._on, self._vol = False, 30
    def is_on(self): return self._on
    def power(self, on): self._on = on
    def volume(self): return self._vol
    def set_volume(self, v): self._vol = max(0, min(100, v))

class Radio(Device):
    def __init__(self): self._on, self._vol = False, 10
    def is_on(self): return self._on
    def power(self, on): self._on = on
    def volume(self): return self._vol
    def set_volume(self, v): self._vol = max(0, min(50, v))          # radio ki max 50

class Remote:                                       # Abstraction
    def __init__(self, device: Device):
        self.device = device
    def toggle_power(self):
        self.device.power(not self.device.is_on())
    def volume_up(self):
        self.device.set_volume(self.device.volume() + 10)
    def volume_down(self):
        self.device.set_volume(self.device.volume() - 10)

class AdvancedRemote(Remote):                       # RefinedAbstraction (naye features, same implementor)
    def mute(self):
        self.device.set_volume(0)

tv, radio = TV(), Radio()
remote = Remote(tv)
remote.toggle_power(); remote.volume_up()
print(tv.is_on(), tv.volume())                      # Output: True 40

adv = AdvancedRemote(radio)
adv.toggle_power()
for _ in range(7): adv.volume_up()                  # 10 -> 80 chahta, par radio ki max 50
print(radio.is_on(), radio.volume())                # Output: True 50
adv.mute()
print(radio.volume())                               # Output: 0
# Remote ke variants (Remote, AdvancedRemote) aur Device ke variants (TV, Radio) alag badhte hain.

# ------------------------------------------------------------
# 3.3 Notification type + Channel
# ------------------------------------------------------------
# Type (abstraction): Alert, Reminder, Promo. Channel (implementor): Email, SMS, Push.
# 3 x 3 = 9 classes ki jagah 3 + 3 = 6.

class Channel(ABC):                                 # Implementor
    @abstractmethod
    def deliver(self, to: str, subject: str, body: str) -> str: ...

class EmailChannel(Channel):
    def deliver(self, to, subject, body): return f"EMAIL to {to} | {subject} | {body}"

class SmsChannel(Channel):
    def deliver(self, to, subject, body): return f"SMS to {to}: {subject} - {body[:20]}"

class PushChannel(Channel):
    def deliver(self, to, subject, body): return f"PUSH to {to}: {subject}"

class Notification:                                 # Abstraction
    def __init__(self, channel: Channel):
        self.channel = channel
    def send(self, to, message):
        raise NotImplementedError

class Alert(Notification):                          # RefinedAbstraction
    def send(self, to, message):
        return self.channel.deliver(to, "ALERT!", message.upper())

class Reminder(Notification):
    def send(self, to, message):
        return self.channel.deliver(to, "Reminder", f"Don't forget: {message}")

print(Alert(EmailChannel()).send("amit", "server down"))
# Output: EMAIL to amit | ALERT! | SERVER DOWN
print(Alert(SmsChannel()).send("amit", "server down"))
# Output: SMS to amit: ALERT! - SERVER DOWN
print(Reminder(PushChannel()).send("riya", "meeting at 5"))
# Output: PUSH to riya: Reminder
print(Reminder(EmailChannel()).send("riya", "meeting at 5"))
# Output: EMAIL to riya | Reminder | Don't forget: meeting at 5

# ------------------------------------------------------------
# 3.4 Runtime pe implementor badalna
# ------------------------------------------------------------
# Bridge ka ek bonus: abstraction ka implementor runtime pe badal sakte ho (inheritance me ye nahi hota).
alert = Alert(EmailChannel())
print(alert.send("amit", "disk full"))              # Output: EMAIL to amit | ALERT! | DISK FULL
alert.channel = SmsChannel()                        # runtime pe channel badla (email fail ho gaya, SMS pe)
print(alert.send("amit", "disk full"))              # Output: SMS to amit: ALERT! - DISK FULL

# Fallback chain (ek channel fail ho to agla): implementor ka implementor
class FallbackChannel(Channel):                     # khud bhi ek Channel (Composite/Decorator jaisa)
    def __init__(self, *channels): self.channels = channels
    def deliver(self, to, subject, body):
        errors = []
        for ch in self.channels:
            try:
                return ch.deliver(to, subject, body)
            except Exception as e:
                errors.append(str(e))
        raise RuntimeError("sab channel fail: " + "; ".join(errors))

class BrokenEmail(Channel):
    def deliver(self, to, subject, body): raise ConnectionError("smtp down")

safe_alert = Alert(FallbackChannel(BrokenEmail(), SmsChannel()))
print(safe_alert.send("amit", "db crash"))          # Output: SMS to amit: ALERT! - DB CRASH
# Alert ko pata hi nahi ki email fail hua aur SMS gaya: abstraction aur implementor alag the.


# ============================================================
# 4. Bridge vs Adapter vs Strategy
# ============================================================

# | Point          | Bridge                                | Adapter                            | Strategy                          |
# |----------------|---------------------------------------|------------------------------------|-----------------------------------|
# | Maqsad         | Abstraction + Implementation ALAG     | Incompatible interface JODNA       | Algorithm SWAP karna              |
# | Kab design     | PEHLE (upfront)                       | BAAD me (jab mismatch mile)        | Jab behaviour badalna ho          |
# | Hierarchies    | DO (abstraction + implementor), dono badhti| Ek (adaptee) + wrapper        | Ek context + kai strategies       |
# | Kya badalta    | Dono dimensions independently         | Interface convert                  | Ek step ka algorithm              |
# | Structure       | Abstraction HAS-A Implementor        | Adapter HAS-A Adaptee              | Context HAS-A Strategy            |
# | Abstraction badhna| Haan (RefinedAbstraction)          | Nahi                               | Nahi (context aam taur par ek)    |
# | Example        | Shape + Renderer, Remote + Device     | TextIOWrapper, payment SDK wrapper | sorted(key=...), compression algo |
#
# Structure UML me Bridge aur Strategy lagbhag same (HAS-A + interface). Fark INTENT aur SCALE me:
#   Strategy : ek class (Context) ko ek algorithm bahar se do, chhota, ek behaviour swap
#   Bridge   : poori hierarchy (abstraction ke variants) ko poori hierarchy (implementors) se alag karna, do
#              dimensions ki bhari design decision
#
# Ek line: Bridge = "do dimensions alag rakho, M+N". Adapter = "baad me jodo". Strategy = "behaviour swap".

# Strategy ka chhota example (Bridge se compare):
class Sorter:                                       # Context: ek hi class, strategy swap
    def __init__(self, key): self.key = key
    def sort(self, items): return sorted(items, key=self.key)

print(Sorter(len).sort(["ccc", "a", "bb"]))         # Output: ['a', 'bb', 'ccc']
print(Sorter(lambda s: s[-1]).sort(["ab", "ca", "bc"]))     # Output: ['ca', 'ab', 'bc']
# Yahan abstraction ki koi hierarchy nahi (Sorter ek). Bridge me abstraction (Shape/Remote/Notification)
# ke khud kai variants hote hain aur implementor ke bhi.

# Adapter jaisa mismatch: pehle se bane alag classes ko jodna (Bridge ka sawal nahi uthta, kyunki
# unhe pehle se alag-alag design nahi kiya gaya tha).


# ============================================================
# 5. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 5.1 Device + remote (3.2), shapes + renderers (3.1)
# ------------------------------------------------------------
# Upar dono dekhe. Real: Java AWT (Component + peer), JDBC (Connection abstraction + Driver implementation),
# Qt platform abstraction (QWidget + QPA backend), OpenGL/Vulkan/DirectX renderers.

# ------------------------------------------------------------
# 5.2 DB dialects (SQLAlchemy jaisa)
# ------------------------------------------------------------
# Query (abstraction): select/insert/limit ka high-level builder. Dialect (implementor): quoting, placeholder,
# LIMIT syntax. Query types (Select, Insert) x Dialects (SQLite, Postgres, MSSQL).

class Dialect(ABC):                                 # Implementor
    @abstractmethod
    def quote(self, name: str) -> str: ...
    @abstractmethod
    def placeholder(self) -> str: ...
    @abstractmethod
    def limit(self, sql: str, n: int) -> str: ...

class SQLiteDialect(Dialect):
    def quote(self, name): return f'"{name}"'
    def placeholder(self): return "?"
    def limit(self, sql, n): return f"{sql} LIMIT {n}"

class MySQLDialect(Dialect):
    def quote(self, name): return f"`{name}`"
    def placeholder(self): return "%s"
    def limit(self, sql, n): return f"{sql} LIMIT {n}"

class MSSQLDialect(Dialect):
    def quote(self, name): return f"[{name}]"
    def placeholder(self): return "?"
    def limit(self, sql, n):                         # alag syntax (TOP)
        return sql.replace("SELECT", f"SELECT TOP {n}", 1)

class Query:                                        # Abstraction
    def __init__(self, dialect: Dialect, table):
        self.d, self.table = dialect, table
    def sql(self) -> str:
        raise NotImplementedError

class SelectQuery(Query):                           # RefinedAbstraction
    def __init__(self, dialect, table, columns, limit=None):
        super().__init__(dialect, table)
        self.columns, self._limit = columns, limit
    def sql(self):
        cols = ", ".join(self.d.quote(c) for c in self.columns)
        sql = f"SELECT {cols} FROM {self.d.quote(self.table)}"
        return self.d.limit(sql, self._limit) if self._limit else sql

class InsertQuery(Query):
    def __init__(self, dialect, table, columns):
        super().__init__(dialect, table)
        self.columns = columns
    def sql(self):
        cols = ", ".join(self.d.quote(c) for c in self.columns)
        marks = ", ".join(self.d.placeholder() for _ in self.columns)
        return f"INSERT INTO {self.d.quote(self.table)} ({cols}) VALUES ({marks})"

for d in (SQLiteDialect(), MySQLDialect(), MSSQLDialect()):
    print(SelectQuery(d, "users", ["name", "age"], limit=5).sql())
# Output:
# SELECT "name", "age" FROM "users" LIMIT 5
# SELECT `name`, `age` FROM `users` LIMIT 5
# SELECT TOP 5 [name], [age] FROM [users]

print(InsertQuery(MySQLDialect(), "users", ["name", "age"]).sql())
# Output: INSERT INTO `users` (`name`, `age`) VALUES (%s, %s)
# 2 query types + 3 dialects = 5 classes (2x3 = 6 nahi). Naya DB = 1 class. Naya query type = 1 class.
# (File 27, Abstract Factory ke DB example se compare: wahan family match karna tha, yahan do dimensions alag.)

# ------------------------------------------------------------
# 5.3 Logging (Logger + Handler, ASLI)
# ------------------------------------------------------------
# Python logging me Logger (abstraction: levels, naming, hierarchy) aur Handler (implementor: StreamHandler,
# FileHandler, SMTPHandler...) alag hierarchies hain. Logger handler ko hold karta hai aur emit karwata hai.
import logging
import io

buf1, buf2 = io.StringIO(), io.StringIO()
logger = logging.getLogger("bridge-demo")
logger.setLevel(logging.INFO)
logger.propagate = False
logger.addHandler(logging.StreamHandler(buf1))      # implementor 1
h2 = logging.StreamHandler(buf2)                    # implementor 2 (alag format)
h2.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
logger.addHandler(h2)

logger.info("server started")
logger.warning("disk 90%")
print(buf1.getvalue().splitlines())                 # Output: ['server started', 'disk 90%']
print(buf2.getvalue().splitlines())                 # Output: ['[INFO] server started', '[WARNING] disk 90%']
# Logger ne ek baar log kiya, do alag implementors ne alag tarah se likha. Naya handler (Slack) = ek class.

# ------------------------------------------------------------
# 5.4 Cross-platform GUI (Window + OS backend)
# ------------------------------------------------------------
class WindowBackend(ABC):                           # Implementor: OS ke native calls
    @abstractmethod
    def draw_frame(self, title) -> str: ...
    @abstractmethod
    def draw_text(self, text) -> str: ...

class WinBackend(WindowBackend):
    def draw_frame(self, title): return f"Win32 CreateWindow('{title}')"
    def draw_text(self, text): return f"Win32 TextOut('{text}')"

class MacBackend(WindowBackend):
    def draw_frame(self, title): return f"Cocoa NSWindow('{title}')"
    def draw_text(self, text): return f"Cocoa NSText('{text}')"

class Window:                                       # Abstraction
    def __init__(self, backend: WindowBackend, title):
        self.backend, self.title = backend, title
    def render(self): return [self.backend.draw_frame(self.title)]

class DialogWindow(Window):                         # RefinedAbstraction
    def __init__(self, backend, title, message):
        super().__init__(backend, title)
        self.message = message
    def render(self): return super().render() + [self.backend.draw_text(self.message)]

print(DialogWindow(WinBackend(), "Warning", "Disk full").render())
# Output: ["Win32 CreateWindow('Warning')", "Win32 TextOut('Disk full')"]
print(DialogWindow(MacBackend(), "Warning", "Disk full").render())
# Output: ["Cocoa NSWindow('Warning')", "Cocoa NSText('Disk full')"]

# ------------------------------------------------------------
# 5.5 Aur jagah jahan Bridge dikhta hai
# ------------------------------------------------------------
#   - Python std lib: logging (Logger/Handler), json (JSONEncoder subclass), io (stream + codec), pathlib
#                     (PurePath + flavour/_Accessor purane versions), unittest (TestCase + runner/result)
#   - DB: JDBC/DB-API driver model, SQLAlchemy (engine + dialect), Django ORM backends
#   - GUI: Java AWT (Component + peers), Qt platform abstraction, Tk/Tcl, wxWidgets
#   - Graphics: Skia/Cairo/OpenGL/Vulkan backends, matplotlib (Figure + backend: Agg, SVG, PDF)
#   - Devices: remotes + TV/Radio, drivers (OS file API + filesystem driver)
#   - Messaging: notification type + channel, payment (Payment type + gateway)
#   - Reports: Report + Exporter (PDF / HTML / CSV)
#
# matplotlib (ASLI Bridge): Figure/Axes (abstraction) aur backend (Agg, SVG, PDF, Cairo) alag.
#   import matplotlib; matplotlib.use("Agg")      # implementor chuno
#   fig.savefig("x.png")  /  fig.savefig("x.svg") # same abstraction, alag implementation


# ============================================================
# 6. Pythonic tareeke
# ============================================================

# ------------------------------------------------------------
# 6.1 Protocol (inheritance ke bina implementor)
# ------------------------------------------------------------
from typing import Protocol

class Formatter(Protocol):                          # Implementor (structural)
    def format(self, title: str, rows: list) -> str: ...

class TextFormatter:
    def format(self, title, rows):
        return title + "\n" + "\n".join(f"- {r}" for r in rows)

class MarkdownFormatter:
    def format(self, title, rows):
        return f"# {title}\n" + "\n".join(f"* {r}" for r in rows)

class Report:                                       # Abstraction
    def __init__(self, formatter: Formatter): self.formatter = formatter
    def render(self, rows): return self.formatter.format("Report", rows)

class SortedReport(Report):                         # RefinedAbstraction
    def render(self, rows): return super().render(sorted(rows))

print(SortedReport(MarkdownFormatter()).render(["b", "a"]))
# Output:
# # Report
# * a
# * b
print(Report(TextFormatter()).render(["x"]))
# Output:
# Report
# - x

# ------------------------------------------------------------
# 6.2 Implementor = ek function/callable
# ------------------------------------------------------------
# Implementor me ek hi operation ho to class ki zarurat nahi, function bhi bridge ban sakta hai.
class Greeter:
    def __init__(self, write):                      # write = implementor (callable)
        self.write = write
    def greet(self, name): self.write(f"Hello {name}")

out = []
Greeter(out.append).greet("amit")                   # implementor: list.append
Greeter(lambda s: out.append(s.upper())).greet("riya")      # implementor: upper + append
print(out)                                          # Output: ['Hello amit', 'HELLO RIYA']
# Yehi Strategy jaisa dikhta hai: Bridge ka chhota roop. Dono dimensions bade hon tab asli Bridge.

# ------------------------------------------------------------
# 6.3 Dependency Injection se bridge
# ------------------------------------------------------------
# Bridge = "abstraction ko implementor constructor se do" = Dependency Injection (file 33). Composition root
# me tay karo kaunsa implementor (config se): app code me `if platform == ...` nahi.
BACKENDS = {"win": WinBackend, "mac": MacBackend}

def make_window(platform_name, title):
    return Window(BACKENDS[platform_name](), title)

print(make_window("mac", "Home").render())          # Output: ["Cocoa NSWindow('Home')"]


# ============================================================
# 7. UML diagram
# ============================================================

#      +---------------------+   implementor   +--------------------+
#      |    Abstraction      |---------------->|  <<interface>>     |
#      +---------------------+                 |  Implementor       |
#      | - implementor       |                 +--------------------+
#      | + operation()       |                 | + operationImpl()  |
#      |   implementor.operationImpl()         +--------------------+
#      +---------------------+                          ^
#               ^                                +------+-------+
#               |                                |              |
#      +---------------------+          +----------------+ +----------------+
#      | RefinedAbstraction  |          | ConcreteImplA  | | ConcreteImplB  |
#      +---------------------+          +----------------+ +----------------+
#      | + operation()       |          | operationImpl()| | operationImpl()|
#      +---------------------+          +----------------+ +----------------+
#
#      Do alag hierarchies (upar-neeche), beech me ek "bridge" (HAS-A reference).
#
# Mermaid:
mermaid_bridge = """
classDiagram
    class Abstraction {
        -implementor: Implementor
        +operation()
    }
    class RefinedAbstraction {
        +operation()
    }
    class Implementor {
        <<interface>>
        +operationImpl()
    }
    class ConcreteImplementorA {
        +operationImpl()
    }
    class ConcreteImplementorB {
        +operationImpl()
    }
    Abstraction <|-- RefinedAbstraction
    Abstraction o--> Implementor : bridge
    Implementor <|.. ConcreteImplementorA
    Implementor <|.. ConcreteImplementorB
"""
print(mermaid_bridge.strip().splitlines()[0])       # Output: classDiagram

# Flow:  client -> refinedAbstraction.operation() -> implementor.operationImpl() -> ConcreteImpl kaam


# ============================================================
# 8. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Class explosion nahi: M x N ki jagah M + N classes
#   2. Dono hierarchies independently badhti hain (naya shape / naya renderer, ek class)
#   3. Runtime pe implementor badalna (channel fallback, backend switch)
#   4. Open/Closed: abstraction aur implementor dono extend, purana code safe
#   5. SRP: high-level logic aur platform-specific logic alag
#   6. Client abstraction ke saath kaam karta hai, implementation ki details chhupi hain
#   7. Testing: implementor ko fake se badal kar abstraction test
#
# --- Nuksan ---
#   1. Complexity: do hierarchies + composition, chhote problem ke liye overkill
#   2. Pehle se sahi dimensions pehchanna mushkil (galat split = bekaar design)
#   3. Indirection: debug me "kaun kaun sa implementor chal raha" dekhna padta hai
#   4. Abstraction aur Implementor ke interfaces me balance (implementor bahut chhota ya bahut bada na ho)
#   5. Aksar Strategy ya DI se confuse; galat jagah laga diya to over-engineering
#   6. Implementor ke interface me naya method = saare concrete implementors badlo
#
# --- Kab USE karein ---
#   [ok] Class ke do (ya zyada) orthogonal dimensions hain (kya + kaise) aur dono badhne wale hain
#   [ok] M x N classes ka explosion dikh raha hai
#   [ok] Implementation runtime pe badalni hai (platform, channel, backend)
#   [ok] Platform-independent high-level code + platform-specific low-level (cross-platform)
#   [ok] Abstraction ke changes se implementation ko aur ulta, alag rakhna hai
#
# --- Kab NAHI karein ---
#   [x] Sirf ek dimension hai -> simple inheritance / Strategy
#   [x] Bas ek algorithm swap karna hai -> Strategy (function pass karo)
#   [x] Pehle se bane incompatible classes jodni hain -> Adapter
#   [x] Implementations kabhi nahi badlengi (YAGNI)
#   [x] Chhota project jahan 2-3 combos hi hain (seedha classes theek)


# ============================================================
# 9. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Bridge aur Adapter ko ek samajhna (pehle design vs baad me jodna)
#   2. Bridge aur Strategy ko ek samajhna (dono HAS-A; Bridge me abstraction ki apni hierarchy hoti hai)
#   3. Abstraction aur Implementor ka interface ek jaisa rakhna (phir fayda kya; implementor low-level ho)
#   4. Implementor me high-level logic daalna (ya abstraction me platform-specific code)
#   5. Galat dimensions chunna (jo dimensions orthogonal nahi, wo Bridge se alag nahi hote)
#   6. Ek hi dimension par Bridge laga dena (over-engineering)
#   7. Implementor interface bahut bada (har concrete ko saare methods likhne padte)
#   8. Abstraction me concrete implementor ka naam hard-code karna (inject karo)
#   9. Class explosion hone ka intezaar kiye bina pehle se Bridge (YAGNI) ya bahut der se (refactor mushkil)
#   10. Runtime pe implementor badalte waqt abstraction ka state consistent na rakhna
#   11. Implementor ko stateless/stateful ka dhyan na dena (shared ho to thread-safety)
#
# Interview Q&A:
#   Q1. Bridge pattern kya hai?
#       A: Abstraction aur implementation ko alag hierarchies me rakhna (composition se jodna) taaki dono
#          independently badal sakein; M x N classes ki jagah M + N.
#
#   Q2. Bridge kab use karte hain?
#       A: Jab class ke do orthogonal dimensions hon aur dono badhne wale hon (shape + renderer, notification
#          + channel), ya implementation runtime pe badalni ho.
#
#   Q3. Bridge aur Adapter me farak?
#       A: Bridge PEHLE se alag design karta hai (abstraction + implementation). Adapter BAAD me pehle se bane
#          incompatible classes ko jodta hai.
#
#   Q4. Bridge aur Strategy me farak?
#       A: Structure same (HAS-A interface). Strategy: ek context ka ek algorithm swap. Bridge: abstraction ki
#          poori hierarchy ko implementors ki hierarchy se alag rakhna (do dimensions).
#
#   Q5. Bridge aur Abstract Factory me rishta?
#       A: Abstract Factory bridge ke implementors (family) ko banane me kaam aa sakta hai: platform ke hisaab
#          se sahi family ka implementor create karna.
#
#   Q6. Bridge aur Dependency Injection?
#       A: DI se implementor abstraction ko constructor se milta hai: Bridge ka standard tareeka.
#
#   Q7. Real-world examples?
#       A: matplotlib backends, logging Logger + Handler, JDBC drivers, SQLAlchemy dialects, GUI toolkits
#          (AWT peers, Qt QPA), remote + device, notification + channel.
#
#   Q8. "Abstraction" aur "Implementation" ka matlab?
#       A: Abstraction = high-level control/interface (jo client use karta). Implementation = low-level
#          operations (platform/driver). Ye inheritance ke "base/derived" se alag hain.
#
#   Q9. Bridge ka UML me kya dikhta hai?
#       A: Do inheritance hierarchies (abstraction, implementor) aur unke beech composition (HAS-A) ka "bridge".
#
#   Q10. Bridge ke nuksan?
#        A: Zyada classes/indirection, sahi dimensions chunna mushkil, aksar overkill.
#
#   Q11. Bridge SOLID ka kaun sa principle follow karta hai?
#        A: OCP (dono extend), SRP (alag concerns), DIP (abstraction implementor interface par).
#
#   Q12. Bridge aur Decorator me farak?
#        A: Decorator same interface wrap karke behaviour jodta (chain). Bridge do alag interfaces
#           (abstraction/implementor) ko compose karta, kaam delegate hota hai.


# ============================================================
# Quick Comparison
# ============================================================

# Bridge    -> abstraction + implementation ALAG hierarchies (M+N), PEHLE se design
# Adapter   -> incompatible ko BAAD me jodo
# Strategy  -> ek context me algorithm swap
# Decorator -> same interface wrap, behaviour jodo
# Abstract Factory -> related objects ki family banao
#
# Bridge = "do dimensions, M + N"


# ============================================================
# Quick Revision
# ============================================================

# Bridge
#     -> abstraction ko implementation se alag karo, dono independently badlein
#
# Participants
#     -> Abstraction, RefinedAbstraction, Implementor, ConcreteImplementor, Client
#
# Core
#     -> Abstraction HAS-A Implementor (composition = bridge); M x N -> M + N
#
# Python
#     -> ABC/Protocol implementor, constructor injection, callable as implementor
#
# Dhyan
#     -> sahi orthogonal dimensions, Strategy/Adapter se confusion, over-engineering
#
# Real-world
#     -> matplotlib backends, logging Handler, SQLAlchemy dialects, remote + device, notification + channel
#
# vs Adapter
#     -> pehle design vs baad me jodna
#
# Principles
#     -> OCP, SRP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Bridge         -> "DO DIMENSIONS ALAG, JODO COMPOSITION SE"
# M x N          -> "M + N" (class explosion khatam)
# Remote + TV    -> "KOI BHI REMOTE, KOI BHI TV"
# Bridge vs Adapter -> "BRIDGE PEHLE, ADAPTER BAAD ME"
# Bridge vs Strategy-> "BRIDGE = DO HIERARCHY, STRATEGY = EK BEHAVIOUR"
# Runtime        -> "IMPLEMENTOR BADAL SAKTE HO"
# Python         -> "CONSTRUCTOR SE INJECT = DI"
