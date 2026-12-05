# Behavioral Pattern: Template Method

# Intent (maqsad):
#   Define the SKELETON of an algorithm in an operation, DEFERRING some steps to subclasses.
#   Template Method lets subclasses REDEFINE certain steps of an algorithm WITHOUT changing the algorithm's structure.
#   Matlab: Kaam ke steps ka ORDER (dhaancha) base class me fix karo, aur jin steps me farak hai unhe subclass ke
#   liye khula chhod do. Base class kehti hai "main batati hoon kab kya hoga; tum bas apna step bharo".
#
# Real life: Ghar banane ka naksha/recipe. Steps fix hain: neev -> deewar -> chhat -> rang. Har builder (subclass)
# apne tareeke se deewar (eent/concrete) banata hai, par order wahi. Ya: chai aur coffee banana: paani ubalo ->
# (chai-patti ya coffee) dalo -> cup me daalo -> (doodh/cheeni ya chocolate) milao. Dhaancha ek, do steps alag.
#
# Template Method = skeleton INHERITANCE se (steps subclass me). Strategy = poora algorithm COMPOSITION se swap.
# Factory Method = Template Method ka ek special case (creation step subclass decide kare, file 24).

'''
  1. Intent aur Problem (duplicate skeleton, har class me copy)
  2. Structure (AbstractClass, template method, primitive operations, hooks, ConcreteClass)
  3. Abstract steps + hook methods
     3.1 Classic: chai / coffee
     3.2 ETL pipeline (extract -> transform -> load)
     3.3 Hook methods (optional extension points)
     3.4 Template ko "final" rakhna (override se bachana)
  4. Hollywood Principle connection ("Don't call us, we'll call you")
  5. Template Method vs Strategy (inheritance vs composition)
     5.1 Same kaam do tareeke se
     5.2 Function-based template (Pythonic)
  6. Real-world examples
     6.1 unittest setUp / tearDown (asli)
     6.2 Django class-based views (mini)
     6.3 Framework lifecycle hooks (Thread.run, cmd.Cmd, logging.Handler, JSONEncoder, game loop)
     6.4 ETL pipelines
  7. Pitfalls (constructor me override-able call, fragile base class, LSP)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: do classes me same skeleton, sirf kuch steps alag ---
class TeaBad:
    def prepare(self):
        steps = []
        steps.append("boil water")                   # common
        steps.append("steep tea bag")                # alag
        steps.append("pour in cup")                  # common
        steps.append("add lemon")                    # alag
        return steps

class CoffeeBad:
    def prepare(self):
        steps = []
        steps.append("boil water")                   # copy-paste
        steps.append("brew coffee grounds")          # alag
        steps.append("pour in cup")                  # copy-paste
        steps.append("add sugar and milk")           # alag
        return steps

print(TeaBad().prepare())                            # Output: ['boil water', 'steep tea bag', 'pour in cup', 'add lemon']

# NUKSAN:
# 1. Common steps (boil, pour) duplicate: ek jagah badlao (pehle cup warm karo) = har class me badlo
# 2. Skeleton (order) har class me alag likha: koi galat order likh sakta (pour pehle, boil baad me)
# 3. Naya beverage (hot chocolate) = pura prepare() phir copy
# 4. Algorithm ka dhaancha kahin ek jagah dikhta nahi
#
# Chahiye: ek base class me dhaancha (prepare) fix, common steps wahin, alag steps subclass bharein.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   AbstractClass     : template method (algorithm ka skeleton) + common steps; abstract steps declare karti hai
#   Template method   : concrete method jo steps ko FIXED ORDER me bulata (aam taur par override na ho)
#   Primitive ops     : abstract steps (subclass ko zaroor likhna padta)
#   Hook methods      : optional steps (default khali/simple), subclass chahe to override kare
#   ConcreteClass     : primitive operations (aur chaahe to hooks) implement karti hai
#
# Flow:  client -> concrete.template_method() -> base: step1(); step2() [subclass]; hook(); step3() [subclass]
#
# Kuncha: control base class ke paas (wo subclass ke methods ko bulati hai, ulta nahi): Hollywood Principle.


# ============================================================
# 3. Abstract steps + hook methods
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Classic: chai / coffee
# ------------------------------------------------------------
class Beverage(ABC):                                 # AbstractClass
    def prepare(self):                               # TEMPLATE METHOD (skeleton fixed)
        steps = []
        steps.append(self.boil_water())              # concrete (common)
        steps.append(self.brew())                    # primitive (subclass)
        steps.append(self.pour_in_cup())             # concrete (common)
        if self.customer_wants_condiments():         # hook (optional decision)
            steps.append(self.add_condiments())      # primitive (subclass)
        return steps

    def boil_water(self): return "boil water"        # common steps base me
    def pour_in_cup(self): return "pour in cup"

    @abstractmethod
    def brew(self): ...                              # primitive operations
    @abstractmethod
    def add_condiments(self): ...

    def customer_wants_condiments(self):             # HOOK: default True, subclass badal sakti
        return True

class Tea(Beverage):                                 # ConcreteClass
    def brew(self): return "steep tea bag"
    def add_condiments(self): return "add lemon"

class Coffee(Beverage):
    def brew(self): return "brew coffee grounds"
    def add_condiments(self): return "add sugar and milk"

class BlackCoffee(Coffee):                           # hook override
    def customer_wants_condiments(self): return False

print(Tea().prepare())                               # Output: ['boil water', 'steep tea bag', 'pour in cup', 'add lemon']
print(Coffee().prepare())                            # Output: ['boil water', 'brew coffee grounds', 'pour in cup', 'add sugar and milk']
print(BlackCoffee().prepare())                       # Output: ['boil water', 'brew coffee grounds', 'pour in cup']

try:
    Beverage()
except TypeError:
    print("abstract steps likhe bina object nahi")   # Output: abstract steps likhe bina object nahi

# Common steps ek jagah (boil_water). Order ek jagah (prepare). Subclass sirf alag steps.
# Naya beverage = nayi chhoti class (do methods). prepare() ki ek line nahi badli.

# ------------------------------------------------------------
# 3.2 ETL pipeline (extract -> transform -> load)
# ------------------------------------------------------------
import csv
import io
import json

class ETLJob(ABC):                                   # AbstractClass
    def run(self, source):                           # TEMPLATE METHOD
        self.before()                                # hook
        raw = self.extract(source)                   # primitive
        rows = self.transform(raw)                   # primitive
        good, bad = [], []
        for row in rows:
            (good if self.validate(row) else bad).append(row)    # hook (default sab valid)
        self.load(good)                              # primitive
        self.after(good, bad)                        # hook
        return {"loaded": len(good), "rejected": len(bad)}

    @abstractmethod
    def extract(self, source): ...
    @abstractmethod
    def transform(self, raw): ...
    @abstractmethod
    def load(self, rows): ...

    def before(self): pass                           # HOOKS (default khali)
    def after(self, good, bad): pass
    def validate(self, row): return True

class CsvUserJob(ETLJob):                            # ConcreteClass 1
    def __init__(self): self.db = []
    def extract(self, source):
        return list(csv.DictReader(io.StringIO(source)))
    def transform(self, raw):
        return [{"name": r["name"].strip().title(), "age": int(r["age"])} for r in raw]
    def load(self, rows):
        self.db.extend(rows)
    def validate(self, row):                         # hook override: sirf 18+
        return row["age"] >= 18

class JsonUserJob(ETLJob):                           # ConcreteClass 2: alag format, same skeleton
    def __init__(self): self.db = []; self.log = []
    def extract(self, source): return json.loads(source)
    def transform(self, raw): return [{"name": r["n"].title(), "age": r["a"]} for r in raw]
    def load(self, rows): self.db.extend(rows)
    def before(self): self.log.append("start")       # hook override
    def after(self, good, bad): self.log.append(f"done {len(good)}/{len(good) + len(bad)}")

csv_text = "name,age\n amit ,25\nriya,17\nkaran,31\n"
job = CsvUserJob()
print(job.run(csv_text))                             # Output: {'loaded': 2, 'rejected': 1}
print(job.db)                                        # Output: [{'name': 'Amit', 'age': 25}, {'name': 'Karan', 'age': 31}]

jjob = JsonUserJob()
print(jjob.run('[{"n": "sana", "a": 22}, {"n": "vikas", "a": 40}]'))     # Output: {'loaded': 2, 'rejected': 0}
print(jjob.db[0], jjob.log)                          # Output: {'name': 'Sana', 'age': 22} ['start', 'done 2/2']
# Extract/transform/load ka order, validate/reject ki ginti, summary: sab ETLJob.run() me ek jagah.
# Naya source (XML, API) = nayi class jo 3 primitive likhe.

# ------------------------------------------------------------
# 3.3 Hook methods (optional extension points)
# ------------------------------------------------------------
# Primitive (abstract) = subclass ko ZAROOR likhna. Hook = chahe to override: default me kuch na kare (ya sensible default).
#   Naming: before_xxx / after_xxx / on_xxx / should_xxx / can_xxx / customer_wants_xxx.
# Hook ke prakaar:
#   1. Do-nothing hook   : def after(self): pass                 (notification point)
#   2. Decision hook     : def should_retry(self): return True   (flow ka faisla)
#   3. Default-behaviour : def format(self, x): return str(x)    (override se customize)

class Downloader(ABC):
    def download(self, url):
        attempts = 0
        while True:
            attempts += 1
            try:
                data = self.fetch(url)               # primitive
                return self.postprocess(data), attempts      # hook (default: as-is)
            except ConnectionError:
                if not self.should_retry(attempts):  # decision hook
                    return None, attempts

    @abstractmethod
    def fetch(self, url): ...
    def postprocess(self, data): return data
    def should_retry(self, attempts): return attempts < 3

class FlakyDownloader(Downloader):
    def __init__(self): self.calls = 0
    def fetch(self, url):
        self.calls += 1
        if self.calls < 3:
            raise ConnectionError("net down")
        return f"data from {url}"

class ImpatientDownloader(FlakyDownloader):
    def should_retry(self, attempts): return attempts < 2        # sirf 1 retry
    def postprocess(self, data): return data.upper()

print(FlakyDownloader().download("a.com"))           # Output: ('data from a.com', 3)
print(ImpatientDownloader().download("a.com"))       # Output: (None, 2)

# ------------------------------------------------------------
# 3.4 Template ko "final" rakhna (override se bachana)
# ------------------------------------------------------------
# Template method ka point: skeleton fix. Subclass galti se `prepare()` hi override na kare.
# Python me "final" enforce nahi hota; typing.final sirf type-checker (mypy/pyright) ke liye.
# Runtime guard: __init_subclass__ me check.
from typing import final

class SafeBeverage(ABC):
    _final_methods = ("prepare",)

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for name in SafeBeverage._final_methods:
            if name in cls.__dict__:
                raise TypeError(f"{cls.__name__} ne final template method '{name}' override kiya")

    @final                                           # type-checker ko batao: override mat karna
    def prepare(self):
        return [self.boil(), self.brew()]

    def boil(self): return "boil"
    @abstractmethod
    def brew(self): ...

class OkTea(SafeBeverage):
    def brew(self): return "steep"

print(OkTea().prepare())                             # Output: ['boil', 'steep']

try:
    class BadTea(SafeBeverage):
        def prepare(self): return ["skip boiling!"]  # skeleton tod rahi
        def brew(self): return "steep"
except TypeError as e:
    print(e)                                         # Output: BadTea ne final template method 'prepare' override kiya
# (Java me `final` keyword; Python me convention + @final + ya __init_subclass__ guard.)


# ============================================================
# 4. Hollywood Principle connection
# ============================================================

# "DON'T CALL US, WE'LL CALL YOU." Normal library: tum library ke functions bulate ho (tum control me).
# Framework/Template Method: BASE class tumhare methods ko bulati hai (control base ke paas). Isko
# Inversion of Control (IoC) bhi kehte hain. Subclass sirf jawab deti hai "jab bulaoge to ye karungi".
#
# Hollywood Principle (audition ke baad producer bolta hai "hum aapko phone karenge"): high-level (base) component
# low-level (subclass) ko call karta hai, low-level high-level ko seedha nahi bulata (dependency inversion).

class GameFramework:                                  # framework (control iske paas)
    def run(self, game, events):
        log = [game.setup()]                          # framework bulata
        for e in events:
            log.append(game.on_event(e))              # framework bulata
            if game.is_over():
                break
        log.append(game.teardown())                   # framework bulata
        return log

class SnakeGame:                                      # tumhara code: sirf methods, loop tum nahi chalate
    def __init__(self): self.score = 0
    def setup(self): return "snake: setup"
    def on_event(self, e):
        if e == "eat": self.score += 10
        return f"snake: {e} (score {self.score})"
    def is_over(self): return self.score >= 20
    def teardown(self): return f"snake: over with {self.score}"

print(GameFramework().run(SnakeGame(), ["move", "eat", "move", "eat", "move"]))
# Output: ['snake: setup', 'snake: move (score 0)', 'snake: eat (score 10)', 'snake: move (score 10)',
#          'snake: eat (score 20)', 'snake: over with 20']
# Tumne loop nahi likha, "kab setup, kab event, kab teardown" framework ne tay kiya. Tumhe sirf jawab dene the.

# Library (tum control me) vs Framework (control inverted):
#   library  : data = json.loads(text)           # tum bulate ho
#   framework: class MyView(View): def get(...)  # framework tumhe bulata (Django/Flask/pytest/unittest)

# IoC ke tareeke: Template Method (inheritance), Strategy/callbacks (composition), Dependency Injection (file 33),
#                 Observer/events (file 47), plugin hooks. Template Method inka sabse purana roop.


# ============================================================
# 5. Template Method vs Strategy (inheritance vs composition)
# ============================================================

# | Point             | Template Method                          | Strategy                                  |
# |-------------------|------------------------------------------|-------------------------------------------|
# | Mechanism         | INHERITANCE (IS-A, subclass)             | COMPOSITION (HAS-A, object/function inject)|
# | Kya vary hota     | Algorithm ke kuch STEPS                  | POORA algorithm                           |
# | Skeleton          | Base class me FIXED                      | Context me, algorithm bahar se            |
# | Runtime badlav    | Nahi (class-time par tay)                | Haan (strategy swap)                      |
# | Control           | Base class (Hollywood)                   | Context strategy ko bulata                |
# | Coupling          | Zyada (subclass-base tight)              | Kam (interface se)                        |
# | Granularity       | Bahut saare chhote steps/hooks           | Ek chhota interface                       |
# | Reuse             | Common steps base me (code reuse)        | Algorithms alag-alag reuse                |
# | Python me         | Subclass + methods                       | Function/callable pass karo               |
#
# Ek line: Template Method = "dhaancha base me, steps subclass me (inheritance)". Strategy = "pura tareeka bahar se
#          swap (composition)". "Favor composition over inheritance": jab runtime swap ya flexibility chahiye.

# ------------------------------------------------------------
# 5.1 Same kaam do tareeke se
# ------------------------------------------------------------
# (A) Template Method: report banana
class ReportTM(ABC):
    def build(self, rows):
        return "\n".join([self.header(), *[self.format_row(r) for r in rows], self.footer(len(rows))])
    def header(self): return "== REPORT =="
    def footer(self, n): return f"-- {n} rows --"
    @abstractmethod
    def format_row(self, row): ...

class CsvReportTM(ReportTM):
    def format_row(self, row): return ",".join(map(str, row))

class BulletReportTM(ReportTM):
    def format_row(self, row): return "* " + " | ".join(map(str, row))

rows = [("amit", 25), ("riya", 22)]
print(CsvReportTM().build(rows))
# Output:
# == REPORT ==
# amit,25
# riya,22
# -- 2 rows --
print(BulletReportTM().build(rows).splitlines()[1])  # Output: * amit | 25

# (B) Strategy: wahi kaam, format_row ek function jo bahar se diya
class ReportS:
    def __init__(self, format_row): self.format_row = format_row
    def build(self, rows):
        return "\n".join(["== REPORT ==", *[self.format_row(r) for r in rows], f"-- {len(rows)} rows --"])

print(ReportS(lambda r: ",".join(map(str, r))).build(rows) == CsvReportTM().build(rows))   # Output: True
# Strategy version me subclass nahi banana: lambda do. Runtime pe format badal sakte: report.format_row = ...
report = ReportS(lambda r: ",".join(map(str, r)))
report.format_row = lambda r: f"[{r[0]}]"
print(report.build(rows).splitlines()[1])            # Output: [amit]

# ------------------------------------------------------------
# 5.2 Function-based template (Pythonic)
# ------------------------------------------------------------
# Skeleton ek function, steps callables (default ke saath): Template Method + Strategy ka mel.
def process(items, *, parse, validate=lambda x: True, store, before=lambda: None, after=lambda n: None):
    before()                                         # hook
    parsed = [parse(i) for i in items]               # primitive (zaroori argument)
    valid = [p for p in parsed if validate(p)]       # hook (default sab valid)
    store(valid)                                     # primitive
    after(len(valid))                                # hook
    return len(valid)

stored = []
events = []
n = process(["1", "x", "3"],
            parse=lambda s: int(s) if s.isdigit() else -1,
            validate=lambda v: v >= 0,
            store=stored.extend,
            before=lambda: events.append("start"),
            after=lambda k: events.append(f"stored {k}"))
print(n, stored, events)                             # Output: 2 [1, 3] ['start', 'stored 2']
# Skeleton ek (process), steps keyword arguments. Subclass nahi, par wahi idea. Chhote skeleton ke liye perfect.
# (Class-based tab: kai steps/state, hooks ka naam-wala contract, framework jaisa API.)


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 unittest setUp / tearDown (ASLI)
# ------------------------------------------------------------
# unittest.TestCase.run() = template method: setUp -> test method -> tearDown -> cleanups (fixed order).
# Tum sirf setUp/tearDown/test_xxx (primitive/hooks) likhte ho; run() framework chalata.
import unittest

order = []

class DemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):    order.append("setUpClass")
    @classmethod
    def tearDownClass(cls): order.append("tearDownClass")
    def setUp(self):
        order.append("setUp")
        self.addCleanup(lambda: order.append("cleanup"))
    def tearDown(self):     order.append("tearDown")
    def test_a(self):       order.append("test_a")
    def test_b(self):       order.append("test_b")

suite = unittest.TestLoader().loadTestsFromTestCase(DemoTest)
result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
print(order)
# Output: ['setUpClass', 'setUp', 'test_a', 'tearDown', 'cleanup', 'setUp', 'test_b', 'tearDown', 'cleanup', 'tearDownClass']
print(result.testsRun, result.wasSuccessful())       # Output: 2 True
# Order fix: tumhare test me koi galti ho tab bhi tearDown chalta (template ka guarantee).
# Hooks: setUp/tearDown/setUpClass/tearDownClass/addCleanup/skipTest. Primitive: test_xxx methods.

# ------------------------------------------------------------
# 6.2 Django class-based views (mini)
# ------------------------------------------------------------
# Django View.as_view() -> dispatch(): request.method dekh ke get()/post() bulata. TemplateView: get() ->
# get_context_data() -> render. Tum get/post/get_context_data (hooks) override karte ho.
class View:
    http_method_names = ("get", "post")

    def dispatch(self, request):                     # TEMPLATE METHOD
        self.setup(request)                          # hook
        method = request["method"].lower()
        handler = getattr(self, method, self.http_method_not_allowed) if method in self.http_method_names \
                  else self.http_method_not_allowed
        response = handler(request)
        return self.finalize(response)               # hook

    def setup(self, request): self.request = request
    def finalize(self, response): return response
    def http_method_not_allowed(self, request): return "405 Method Not Allowed"

class TemplateView(View):
    template = ""
    def get_context_data(self, **kw): return kw      # hook
    def get(self, request):                          # template: context -> render
        ctx = self.get_context_data(path=request["path"])
        return f"render({self.template}, {ctx})"

class AboutView(TemplateView):
    template = "about.html"
    def get_context_data(self, **kw):                # hook override
        kw["company"] = "Acme"
        return super().get_context_data(**kw)

class ContactView(View):
    def get(self, request): return "contact form"
    def post(self, request): return "message sent"
    def finalize(self, response): return f"[200] {response}"      # hook override

print(AboutView().dispatch({"method": "GET", "path": "/about"}))
# Output: render(about.html, {'path': '/about', 'company': 'Acme'})
print(ContactView().dispatch({"method": "POST", "path": "/contact"}))      # Output: [200] message sent
print(ContactView().dispatch({"method": "DELETE", "path": "/contact"}))    # Output: [200] 405 Method Not Allowed
print(AboutView().dispatch({"method": "POST", "path": "/about"}))          # Output: 405 Method Not Allowed
# Flask MethodView, DRF (APIView/ViewSet: initial, get_queryset, perform_create), Spring (AbstractController),
# Django Forms (clean/clean_<field>), Django admin (save_model, get_queryset): sab Template Method + hooks.

# ------------------------------------------------------------
# 6.3 Framework lifecycle hooks
# ------------------------------------------------------------
# (a) threading.Thread: start() template (naya thread banata, run() bulata); tum run() override karte ho
import threading

class Worker(threading.Thread):
    def __init__(self): super().__init__(); self.result = None
    def run(self):                                   # primitive (tum likhte)
        self.result = sum(range(10))

wk = Worker()
wk.start()                                            # template: thread bana ke run() bulata
wk.join()
print(wk.result)                                      # Output: 45

# (b) cmd.Cmd.cmdloop(): preloop -> [precmd -> do_xxx -> postcmd]* -> postloop (ASLI)
import cmd

class Shell(cmd.Cmd):
    use_rawinput = False
    prompt = ""
    def __init__(self, stdin):
        super().__init__(stdin=stdin, stdout=io.StringIO())
        self.events = []
    def preloop(self): self.events.append("preloop")
    def postloop(self): self.events.append("postloop")
    def precmd(self, line): self.events.append(f"precmd:{line}"); return line
    def postcmd(self, stop, line): self.events.append(f"postcmd:{line}"); return stop
    def do_hi(self, arg): self.events.append("do_hi")
    def do_EOF(self, arg): self.events.append("do_EOF"); return True      # True = loop khatam

sh = Shell(io.StringIO("hi\nEOF\n"))
sh.cmdloop()
print(sh.events)
# Output: ['preloop', 'precmd:hi', 'do_hi', 'postcmd:hi', 'precmd:EOF', 'do_EOF', 'postcmd:EOF', 'postloop']

# (c) logging.Handler: handle() template (filter -> lock -> emit); tum emit() likhte
import logging

class ListHandler(logging.Handler):
    def __init__(self): super().__init__(); self.records = []
    def emit(self, record):                          # primitive
        self.records.append(self.format(record))

lh = ListHandler()
lh.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))
lgr = logging.getLogger("tm-demo"); lgr.setLevel(logging.INFO); lgr.addHandler(lh); lgr.propagate = False
lgr.info("hello")
lgr.debug("filtered out")                             # level se pehle hi rok diya (template ka kaam)
print(lh.records)                                     # Output: ['INFO:hello']

# (d) json.JSONEncoder.default(): encode() template, default() hook (jo type pata nahi uske liye)
import datetime

class MyEncoder(json.JSONEncoder):
    def default(self, o):                            # hook
        if isinstance(o, datetime.date):
            return o.isoformat()
        return super().default(o)

print(json.dumps({"d": datetime.date(2026, 3, 4)}, cls=MyEncoder))     # Output: {"d": "2026-03-04"}

# (e) Aur: http.server.BaseHTTPRequestHandler (do_GET/do_POST), socketserver.BaseRequestHandler.handle(),
#     collections.abc (abstract methods + mixin), string.Formatter.get_value/format_field, ast.NodeVisitor
#     (generic_visit), pytest hooks (conftest), Scrapy Spider (parse), Airflow Operator.execute(),
#     Keras/PyTorch Module.forward() + __call__ (hooks), scikit-learn BaseEstimator.fit/predict.
#
# Game loop: init() -> loop { handle_input(); update(dt); draw() } -> shutdown()  (Unity: Awake/Start/Update)

# ------------------------------------------------------------
# 6.4 ETL pipelines
# ------------------------------------------------------------
# (3.2 me dekha.) Real: Airflow/Luigi/Prefect task classes (execute/run), Scrapy spider (start_requests -> parse),
# data validation frameworks (validate hooks), ML training loops (on_epoch_start/on_batch_end callbacks:
# Keras Callback, PyTorch Lightning hooks).
#
# ML training loop ka template:
class Trainer(ABC):
    def fit(self, epochs, data):                     # TEMPLATE
        log = []
        for epoch in range(1, epochs + 1):
            self.on_epoch_start(epoch, log)          # hook
            total = sum(self.train_step(batch) for batch in data)    # primitive
            log.append(f"epoch {epoch} loss {total:.1f}")
            self.on_epoch_end(epoch, log)            # hook
        return log
    @abstractmethod
    def train_step(self, batch): ...
    def on_epoch_start(self, epoch, log): pass
    def on_epoch_end(self, epoch, log): pass

class SquaredLoss(Trainer):
    def train_step(self, batch): return batch ** 2 / 10
    def on_epoch_end(self, epoch, log):
        if epoch == 2: log.append("checkpoint saved")

print(SquaredLoss().fit(3, [1, 2, 3]))
# Output: ['epoch 1 loss 1.4', 'epoch 2 loss 1.4', 'checkpoint saved', 'epoch 3 loss 1.4']


# ============================================================
# 7. Pitfalls (constructor me override-able call, fragile base class, LSP)
# ============================================================

# --- 7.1 Constructor me override-able method bulana ---
# Base.__init__ ne self.setup() bulaya; subclass ka setup abhi subclass ke attributes set hone se PEHLE chal gaya.
class BaseBad:
    def __init__(self):
        self.setup()                                  # subclass ka method, par subclass __init__ abhi bacha hai
    def setup(self): pass

class ChildBad(BaseBad):
    def __init__(self, name):
        super().__init__()                            # yahan setup() chal gaya, self.name abhi nahi
        self.name = name
    def setup(self):
        self.greeting = f"hello {self.name}"          # name abhi set hi nahi hua

try:
    ChildBad("amit")
except AttributeError as e:
    print("AttributeError:", e)                       # Output: AttributeError: 'ChildBad' object has no attribute 'name'
# Fix: attributes pehle set karo phir super().__init__(), ya template ko alag method me rakho (run()),
# __init__ me nahi (6.x me sab template `run/prepare/build` method hain, constructor nahi).

# --- 7.2 Fragile base class: base ka skeleton badla to saari subclasses tooti ---
# Base me step ka order/semantics badalna (ya naya abstract step jodna) sab subclasses ko tod sakta hai.
class V1(ABC):
    def run(self): return [self.a(), self.b()]
    @abstractmethod
    def a(self): ...
    @abstractmethod
    def b(self): ...

class Impl(V1):
    def a(self): return "A"
    def b(self): return "B"

class V2(ABC):                                        # base me naya abstract step c() jod diya
    def run(self): return [self.a(), self.b(), self.c()]
    @abstractmethod
    def a(self): ...
    @abstractmethod
    def b(self): ...
    @abstractmethod
    def c(self): ...

class Impl2(V2):                                      # purani subclass, c() nahi
    def a(self): return "A"
    def b(self): return "B"

try:
    Impl2()
except TypeError:
    print("naya abstract step: purani subclass tooti")      # Output: naya abstract step: purani subclass tooti
# Isliye naye steps hook (default ke saath) banao, abstract nahi (backward compatible).

# --- 7.3 Bahut zyada hooks/steps: base class "kaanta" ban jata ---
# 15 hooks = subclass ko pata nahi kaunsa kab chalta (Liskov/readability). Thode primitive + thode hooks; baaki
# composition (Strategy) se.

# --- 7.4 LSP: subclass skeleton ke contract ko tode ---
# Hook se subclass ko "kuch bhi" karne ki azadi mat do jo base ke invariants tod de (jaise exception phenkna,
# state bigaadna). Document karo: hook kab chalta, kya return karna, kya nahi karna.


# ============================================================
# 8. UML diagram
# ============================================================

#      +------------------------------+
#      |        AbstractClass         |
#      +------------------------------+
#      | + templateMethod()  {final}  |   templateMethod():
#      |     step1(); step2(); hook(); |       step1()           # concrete (common)
#      |     step3()                  |       step2()           # primitive (abstract)
#      | # step1()                    |       hook()            # optional hook
#      | # step2()  {abstract}        |       step3()           # primitive (abstract)
#      | # step3()  {abstract}        |
#      | # hook()                     |
#      +------------------------------+
#                     ^
#          +----------+----------+
#   +-----------------+   +-----------------+
#   | ConcreteClassA  |   | ConcreteClassB  |
#   +-----------------+   +-----------------+
#   | # step2() step3()|  | # step2() step3()|
#   | # hook() (opt.)  |  +-----------------+
#   +-----------------+
#
# Mermaid:
mermaid_template = """
classDiagram
    class AbstractClass {
        +templateMethod()
        #step1()
        #step2()*
        #step3()*
        #hook()
    }
    class ConcreteClassA {
        #step2()
        #step3()
        #hook()
    }
    class ConcreteClassB {
        #step2()
        #step3()
    }
    AbstractClass <|-- ConcreteClassA
    AbstractClass <|-- ConcreteClassB
"""
print(mermaid_template.strip().splitlines()[0])       # Output: classDiagram

# Flow:  client -> concrete.templateMethod() [base] -> step1() [base] -> step2() [subclass] -> hook() [subclass?]
#                                                    -> step3() [subclass]


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Code reuse: common steps aur skeleton ek jagah (duplication khatam)
#   2. Algorithm ka structure (order) fix aur guaranteed (subclass galat order nahi kar sakti)
#   3. Subclass sirf jo alag hai wahi likhe (chhoti classes)
#   4. Controlled extension: sirf abstract steps aur hooks (baaki base ka)
#   5. Hollywood Principle / IoC: framework control rakhta (lifecycle, cleanup guarantee)
#   6. Open/Closed: naya variant = nayi subclass
#   7. Common change (skeleton me naya common step) ek jagah
#
# --- Nuksan ---
#   1. Inheritance ki limits: subclass base se tightly coupled, runtime pe skeleton/steps badal nahi sakte
#   2. Fragile base class: base ka skeleton/steps badalna sab subclasses tod sakta
#   3. Skeleton alag-alag algorithms ke liye force fit nahi hota (kuch variants ko steps order alag chahiye)
#   4. Bahut saare hooks/steps = samajhna mushkil (kaun kab chalta)
#   5. LSP risk: subclass hook se contract tod sakti
#   6. Ek hi skeleton ke upar single inheritance (kai alag dimensions swap karna ho to Strategy)
#   7. Testing: steps akele test mushkil (base ke bina)
#
# --- Kab USE karein ---
#   [ok] Kai classes ka algorithm ka skeleton same, sirf kuch steps alag
#   [ok] Duplicate code ko ek jagah karna aur order guarantee karna
#   [ok] Framework/library banate ho jahan user ko hooks do (lifecycle: setup/run/teardown)
#   [ok] Extension points control me rakhne hain (sirf kuch steps override ho sakein)
#
# --- Kab NAHI karein ---
#   [x] Runtime pe algorithm badalna hai / pura algorithm swap -> Strategy
#   [x] Kam steps, sirf ek varying step (function pass kar do) -> Strategy / function argument
#   [x] Bahut alag-alag algorithms jinka skeleton hi alag -> alag classes ya Strategy
#   [x] Inheritance se bachna hai (composition prefer) -> Strategy/Decorator
#   [x] Python me ek function + callbacks (5.2) kaafi hai (class overkill)


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Template method ko override karne dena (skeleton toot jata): @final / __init_subclass__ guard / docs
#   2. Constructor me override-able method bulana (subclass ka state taiyar nahi)
#   3. Naya abstract step base me jodna (purani subclasses tooti): hook (default ke saath) banao
#   4. Bahut saare hooks (padhna mushkil, kaun kab): kam rakho, document karo
#   5. Hook se base ke invariants todna (LSP): contract clear karo
#   6. Template Method aur Strategy ko ek samajhna (inheritance vs composition)
#   7. Subclass me super() hook ko bulana bhool jana (jab base ka default kaam zaruri ho)
#   8. Abstract step aur hook me confuse (abstract = zaruri; hook = optional)
#   9. Chhoti si variation ke liye poori subclass hierarchy (function argument kaafi)
#  10. Steps ko public bana dena (client unhe seedha bulaye aur order tod de): _protected naam
#  11. Base class me business logic aur skeleton mix kar dena (bada God base)
#  12. Deep inheritance (base -> mid -> sub -> subsub) me kaun step kahan override hua, pata na chalna
#
# Interview Q&A:
#   Q1. Template Method pattern kya hai?
#       A: Base class me algorithm ka skeleton (steps ka fixed order) aur kuch steps subclasses ke liye khule;
#          subclass skeleton badle bina steps redefine karti hai.
#
#   Q2. Primitive operation aur hook me farak?
#       A: Primitive abstract hoti (subclass ko zaroor likhna). Hook optional, default (khali ya sensible) ke saath,
#          subclass chahe to override.
#
#   Q3. Hollywood Principle kya hai?
#       A: "Don't call us, we'll call you": base (high-level) subclass ke methods ko bulati hai, subclass base ko
#          nahi. Inversion of Control, frameworks ka bunyadi idea.
#
#   Q4. Template Method aur Strategy me farak?
#       A: Template Method: inheritance, skeleton fixed, kuch steps subclass; class-time. Strategy: composition,
#          pura algorithm swap; runtime.
#
#   Q5. Template Method aur Factory Method me rishta?
#       A: Factory Method Template Method ka special case: algorithm ka ek step (object creation) subclass
#          decide karti hai.
#
#   Q6. Template method ko override hone se kaise bachayein?
#       A: Java me final. Python me @typing.final (type-checker), __init_subclass__ guard, ya docs/convention.
#
#   Q7. Real-world examples?
#       A: unittest setUp/tearDown, Django class-based views, Thread.run, cmd.Cmd, logging.Handler.emit,
#          JSONEncoder.default, Keras/Lightning hooks, Airflow Operator.execute, game loops.
#
#   Q8. Template Method ka nuksan?
#       A: Inheritance coupling, fragile base class, runtime swap nahi, zyada hooks se complexity, LSP risk.
#
#   Q9. Python me function-based Template Method?
#       A: Skeleton ek function, steps callables/keyword arguments (defaults ke saath): chhote skeleton ke liye.
#
#   Q10. Constructor me template/override-able method kyun nahi?
#        A: Subclass ke attributes abhi set nahi hue honge (init order), AttributeError/galat state.
#
#   Q11. Hook ke prakaar?
#        A: Do-nothing (notification), decision (should_/can_), default-behaviour (override se customize).
#
#   Q12. Template Method SOLID ka kaun sa principle?
#        A: OCP (naya variant subclass), DIP (high-level base low-level steps ke abstraction par), LSP (subclass
#           skeleton ka contract nibhaye); SRP me skeleton aur steps alag.


# ============================================================
# Quick Comparison
# ============================================================

# Template Method -> skeleton base me, steps subclass me (INHERITANCE, class-time)
# Strategy        -> pura algorithm swap (COMPOSITION, runtime)
# Factory Method  -> Template Method ka special case (creation step subclass ka)
# State           -> behaviour state ke hisaab se (object khud badalta)
# Hooks           -> optional extension points (default ke saath)
# Decorator       -> wrap karke behaviour jodo (object-level)
#
# Template Method = "recipe ka dhaancha fix, kuch steps tum bharo"


# ============================================================
# Quick Revision
# ============================================================

# Template Method
#     -> skeleton base class me, steps (primitive + hooks) subclass me
#
# Participants
#     -> AbstractClass (template method), primitive operations, hooks, ConcreteClass
#
# Hollywood Principle
#     -> base subclass ko bulati hai (IoC): "Don't call us, we'll call you"
#
# vs Strategy
#     -> inheritance + steps vs composition + pura algorithm; function-based template dono ka mel
#
# Python
#     -> ABC + abstractmethod, hook defaults, @final / __init_subclass__ guard, function with keyword callbacks
#
# Dhyan
#     -> template override, constructor me override-able call, naya abstract step = hook, hooks kam
#
# Real-world
#     -> unittest, Django CBV, Thread.run, cmd.Cmd, logging.Handler, JSONEncoder.default, ML trainer hooks
#
# Principles
#     -> OCP, DIP, LSP, Hollywood


# ============================================================
# Easy Memory Trick
# ============================================================

# Template Method -> "RECIPE KA DHAANCHA FIX, KUCH STEPS TUM BHARO"
# Primitive       -> "ZAROORI (abstract)"
# Hook            -> "OPTIONAL (default ke saath)"
# Hollywood       -> "DON'T CALL US, WE'LL CALL YOU"
# vs Strategy     -> "INHERITANCE (steps) vs COMPOSITION (pura)"
# final           -> "SKELETON MAT TODO"
# Naya step       -> "HOOK BANAO, ABSTRACT NAHI"
# Constructor     -> "WAHAN OVERRIDE-ABLE METHOD MAT BULAO"
