# Behavioral Pattern: Chain of Responsibility

# Intent (maqsad):
#   Avoid COUPLING the sender of a request to its receiver by giving MORE THAN ONE object a chance to handle the request.
#   CHAIN the receiving objects and PASS the request along the chain until an object handles it.
#   Matlab: Request ko ek handler se doosre handler tak ek zanjeer (chain) me ghumao. Har handler dekhta hai:
#   "main sambhal sakta hoon?" haan to sambhal leta (aur aksar yahin ruk jata), nahi to agle ko de deta.
#   Sender ko pata nahi ki kaun sambhalega.
#
# Real life: Company me kharch ki manzoori. Rs500 ka bill: team lead approve kar deta. Rs5,000: team lead ke bas
# ka nahi to manager ko. Rs50,000: director ko. Employee ko nahi pata kaun approve karega; bas bill de diya.
# Ya: customer support (L1 -> L2 -> L3 engineer), airport security checks, ATM me notes ka dispenser (2000 -> 500 -> 100).
#
# Chain of Responsibility = request chain me ghumti, ek (ya kuch) handle kare. Decorator = ek hi object ko wrap karke
# behaviour jodna (sab layers chalti). Observer = event sab subscribers ko jata. Pipeline/Middleware = CoR ka roop
# jahan har stage request/response par kaam karke agle ko deta.

'''
  1. Intent aur Problem (if-elif approval, hard-coded routing)
  2. Structure (Handler, ConcreteHandler, Client)
  3. Handler chain (next handler)
     3.1 Expense approval chain
     3.2 Chain kaise banate hain (set_next, helper, list)
     3.3 Koi handle na kare to (default / unhandled)
     3.4 Sab handlers chalein (stop nahi) vs pehla handle kare
  4. Pipeline / Middleware style
     4.1 Wrapper style (next_handler ko call)
     4.2 Short-circuit (auth), request aur response phases
     4.3 compose() / functools.reduce
     4.4 Pythonic: functions ki list, first non-None
  5. Real-world examples
     5.1 logging (Logger hierarchy propagate, asli)
     5.2 WSGI middleware (wsgiref, asli) / Django-style middleware
     5.3 Request validation chain
     5.4 Event bubbling (DOM jaisa)
     5.5 Exception handling (try/except chain), collections.ChainMap (asli)
     5.6 Support escalation, ATM dispenser
     5.7 Aur jagah
  6. CoR vs Decorator vs Observer vs Command vs Strategy
  7. Pitfalls (unhandled, cycle, order, debugging)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: sender ko saare possible receivers aur routing ka gyaan ---
def approve_bad(amount):
    if amount <= 1000:
        return f"TeamLead approved {amount}"
    elif amount <= 10000:
        return f"Manager approved {amount}"
    elif amount <= 100000:
        return f"Director approved {amount}"
    else:
        return f"{amount}: board approval chahiye"

print(approve_bad(5000))                             # Output: Manager approved 5000

# NUKSAN:
# 1. Saari routing ek jagah hard-coded: naya level (VP) = ye function badlo (OCP toota)
# 2. Order/limits badalna (har dept ke alag rules) = if-elif ka jhamela
# 3. Sender (caller) ko pata hona chahiye ki kaunsa level kitna approve karta (tight coupling)
# 4. Alag-alag dept ke liye alag chain (sales vs IT) = duplicate functions
# 5. Runtime pe chain badalna (kisi ki chhutti: use skip karo) mushkil
#
# Chahiye: har level apni limit jaane aur "mere bas ka nahi" par agle ko de; chain runtime pe jodi ja sake.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Handler          : interface (handle(request)) + agle handler ka reference (successor/next)
#   ConcreteHandler  : request sambhalta (agar kar sakta), warna agle ko forward
#   Client           : chain ka PEHLA handler ko request deta; chain kaise bani ye nahi jaanta
#
# Flow:  client -> handler1.handle(req) -> (nahi sambhal sakta) -> handler2.handle(req) -> ... -> handlerN
#
# Kuncha: sender ko receiver ka pata nahi (loose coupling); receiver ko pata nahi chain me aur kaun hai (sirf next).


# ============================================================
# 3. Handler chain (next handler)
# ============================================================

from abc import ABC, abstractmethod
from dataclasses import dataclass

# ------------------------------------------------------------
# 3.1 Expense approval chain
# ------------------------------------------------------------
@dataclass
class Expense:
    amount: int
    purpose: str = ""

class Approver(ABC):                                 # Handler
    def __init__(self):
        self._next = None

    def set_next(self, handler):                     # fluent: chain banana
        self._next = handler
        return handler                               # return next: a.set_next(b).set_next(c)

    def handle(self, expense):                       # template: sambhalo ya aage do
        if self.can_approve(expense):
            return self.approve(expense)
        if self._next:
            return self._next.handle(expense)        # forward
        return f"{expense.amount}: koi approve nahi kar sakta (board chahiye)"

    @abstractmethod
    def can_approve(self, expense) -> bool: ...

    def approve(self, expense):
        return f"{type(self).__name__} approved {expense.amount}"

class TeamLead(Approver):                            # ConcreteHandlers
    def can_approve(self, e): return e.amount <= 1_000

class Manager(Approver):
    def can_approve(self, e): return e.amount <= 10_000

class Director(Approver):
    def can_approve(self, e): return e.amount <= 100_000

lead, manager, director = TeamLead(), Manager(), Director()
lead.set_next(manager).set_next(director)            # chain: lead -> manager -> director

print(lead.handle(Expense(500)))                     # Output: TeamLead approved 500
print(lead.handle(Expense(5_000)))                   # Output: Manager approved 5000
print(lead.handle(Expense(50_000)))                  # Output: Director approved 50000
print(lead.handle(Expense(500_000)))                 # Output: 500000: koi approve nahi kar sakta (board chahiye)

# Client ne sirf `lead.handle(expense)` bola. Kaun approve karega, chain ne tay kiya.

# Chain me beech ka handler skip/insert (runtime): chhutti par manager skip
lead.set_next(director)                              # manager nikal diya
print(lead.handle(Expense(5_000)))                   # Output: Director approved 5000
lead.set_next(manager).set_next(director)            # wapas

# Naya level (VP): nayi class + chain me jodna. Purana code nahi badla.
class VP(Approver):
    def can_approve(self, e): return e.amount <= 1_000_000

director.set_next(VP())
print(lead.handle(Expense(500_000)))                 # Output: VP approved 500000

# ------------------------------------------------------------
# 3.2 Chain kaise banate hain (set_next, helper, list)
# ------------------------------------------------------------
# (a) set_next chaining (upar).
# (b) Helper: handlers ki list se chain banao (order ek jagah dikhta)
def build_chain(*handlers):
    for current, nxt in zip(handlers, handlers[1:]):
        current.set_next(nxt)
    return handlers[0]

chain = build_chain(TeamLead(), Manager(), Director())
print(chain.handle(Expense(20_000)))                 # Output: Director approved 20000

# (c) Chain config/DB se: handler ke naam ki list
REGISTRY = {"lead": TeamLead, "manager": Manager, "director": Director, "vp": VP}
def chain_from_config(names):
    return build_chain(*(REGISTRY[n]() for n in names))

print(chain_from_config(["manager", "vp"]).handle(Expense(500)))     # Output: Manager approved 500
# Alag department ka alag chain: sirf config badla, code same.

# Trace: kis-kis handler ne dekha (debugging ke liye)
class TracingApprover(Approver):
    trace = []
    def handle(self, expense):
        TracingApprover.trace.append(type(self).__name__)
        return super().handle(expense)

class TLt(TracingApprover, TeamLead): pass
class Mt(TracingApprover, Manager): pass
class Dt(TracingApprover, Director): pass

TracingApprover.trace.clear()
tchain = build_chain(TLt(), Mt(), Dt())
print(tchain.handle(Expense(5_000)), TracingApprover.trace)
# Output: Mt approved 5000 ['TLt', 'Mt']      (Director tak request gayi hi nahi; Mt = Manager ki tracing subclass)

# ------------------------------------------------------------
# 3.3 Koi handle na kare to (default / unhandled)
# ------------------------------------------------------------
# Chain ke aakhir tak koi handler nahi mila: request chupchap gum na ho.
#   1. Default handler chain ke aakhir me (catch-all): hamesha handle kare (error/queue/log)
#   2. Exception phenko (UnhandledRequest)
#   3. None/False return karo aur client check kare
class Unhandled(Exception):
    pass

class ManagerStrict(Manager):
    pass

class FallbackHandler(Approver):                     # catch-all
    def can_approve(self, e): return True
    def approve(self, e): return f"ESCALATED: {e.amount} board ko bheja gaya"

c2 = build_chain(TeamLead(), Manager(), FallbackHandler())
print(c2.handle(Expense(90_000)))                    # Output: ESCALATED: 90000 board ko bheja gaya

class StrictApprover(Approver):
    def handle(self, expense):
        if self.can_approve(expense): return self.approve(expense)
        if self._next: return self._next.handle(expense)
        raise Unhandled(f"{expense.amount} ka koi handler nahi")

class StrictLead(StrictApprover, TeamLead): pass
try:
    StrictLead().handle(Expense(9_999_999))
except Unhandled as e:
    print(e)                                         # Output: 9999999 ka koi handler nahi

# ------------------------------------------------------------
# 3.4 Sab handlers chalein (stop nahi) vs pehla handle kare
# ------------------------------------------------------------
# Do variants:
#   (1) First-match (classic): jo pehla sambhale, wahi rukta (approval, support escalation, event bubbling stop)
#   (2) Pass-through-all: har handler apna kaam karke agle ko DETA (logging, validation, middleware pipeline)
class Validator(ABC):
    def __init__(self): self._next = None
    def set_next(self, v): self._next = v; return v
    def validate(self, value, errors=None):
        errors = [] if errors is None else errors
        err = self.check(value)
        if err:
            errors.append(err)                       # error jama karke bhi aage jao (sab errors chahiye)
        return self._next.validate(value, errors) if self._next else errors
    @abstractmethod
    def check(self, value): ...

class NotEmpty(Validator):
    def check(self, v): return None if v else "khali nahi hona chahiye"
class MinLen(Validator):
    def check(self, v): return None if len(v) >= 8 else "kam se kam 8 characters"
class HasDigit(Validator):
    def check(self, v): return None if any(c.isdigit() for c in v) else "ek digit chahiye"

v = NotEmpty(); v.set_next(MinLen()).set_next(HasDigit())
print(v.validate(""))                                # Output: ['khali nahi hona chahiye', 'kam se kam 8 characters', 'ek digit chahiye']
print(v.validate("abc"))                             # Output: ['kam se kam 8 characters', 'ek digit chahiye']
print(v.validate("abcdefg1"))                        # Output: []
# Yahan koi "handle karke rukta" nahi: sab handlers chalte, errors jama. (Stop-at-first-error chahiye to return early.)


# ============================================================
# 4. Pipeline / Middleware style
# ============================================================

# Middleware: har handler ke paas `next` hai; wo request par kaam kare, next ko BULAYE, aur response par bhi kaam kare.
# "Sandwich": request neeche jati (A -> B -> core), response upar aati (core -> B -> A). Web frameworks ka standard.

# ------------------------------------------------------------
# 4.1 Wrapper style (next_handler ko call)
# ------------------------------------------------------------
def core_handler(request):                           # asli kaam (chain ka aakhir)
    return {"status": 200, "body": f"hello {request['user']}"}

def logging_mw(next_handler, log):
    def handler(request):
        log.append(f"-> {request['path']}")
        response = next_handler(request)             # aage do
        log.append(f"<- {response['status']}")
        return response
    return handler

def timing_mw(next_handler, log):
    def handler(request):
        log.append("timer start")
        response = next_handler(request)
        log.append("timer stop")
        return response
    return handler

log = []
app = logging_mw(timing_mw(core_handler, log), log)  # logging bahar, timing andar
print(app({"path": "/home", "user": "amit"}))        # Output: {'status': 200, 'body': 'hello amit'}
print(log)                                           # Output: ['-> /home', 'timer start', 'timer stop', '<- 200']
# Request: logging -> timing -> core. Response: core -> timing -> logging (ulta order).

# ------------------------------------------------------------
# 4.2 Short-circuit (auth), request aur response phases
# ------------------------------------------------------------
def auth_mw(next_handler):
    def handler(request):
        if not request.get("user"):
            return {"status": 401, "body": "login karo"}      # SHORT-CIRCUIT: next ko bulaya hi nahi
        return next_handler(request)
    return handler

def add_header_mw(next_handler):                     # response phase par kaam
    def handler(request):
        response = next_handler(request)
        response["headers"] = {"X-Powered-By": "chain"}
        return response
    return handler

secured = add_header_mw(auth_mw(core_handler))
print(secured({"path": "/x"}))                       # Output: {'status': 401, 'body': 'login karo', 'headers': {'X-Powered-By': 'chain'}}
print(secured({"path": "/x", "user": "riya"}))
# Output: {'status': 200, 'body': 'hello riya', 'headers': {'X-Powered-By': 'chain'}}
# auth ne core tak jaane se roka (short-circuit), par header middleware (bahar wala) phir bhi response par chala.

# ------------------------------------------------------------
# 4.3 compose() / functools.reduce
# ------------------------------------------------------------
from functools import reduce

def compose(handler, *middlewares):
    # middlewares[0] sabse bahar, middlewares[-1] sabse andar (core ke paas)
    return reduce(lambda h, mw: mw(h), reversed(middlewares), handler)

order = []
def make_mw(name):
    def mw(next_handler):
        def handler(request):
            order.append(f"{name} in")
            response = next_handler(request)
            order.append(f"{name} out")
            return response
        return handler
    return mw

app2 = compose(lambda req: order.append("core") or "ok", make_mw("A"), make_mw("B"), make_mw("C"))
app2({})
print(order)                                         # Output: ['A in', 'B in', 'C in', 'core', 'C out', 'B out', 'A out']
# Django MIDDLEWARE list ka order aise hi: upar se neeche request, neeche se upar response.
# Order ka matlab: auth pehle, cache baad me (file 36 ka lesson: auth bahar, cache andar).

# Class-based middleware (state/config ke saath)
class RateLimit:
    def __init__(self, next_handler, limit):
        self.next, self.limit, self.count = next_handler, limit, 0
    def __call__(self, request):
        self.count += 1
        if self.count > self.limit:
            return {"status": 429, "body": "too many requests"}
        return self.next(request)

limited = RateLimit(core_handler, limit=2)
print([limited({"user": "a"})["status"] for _ in range(4)])     # Output: [200, 200, 429, 429]

# ------------------------------------------------------------
# 4.4 Pythonic: functions ki list, first non-None
# ------------------------------------------------------------
# Chhoti chain: handlers ek list, har ek result ya None (mere bas ka nahi) deta; pehla non-None jeeta.
def handle_vip(order): return "VIP lane" if order.get("vip") else None
def handle_small(order): return "express lane" if order["items"] <= 5 else None
def handle_default(order): return "normal lane"

HANDLERS = [handle_vip, handle_small, handle_default]

def dispatch(order):
    return next(r for h in HANDLERS if (r := h(order)) is not None)    # walrus: result None nahi to ruk

print(dispatch({"vip": True, "items": 20}))          # Output: VIP lane
print(dispatch({"items": 3}))                        # Output: express lane
print(dispatch({"items": 30}))                       # Output: normal lane
# Class/linked list ki zarurat nahi: list ka order hi chain hai. Naya handler = list me insert.
# Default dene ke liye next(..., fallback) bhi: next((r for ...), "no handler")


# ============================================================
# 5. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 5.1 logging (Logger hierarchy propagate, ASLI)
# ------------------------------------------------------------
# Logger "cor.app.db" ka record: pehle apne handlers, phir parent "cor.app" ke handlers, phir "cor" ke...
# (propagate=True: chain me aage). propagate=False par chain tut jati.
import logging
import io

buf_root, buf_app, buf_db = io.StringIO(), io.StringIO(), io.StringIO()

def make_logger(name, buf, level=None):
    lg = logging.getLogger(name)
    lg.handlers.clear()
    h = logging.StreamHandler(buf)
    h.setFormatter(logging.Formatter(f"[{name}] %(message)s"))
    if level:
        h.setLevel(level)                            # handler level (is handler tak pahunchne ki shart)
    lg.addHandler(h)
    lg.setLevel(logging.DEBUG)
    lg.propagate = True
    return lg

root_l = make_logger("cor", buf_root, logging.ERROR)     # sirf ERROR+
app_l = make_logger("cor.app", buf_app)
db_l = make_logger("cor.app.db", buf_db)

db_l.info("query ran")
db_l.error("query failed")
print(buf_db.getvalue().splitlines())                # Output: ['[cor.app.db] query ran', '[cor.app.db] query failed']
print(buf_app.getvalue().splitlines())               # Output: ['[cor.app] query ran', '[cor.app] query failed']       (parent chain)
print(buf_root.getvalue().splitlines())              # Output: ['[cor] query failed']       (cor ka handler sirf ERROR leta)

app_l.propagate = False                              # app par chain tod di
db_l.error("another failure")
print(len(buf_root.getvalue().splitlines()))         # Output: 1        (root tak nahi pahunchi)

# ------------------------------------------------------------
# 5.2 WSGI middleware (wsgiref, ASLI) / Django-style middleware
# ------------------------------------------------------------
# WSGI app = callable(environ, start_response). Middleware = ek WSGI app jo doosre WSGI app ko wrap karta.
from wsgiref.util import setup_testing_defaults

def hello_app(environ, start_response):
    start_response("200 OK", [("Content-Type", "text/plain")])
    return [f"hello from {environ['PATH_INFO']}".encode()]

class UpperMiddleware:                               # response body ko UPPER
    def __init__(self, app): self.app = app
    def __call__(self, environ, start_response):
        body = b"".join(self.app(environ, start_response))
        return [body.upper()]

class AuthMiddleware:                                # short-circuit
    def __init__(self, app): self.app = app
    def __call__(self, environ, start_response):
        if environ.get("HTTP_AUTHORIZATION") != "secret":
            start_response("401 Unauthorized", [("Content-Type", "text/plain")])
            return [b"unauthorized"]
        return self.app(environ, start_response)

def call(app, path="/", **extra):
    environ = {"PATH_INFO": path, **extra}
    setup_testing_defaults(environ)
    status = []
    body = b"".join(app(environ, lambda s, h, exc=None: status.append(s)))
    return status[0], body

stack = AuthMiddleware(UpperMiddleware(hello_app))   # auth -> upper -> app
print(call(stack, "/home"))                          # Output: ('401 Unauthorized', b'unauthorized')
print(call(stack, "/home", HTTP_AUTHORIZATION="secret"))     # Output: ('200 OK', b'HELLO FROM /HOME')
# Flask/Django/Gunicorn/Starlette (ASGI) isi chain par bane: auth, CORS, sessions, gzip, logging sab middleware.

# Django-style: MIDDLEWARE list + get_response chain (har middleware get_response ko call kare)
class SecurityMW:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        request["secure"] = True                      # request phase
        response = self.get_response(request)
        response["headers"] = ["HSTS"]                # response phase
        return response

class SessionMW:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        request["session"] = {"id": 1}
        return self.get_response(request)

MIDDLEWARE = [SecurityMW, SessionMW]                  # settings.py ki list

def build_stack(view, middleware_classes):
    handler = view
    for mw in reversed(middleware_classes):           # andar se bahar lapeto
        handler = mw(handler)
    return handler

def view(request):
    return {"body": f"session={request['session']['id']} secure={request['secure']}"}

django_app = build_stack(view, MIDDLEWARE)
print(django_app({}))                                 # Output: {'body': 'session=1 secure=True', 'headers': ['HSTS']}

# ------------------------------------------------------------
# 5.3 Request validation chain
# ------------------------------------------------------------
# API request pehle: size check -> content-type -> auth -> rate limit -> schema. Pehla fail = 4xx, aage nahi.
def check_size(req):   return (413, "too large") if len(req.get("body", "")) > 20 else None
def check_type(req):   return (415, "json only") if req.get("type") != "json" else None
def check_auth(req):   return (401, "no token") if not req.get("token") else None

CHECKS = [check_size, check_type, check_auth]

def validate_request(req):
    for check in CHECKS:
        failure = check(req)
        if failure:
            return failure                            # pehla failure: chain yahin ruki
    return (200, "ok")

print(validate_request({"body": "x" * 30, "type": "json", "token": "t"}))       # Output: (413, 'too large')
print(validate_request({"body": "{}", "type": "xml", "token": "t"}))            # Output: (415, 'json only')
print(validate_request({"body": "{}", "type": "json"}))                          # Output: (401, 'no token')
print(validate_request({"body": "{}", "type": "json", "token": "t"}))            # Output: (200, 'ok')

# ------------------------------------------------------------
# 5.4 Event bubbling (DOM jaisa)
# ------------------------------------------------------------
# Browser: button par click -> button ke handlers -> parent div -> body -> document (bubbling). stopPropagation se ruk.
class UINode:
    def __init__(self, name, parent=None):
        self.name, self.parent, self.handlers = name, parent, []
    def on(self, fn):
        self.handlers.append(fn); return fn
    def dispatch(self, event):
        node = self
        while node:
            for h in node.handlers:
                h(event, node)
            if event.get("stopped"):
                break                                  # stopPropagation
            node = node.parent                         # chain me upar (parent = next)

document = UINode("document")
panel = UINode("panel", document)
button = UINode("button", panel)

seen = []
button.on(lambda e, n: seen.append(f"{n.name} handled"))
panel.on(lambda e, n: seen.append(f"{n.name} saw bubbled click"))
document.on(lambda e, n: seen.append(f"{n.name} saw bubbled click"))
button.dispatch({"type": "click"})
print(seen)                                            # Output: ['button handled', 'panel saw bubbled click', 'document saw bubbled click']

seen.clear()
panel.on(lambda e, n: e.update(stopped=True))          # panel ne propagation roka
button.dispatch({"type": "click"})
print(seen)                                            # Output: ['button handled', 'panel saw bubbled click']      (document tak nahi gaya)

# ------------------------------------------------------------
# 5.5 Exception handling (try/except chain), collections.ChainMap (ASLI)
# ------------------------------------------------------------
# try/except ek CoR hai: exception upar se neeche `except` clauses me tab tak jaati jab tak koi match na kare.
def classify(fn):
    try:
        fn()
    except KeyError:                                   # sabse specific pehle
        return "KeyError handler"
    except LookupError:                                # KeyError ka parent
        return "LookupError handler"
    except Exception:
        return "generic handler"
    return "no error"

print(classify(lambda: {}["x"]))                       # Output: KeyError handler
print(classify(lambda: [][1]))                         # Output: LookupError handler      (IndexError -> LookupError)
print(classify(lambda: 1 / 0))                         # Output: generic handler
print(classify(lambda: None))                          # Output: no error
# Order matter karta: `except Exception` pehle likha to baaki kabhi nahi chalenge (chain ka pehla handler sab kha leta).
# Call stack bhi chain: exception function se caller, caller ke caller... jab tak koi handle na kare.

# collections.ChainMap: kai dicts ki chain, key pehle dict me mile to wahi (config override ka classic)
from collections import ChainMap

defaults = {"color": "blue", "debug": False, "port": 8000}
env = {"port": 9000}
cli = {"debug": True}
config = ChainMap(cli, env, defaults)                  # priority: cli > env > defaults
print(config["debug"], config["port"], config["color"])     # Output: True 9000 blue
print([list(m) for m in config.maps])                  # Output: [['debug'], ['port'], ['color', 'debug', 'port']]
child = config.new_child({"port": 1234})               # sabse upar ek aur layer
print(child["port"], config["port"])                   # Output: 1234 9000

# ------------------------------------------------------------
# 5.6 Support escalation, ATM dispenser
# ------------------------------------------------------------
# Support: L1 (FAQ) -> L2 (tech) -> L3 (engineer). Ticket ki severity par.
class SupportLevel(ABC):
    def __init__(self, name, max_severity):
        self.name, self.max_severity, self.next = name, max_severity, None
    def handle(self, ticket):
        if ticket["severity"] <= self.max_severity:
            return f"{self.name} solved '{ticket['issue']}'"
        if self.next:
            ticket.setdefault("escalations", []).append(self.name)
            return self.next.handle(ticket)
        return "no level could solve"

class Level(SupportLevel): pass

l1, l2, l3 = Level("L1", 1), Level("L2", 3), Level("L3", 5)
l1.next, l2.next = l2, l3
t = {"issue": "password reset", "severity": 1}
print(l1.handle(t))                                    # Output: L1 solved 'password reset'
t2 = {"issue": "db corruption", "severity": 5}
print(l1.handle(t2), t2["escalations"])                # Output: L3 solved 'db corruption' ['L1', 'L2']

# ATM dispenser: 2000 -> 500 -> 100: har handler jitna kar sake dekar BAAKI agle ko (partial handling)
class Dispenser:
    def __init__(self, note, next_=None): self.note, self.next = note, next_
    def dispense(self, amount, result=None):
        result = {} if result is None else result
        count, rest = divmod(amount, self.note)
        if count:
            result[self.note] = count                  # apne hisse ke notes
        return self.next.dispense(rest, result) if self.next else (result, rest)

atm = Dispenser(2000, Dispenser(500, Dispenser(100)))
print(atm.dispense(4700))                              # Output: ({2000: 2, 500: 1, 100: 2}, 0)
print(atm.dispense(250))                               # Output: ({100: 2}, 50)        (50 bacha: koi note nahi)

# ------------------------------------------------------------
# 5.7 Aur jagah jahan Chain of Responsibility dikhta hai
# ------------------------------------------------------------
#   - Python std lib: logging (Logger hierarchy, Filters, Handlers), try/except, collections.ChainMap, MRO/super()
#                     chain, unittest.mock side_effect list, str.format hooks, email policy, urllib.request handlers
#                     (OpenerDirector handler chain: HTTPHandler, HTTPRedirectHandler, ProxyHandler...)
#   - Web: WSGI/ASGI middleware, Django middleware, Flask before_request/after_request, Express.js middleware,
#          Starlette/FastAPI middleware, Servlet filters (Java), Spring Security filter chain, nginx phases
#   - Frameworks: pytest fixtures/hooks, Scrapy middlewares/pipelines, Django REST (authentication, permission,
#                 throttle classes: list me sab check), Celery task chains/canvas
#   - Events: DOM event bubbling, Qt/Tk event propagation
#   - Business: approval workflows, customer support escalation, fraud checks, loan approvals, exception handling
#   - Hardware: ATM dispenser, vending coin sorting
#   - Compiler/text: lexer/parser pass chain, text normalizers pipeline
#
# urllib handlers (asli): OpenerDirector ek chain of handlers (har ek request par apni kaam) — dekho:
import urllib.request
opener = urllib.request.build_opener()
print([type(h).__name__ for h in opener.handlers][:5])
# Output: ['UnknownHandler', 'HTTPHandler', 'HTTPDefaultErrorHandler', 'HTTPRedirectHandler', 'FTPHandler']   (Python version ke hisaab se thoda alag ho sakta)


# ============================================================
# 6. CoR vs Decorator vs Observer vs Command vs Strategy
# ============================================================

# | Point            | Chain of Responsibility            | Decorator                        | Observer                         | Command                     |
# |------------------|------------------------------------|----------------------------------|----------------------------------|-----------------------------|
# | Maqsad           | Handler dhoondhna (kaun sambhale)  | Behaviour JODNA (wrap)           | Sab dependents ko khabar         | Request ko object           |
# | Kaun chalta      | Ek (ya kuch) handler               | SAB layers (wrap)                | SAB observers                    | Ek command                  |
# | Request kahan    | Chain me aage badhti (rukti)       | Andar ke object tak jati         | Sab ko broadcast                 | Receiver tak                |
# | Sender-receiver  | Sender ko receiver nahi pata       | Client wrapped ko jaanta         | Subject observers ko nahi jaanta | Invoker receiver ko nahi    |
# | Chain/Stack      | Handlers ki chain (linked)         | Wrapper stack (nested)           | List                             | History/queue               |
# | Interface        | Handler.handle(req)                | Component ka same interface      | Observer.update()                | Command.execute()           |
# | Example          | Approval, logging propagate, DOM bubbling | io streams, @decorator   | Events, signals                  | Undo, job queue             |
#
# Ek line: CoR = "kaun sambhale (chain me ghumao)". Decorator = "sab layers chalein (behaviour jodo)".
#          Observer = "sabko batao". Command = "request ko object".
#
# CoR vs Decorator (code ek jaisa dikhta: wrapper + next): fark: Decorator ka maqsad behaviour jodna (har layer
# chalti, request andar tak jati). CoR me handler request ko RAAK sakta / sambhal sakta (chain yahin ruk sakti).
# Middleware dono ka mel: har layer behaviour jodti, par short-circuit (auth) bhi kar sakti.
#
# CoR vs Strategy: Strategy me client ek algorithm CHUNTA. CoR me chain ke handlers khud decide karte "mera hai ya nahi".

# Decorator vs CoR code me:
class Plain:
    def get(self): return "data"

class UpperDec:                                         # Decorator: hamesha andar ko bulata, behaviour jodta
    def __init__(self, inner): self.inner = inner
    def get(self): return self.inner.get().upper()

class CacheHandler:                                     # CoR: handle kar sakta to andar nahi jata
    def __init__(self, next_): self.next, self.cache = next_, {}
    def get(self):
        if "k" in self.cache:
            return self.cache["k"] + " (cached)"        # sambhal liya, chain roki
        self.cache["k"] = self.next.get()
        return self.cache["k"]

print(UpperDec(Plain()).get())                          # Output: DATA
ch = CacheHandler(Plain())
print(ch.get(), "|", ch.get())                          # Output: data | data (cached)


# ============================================================
# 7. Pitfalls (unhandled, cycle, order, debugging)
# ============================================================

# --- 7.1 Request kisi ne handle nahi ki (chupchap gum) ---
class SilentHandler(Approver):
    def can_approve(self, e): return e.amount < 0       # kabhi nahi
    def handle(self, expense):
        if self.can_approve(expense): return self.approve(expense)
        return self._next.handle(expense) if self._next else None      # None: koi nahi bata
print(SilentHandler().handle(Expense(10)))              # Output: None
# Fix: default handler / exception / explicit result (3.3). Silent None bug chhupa deta.

# --- 7.2 Chain me cycle (a -> b -> a): infinite recursion ---
a, b = TeamLead(), TeamLead()
a.set_next(b); b.set_next(a)
class Never(Approver):
    def can_approve(self, e): return False
n1, n2 = Never(), Never()
n1.set_next(n2); n2.set_next(n1)
try:
    n1.handle(Expense(1))
except RecursionError:
    print("RecursionError: chain me cycle thi")         # Output: RecursionError: chain me cycle thi
# Fix: chain banate waqt cycle check; ya request me visited set.

# --- 7.3 Order ka asar ---
# Chain ka order galat to behaviour galat: (specific pehle, general baad me). ATM me 100 pehle rakha to 100 ke hi
# bahut notes. Exceptions me `except Exception` pehle likha to baaki dead code. Middleware me auth pehle, cache baad me.
bad_atm = Dispenser(100, Dispenser(500, Dispenser(2000)))
print(bad_atm.dispense(4700))                           # Output: ({100: 47}, 0)       (47 notes: galat order)

# --- 7.4 Debugging: kis handler ne kya kiya? ---
# Lambi chain me trace/log (3.2 me TracingApprover) ya har handler ka naam response/ticket me jodo.

# --- 7.5 Performance: bahut lambi chain = har request par O(n) ---
# Common handlers pehle rakho, ya dict/dispatch table (Strategy/registry) se seedha jao (file 46).

# --- 7.6 Handler me state / thread-safety ---
# Shared handler (RateLimit.count) kai threads/requests me share: lock ya per-request state.


# ============================================================
# 8. UML diagram
# ============================================================

#      +----------+        +---------------------------+   next
#      |  Client  |------->|   <<interface>> Handler   |<------+
#      +----------+        +---------------------------+       |
#                          | - next: Handler           |-------+
#                          | + setNext(h)              |
#                          | + handle(request)         |
#                          +---------------------------+
#                                      ^
#                         +------------+------------+
#                +-----------------+     +-----------------+
#                | ConcreteHandler1|     | ConcreteHandler2|
#                +-----------------+     +-----------------+
#                | handle(req):    |     | handle(req):    |
#                |  if can: process|     |  if can: process|
#                |  else next.handle|    |  else next.handle|
#                +-----------------+     +-----------------+
#
#      Client -> H1 -> H2 -> H3 -> ... (har ek "mera hai?" dekhta, warna aage)
#
# Mermaid:
mermaid_cor = """
classDiagram
    class Handler {
        <<interface>>
        -next: Handler
        +setNext(h)
        +handle(request)
    }
    class ConcreteHandlerA {
        +handle(request)
    }
    class ConcreteHandlerB {
        +handle(request)
    }
    class Client
    Handler <|.. ConcreteHandlerA
    Handler <|.. ConcreteHandlerB
    Handler o--> Handler : next
    Client ..> Handler : sends request
"""
print(mermaid_cor.strip().splitlines()[0])              # Output: classDiagram

# Flow:  client -> H1.handle(req): can't -> H2.handle(req): can't -> H3.handle(req): handled! (chain ruki)
#        Middleware: client -> M1(in) -> M2(in) -> core -> M2(out) -> M1(out)


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Sender aur receiver decoupled: sender ko pata nahi kaun sambhalega
#   2. Open/Closed: naya handler chain me jodo, purana code safe
#   3. Single Responsibility: har handler ek chhota kaam/limit
#   4. Flexible: chain ka order/membership runtime ya config se badalna
#   5. Ek request ko kai handlers (pipeline) ya pehla jo sambhale (first-match) dono
#   6. Cross-cutting (auth, log, cache) middleware me reusable
#   7. Python me halka: functions ki list / next(r for ...)
#
# --- Nuksan ---
#   1. Request kisi ne handle nahi ki (chupchap gum) agar default/error na ho
#   2. Debug/trace mushkil (kaun se handler ne kya kiya)
#   3. Order sensitive: galat order = galat behaviour
#   4. Performance: lambi chain O(n) har request par
#   5. Cycle (a -> b -> a) ka khatra
#   6. Guarantee nahi ki request handle hogi
#   7. Handlers ke beech implicit coupling (ek ne request badli to agle par asar)
#
# --- Kab USE karein ---
#   [ok] Kai objects request handle kar sakte, par kaun, ye runtime pe tay hoga
#   [ok] Sender ko receiver se decouple karna hai (approval, escalation, validation)
#   [ok] Handlers ka set/order dynamic (config se)
#   [ok] Middleware/pipeline (auth, logging, rate limit, compression) har request par
#   [ok] Hierarchical propagation (logging, event bubbling, config overrides)
#
# --- Kab NAHI karein ---
#   [x] Handler pehle se pata hai aur ek hi hai -> seedha call
#   [x] Handler guaranteed chahiye aur routing simple -> dict dispatch / Strategy
#   [x] Sab observers ko khabar -> Observer
#   [x] Ek hi object ko wrap karke behaviour jodna (request rokna nahi) -> Decorator
#   [x] Chain bahut lambi aur performance critical -> dispatch table
#   [x] Order/dependency bahut complex -> explicit workflow engine / State machine


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Chain ke aakhir me koi default/fallback na rakhna (request chupchap gum)
#   2. Cycle (a -> b -> a): infinite recursion
#   3. Order galat (general pehle, specific baad me): specific handler kabhi nahi chalta
#   4. Handler me request ko modify karke agle par asar (hidden coupling)
#   5. CoR aur Decorator ko ek samajhna (request rokna vs behaviour jodna)
#   6. Handler me `next.handle()` call karna bhool jana (chain beech me tut jati, request gum)
#   7. Response phase bhoolna (middleware me sirf request phase socha)
#   8. Shared state wale handler ko kai threads me bina lock ke chalana
#   9. Bahut lambi chain par performance ka dhyan na dena
#  10. Exception swallow (handler me except: pass) jisse upar ko khabar nahi
#  11. except Exception sabse pehle likhna (specific except dead code)
#  12. Chain debug na kar paana (trace/log na rakhna)
#
# Interview Q&A:
#   Q1. Chain of Responsibility kya hai?
#       A: Request ko handlers ki chain me bhejna jab tak koi ek (ya kuch) use handle na kare; sender ko receiver
#          ka pata nahi hota, handler ko sirf next ka.
#
#   Q2. Kab use karte hain?
#       A: Jab kai objects request handle kar sakte aur kaun handle karega ye runtime pe tay ho: approval workflow,
#          support escalation, validation, middleware, logging/event propagation.
#
#   Q3. Middleware aur CoR me rishta?
#       A: Middleware CoR ka pipeline roop: har layer request par kaam karke next ko bulati aur response par bhi kaam
#          karti; short-circuit bhi kar sakti (auth). WSGI/Django/Express.
#
#   Q4. CoR aur Decorator me farak?
#       A: Decorator me har wrapper chalta (behaviour jodna) aur request andar tak jati. CoR me handler request
#          sambhal ke chain rok sakta. Code dikhne me ek jaisa (wrapper + next), intent alag.
#
#   Q5. CoR aur Observer me farak?
#       A: Observer: ek event sab observers ko. CoR: request chain me ghumti, aksar ek handler sambhalta.
#
#   Q6. CoR aur Strategy me farak?
#       A: Strategy: client algorithm chunta. CoR: handlers khud decide karte ki request unka hai ya nahi.
#
#   Q7. Koi handler handle na kare to?
#       A: Default/fallback handler, exception, ya explicit unhandled result. Chupchap gum nahi.
#
#   Q8. First-match aur pass-through-all variants?
#       A: First-match: pehla sambhalne wala rukta (approval, bubbling). Pass-through-all: sab handlers kaam karke
#          aage dete (validation errors jama karna, logging, middleware).
#
#   Q9. Real-world examples?
#       A: logging Logger hierarchy, WSGI/Django/Express middleware, DOM event bubbling, try/except, ChainMap,
#          Servlet filters, Spring Security filter chain, approval/escalation.
#
#   Q10. Python me CoR ke chhote roop?
#        A: Functions ki list + first non-None (next(r for h in handlers if (r := h(x)))), reduce se middleware
#           compose, ChainMap, try/except.
#
#   Q11. Chain ke nuksan?
#        A: Request gum ho sakti, debug mushkil, order sensitive, lambi chain slow, cycle.
#
#   Q12. CoR SOLID ka kaun sa principle follow karta hai?
#        A: OCP (naya handler bina baaki badle), SRP (har handler ek zimmedari), DIP (sender Handler abstraction par).


# ============================================================
# Quick Comparison
# ============================================================

# Chain of Responsibility -> request chain me ghumti, KAUN sambhale (ek ya sab)
# Decorator               -> wrap karke behaviour jodo (sab layers chalti)
# Observer                -> ek event, sab observers
# Command                 -> request ko object (queue/undo)
# Strategy                -> client algorithm chunta
# Middleware/Pipeline     -> CoR + decorator ka mel (request in, response out, short-circuit)
#
# CoR = "approval: lead -> manager -> director"


# ============================================================
# Quick Revision
# ============================================================

# Chain of Responsibility
#     -> request handlers ki chain se; sambhal sake to handle, warna next; sender ko receiver nahi pata
#
# Participants
#     -> Handler (next), ConcreteHandler, Client
#
# Variants
#     -> first-match (approval, bubbling) vs pass-through-all (validation, logging, middleware)
#
# Middleware
#     -> next ko call; request phase + response phase; short-circuit (auth); compose via reduce
#
# Python
#     -> handlers list + first non-None, reduce/compose, class set_next, ChainMap, try/except
#
# Dhyan
#     -> default handler, cycle, order, next.handle() bhoolna, debug trace, lambi chain
#
# Real-world
#     -> logging propagate, WSGI/Django middleware, DOM bubbling, validation, approval, ATM dispenser
#
# vs Decorator
#     -> request rokna/sambhalna vs sab layers behaviour jodti
#
# Principles
#     -> OCP, SRP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# CoR            -> "APPROVAL CHAIN: LEAD -> MANAGER -> DIRECTOR"
# Handler        -> "MERA HAI? HAAN: SAMBHALO, NAHI: AAGE DO"
# Middleware     -> "SANDWICH: REQUEST NEECHE, RESPONSE UPAR"
# Short-circuit  -> "AUTH ROK DE TO CORE TAK NAHI"
# Unhandled      -> "DEFAULT HANDLER RAKHO"
# vs Decorator   -> "CoR RAAK SAKTA, DECORATOR HAMESHA ANDAR JAATA"
# Order          -> "SPECIFIC PEHLE, GENERAL BAAD ME"
# Python         -> "LIST + next(r for h in handlers if (r := h(x)))"
