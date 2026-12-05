# Behavioral Pattern: Command

# Intent (maqsad):
#   ENCAPSULATE a request as an OBJECT, thereby letting you parameterize clients with different requests,
#   QUEUE or LOG requests, and support UNDOABLE operations.
#   Matlab: "Ye kaam karo" ko ek object bana do (kya karna hai + kis par + kin arguments se). Phir us object ko
#   kahin bhi rakh sakte ho: queue me, log me, baad me chalane ko, undo ke liye, kisi doosre ko pass karne ko.
#
# Real life: Restaurant ka order slip. Customer (client) slip likhta hai, waiter (invoker) kitchen (receiver) tak
# pahunchata hai. Slip ek OBJECT hai: usse rakh sakte ho, ginte ho, line me laga sakte ho, cancel kar sakte ho
# (undo). Waiter ko khana banana nahi aata; usse sirf slip pahunchani hai.
# Ya: TV remote ke buttons, ATM transaction log, "Ctrl+Z" undo, cron job/task queue.
#
# Command = request ko OBJECT banana (queue/log/undo). Strategy = algorithm swap (kaise). Memento = state snapshot
# (undo ka doosra tareeka). Observer = ek ke badlav par kai ko khabar.

'''
  1. Intent aur Problem (button seedha method bulata, undo/queue/log nahi)
  2. Structure (Command, ConcreteCommand, Receiver, Invoker, Client)
  3. Command, Invoker, Receiver, Client (classic)
     3.1 Light remote example
     3.2 Receiver ko command nahi pata, Invoker ko receiver nahi pata
  4. Undo / Redo (command history stack)
     4.1 Text editor: Insert / Delete commands
     4.2 History: undo stack + redo stack
     4.3 Redo stack kab clear hota hai
  5. Macro commands (composite of commands)
  6. Pythonic: callables, functools.partial, closures
     6.1 Callable ko command banana
     6.2 partial / closure se arguments bandhna
     6.3 (do, undo) pair aur dataclass command
  7. Command Queue / Task Queue (Celery jaisa)
     7.1 queue + worker thread (asli)
     7.2 Command ko data banana (serialize) aur retry
     7.3 Command log aur replay (event sourcing)
  8. Real-world examples
     8.1 CLI subcommands (argparse, asli)
     8.2 ThreadPoolExecutor.submit (asli)
     8.3 Transactions / rollback (sqlite3 asli) aur Saga (compensating commands)
     8.4 GUI actions (ek command, kai triggers)
     8.5 Aur jagah
  9. Command vs Strategy vs Memento vs Observer
  10. UML diagram
  11. Fayde-Nuksan, kab use karein / kab nahi
  12. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: button/menu seedha receiver ka method bulata hai ---
class LightBad:
    def __init__(self): self.is_on = False
    def on(self): self.is_on = True; return "light on"
    def off(self): self.is_on = False; return "light off"

class RemoteBad:
    def __init__(self, light): self.light = light              # remote light ke concrete methods se bandha
    def press_on(self): return self.light.on()
    def press_off(self): return self.light.off()
    # Fan, AC, TV ke liye? Har button ke liye nayi method. Undo? Queue? Log? Kuch nahi.

print(RemoteBad(LightBad()).press_on())              # Output: light on

# NUKSAN:
# 1. Invoker (Remote/Button) receiver ke concrete methods se tight coupling: naya device = Remote badlo
# 2. Request sirf ek turant call: use store/queue/log/delay nahi kar sakte
# 3. Undo/Redo ke liye rasta nahi (kya kiya tha ye pata hi nahi)
# 4. Ek hi action kai jagah se (button, menu, shortcut) = code duplicate
# 5. Kai actions ek saath (macro) ya baad me (scheduled) chalana mushkil
#
# Chahiye: har request ko ek OBJECT (execute() aur undo() wala) banao. Invoker sirf command.execute() jaane.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Command          : interface (execute(), aksar undo())
#   ConcreteCommand  : ek request ko Receiver aur uske arguments ke saath bandh deta hai (LightOnCommand)
#   Receiver         : jo asli kaam jaanta hai (Light, Document). Command use bulata hai.
#   Invoker          : command ko chalata hai (Remote, Button, Scheduler, Queue). Command ka kaam nahi jaanta.
#   Client           : ConcreteCommand banata hai, Receiver set karta hai, Invoker ko command deta hai
#
# Flow:  Client -> LightOnCommand(light) -> remote.set(cmd) -> remote.press() -> cmd.execute() -> light.on()
#
# Kuncha: Command = (Receiver + method + arguments) ka packet. Invoker ko pata nahi andar kya hai.


# ============================================================
# 3. Command, Invoker, Receiver, Client (classic)
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Light remote example
# ------------------------------------------------------------
class Light:                                         # Receiver
    def __init__(self, name): self.name, self.is_on = name, False
    def on(self):  self.is_on = True;  return f"{self.name} light ON"
    def off(self): self.is_on = False; return f"{self.name} light OFF"

class Fan:                                           # alag Receiver
    def __init__(self): self.speed = 0
    def set_speed(self, s): self.speed = s; return f"fan speed {s}"

class Command(ABC):                                  # Command interface
    @abstractmethod
    def execute(self) -> str: ...
    @abstractmethod
    def undo(self) -> str: ...

class LightOnCommand(Command):                       # ConcreteCommand
    def __init__(self, light: Light): self.light = light
    def execute(self): return self.light.on()
    def undo(self): return self.light.off()

class LightOffCommand(Command):
    def __init__(self, light: Light): self.light = light
    def execute(self): return self.light.off()
    def undo(self): return self.light.on()

class FanSpeedCommand(Command):
    def __init__(self, fan: Fan, speed):
        self.fan, self.speed, self.prev = fan, speed, None
    def execute(self):
        self.prev = self.fan.speed                   # undo ke liye purani speed yaad
        return self.fan.set_speed(self.speed)
    def undo(self):
        return self.fan.set_speed(self.prev)

class Remote:                                        # Invoker
    def __init__(self):
        self.slots, self.last = {}, None
    def set_command(self, slot, command: Command):
        self.slots[slot] = command
    def press(self, slot):
        self.last = self.slots[slot]
        return self.last.execute()                   # sirf execute(): andar kya hai nahi pata
    def undo(self):
        return self.last.undo() if self.last else "kuch undo karne ko nahi"

living = Light("living-room")
fan = Fan()
remote = Remote()
remote.set_command("A", LightOnCommand(living))      # Client: wiring
remote.set_command("B", LightOffCommand(living))
remote.set_command("C", FanSpeedCommand(fan, 3))

print(remote.press("A"))                             # Output: living-room light ON
print(remote.press("B"))                             # Output: living-room light OFF
print(remote.press("C"))                             # Output: fan speed 3
print(remote.undo())                                 # Output: fan speed 0
print(Remote().undo())                               # Output: kuch undo karne ko nahi

# ------------------------------------------------------------
# 3.2 Receiver ko command nahi pata, Invoker ko receiver nahi pata
# ------------------------------------------------------------
# Remote ne kabhi Light ya Fan ka naam nahi liya. Naya device (AC) = nayi Command class, Remote waisa hi.
class AC:
    def __init__(self): self.temp = 28
    def set_temp(self, t): self.temp = t; return f"AC set to {t}"

class ACTempCommand(Command):
    def __init__(self, ac, temp): self.ac, self.temp, self.prev = ac, temp, None
    def execute(self): self.prev = self.ac.temp; return self.ac.set_temp(self.temp)
    def undo(self): return self.ac.set_temp(self.prev)

ac = AC()
remote.set_command("D", ACTempCommand(ac, 22))
print(remote.press("D"), "|", remote.undo())         # Output: AC set to 22 | AC set to 28
# Remote class ek line nahi badli. Wahi button (slot) alag-alag command ke saath: parameterize.


# ============================================================
# 4. Undo / Redo (command history stack)
# ============================================================

# ------------------------------------------------------------
# 4.1 Text editor: Insert / Delete commands
# ------------------------------------------------------------
class TextDocument:                                  # Receiver
    def __init__(self): self.text = ""

class InsertCommand(Command):
    def __init__(self, doc, pos, text):
        self.doc, self.pos, self.text = doc, pos, text
    def execute(self):
        self.doc.text = self.doc.text[:self.pos] + self.text + self.doc.text[self.pos:]
        return self.doc.text
    def undo(self):
        self.doc.text = self.doc.text[:self.pos] + self.doc.text[self.pos + len(self.text):]
        return self.doc.text

class DeleteCommand(Command):
    def __init__(self, doc, pos, length):
        self.doc, self.pos, self.length, self.deleted = doc, pos, length, ""
    def execute(self):
        self.deleted = self.doc.text[self.pos:self.pos + self.length]     # undo ke liye yaad
        self.doc.text = self.doc.text[:self.pos] + self.doc.text[self.pos + self.length:]
        return self.doc.text
    def undo(self):
        self.doc.text = self.doc.text[:self.pos] + self.deleted + self.doc.text[self.pos:]
        return self.doc.text

# ------------------------------------------------------------
# 4.2 History: undo stack + redo stack
# ------------------------------------------------------------
class History:                                       # Invoker with undo/redo
    def __init__(self):
        self._undo, self._redo = [], []

    def run(self, command: Command):
        result = command.execute()
        self._undo.append(command)
        self._redo.clear()                           # naya kaam: redo ka rasta band (4.3)
        return result

    def undo(self):
        if not self._undo:
            return None
        cmd = self._undo.pop()
        self._redo.append(cmd)
        return cmd.undo()

    def redo(self):
        if not self._redo:
            return None
        cmd = self._redo.pop()
        self._undo.append(cmd)
        return cmd.execute()

    @property
    def sizes(self):
        return len(self._undo), len(self._redo)

doc = TextDocument()
hist = History()
print(hist.run(InsertCommand(doc, 0, "Hello")))              # Output: Hello
print(hist.run(InsertCommand(doc, 5, " World")))             # Output: Hello World
print(hist.run(DeleteCommand(doc, 5, 6)))                    # Output: Hello
print(hist.sizes)                                            # Output: (3, 0)

print(hist.undo())                                           # Output: Hello World      (delete undo)
print(hist.undo())                                           # Output: Hello            (insert " World" undo)
print(hist.redo())                                           # Output: Hello World      (insert dobara)
print(hist.sizes)                                            # Output: (2, 1)

# ------------------------------------------------------------
# 4.3 Redo stack kab clear hota hai
# ------------------------------------------------------------
# Undo karke naya kaam kiya to purana "future" (redo) bekaar: editors me yehi hota (Ctrl+Z ke baad type karo).
print(hist.run(InsertCommand(doc, 11, "!")))                 # Output: Hello World!
print(hist.sizes)                                            # Output: (3, 0)           (redo clear)
print(hist.redo())                                           # Output: None             (redo karne ko kuch nahi)

# Poora undo:
while hist.undo() is not None:
    pass
print(repr(doc.text), hist.sizes)                            # Output: '' (0, 3)
# Har command ne apna undo jaanta tha (kya kaata, kahan daala). Editor ko sirf stack sambhalna.
# (Doosra tareeka: har step par pura state ka snapshot = Memento, file 54. Bade document me command-diff sasta.)


# ============================================================
# 5. Macro commands (composite of commands)
# ============================================================

# Kai commands ko ek command banao (Composite, file 39): execute = sab execute, undo = ULTE order me undo.
class MacroCommand(Command):
    def __init__(self, *commands):
        self.commands = list(commands)
    def execute(self):
        return [c.execute() for c in self.commands]
    def undo(self):
        return [c.undo() for c in reversed(self.commands)]     # ulta order zaroori

hall, bedroom, fan2, ac2 = Light("hall"), Light("bedroom"), Fan(), AC()
good_night = MacroCommand(
    LightOffCommand(hall),
    LightOffCommand(bedroom),
    FanSpeedCommand(fan2, 1),
    ACTempCommand(ac2, 24),
)
print(good_night.execute())
# Output: ['hall light OFF', 'bedroom light OFF', 'fan speed 1', 'AC set to 24']
print(good_night.undo())
# Output: ['AC set to 28', 'fan speed 0', 'bedroom light ON', 'hall light ON']
# Macro bhi ek Command hai: remote ke slot me ya History me daal sakte ho, undo bhi ek hi baar me.

history2 = History()
history2.run(good_night)
print(hist.sizes, history2.sizes)                            # Output: (0, 3) (1, 0)
print(history2.undo())                                       # Output: ['AC set to 28', 'fan speed 0', 'bedroom light ON', 'hall light ON']

# Order kyun ulta? Maan lo commands: "a ko b se overwrite karo" phir "b ko c se". Undo me pehle doosra wapas
# karo, phir pehla. Seedha order me undo karoge to state galat milegi (jaise parat dar parat utaarna).


# ============================================================
# 6. Pythonic: callables, functools.partial, closures
# ============================================================

# Python me functions objects hain: execute() wali class aksar zaruri nahi. Callable hi command ho sakta hai.

# ------------------------------------------------------------
# 6.1 Callable ko command banana
# ------------------------------------------------------------
class Button:                                        # Invoker (command = koi bhi callable)
    def __init__(self, command): self.command = command
    def click(self): return self.command()

log = []
save_btn = Button(lambda: log.append("saved") or "saved")
print(save_btn.click(), log)                         # Output: saved ['saved']

# ------------------------------------------------------------
# 6.2 partial / closure se arguments bandhna
# ------------------------------------------------------------
from functools import partial

def send_email(to, subject, body="") :
    return f"mail to {to}: {subject} {body}".strip()

cmd1 = partial(send_email, "amit@x.com", "Welcome")                  # arguments pehle se bandh: ab command
cmd2 = partial(send_email, "riya@x.com", "Offer", body="50% off")
queue_of_commands = [cmd1, cmd2]                                     # command objects ki list
print([cmd() for cmd in queue_of_commands])
# Output: ['mail to amit@x.com: Welcome', 'mail to riya@x.com: Offer 50% off']

def make_insert(doc, pos, text):                     # closure: (do, undo) jodi
    def do():
        doc.text = doc.text[:pos] + text + doc.text[pos:]
    def undo():
        doc.text = doc.text[:pos] + doc.text[pos + len(text):]
    return do, undo

d2 = TextDocument()
undo_stack = []
for pos, txt in [(0, "abc"), (3, "def"), (0, ">>")]:
    do, undo = make_insert(d2, pos, txt)
    do()
    undo_stack.append(undo)
print(d2.text)                                       # Output: >>abcdef
undo_stack.pop()()                                   # last undo
undo_stack.pop()()
print(d2.text)                                       # Output: abc

# Dhyan (late binding): loop me lambda banate waqt variable capture galat ho sakta hai.
bad = [lambda: i for i in range(3)]
print([f() for f in bad])                            # Output: [2, 2, 2]     (sab ne aakhri i dekha!)
good = [partial(lambda i: i, i) for i in range(3)]   # partial / default arg se value bandho
print([f() for f in good])                           # Output: [0, 1, 2]
good2 = [lambda i=i: i for i in range(3)]            # default argument trick
print([f() for f in good2])                          # Output: [0, 1, 2]

# ------------------------------------------------------------
# 6.3 (do, undo) pair aur dataclass command
# ------------------------------------------------------------
from dataclasses import dataclass, field
from typing import Callable

@dataclass
class Cmd:                                           # chhota, generic command: naam + do + undo
    name: str
    do: Callable[[], object]
    undo: Callable[[], object] = lambda: None
    def __call__(self): return self.do()             # callable bhi (Invoker ke liye)

balance = {"amt": 100}

def deposit(n): 
    return Cmd(f"deposit {n}",
               do=lambda: balance.__setitem__("amt", balance["amt"] + n),
               undo=lambda: balance.__setitem__("amt", balance["amt"] - n))

def withdraw(n):
    return Cmd(f"withdraw {n}",
               do=lambda: balance.__setitem__("amt", balance["amt"] - n),
               undo=lambda: balance.__setitem__("amt", balance["amt"] + n))

executed = []
for c in (deposit(50), withdraw(30), deposit(10)):
    c()
    executed.append(c)
print(balance["amt"], [c.name for c in executed])    # Output: 130 ['deposit 50', 'withdraw 30', 'deposit 10']
for c in reversed(executed[1:]):                     # last do undo
    c.undo()
print(balance["amt"])                                # Output: 150      (deposit 50 baki)

# Kab class, kab function?
#   Function/partial/closure: chhoti, ek kaam, undo nahi ya (do, undo) pair kaafi
#   Class/dataclass: state yaad rakhna (prev value), kai methods (execute/undo/describe/serialize), type-check, naam


# ============================================================
# 7. Command Queue / Task Queue (Celery jaisa)
# ============================================================

# Command ek OBJECT hai, to usse queue me daal ke BAAD me (aur kisi aur thread/machine par) chala sakte ho.
# Invoker = worker. (Celery/RQ/Sidekiq/SQS = isi idea ka bada roop.)

import queue
import threading
import json

# ------------------------------------------------------------
# 7.1 queue + worker thread (asli)
# ------------------------------------------------------------
class Worker:                                        # Invoker (background)
    def __init__(self):
        self.q = queue.Queue()
        self.results = []
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()

    def submit(self, command):                       # command = koi bhi callable
        self.q.put(command)

    def _run(self):
        while True:
            command = self.q.get()
            if command is None:                      # sentinel: khatam
                break
            try:
                self.results.append(command())
            except Exception as e:                   # ek command fail ho to worker na mare
                self.results.append(f"ERR {type(e).__name__}")

    def stop(self):
        self.q.put(None)
        self._t.join()

w = Worker()
w.submit(partial(send_email, "a@x.com", "one"))
w.submit(lambda: 1 / 0)                              # fail hone wala command
w.submit(partial(send_email, "b@x.com", "two"))
w.stop()
print(w.results)                                     # Output: ['mail to a@x.com: one', 'ERR ZeroDivisionError', 'mail to b@x.com: two']
# Submit karne wale (client) ko kaam ke khatam hone ka intezaar nahi karna pada: producer aur executor alag
# (time se decouple). Queue FIFO hai: order bana raha.

# ------------------------------------------------------------
# 7.2 Command ko data banana (serialize) aur retry
# ------------------------------------------------------------
# Celery jaisa: command = {task naam, arguments}: JSON jaisa DATA. Ise network par bhej sakte, DB me rakh sakte,
# doosri machine par chala sakte. Worker registry se naam -> function dhoondhta hai (file 32).
TASKS = {}

def task(fn):
    TASKS[fn.__name__] = fn                          # registry
    return fn

@task
def add(a, b): return a + b

attempts = {"n": 0}

@task
def flaky(x):
    attempts["n"] += 1
    if attempts["n"] < 3:
        raise ConnectionError("temporary")
    return f"ok {x}"

def send_task(name, *args):                          # command ko data (JSON string) me badlo
    return json.dumps({"task": name, "args": list(args), "retries": 0})

def run_message(message, max_retries=3):             # worker: JSON -> function -> chalao (retry ke saath)
    data = json.loads(message)
    fn = TASKS[data["task"]]
    for attempt in range(1, max_retries + 1):
        try:
            return fn(*data["args"])
        except ConnectionError:
            if attempt == max_retries:
                return "FAILED"
    return "FAILED"

msg = send_task("add", 2, 3)
print(msg)                                           # Output: {"task": "add", "args": [2, 3], "retries": 0}
print(run_message(msg))                              # Output: 5
print(run_message(send_task("flaky", "job1")))       # Output: ok job1        (3rd attempt par)
print(attempts["n"])                                 # Output: 3
# Command DATA bani (string): ab queue, DB, log, network sab me ja sakti. Retry, delay, priority = Invoker ki policy.

# ------------------------------------------------------------
# 7.3 Command log aur replay (event sourcing)
# ------------------------------------------------------------
# Commands ka log rakh lo: crash ke baad log replay karke state wapas bana lo (database WAL, event sourcing,
# Redis AOF, Git history sab isi tarah).
class BankAccount:
    def __init__(self): self.balance = 0
    def apply(self, command):                        # command = (type, amount)
        kind, amount = command
        if kind == "deposit":
            self.balance += amount
        elif kind == "withdraw":
            if amount > self.balance:
                raise ValueError("insufficient funds")
            self.balance -= amount

command_log = []
acct = BankAccount()
for cmd in [("deposit", 100), ("withdraw", 30), ("deposit", 50)]:
    acct.apply(cmd)
    command_log.append(cmd)                          # sirf SUCCESS wale commands log me
try:
    acct.apply(("withdraw", 999))                    # fail: log me nahi
except ValueError:
    pass
print(acct.balance, command_log)                     # Output: 120 [('deposit', 100), ('withdraw', 30), ('deposit', 50)]

recovered = BankAccount()                            # naya (crash ke baad khali) account
for cmd in command_log:                              # log replay
    recovered.apply(cmd)
print(recovered.balance)                             # Output: 120      (same state wapas)
print(BankAccount().balance, "->", recovered.balance)    # Output: 0 -> 120
# Audit trail bhi mil gaya: "kisne kab kya kiya". Time-travel: log ke pehle k commands replay.
partial_state = BankAccount()
for cmd in command_log[:2]:
    partial_state.apply(cmd)
print(partial_state.balance)                         # Output: 70       (2 commands tak ki state)


# ============================================================
# 8. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 8.1 CLI subcommands (argparse, ASLI)
# ------------------------------------------------------------
# `tool add 2 3`, `tool mul 4 5`: har subcommand ek command (function) jo parser ke saath bandh. Invoker = main().
import argparse

def cmd_add(args): return args.a + args.b
def cmd_mul(args): return args.a * args.b

parser = argparse.ArgumentParser(prog="calc")
sub = parser.add_subparsers(dest="command", required=True)
p_add = sub.add_parser("add"); p_add.add_argument("a", type=int); p_add.add_argument("b", type=int)
p_add.set_defaults(func=cmd_add)                     # command ko subcommand se bandha
p_mul = sub.add_parser("mul"); p_mul.add_argument("a", type=int); p_mul.add_argument("b", type=int)
p_mul.set_defaults(func=cmd_mul)

for argv in (["add", "2", "3"], ["mul", "4", "5"]):
    ns = parser.parse_args(argv)
    print(ns.command, ns.func(ns))                   # Output: add 5  (phir) mul 20
# git commit / git push / docker run / pip install: sab command dispatch.

# ------------------------------------------------------------
# 8.2 ThreadPoolExecutor.submit (ASLI)
# ------------------------------------------------------------
# submit(fn, *args) = command (callable + arguments) executor (invoker) ko do; Future me result.
from concurrent.futures import ThreadPoolExecutor

def square(n): return n * n

with ThreadPoolExecutor(max_workers=3) as pool:
    futures = [pool.submit(square, n) for n in range(5)]         # 5 commands queue me
    print([f.result() for f in futures])             # Output: [0, 1, 4, 9, 16]
# Aur: threading.Thread(target=fn, args=...), asyncio.create_task(coro), loop.call_later(delay, fn),
# sched.scheduler.enter(delay, priority, fn): sab "command ko baad me chalao".
import sched
fake_now = [0.0]                                     # naqli clock: delay hone par aage badhta (asli sleep nahi)
s = sched.scheduler(timefunc=lambda: fake_now[0],
                    delayfunc=lambda t: fake_now.__setitem__(0, fake_now[0] + t))
fired = []
s.enter(5, 1, fired.append, ("second",))
s.enter(1, 1, fired.append, ("first",))
s.run()
print(fired)                                         # Output: ['first', 'second']       (delay ke hisaab se order)

# ------------------------------------------------------------
# 8.3 Transactions / rollback (sqlite3 ASLI) aur Saga (compensating commands)
# ------------------------------------------------------------
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE accounts (name TEXT, bal INTEGER)")
conn.executemany("INSERT INTO accounts VALUES (?, ?)", [("amit", 100), ("riya", 50)])
conn.commit()

def transfer(conn, src, dst, amt):
    with conn:                                       # transaction: exception par rollback, warna commit
        conn.execute("UPDATE accounts SET bal = bal - ? WHERE name = ?", (amt, src))
        if conn.execute("SELECT bal FROM accounts WHERE name = ?", (src,)).fetchone()[0] < 0:
            raise ValueError("insufficient funds")
        conn.execute("UPDATE accounts SET bal = bal + ? WHERE name = ?", (amt, dst))

transfer(conn, "amit", "riya", 30)
print(conn.execute("SELECT name, bal FROM accounts ORDER BY name").fetchall())     # Output: [('amit', 70), ('riya', 80)]
try:
    transfer(conn, "amit", "riya", 500)              # beech me fail -> rollback
except ValueError as e:
    print(e)                                         # Output: insufficient funds
print(conn.execute("SELECT name, bal FROM accounts ORDER BY name").fetchall())     # Output: [('amit', 70), ('riya', 80)]
# (rollback ne beech ka UPDATE wapas kar diya: transaction = commands ka batch jo "all or nothing".)

# Saga: alag services (DB transaction nahi chalega) me har command ka COMPENSATING command (undo).
# Fail hone par ab tak ke done commands ke undo ulte order me chalao.
class SagaStep:
    def __init__(self, name, action, compensate, fail=False):
        self.name, self.action, self.compensate, self.fail = name, action, compensate, fail

def run_saga(steps):
    done, journal = [], []
    for step in steps:
        try:
            if step.fail:
                raise RuntimeError(f"{step.name} failed")
            journal.append(step.action())
            done.append(step)
        except RuntimeError as e:
            journal.append(f"ERROR: {e}")
            for d in reversed(done):                 # compensate ulte order me
                journal.append(d.compensate())
            return "ROLLED BACK", journal
    return "COMMITTED", journal

trip = [
    SagaStep("flight", lambda: "flight booked",  lambda: "flight cancelled"),
    SagaStep("hotel",  lambda: "hotel booked",   lambda: "hotel cancelled"),
    SagaStep("payment", lambda: "payment done",  lambda: "payment refunded", fail=True),
]
print(run_saga(trip))
# Output: ('ROLLED BACK', ['flight booked', 'hotel booked', 'ERROR: payment failed', 'hotel cancelled', 'flight cancelled'])
print(run_saga(trip[:2]))                            # Output: ('COMMITTED', ['flight booked', 'hotel booked'])

# ------------------------------------------------------------
# 8.4 GUI actions (ek command, kai triggers)
# ------------------------------------------------------------
# Menu item, toolbar button, keyboard shortcut: teeno ek hi "Save" command ko trigger karte hain.
class Action:
    def __init__(self, name, callback, shortcut=None):
        self.name, self.callback, self.shortcut, self.enabled = name, callback, shortcut, True
    def trigger(self, source):
        if not self.enabled:
            return f"{self.name} disabled ({source})"
        return f"{self.callback()} via {source}"

saves = []
save = Action("Save", lambda: saves.append(1) or "saved", shortcut="Ctrl+S")
print(save.trigger("menu"))                          # Output: saved via menu
print(save.trigger("toolbar"))                       # Output: saved via toolbar
print(save.trigger("Ctrl+S"))                        # Output: saved via Ctrl+S
save.enabled = False                                 # ek jagah disable: teeno jagah disable
print(save.trigger("menu"))                          # Output: Save disabled (menu)
print(len(saves))                                    # Output: 3
# Qt QAction, Tkinter command=, VS Code commands (command palette), Excel ribbon: yehi.

# ------------------------------------------------------------
# 8.5 Aur jagah jahan Command dikhta hai
# ------------------------------------------------------------
#   - Python std lib: functools.partial, threading.Thread(target=), concurrent.futures.submit, asyncio.create_task,
#                     sched, argparse subcommands, unittest.TestCase (test = command), atexit, cmd.Cmd (do_xxx methods)
#   - Frameworks: Celery/RQ/Dramatiq tasks, Django management commands (`manage.py migrate`), Click commands,
#                 Django migrations (forward/backward = execute/undo), Alembic (upgrade/downgrade)
#   - Editors/IDE: undo/redo, macros recording, command palette
#   - Databases: transactions, WAL (write-ahead log), SQL statements as commands, event sourcing / CQRS
#   - DevOps: Ansible tasks, Terraform plan/apply, make targets, CI pipeline steps
#   - Games: input replay (record keystrokes as commands), turn-based moves with undo
#   - Hardware: remote controls, smart-home scenes
#   - Java: Runnable/Callable, Swing Action, Spring Batch jobs
#
# cmd.Cmd (ASLI): do_xxx methods = commands, interpreter = invoker
import cmd as cmd_module

class MiniShell(cmd_module.Cmd):
    def __init__(self):
        super().__init__(stdin=None)
        self.out = []
    def do_greet(self, arg): self.out.append(f"hello {arg}")
    def do_add(self, arg): self.out.append(str(sum(int(x) for x in arg.split())))

shell = MiniShell()
shell.onecmd("greet Amit")                           # string -> do_greet("Amit")
shell.onecmd("add 1 2 3")
print(shell.out)                                     # Output: ['hello Amit', '6']

# Alembic/Django migrations: har migration ke upgrade() (execute) aur downgrade() (undo): version control for DB.
class Migration:
    def __init__(self, version, up, down): self.version, self.up, self.down = version, up, down

schema = []
migrations = [
    Migration(1, lambda: schema.append("users"),   lambda: schema.remove("users")),
    Migration(2, lambda: schema.append("orders"),  lambda: schema.remove("orders")),
    Migration(3, lambda: schema.append("coupons"), lambda: schema.remove("coupons")),
]
for m in migrations: m.up()
print(schema)                                        # Output: ['users', 'orders', 'coupons']
migrations[2].down(); migrations[1].down()           # 2 version peeche
print(schema)                                        # Output: ['users']


# ============================================================
# 9. Command vs Strategy vs Memento vs Observer
# ============================================================

# | Point          | Command                               | Strategy                          | Memento                           | Observer                        |
# |----------------|---------------------------------------|-----------------------------------|-----------------------------------|---------------------------------|
# | Maqsad         | Request ko OBJECT (queue/log/undo)    | Algorithm swap ("kaise")          | State SNAPSHOT (undo/restore)     | Badlav par kai ko notify        |
# | Kya encapsulate| Receiver + method + args (kya karna)  | Ek algorithm (kaise karna)        | Object ki internal state          | Dependents ki list              |
# | Kab chalta     | Invoker jab chahe (turant/baad me)    | Context jab kaam kare             | Restore ke time                   | State badalte hi                |
# | Undo           | Haan (undo() / inverse)               | Nahi                              | Haan (purani state wapas)         | Nahi                            |
# | Example        | Undo/redo, job queue, macro           | sorted(key=), payment method      | Game save, editor snapshot        | Events, signals                 |
#
# Ek line: Command = "kya karna hai, packet me". Strategy = "kaise karna hai". Memento = "state ki tasveer".
#
# Command vs Strategy (confusion): dono me object/function pass hota. Strategy me object ek ALGORITHM hai (stateless
# aksar, Context ke andar replace). Command me object ek REQUEST hai (apne receiver aur arguments ke saath bandha,
# alag-alag waqt par chalane/queue/undo ke liye).
#
# Command vs Memento (undo ke do tareeke):
#   Command-undo: har command apna inverse jaanta (insert -> delete). Kam memory, par har command ka undo likhna.
#   Memento     : pure state ka snapshot (copy), restore aasan, par memory zyada (file 54).

# Strategy vs Command code me:
def strategy_sort(items, key):                       # Strategy: "kaise compare" (algorithm)
    return sorted(items, key=key)

cmd_sort = partial(sorted, [3, 1, 2])                # Command: "ye data sort karo" (receiver + args bandh, baad me chalao)
print(strategy_sort(["bb", "a"], key=len), cmd_sort())      # Output: ['a', 'bb'] [1, 2, 3]


# ============================================================
# 10. UML diagram
# ============================================================

#   +----------+          +----------------+       +---------------------+
#   |  Client  |--creates-|   Invoker      |------>|  <<interface>>      |
#   +----------+     |    +----------------+       |  Command            |
#                    |    | - command      |       +---------------------+
#                    |    | + invoke()     |       | + execute()         |
#                    |    |   command.execute()    | + undo()            |
#                    |    +----------------+       +---------------------+
#                    |                                      ^
#                    |                             +--------+--------+
#                    |                    +-------------------+  (ConcreteCommands)
#                    +------------------->| ConcreteCommand   |------------> +------------+
#                                         +-------------------+  receiver    |  Receiver  |
#                                         | - receiver        |              +------------+
#                                         | - args            |              | + action() |
#                                         | + execute(): receiver.action(args)+------------+
#                                         | + undo()          |
#                                         +-------------------+
#
# Mermaid:
mermaid_command = """
classDiagram
    class Command {
        <<interface>>
        +execute()
        +undo()
    }
    class ConcreteCommand {
        -receiver: Receiver
        -args
        +execute()
        +undo()
    }
    class Receiver {
        +action()
    }
    class Invoker {
        -command: Command
        +invoke()
    }
    class Client
    Command <|.. ConcreteCommand
    ConcreteCommand --> Receiver : calls
    Invoker o--> Command : holds
    Client ..> ConcreteCommand : creates
    Client ..> Invoker : configures
"""
print(mermaid_command.strip().splitlines()[0])       # Output: classDiagram

# Flow:  client -> ConcreteCommand(receiver, args) -> invoker.set(cmd)
#        invoker.invoke() -> cmd.execute() -> receiver.action(args)
#        invoker.undo()   -> cmd.undo()    -> receiver.inverseAction(args)


# ============================================================
# 11. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Decoupling: Invoker ko Receiver aur kaam ki details nahi pata (naya command, Invoker safe: OCP)
#   2. Undo/Redo, history, macro (kai commands ek), queue, schedule, log, replay
#   3. Request ek object: store, pass, serialize, retry, delay, priority
#   4. Ek command kai triggers se (button, menu, shortcut, API)
#   5. Transactions/Saga: commands ka batch, compensating commands
#   6. Testing: command ko alag se chala ke test kar sakte ho
#   7. Python me halka: callable/partial/closure
#
# --- Nuksan ---
#   1. Classes ka ginti badhti hai (har action ke liye ek command class, simple kaam me over-engineering)
#   2. Undo likhna mushkil (kai operations ulte nahi hote: email bheja, file delete (bina backup))
#   3. State bachana (undo ke liye prev value) memory le sakta; command history bahut badi (limit/trim)
#   4. Extra indirection: seedha call ki jagah object+execute
#   5. Command serialize karne ke liye stable naam/arguments (versioning, security: arbitrary code mat chalao)
#   6. Concurrent commands me ordering/idempotency ka dhyan (retry me duplicate side effects)
#
# --- Kab USE karein ---
#   [ok] Undo/Redo chahiye (editors, drawing, forms)
#   [ok] Request ko queue/schedule/log/replay karna hai (job queue, audit, event sourcing)
#   [ok] Invoker ko receiver aur action se decouple karna hai (UI buttons, remote)
#   [ok] Kai chhote commands ko macro/batch/transaction banana hai
#   [ok] Ek hi action kai triggers se (menu/toolbar/shortcut)
#
# --- Kab NAHI karein ---
#   [x] Seedha function call kaafi hai (koi undo/queue/log nahi chahiye)
#   [x] Algorithm swap hi karna hai -> Strategy
#   [x] State snapshot se undo aasan aur state chhoti -> Memento
#   [x] Ek ke badlav par kai ko khabar -> Observer
#   [x] Operation irreversible hai aur undo ka matlab nahi (real-world side effects): confirm dialog / Saga compensation
#   [x] Python me partial/lambda se kaam chal jaye (class overkill)


# ============================================================
# 12. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Command me business logic bhar dena (Command Receiver ko delegate kare, khud ka kaam kam)
#   2. undo() me galat state wapas karna (execute ke waqt purani state na yaad rakhna)
#   3. Macro me undo seedha order me (ulta order zaroori)
#   4. Naya command run hone par redo stack clear na karna (galat "future" redo ho jata)
#   5. Command history ko unbounded chhodna (memory); limit/trim karo
#   6. Irreversible action ka undo maan lena (email bheja, payment hua): compensating command ya confirmation
#   7. Command ko mutable shared state par bina soche chalana (re-execute par alag result)
#   8. Retry me idempotency na dekhna (do baar execute = double charge): idempotency key
#   9. Loop me lambda late-binding (sab commands ne aakhri value li)
#  10. Serialize kiye commands me arbitrary code/pickle (security risk): naam + JSON arguments, registry se hi chalao
#  11. Command aur Strategy ko ek samajhna (request vs algorithm)
#  12. Chhote kaam ke liye har button ki alag class (callable/partial kaafi)
#
# Interview Q&A:
#   Q1. Command pattern kya hai?
#       A: Request ko ek object me encapsulate karna (receiver + method + arguments), taaki use queue/log/undo kiya
#          ja sake aur Invoker ko pata na ho ki kaam kya hai.
#
#   Q2. Command ke participants?
#       A: Command (interface), ConcreteCommand, Receiver (asli kaam), Invoker (chalata), Client (jodta).
#
#   Q3. Undo/Redo kaise implement karte hain?
#       A: Har command execute() aur undo() rakhta. Invoker do stacks (undo, redo) rakhta: run -> undo stack me push,
#          redo clear; undo -> pop, undo(), redo me push; redo -> pop, execute(), undo me push.
#
#   Q4. Macro command kya hai?
#       A: Kai commands ko ek command banana (Composite): execute sab, undo ulte order me.
#
#   Q5. Command aur Strategy me farak?
#       A: Strategy "kaise" (algorithm swap, Context ke andar). Command "kya" (request ko object: queue/undo/log,
#          receiver aur arguments ke saath bandha).
#
#   Q6. Command aur Memento me farak? Undo ke tareeke?
#       A: Command-based undo me har command apna inverse jaanta (kam memory). Memento me pura state snapshot
#          (restore aasan, memory zyada). Kai baar dono saath.
#
#   Q7. Python me Command ka chhota roop?
#       A: Callable, lambda, functools.partial, closure ((do, undo) pair), dataclass(__call__).
#
#   Q8. Task queue (Celery) Command pattern kaise hai?
#       A: Task = command (naam + arguments data), broker queue, worker = invoker jo registry se function dhoondh
#          ke chalata. Retry/delay/priority invoker ki policy.
#
#   Q9. Event sourcing aur Command?
#       A: Commands/events ka append-only log rakhte aur replay karke state banate: audit + time travel.
#
#   Q10. Saga/compensating command kya hai?
#        A: Distributed steps me DB transaction nahi hota; har step ka compensating (undo) command; fail par
#           ab tak ke done steps ke compensations ulte order me.
#
#   Q11. Real-world examples?
#        A: Undo/redo, argparse/Click subcommands, Celery tasks, ThreadPoolExecutor.submit, Django migrations,
#           transactions/WAL, Qt QAction, smart-home scenes.
#
#   Q12. Command SOLID ka kaun sa principle follow karta hai?
#        A: OCP (naya command bina Invoker badle), SRP (request ko alag object: kaam aur uske trigger alag),
#           DIP (Invoker Command abstraction par).


# ============================================================
# Quick Comparison
# ============================================================

# Command   -> request ko OBJECT (queue / log / undo / macro)
# Strategy  -> algorithm SWAP (kaise)
# Memento   -> state SNAPSHOT (restore)
# Observer  -> badlav par kai ko NOTIFY
# Composite -> macro command ka structure
# Chain of Responsibility -> request handlers ki chain se (file 52)
#
# Command = "restaurant order slip"


# ============================================================
# Quick Revision
# ============================================================

# Command
#     -> request = object (receiver + method + args); execute() aur undo()
#
# Participants
#     -> Command, ConcreteCommand, Receiver, Invoker, Client
#
# Undo/Redo
#     -> undo stack + redo stack; naya command run => redo clear; macro undo ulte order me
#
# Python
#     -> callable / partial / closure ((do, undo)) / dataclass; queue + worker thread; JSON task (Celery jaisa)
#
# Dhyan
#     -> undo ke liye prev state yaad, irreversible actions, idempotent retry, late-binding lambda, history limit,
#        serialize me security
#
# Real-world
#     -> editor undo, argparse subcommands, Celery/ThreadPoolExecutor, migrations, transactions, Saga, QAction
#
# vs Strategy / Memento
#     -> request vs algorithm vs snapshot
#
# Principles
#     -> OCP, SRP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Command        -> "RESTAURANT ORDER SLIP (REQUEST = OBJECT)"
# Invoker        -> "WAITER: SLIP PAHUNCHATA, KHANA NAHI BANATA"
# Undo           -> "HAR COMMAND APNA ULTA JAANTA"
# Macro undo     -> "ULTE ORDER ME (PARAT UTAARO)"
# Redo           -> "NAYA KAAM = REDO CLEAR"
# Queue/Celery   -> "COMMAND = DATA, BAAD ME CHALAO"
# vs Strategy    -> "COMMAND = KYA, STRATEGY = KAISE"
# Python         -> "partial / closure / callable"
