# Creational Pattern: Abstract Factory

# Intent (maqsad):
#   Provide an interface for creating FAMILIES of related or dependent objects
#   without specifying their concrete classes.
#   Matlab: Ek saath use hone wale RELATED objects (ek "family") banane ka interface do,
#   bina concrete class ka naam bataye. Aur guarantee do ki family ke saare objects MATCH karte hain.
#
# Real life: Furniture shop. "Modern" collection me modern sofa + modern table + modern chair.
# "Victorian" collection me victorian sofa + victorian table + victorian chair.
# Tum collection chunte ho (factory), aur milta hai poora matching set. Modern sofa ke saath
# victorian table kabhi nahi milegi.
#
# Factory Method = EK product banata hai.
# Abstract Factory = product ki poori FAMILY banata hai (aksar kai factory methods ke saath).

'''
  1. Intent aur Problem (bina pattern ka code, mismatch ka dard)
  2. Structure (AbstractFactory, ConcreteFactory, AbstractProduct, ConcreteProduct, Client)
  3. Python implementation: ABC
     3.1 UI Toolkit example (Windows / Mac)
     3.2 Factory ka choice (runtime / config se)
     3.3 Nayi family add karna (aasan) vs naya product type add karna (mushkil)
     3.4 Testing: fake factory
  4. Python implementation: Protocol (inheritance ke bina)  -> UI Themes example
  5. Factory Method vs Abstract Factory (poora farak)
  6. Real-world examples
     6.1 Cross-platform UI themes (Light / Dark)
     6.2 DB backends (SQLite real + Postgres / MySQL family)
     6.3 Cloud providers (AWS / Azure / GCP)
  7. Pythonic tareeke (dataclass kit, namespace/module, dict of classes)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: alag alag objects khud bana ke mix kar dena ---
# Ek UI banani hai jisme Button aur Checkbox hain. Windows pe Windows jaise, Mac pe Mac jaise dikhne chahiye.

class WinButtonBad:
    def render(self): return "[ Windows Button ]"

class MacButtonBad:
    def render(self): return "( Mac Button )"

class WinCheckboxBad:
    def render(self): return "[x] Windows Checkbox"

class MacCheckboxBad:
    def render(self): return "(x) Mac Checkbox"

def build_ui_bad(os_name):
    # Client ko SAARI concrete classes pata hain, aur har jagah ye if-elif likhna padega
    if os_name == "windows":
        button, checkbox = WinButtonBad(), WinCheckboxBad()
    elif os_name == "mac":
        button, checkbox = MacButtonBad(), MacCheckboxBad()
    else:
        raise ValueError("Unknown OS")
    return button.render() + " " + checkbox.render()

print(build_ui_bad("mac"))                    # Output: ( Mac Button ) (x) Mac Checkbox

# Aur ek galti ho sakti hai (mismatch): koi developer galti se mix kar de
mixed = WinButtonBad().render() + " " + MacCheckboxBad().render()
print(mixed)                                  # Output: [ Windows Button ] (x) Mac Checkbox   (bemel UI!)

# NUKSAN:
# 1. Client (build_ui_bad) har concrete class se bandha hai (tight coupling)
# 2. Naya OS (Linux) aaya -> har jagah jahan ye if-elif hai wahan badlo (OCP tuta)
# 3. Family mix ho sakti hai (Windows button + Mac checkbox) aur koi rokne wala nahi
# 4. Kai products (Button, Checkbox, Menu, Slider...) ho to har jagah 2x, 3x, 4x if-elif
#
# Chahiye: ek "factory" chuno (Windows ya Mac), aur wo khud guarantee de ki uske sab products match karte hain.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   AbstractFactory   : interface jisme family ke HAR product ke liye ek create_xxx() method hai
#                       (GUIFactory: create_button(), create_checkbox())
#   ConcreteFactory   : ek poori family ke concrete products banata hai
#                       (WindowsFactory, MacFactory)
#   AbstractProduct   : har product TYPE ka interface (Button, Checkbox)
#   ConcreteProduct   : har family ka asli product (WindowsButton, MacButton, WindowsCheckbox, MacCheckbox)
#   Client            : sirf AbstractFactory aur AbstractProduct jaanta hai. Concrete naam nahi.
#
# Do dimensions samjho (grid):
#
#                       Button           Checkbox
#   Windows family  WindowsButton    WindowsCheckbox     <- WindowsFactory banata hai (ek row)
#   Mac family      MacButton        MacCheckbox         <- MacFactory banata hai    (ek row)
#                   ^ AbstractProduct Button  ^ AbstractProduct Checkbox  (ek column = ek interface)
#
#   Row = ek ConcreteFactory (ek family).  Column = ek AbstractProduct (ek product type).


# ============================================================
# 3. Python implementation: ABC
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 UI Toolkit example
# ------------------------------------------------------------

# --- Abstract Products ---
class Button(ABC):
    style = "generic"

    @abstractmethod
    def render(self) -> str: ...

    def click(self) -> str:
        return f"{self.style} button clicked"

class Checkbox(ABC):
    style = "generic"

    def __init__(self):
        self.checked = False

    @abstractmethod
    def render(self) -> str: ...

    def toggle(self) -> bool:
        self.checked = not self.checked
        return self.checked

# --- Concrete Products: Windows family ---
class WindowsButton(Button):
    style = "windows"
    def render(self):
        return "[ Windows Button ]"

class WindowsCheckbox(Checkbox):
    style = "windows"
    def render(self):
        return "[x] Windows Checkbox" if self.checked else "[ ] Windows Checkbox"

# --- Concrete Products: Mac family ---
class MacButton(Button):
    style = "mac"
    def render(self):
        return "( Mac Button )"

class MacCheckbox(Checkbox):
    style = "mac"
    def render(self):
        return "(x) Mac Checkbox" if self.checked else "( ) Mac Checkbox"

# --- Abstract Factory ---
class GUIFactory(ABC):
    @abstractmethod
    def create_button(self) -> Button: ...

    @abstractmethod
    def create_checkbox(self) -> Checkbox: ...

# --- Concrete Factories ---
class WindowsFactory(GUIFactory):
    def create_button(self):
        return WindowsButton()

    def create_checkbox(self):
        return WindowsCheckbox()

class MacFactory(GUIFactory):
    def create_button(self):
        return MacButton()

    def create_checkbox(self):
        return MacCheckbox()

# --- Client: sirf abstractions jaanta hai ---
class Application:
    def __init__(self, factory: GUIFactory):
        self.button = factory.create_button()           # concrete class ka naam yahan nahi
        self.checkbox = factory.create_checkbox()

    def paint(self):
        return f"{self.button.render()} {self.checkbox.render()}"

    def is_consistent(self):
        return self.button.style == self.checkbox.style

win_app = Application(WindowsFactory())
mac_app = Application(MacFactory())

print(win_app.paint())                      # Output: [ Windows Button ] [ ] Windows Checkbox
print(mac_app.paint())                      # Output: ( Mac Button ) ( ) Mac Checkbox

win_app.checkbox.toggle()
print(win_app.paint())                      # Output: [ Windows Button ] [x] Windows Checkbox
print(win_app.button.click())               # Output: windows button clicked
print(win_app.is_consistent(), mac_app.is_consistent())      # Output: True True

# Dekho: Application ko ek bhi concrete class ka naam nahi pata.
# Factory chuna -> poori family match karti hui mili. Mismatch mumkin hi nahi
# (Application ke andar kisi aur family ka button banane ka koi tareeka hi nahi).

# Abstract classes se object nahi bante:
try:
    GUIFactory()
except TypeError:
    print("Abstract factory ka seedha object nahi")   # Output: Abstract factory ka seedha object nahi

# ------------------------------------------------------------
# 3.2 Factory ka choice (runtime / config se)
# ------------------------------------------------------------
# Pattern ka matlab: factory SIRF EK JAGAH chuni jaye (app ke start me), baaki code usi ko use kare.
# Wo ek jagah = "composition root" (file 18).

import platform

FACTORIES = {
    "windows": WindowsFactory,
    "mac": MacFactory,
}

def get_gui_factory(os_name: str) -> GUIFactory:
    try:
        return FACTORIES[os_name]()
    except KeyError:
        raise ValueError(f"Unsupported OS '{os_name}'. Available: {sorted(FACTORIES)}") from None

# Asli program me OS khud detect hota hai:
OS_NAMES = {"Windows": "windows", "Darwin": "mac"}       # platform.system() ke naam -> humare naam

def detect_factory():
    name = OS_NAMES.get(platform.system())
    return get_gui_factory(name) if name else None

print(type(get_gui_factory("mac")).__name__)             # Output: MacFactory
try:
    get_gui_factory("amiga")
except ValueError as e:
    print(e)                                              # Output: Unsupported OS 'amiga'. Available: ['mac', 'windows']

# Config / environment variable se bhi:
#   factory = get_gui_factory(os.environ.get("UI_THEME", "windows"))

# ------------------------------------------------------------
# 3.3 Nayi family add karna (aasan) vs naya product type add karna (mushkil)
# ------------------------------------------------------------

# (a) NAYI FAMILY (Linux/GTK): sirf nayi classes. Koi purani class nahi badli. OCP follow.
class GTKButton(Button):
    style = "gtk"
    def render(self):
        return "< GTK Button >"

class GTKCheckbox(Checkbox):
    style = "gtk"
    def render(self):
        return "<x> GTK Checkbox" if self.checked else "< > GTK Checkbox"

class GTKFactory(GUIFactory):
    def create_button(self):
        return GTKButton()

    def create_checkbox(self):
        return GTKCheckbox()

FACTORIES["linux"] = GTKFactory                          # registry me ek line
print(Application(get_gui_factory("linux")).paint())     # Output: < GTK Button > < > GTK Checkbox
# Application, GUIFactory, Windows/Mac wali koi class nahi badli.

# (b) NAYA PRODUCT TYPE (Slider): GUIFactory me naya abstract method -> SAARI factories badlo.
#     Abstract Factory ka sabse bada nuksan yehi hai.
class Slider(ABC):
    @abstractmethod
    def render(self) -> str: ...

class GUIFactoryV2(GUIFactory):                          # naya interface: slider bhi
    @abstractmethod
    def create_slider(self) -> Slider: ...

class OldWindowsFactory(GUIFactoryV2):                   # purani factory, slider nahi likha
    def create_button(self):
        return WindowsButton()

    def create_checkbox(self):
        return WindowsCheckbox()

try:
    OldWindowsFactory()
except TypeError:
    print("Naya product type = har factory me create_slider() likhna padega")
    # Output: Naya product type = har factory me create_slider() likhna padega

# Yaad rakho:
#   Nayi FAMILY add karna   -> aasan (nayi ConcreteFactory + products)
#   Naya PRODUCT TYPE add   -> mushkil (AbstractFactory + saari ConcreteFactory badlo)
# Isliye Abstract Factory tab lo jab product types stable hon aur families badalti rahein.

# ------------------------------------------------------------
# 3.4 Testing: fake factory
# ------------------------------------------------------------
class FakeButton(Button):
    style = "fake"
    def render(self): return "FAKE_BUTTON"

class FakeCheckbox(Checkbox):
    style = "fake"
    def render(self): return "FAKE_CHECKBOX"

class FakeFactory(GUIFactory):
    def create_button(self): return FakeButton()
    def create_checkbox(self): return FakeCheckbox()

test_app = Application(FakeFactory())
print(test_app.paint())                      # Output: FAKE_BUTTON FAKE_CHECKBOX
# Asli UI toolkit ke bina Application ka logic test ho gaya (DIP ka fayda, file 18).


# ============================================================
# 4. Python implementation: Protocol (inheritance ke bina)
# ============================================================

# Protocol (file 02): class ko inherit nahi karna, bas required methods hon.
# Abstract Factory aur Products dono Protocol ban sakte hain.
# Example: UI THEMES (Light / Dark). Family = Background + TextStyle + Icon.

from typing import Protocol

# --- Abstract Products (Protocol) ---
class Background(Protocol):
    def color(self) -> str: ...

class TextStyle(Protocol):
    def css(self) -> str: ...

class Icon(Protocol):
    def path(self, name: str) -> str: ...

# --- Abstract Factory (Protocol) ---
class ThemeFactory(Protocol):
    def create_background(self) -> Background: ...
    def create_text_style(self) -> TextStyle: ...
    def create_icon(self) -> Icon: ...

# --- Light family ---
class LightBackground:
    def color(self): return "#FFFFFF"

class LightText:
    def css(self): return "color:#111111;font-weight:400"

class LightIcon:
    def path(self, name): return f"icons/light/{name}.svg"

class LightTheme:                                        # kisi se inherit nahi
    def create_background(self): return LightBackground()
    def create_text_style(self): return LightText()
    def create_icon(self): return LightIcon()

# --- Dark family ---
class DarkBackground:
    def color(self): return "#121212"

class DarkText:
    def css(self): return "color:#EEEEEE;font-weight:300"

class DarkIcon:
    def path(self, name): return f"icons/dark/{name}.svg"

class DarkTheme:
    def create_background(self): return DarkBackground()
    def create_text_style(self): return DarkText()
    def create_icon(self): return DarkIcon()

# --- Client ---
def render_page(theme: ThemeFactory, title: str) -> dict:
    bg = theme.create_background()
    text = theme.create_text_style()
    icon = theme.create_icon()
    return {
        "title": title,
        "background": bg.color(),
        "text": text.css(),
        "logo": icon.path("logo"),
    }

print(render_page(LightTheme(), "Home"))
# Output: {'title': 'Home', 'background': '#FFFFFF', 'text': 'color:#111111;font-weight:400', 'logo': 'icons/light/logo.svg'}
print(render_page(DarkTheme(), "Home"))
# Output: {'title': 'Home', 'background': '#121212', 'text': 'color:#EEEEEE;font-weight:300', 'logo': 'icons/dark/logo.svg'}

# Ek theme ka background kabhi doosre theme ke text ke saath nahi aayega. Poora set match.

# ABC vs Protocol (yahan):
#   ABC      : explicit contract, abstract method miss karne par object banate hi error (upar dekha).
#   Protocol : loose, inherit nahi karna, type-checker (mypy/pyright) check karta hai.
#   Koi bhi ek chuno, team ka style dekh ke. Library likh rahe ho to Protocol, app me ABC bhi theek.


# ============================================================
# 5. Factory Method vs Abstract Factory (poora farak)
# ============================================================

# | Point              | Factory Method                        | Abstract Factory                         |
# |--------------------|---------------------------------------|------------------------------------------|
# | Kya banata hai     | EK product                            | Related products ki FAMILY               |
# | Kaise              | Inheritance (subclass override)       | Composition (factory object client ko do)|
# | Methods            | ek factory method                     | kai factory methods (ek per product)     |
# | Class hierarchy    | Creator hierarchy                     | Factory hierarchy (+ product hierarchies)|
# | Focus              | "kaunsa ek object banega"             | "kaun si family, aur sab match karein"   |
# | Naya product type  | Aasan (nayi subclass)                 | Mushkil (saari factories badlo)          |
# | Nayi family        | n/a                                   | Aasan (nayi ConcreteFactory)             |
# | Complexity         | Kam                                   | Zyada                                    |
#
# Ek line: Factory Method = "ek cheez, subclass chune". Abstract Factory = "poora set, factory chune".
#
# Dono saath: Abstract Factory ke andar har create_xxx() aksar ek Factory Method hota hai.
# (Upar WindowsFactory.create_button() ek factory method hai, aur WindowsFactory + MacFactory milke
#  Abstract Factory banate hain.)

# --- Side by side code ---
# Factory Method: Creator ek product banata hai, subclass decide karti hai
class Dialog(ABC):
    @abstractmethod
    def create_button(self) -> Button: ...             # ek factory method

    def show(self):
        return self.create_button().render()

class WindowsDialog(Dialog):
    def create_button(self): return WindowsButton()

print(WindowsDialog().show())                          # Output: [ Windows Button ]

# Abstract Factory: client ko factory milti hai, wo poori family banati hai
def show_all(factory: GUIFactory):
    return [factory.create_button().render(), factory.create_checkbox().render()]

print(show_all(MacFactory()))                          # Output: ['( Mac Button )', '( ) Mac Checkbox']

# Kab kaunsa?
#   Ek hi product ka variation chahiye (sirf Button)                -> Factory Method
#   Kai products jo saath use hote hain aur match karne chahiye     -> Abstract Factory
#   Bahut saare chhote families?  -> Kai baar ek config/data (dataclass kit, section 7) kaafi hai.


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 Cross-platform UI themes (Light / Dark)
# ------------------------------------------------------------
# Upar section 4 me poora dekha. Real life me: Qt/Tkinter themes (ttk styles), Material/Cupertino widgets
# (Flutter), CSS themes, Android/iOS toolkits, document renderers (PDF/HTML/Markdown ke Heading+Paragraph+Table).

# Chhota ek aur: Document renderer family (HTML vs Markdown)
class Heading(Protocol):
    def render(self, text: str) -> str: ...

class Link(Protocol):
    def render(self, text: str, url: str) -> str: ...

class HtmlHeading:
    def render(self, text): return f"<h1>{text}</h1>"

class HtmlLink:
    def render(self, text, url): return f'<a href="{url}">{text}</a>'

class MarkdownHeading:
    def render(self, text): return f"# {text}"

class MarkdownLink:
    def render(self, text, url): return f"[{text}]({url})"

class HtmlKit:
    def create_heading(self): return HtmlHeading()
    def create_link(self): return HtmlLink()

class MarkdownKit:
    def create_heading(self): return MarkdownHeading()
    def create_link(self): return MarkdownLink()

def build_doc(kit):
    h = kit.create_heading().render("Welcome")
    l = kit.create_link().render("Docs", "https://example.com")
    return f"{h}\n{l}"

print(build_doc(HtmlKit()))
# Output:
# <h1>Welcome</h1>
# <a href="https://example.com">Docs</a>
print(build_doc(MarkdownKit()))
# Output:
# # Welcome
# [Docs](https://example.com)

# ------------------------------------------------------------
# 6.2 DB backends (SQLite real + Postgres / MySQL family)
# ------------------------------------------------------------
# Har database ki ek FAMILY hoti hai: Connection, QueryBuilder (SQL ka dialect), ...
# Postgres ka connection MySQL ke query builder ke saath mix ho gaya to SQL galat jayega
# (quoting, placeholder, syntax alag hote hain). Abstract Factory family ko match rakhta hai.
#
#   Database   | Quote  | Placeholder
#   SQLite     |  "x"   |   ?
#   PostgreSQL |  "x"   |   %s   (psycopg2 style)
#   MySQL      |  `x`   |   %s

import sqlite3

# --- Abstract Products ---
class Connection(ABC):
    @abstractmethod
    def execute(self, sql: str, params: tuple = ()) -> list: ...

class QueryBuilder(ABC):
    quote = '"'
    placeholder = "?"

    def q(self, name: str) -> str:
        return f"{self.quote}{name}{self.quote}"

    def select(self, table, columns, limit=None):
        cols = ", ".join(self.q(c) for c in columns)
        sql = f"SELECT {cols} FROM {self.q(table)}"
        if limit is not None:
            sql += f" LIMIT {int(limit)}"
        return sql

    def insert(self, table, columns):
        cols = ", ".join(self.q(c) for c in columns)
        marks = ", ".join(self.placeholder for _ in columns)
        return f"INSERT INTO {self.q(table)} ({cols}) VALUES ({marks})"

# --- Abstract Factory ---
class DatabaseFactory(ABC):
    @abstractmethod
    def create_connection(self) -> Connection: ...

    @abstractmethod
    def create_query_builder(self) -> QueryBuilder: ...

# --- Family 1: SQLite (ASLI, chalega) ---
class SQLiteConnection(Connection):
    def __init__(self):
        self._conn = sqlite3.connect(":memory:")

    def execute(self, sql, params=()):
        cur = self._conn.execute(sql, params)
        self._conn.commit()
        return cur.fetchall() if cur.description else []

class SQLiteQueryBuilder(QueryBuilder):
    quote = '"'
    placeholder = "?"

class SQLiteFactory(DatabaseFactory):
    def create_connection(self): return SQLiteConnection()
    def create_query_builder(self): return SQLiteQueryBuilder()

# --- Family 2: PostgreSQL (SIMULATION: asli server nahi, sirf statements record karta hai) ---
class RecordingConnection(Connection):
    def __init__(self, label):
        self.label = label
        self.log = []

    def execute(self, sql, params=()):
        self.log.append((sql, params))
        return []

class PostgresQueryBuilder(QueryBuilder):
    quote = '"'
    placeholder = "%s"

class PostgresFactory(DatabaseFactory):
    def create_connection(self): return RecordingConnection("postgres")
    def create_query_builder(self): return PostgresQueryBuilder()

# --- Family 3: MySQL (SIMULATION) ---
class MySQLQueryBuilder(QueryBuilder):
    quote = "`"
    placeholder = "%s"

class MySQLFactory(DatabaseFactory):
    def create_connection(self): return RecordingConnection("mysql")
    def create_query_builder(self): return MySQLQueryBuilder()

# --- Client: Repository sirf abstractions jaanta hai ---
class UserRepository:
    def __init__(self, factory: DatabaseFactory):
        self.conn = factory.create_connection()
        self.qb = factory.create_query_builder()

    def add(self, name, age):
        sql = self.qb.insert("users", ["name", "age"])
        self.conn.execute(sql, (name, age))
        return sql

    def top(self, n):
        sql = self.qb.select("users", ["name", "age"], limit=n)
        return sql, self.conn.execute(sql)

# SQLite: ASLI chalake dekho
repo = UserRepository(SQLiteFactory())
repo.conn.execute('CREATE TABLE "users" ("name" TEXT, "age" INTEGER)')
print(repo.add("Amit", 25))               # Output: INSERT INTO "users" ("name", "age") VALUES (?, ?)
repo.add("Riya", 22)
sql, rows = repo.top(2)
print(sql)                                # Output: SELECT "name", "age" FROM "users" LIMIT 2
print(rows)                               # Output: [('Amit', 25), ('Riya', 22)]

# Postgres aur MySQL: wahi UserRepository, bas factory alag. SQL dialect apne aap sahi.
pg_repo = UserRepository(PostgresFactory())
my_repo = UserRepository(MySQLFactory())
print(pg_repo.add("Amit", 25))            # Output: INSERT INTO "users" ("name", "age") VALUES (%s, %s)
print(my_repo.add("Amit", 25))            # Output: INSERT INTO `users` (`name`, `age`) VALUES (%s, %s)
print(pg_repo.top(5)[0])                  # Output: SELECT "name", "age" FROM "users" LIMIT 5
print(my_repo.top(5)[0])                  # Output: SELECT `name`, `age` FROM `users` LIMIT 5
print(pg_repo.conn.log[0][1])             # Output: ('Amit', 25)

# UserRepository ek line nahi badli. Connection aur QueryBuilder hamesha ek hi database ke milenge.
# Naya DB (Oracle): sirf OracleConnection + OracleQueryBuilder + OracleFactory.
# Real libraries: SQLAlchemy dialects, Django DB backends (django.db.backends.postgresql/mysql/sqlite3),
# DB-API drivers. Django me `DATABASES["default"]["ENGINE"]` badalne se poori family badal jati hai.

# ------------------------------------------------------------
# 6.3 Cloud providers (AWS / Azure / GCP)
# ------------------------------------------------------------
# Har cloud ki family: Storage + MessageQueue (+ Compute, Secrets...). App ko cloud-agnostic rakhna ho
# to Abstract Factory use hota hai. (Simulation: asli cloud se baat nahi hoti, sirf strings.)

class ObjectStorage(ABC):
    @abstractmethod
    def upload(self, key: str, data: bytes) -> str: ...

class MessageQueue(ABC):
    @abstractmethod
    def publish(self, message: str) -> str: ...

class CloudFactory(ABC):
    @abstractmethod
    def create_storage(self) -> ObjectStorage: ...

    @abstractmethod
    def create_queue(self) -> MessageQueue: ...

# --- AWS family ---
class S3Storage(ObjectStorage):
    def upload(self, key, data):
        return f"s3://my-bucket/{key} ({len(data)} bytes)"

class SQSQueue(MessageQueue):
    def publish(self, message):
        return f"SQS <- {message}"

class AWSFactory(CloudFactory):
    def create_storage(self): return S3Storage()
    def create_queue(self): return SQSQueue()

# --- Azure family ---
class BlobStorage(ObjectStorage):
    def upload(self, key, data):
        return f"https://acct.blob.core.windows.net/container/{key} ({len(data)} bytes)"

class ServiceBusQueue(MessageQueue):
    def publish(self, message):
        return f"ServiceBus <- {message}"

class AzureFactory(CloudFactory):
    def create_storage(self): return BlobStorage()
    def create_queue(self): return ServiceBusQueue()

# --- GCP family ---
class GCSStorage(ObjectStorage):
    def upload(self, key, data):
        return f"gs://my-bucket/{key} ({len(data)} bytes)"

class PubSubQueue(MessageQueue):
    def publish(self, message):
        return f"PubSub <- {message}"

class GCPFactory(CloudFactory):
    def create_storage(self): return GCSStorage()
    def create_queue(self): return PubSubQueue()

CLOUDS = {"aws": AWSFactory, "azure": AzureFactory, "gcp": GCPFactory}

def get_cloud(provider: str) -> CloudFactory:
    if provider not in CLOUDS:
        raise ValueError(f"Unknown cloud '{provider}'. Available: {sorted(CLOUDS)}")
    return CLOUDS[provider]()

# --- Client: cloud-agnostic business logic ---
class ReportService:
    def __init__(self, cloud: CloudFactory):
        self.storage = cloud.create_storage()
        self.queue = cloud.create_queue()

    def publish_report(self, name, content: bytes):
        location = self.storage.upload(f"reports/{name}", content)
        notice = self.queue.publish(f"report ready at {location}")
        return location, notice

for provider in ("aws", "azure", "gcp"):
    loc, note = ReportService(get_cloud(provider)).publish_report("q1.pdf", b"data")
    print(provider, "->", loc)
    print("   ", note)
# Output:
# aws -> s3://my-bucket/reports/q1.pdf (4 bytes)
#     SQS <- report ready at s3://my-bucket/reports/q1.pdf (4 bytes)
# azure -> https://acct.blob.core.windows.net/container/reports/q1.pdf (4 bytes)
#     ServiceBus <- report ready at https://acct.blob.core.windows.net/container/reports/q1.pdf (4 bytes)
# gcp -> gs://my-bucket/reports/q1.pdf (4 bytes)
#     PubSub <- report ready at gs://my-bucket/reports/q1.pdf (4 bytes)

# AWS ka S3 aur Azure ka ServiceBus kabhi mix nahi honge. ReportService ko pata hi nahi kaunsa cloud hai.
# Cloud badalna = ek config value (CLOUD_PROVIDER=gcp). Real libraries: Apache libcloud, fsspec (storage backends).

# ------------------------------------------------------------
# 6.4 Aur jagah jahan Abstract Factory dikhta hai
# ------------------------------------------------------------
#   - GUI toolkits: Windows / Mac / Linux widgets, Flutter (Material / Cupertino)
#   - Django: DB backends, cache backends, email backends, template engines (family of settings)
#   - SQLAlchemy: dialects (Connection + Compiler + Types ka family)
#   - Games: Level theme (Forest: tree + enemy + music, Desert: cactus + enemy + music)
#   - Report/Export: PDF / HTML / DOCX (Heading, Table, Image ka family)
#   - Cross-platform libraries: file system, notifications, clipboard (OS ke hisaab se family)
#   - Testing: Production family vs Test (fake) family


# ============================================================
# 7. Pythonic tareeke
# ============================================================

# Java me Abstract Factory = bahut saari classes. Python me kai baar data/config se kaam chal jata hai,
# kyunki classes first-class hain (file 26). Product types stable ho to ye chhota tareeka kaafi hai.

# ------------------------------------------------------------
# 7.1 dataclass "kit": family = classes ka bundle
# ------------------------------------------------------------
from dataclasses import dataclass

@dataclass(frozen=True)
class UIKit:
    button: type
    checkbox: type

WINDOWS_KIT = UIKit(button=WindowsButton, checkbox=WindowsCheckbox)
MAC_KIT = UIKit(button=MacButton, checkbox=MacCheckbox)

def build_with_kit(kit: UIKit):
    return f"{kit.button().render()} {kit.checkbox().render()}"

print(build_with_kit(WINDOWS_KIT))          # Output: [ Windows Button ] [ ] Windows Checkbox
print(build_with_kit(MAC_KIT))              # Output: ( Mac Button ) ( ) Mac Checkbox
# Factory classes ki jagah ek chhota data object. Family = ek kit.

# ------------------------------------------------------------
# 7.2 Module / namespace ko factory banana
# ------------------------------------------------------------
# Windows ke liye windows_ui.py (Button, Checkbox), Mac ke liye mac_ui.py (Button, Checkbox) -
# dono me SAME naam. Jis module ko import karo wahi family. (Module bhi object hai.)
from types import SimpleNamespace

windows_ui = SimpleNamespace(Button=WindowsButton, Checkbox=WindowsCheckbox)
mac_ui = SimpleNamespace(Button=MacButton, Checkbox=MacCheckbox)

def build_with_module(ui):
    return f"{ui.Button().render()} {ui.Checkbox().render()}"

print(build_with_module(mac_ui))            # Output: ( Mac Button ) ( ) Mac Checkbox
# Asli: `ui = importlib.import_module(f"{os_name}_ui")` aur phir `ui.Button()`.

# ------------------------------------------------------------
# 7.3 Dict of classes (registry of families)
# ------------------------------------------------------------
FAMILIES = {
    "windows": {"button": WindowsButton, "checkbox": WindowsCheckbox},
    "mac": {"button": MacButton, "checkbox": MacCheckbox},
}

def create(family, product):
    return FAMILIES[family][product]()

print(create("mac", "checkbox").render())   # Output: ( ) Mac Checkbox

# Kab ye chhote tareeke, kab poora Abstract Factory?
#   Chhote tareeke (kit/dict/module): products sirf constructor se ban jate hain, koi extra logic nahi.
#   Poora Abstract Factory: factory ko state/logic chahiye (connection pool, config, credentials),
#                           ya type-checker se strict contract chahiye, ya family badi aur complex hai.

# ------------------------------------------------------------
# 7.4 Factory ko singleton / module-level banana
# ------------------------------------------------------------
# Concrete factories aksar stateless hoti hain. Har baar naya banane ki zarurat nahi.
WINDOWS_FACTORY = WindowsFactory()
MAC_FACTORY = MacFactory()
print(Application(MAC_FACTORY).paint())     # Output: ( Mac Button ) ( ) Mac Checkbox


# ============================================================
# 8. UML diagram
# ============================================================

#               +----------------------+                    +-----------------+          +-----------------+
#               |  <<interface>>       |                    | <<interface>>   |          | <<interface>>   |
#               |   AbstractFactory    |                    |  ProductA       |          |  ProductB       |
#               +----------------------+                    +-----------------+          +-----------------+
#               | + createProductA()   |                    | + operationA()  |          | + operationB()  |
#               | + createProductB()   |                    +-----------------+          +-----------------+
#               +----------------------+                           ^                             ^
#                  ^               ^                         +-----+-----+                 +-----+-----+
#                  |               |                         |           |                 |           |
#      +-----------+--+       +----+----------+        +-----------+ +-----------+   +-----------+ +-----------+
#      |ConcreteFactory1|     |ConcreteFactory2|       |ProductA1  | |ProductA2  |   |ProductB1  | |ProductB2  |
#      +----------------+     +----------------+       +-----------+ +-----------+   +-----------+ +-----------+
#      | createProductA()|    | createProductA()|            ^             ^               ^             ^
#      |   -> ProductA1  |    |   -> ProductA2  |            |             |               |             |
#      | createProductB()|    | createProductB()|     (Factory1 A1+B1 banata)  (Factory2 A2+B2 banata)
#      |   -> ProductB1  |    |   -> ProductB2  |
#      +-----------------+    +-----------------+
#
#      Client -----> AbstractFactory, ProductA, ProductB   (sirf interfaces ko jaanta hai)
#
# Mermaid:
mermaid_abstract_factory = """
classDiagram
    class GUIFactory {
        <<interface>>
        +createButton() Button
        +createCheckbox() Checkbox
    }
    class Button {
        <<interface>>
        +render()
    }
    class Checkbox {
        <<interface>>
        +render()
    }
    class WindowsFactory
    class MacFactory
    class WindowsButton
    class MacButton
    class WindowsCheckbox
    class MacCheckbox
    GUIFactory <|.. WindowsFactory
    GUIFactory <|.. MacFactory
    Button <|.. WindowsButton
    Button <|.. MacButton
    Checkbox <|.. WindowsCheckbox
    Checkbox <|.. MacCheckbox
    WindowsFactory ..> WindowsButton : creates
    WindowsFactory ..> WindowsCheckbox : creates
    MacFactory ..> MacButton : creates
    MacFactory ..> MacCheckbox : creates
    Application ..> GUIFactory : uses
"""
print(mermaid_abstract_factory.strip().splitlines()[0])      # Output: classDiagram

# Flow:  main -> factory chuno (config/OS se) -> Application(factory)
#          Application -> factory.create_button(), factory.create_checkbox()  (ek hi family ke)
#          Application -> button.render(), checkbox.render()                  (interfaces se)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Family consistency: ek factory ke products hamesha aapas me compatible (mismatch nahi)
#   2. Loose coupling: client concrete classes se nahi, interfaces se juda (DIP)
#   3. Single Responsibility: product creation ek jagah
#   4. Open/Closed: nayi family (Linux, GCP, Oracle) = nayi classes, purana code safe
#   5. Family badalna aasan: ek line (factory change) se poora set badal jata hai
#   6. Testing: poori fake family inject kar sakte ho
#
# --- Nuksan ---
#   1. Complexity: bahut saari classes/interfaces (families x product types)
#   2. Naya product type add karna mushkil: AbstractFactory + saari ConcreteFactory badlo
#   3. Chhote project me over-engineering
#   4. Indirection: "ye object kahan se aaya?" dhundna padta hai
#
# --- Kab USE karein ---
#   [ok] Related products ki family saath use hoti hai aur MATCH karni zaruri hai
#   [ok] System ko multiple families me se ek ke saath chalana hai (OS, DB, cloud, theme)
#   [ok] Family runtime/config se chunni hai
#   [ok] Library likh rahe ho aur product ke implementation chhupana hai
#   [ok] Product TYPES stable hain, FAMILIES badalti ya badhti hain
#
# --- Kab NAHI karein ---
#   [x] Sirf ek product hai -> Factory Method / Simple Factory
#   [x] Family ek hi hai aur aage nahi badhegi (YAGNI)
#   [x] Product types baar baar badalte hain (har baar saari factories badalni padengi)
#   [x] Products me koi relation nahi (mismatch ka darr nahi)
#   [x] Python me dataclass kit / dict / module kaafi hai (section 7)


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Abstract Factory aur Factory Method ko ek samajhna (family vs single product)
#   2. Client me concrete factory ka naam hard-code karna (factory bahar se inject karo)
#   3. Ek factory ke andar alag alag family ke products banana (family mix, pattern ka point khatam)
#   4. Bina zarurat ke Abstract Factory (ek hi family, ek hi product)
#   5. Naya product type baar baar add karna (design galat, product types stable hone chahiye)
#   6. Products ko interface ke bajaye concrete type se use karna (client me isinstance)
#   7. Factory me business logic daalna (sirf object banaye)
#   8. Family ka decision kai jagah lena (ek jagah: composition root)
#
# Interview Q&A:
#   Q1. Abstract Factory kya hai?
#       A: Related objects ki family banane ka interface, bina concrete class bataye, aur family ke
#          products ke match hone ki guarantee ke saath.
#
#   Q2. Factory Method aur Abstract Factory me farak?
#       A: Factory Method ek product banata hai (inheritance se, subclass decide kare). Abstract Factory
#          related products ki poori family banata hai (composition se, factory object ke through).
#
#   Q3. Abstract Factory kab use karte hain?
#       A: Jab kai related products saath use hote hain aur ek hi family ke hone chahiye
#          (UI toolkit, DB backend, cloud provider).
#
#   Q4. Abstract Factory ka sabse bada nuksan?
#       A: Naya product type add karna mushkil hai (interface + saari concrete factories badalni padti hain).
#
#   Q5. Abstract Factory kaun se SOLID principles follow karta hai?
#       A: OCP (nayi family), DIP (interface par depend), SRP (creation alag).
#
#   Q6. Python me Abstract Factory kaise implement karte hain?
#       A: ABC ya Protocol se. Chhote case me dataclass kit, dict of classes ya module/namespace.
#
#   Q7. Abstract Factory aur Dependency Injection ka rishta?
#       A: Factory ko client me inject kiya jata hai (constructor injection). Factory chunne ka kaam
#          composition root me hota hai.
#
#   Q8. Kya Abstract Factory ke andar Factory Methods hote hain?
#       A: Haan, har create_xxx() aksar ek factory method hota hai.
#
#   Q9. Abstract Factory aur Builder me farak?
#       A: Abstract Factory products ki family turant deta hai. Builder ek complex object step by step
#          banata hai.
#
#   Q10. Abstract Factory aur Singleton?
#        A: Concrete factories aksar Singleton (ya module-level object) hoti hain kyunki stateless hoti hain.
#
#   Q11. Real-world example?
#        A: Django DB/cache backends, SQLAlchemy dialects, GUI toolkits (Windows/Mac widgets),
#           Flutter Material/Cupertino, cloud SDK abstraction (libcloud).
#
#   Q12. Family consistency kaise guarantee hoti hai?
#        A: Client ko sirf ek factory milti hai, aur wo factory ek hi family ke products deti hai;
#           client ke paas doosre family ka product banane ka tareeka hi nahi hota.


# ============================================================
# Quick Comparison
# ============================================================

# Simple Factory   -> ek function, input se ek object
# Factory Method   -> subclass decide kare, EK product
# Abstract Factory -> factory object, product ki FAMILY, sab match
# Builder          -> ek complex object step by step
# Singleton        -> ek hi instance
#
# Nayi family       -> Abstract Factory me aasan
# Naya product type -> Abstract Factory me mushkil


# ============================================================
# Quick Revision
# ============================================================

# Abstract Factory
#     -> related objects ki family banane ka interface, concrete class bataye bina
#
# Participants
#     -> AbstractFactory, ConcreteFactory, AbstractProduct, ConcreteProduct, Client
#
# Grid
#     -> Row = factory (family), Column = product type
#
# Python
#     -> ABC (strict) ya Protocol (loose); chhote case: dataclass kit / dict / module
#
# Trade-off
#     -> nayi family aasan, naya product type mushkil
#
# vs Factory Method
#     -> ek product (inheritance) vs poori family (composition)
#
# Real-world
#     -> UI themes, DB backends (SQLite/Postgres/MySQL), cloud (AWS/Azure/GCP)
#
# Principles
#     -> OCP, DIP, SRP


# ============================================================
# Easy Memory Trick
# ============================================================

# Abstract Factory -> "POORA SET, MATCHING"
# Factory Method   -> "EK CHEEZ, BACHCHA CHUNE"
# Family           -> "MODERN SOFA + MODERN TABLE"
# Row/Column       -> "ROW = FACTORY, COLUMN = PRODUCT TYPE"
# Nayi family      -> "NAYI ROW, AASAAN"
# Naya product type-> "NAYA COLUMN, SAB ROW BADLO"
# Choice           -> "FACTORY EK JAGAH CHUNO"
# Python           -> "DATACLASS KIT BHI CHALEGA"
