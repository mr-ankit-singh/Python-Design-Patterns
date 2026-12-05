# Structural Pattern: Composite

# Intent (maqsad):
#   Compose objects into TREE structures to represent part-whole hierarchies. Composite lets clients
#   treat INDIVIDUAL objects and COMPOSITIONS of objects UNIFORMLY.
#   Matlab: Ek cheez (leaf) aur cheezon ka group (composite) dono ko ek hi interface se use karo.
#   Client ko pata hi nahi chalta ki wo ek file se baat kar raha hai ya poore folder se.
#
# Real life: Folder aur files. "Size batao" dono se pucho: file apna size batati hai, folder apne andar
# ki sab files + subfolders ka jod. Ya: army (soldier, platoon, battalion sab ko "attack" order),
# company org chart (employee aur department dono ka salary-total), menu (item aur submenu).
#
# Composite = TREE (part-whole), leaf aur group same interface. Decorator = ek object ko wrap (linear chain).
# Iterator/Visitor aksar Composite ke saath aate hain (tree me ghoomna / operation lagana).

'''
  1. Intent aur Problem (alag-alag handling, isinstance ka jungle)
  2. Structure (Component, Leaf, Composite, Client)
  3. Component, Leaf, Composite
     3.1 File system example
     3.2 Safe vs Transparent composite (add/remove kahan)
     3.3 Parent reference (upar chadhna)
  4. Recursive operations
     4.1 size(), tree print, find
     4.2 Iterator (__iter__ se poora tree)
     4.3 Depth limit / cycle se bachna
  5. Real-world examples
     5.1 UI widgets
     5.2 Menus
     5.3 Org chart
     5.4 AST nodes (ast module, asli)
     5.5 HTML DOM (xml.etree, asli)
     5.6 Aur jagah
  6. Composite + Visitor / Decorator
  7. UML diagram
  8. Fayde-Nuksan, kab use karein / kab nahi
  9. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: file aur folder ko alag alag handle karna ---
class FileBad:
    def __init__(self, name, size): self.name, self.size = name, size

class FolderBad:
    def __init__(self, name): self.name, self.children = name, []

def total_size_bad(node):
    if isinstance(node, FileBad):                  # client ko har type pe check karna padta
        return node.size
    elif isinstance(node, FolderBad):
        return sum(total_size_bad(c) for c in node.children)
    raise TypeError(node)                          # naya type (Shortcut, Zip) = har function me naya elif

root_bad = FolderBad("root")
root_bad.children += [FileBad("a.txt", 10), FileBad("b.txt", 20)]
sub = FolderBad("sub"); sub.children.append(FileBad("c.txt", 5)); root_bad.children.append(sub)
print(total_size_bad(root_bad))                    # Output: 35

# NUKSAN:
# 1. Client (har function) ko isinstance se pata hona chahiye ki leaf hai ya group (type-checking ka jungle)
# 2. Naya node type (Shortcut, ZipFile) = SAARE functions (size, print, find, delete) me naya elif
# 3. Tree ke upar ka code (size, search, render) har jagah recursion alag likhna
# 4. Open/Closed toota; leaf aur group me common behaviour ka koi contract nahi
#
# Chahiye: leaf aur group ka ek hi interface (size()), group apne bachchon ko recursive bulaye.
#          Client sirf node.size() likhe, type ki parwah kiye bina.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Component  : common interface (size(), render()) leaf aur composite dono ke liye
#   Leaf       : tree ka patta: kaam khud karta hai, bachche nahi hote (File)
#   Composite  : bachche (Component) rakhta hai; operation bachchon ko DELEGATE karke combine karta hai (Folder)
#   Client     : Component interface se kaam karta hai (leaf ya composite ki parwah nahi)
#
# Flow:  folder.size() -> for child in children: child.size()  -> (child folder ho to wo apne bachchon ko...)
#        Recursion tab tak jab tak leaf na aa jaye.
#
# Kuncha: Composite IS-A Component aur HAS-MANY Component (isliye composite ke andar composite ho sakta hai).


# ============================================================
# 3. Component, Leaf, Composite
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 File system example
# ------------------------------------------------------------

class FSNode(ABC):                                  # Component
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def size(self) -> int: ...

    @abstractmethod
    def render(self, indent=0) -> str: ...

class File(FSNode):                                 # Leaf
    def __init__(self, name, size):
        super().__init__(name)
        self._size = size

    def size(self): return self._size

    def render(self, indent=0):
        return f"{' ' * indent}{self.name} ({self._size}B)"

class Folder(FSNode):                               # Composite
    def __init__(self, name):
        super().__init__(name)
        self._children = []

    def add(self, node: FSNode):
        self._children.append(node)
        return self                                 # chaining ke liye

    def remove(self, node: FSNode):
        self._children.remove(node)

    def size(self):
        return sum(c.size() for c in self._children)       # bachchon ko delegate, jod do

    def render(self, indent=0):
        lines = [f"{' ' * indent}{self.name}/ ({self.size()}B)"]
        lines += [c.render(indent + 2) for c in self._children]
        return "\n".join(lines)

root = Folder("root")
docs = Folder("docs")
docs.add(File("cv.pdf", 120)).add(File("notes.txt", 30))
root.add(File("readme.md", 10)).add(docs).add(Folder("empty"))

print(root.size())                                  # Output: 160
print(docs.size())                                  # Output: 150
print(File("x", 7).size())                          # Output: 7
print(root.render())
# Output:
# root/ (160B)
#   readme.md (10B)
#   docs/ (150B)
#     cv.pdf (120B)
#     notes.txt (30B)
#   empty/ (0B)

# Dekho: client ne root.size() likha. Pata hi nahi root folder hai, uske andar folder, uske andar file.
# Folder aur File dono FSNode. Ek function jo FSNode leta hai dono par chalta hai:
def show_size(node: FSNode):
    return f"{node.name}: {node.size()}B"

print(show_size(root), "|", show_size(File("solo.txt", 3)))     # Output: root: 160B | solo.txt: 3B
# Naya node type (Shortcut) = ek nayi class jo FSNode implement kare. size()/render() wale functions me kuch nahi badla.

# ------------------------------------------------------------
# 3.2 Safe vs Transparent composite (add/remove kahan)
# ------------------------------------------------------------
# Sawaal: add()/remove() Component me rakhein ya sirf Composite me?
#
#   TRANSPARENT: Component me hi add/remove (leaf par bhi). Client ko leaf/composite me farak nahi pata
#                (uniformity zyada), par leaf par add() ka matlab nahi (error ya no-op).
#   SAFE       : add/remove sirf Composite me (leaf par hai hi nahi). Type-safe, par client ko
#                composite ki type pata honi chahiye (isinstance) jab add karna ho.
#
# Upar hamne SAFE style use kiya (Folder me add). Transparent version:

class TNode(ABC):
    def add(self, node): raise NotImplementedError(f"{type(self).__name__} me bachche nahi hote")
    def remove(self, node): raise NotImplementedError(f"{type(self).__name__} me bachche nahi hote")
    @abstractmethod
    def total(self) -> int: ...

class TLeaf(TNode):
    def __init__(self, v): self.v = v
    def total(self): return self.v

class TGroup(TNode):
    def __init__(self): self.items = []
    def add(self, node): self.items.append(node)
    def remove(self, node): self.items.remove(node)
    def total(self): return sum(i.total() for i in self.items)

g = TGroup()
g.add(TLeaf(5)); g.add(TLeaf(7))
print(g.total())                                    # Output: 12
try:
    TLeaf(1).add(TLeaf(2))
except NotImplementedError as e:
    print(e)                                        # Output: TLeaf me bachche nahi hote

# Python me aam taur par SAFE style (add sirf composite me) ya "duck typing + EAFP":
# Python me type-safety runtime pe hoti hai, to choice team ki: uniformity (transparent) vs safety (safe).

# ------------------------------------------------------------
# 3.3 Parent reference (upar chadhna)
# ------------------------------------------------------------
# Kai baar node ko apna parent chahiye (full path, delete-self, "..", breadcrumbs).
# Dhyan: parent <-> child cycle memory ke liye (Python GC sambhal leta hai, par weakref bhi chalta hai).

class PNode:
    def __init__(self, name):
        self.name = name
        self.parent = None
        self.children = []

    def add(self, child):
        child.parent = self                         # child ko parent bata do
        self.children.append(child)
        return child

    def path(self):
        return (self.parent.path() + "/" if self.parent else "") + self.name

    def detach(self):
        if self.parent:
            self.parent.children.remove(self)
            self.parent = None

r = PNode("home")
u = r.add(PNode("amit"))
d = u.add(PNode("docs"))
f = d.add(PNode("cv.pdf"))
print(f.path())                                     # Output: home/amit/docs/cv.pdf
f.detach()
print(d.children, f.parent)                         # Output: [] None


# ============================================================
# 4. Recursive operations
# ============================================================

# ------------------------------------------------------------
# 4.1 size(), tree print, find
# ------------------------------------------------------------
# Composite ki taqat: har operation recursion se poore tree par ek jaisa chalta hai.
# Naya operation (find, count, delete) bhi Component me add karo, leaf apna, composite bachchon ko delegate.

class Node(ABC):
    def __init__(self, name): self.name = name
    @abstractmethod
    def count(self) -> int: ...
    @abstractmethod
    def find(self, name) -> list: ...
    @abstractmethod
    def depth(self) -> int: ...

class Leaf(Node):
    def __init__(self, name, size=0):
        super().__init__(name); self.size = size
    def count(self): return 1
    def find(self, name): return [self.name] if self.name == name else []
    def depth(self): return 1

class Group(Node):
    def __init__(self, name, *children):
        super().__init__(name); self.children = list(children)
    def count(self): return 1 + sum(c.count() for c in self.children)       # khud + sab bachche
    def find(self, name):
        found = [self.name] if self.name == name else []
        for c in self.children:
            found += c.find(name)
        return found
    def depth(self): return 1 + max((c.depth() for c in self.children), default=0)

tree = Group("root",
             Leaf("a"), Leaf("b"),
             Group("mid", Leaf("a"), Group("deep", Leaf("c"))))

print(tree.count())                                 # Output: 7       (root, a, b, mid, a, deep, c)
print(tree.find("a"))                               # Output: ['a', 'a']
print(tree.depth())                                 # Output: 4       (root -> mid -> deep -> c)

# ------------------------------------------------------------
# 4.2 Iterator (__iter__ se poora tree)
# ------------------------------------------------------------
# Tree ke upar for-loop chalane ke liye generator (recursion + yield from). Pre-order: pehle node, phir bachche.

class INode:
    def __init__(self, name, *children):
        self.name, self.children = name, list(children)

    def __iter__(self):
        yield self                                   # pehle khud
        for child in self.children:
            yield from child                         # phir har bachche ka poora subtree

    def walk(self, level=0):                         # (node, depth) bhi
        yield self, level
        for child in self.children:
            yield from child.walk(level + 1)

t = INode("A", INode("B", INode("D"), INode("E")), INode("C"))
print([n.name for n in t])                           # Output: ['A', 'B', 'D', 'E', 'C']
print([(n.name, lvl) for n, lvl in t.walk()])        # Output: [('A', 0), ('B', 1), ('D', 2), ('E', 2), ('C', 1)]
print(sum(1 for _ in t), any(n.name == "E" for n in t))      # Output: 5 True

# Breadth-first (level by level): queue (deque)
from collections import deque

def bfs(root):
    q = deque([root])
    while q:
        node = q.popleft()
        yield node.name
        q.extend(node.children)

print(list(bfs(t)))                                  # Output: ['A', 'B', 'C', 'D', 'E']

# ------------------------------------------------------------
# 4.3 Depth limit / cycle se bachna
# ------------------------------------------------------------
# Galti se node ko apne hi descendant me add kar diya = cycle = infinite recursion (RecursionError).
class SafeGroup:
    def __init__(self, name):
        self.name, self.children = name, []

    def _contains(self, other):                      # kya other mere subtree me hai?
        return self is other or any(c._contains(other) for c in self.children)

    def add(self, child):
        if child._contains(self):                    # child ke andar main hoon? to cycle banegi
            raise ValueError(f"cycle: {child.name} ke andar {self.name} pehle se hai")
        self.children.append(child)

    def count(self):
        return 1 + sum(c.count() for c in self.children)

a, b = SafeGroup("a"), SafeGroup("b")
a.add(b)
try:
    b.add(a)                                         # a -> b -> a (cycle)
except ValueError as e:
    print(e)                                         # Output: cycle: a ke andar b pehle se hai
print(a.count())                                     # Output: 2

# Bina check ke cycle:
class BadGroup:
    def __init__(self): self.children = []
    def count(self): return 1 + sum(c.count() for c in self.children)

x, y = BadGroup(), BadGroup()
x.children.append(y); y.children.append(x)
try:
    x.count()
except RecursionError:
    print("RecursionError: tree me cycle thi")       # Output: RecursionError: tree me cycle thi

# Bahut gehra tree (10000 levels) par recursion limit (default ~1000) lag sakti hai:
# tab iterative (stack/deque) traversal use karo (upar bfs jaisa).
import sys
print(sys.getrecursionlimit() >= 1000)               # Output: True


# ============================================================
# 5. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 5.1 UI widgets
# ------------------------------------------------------------
# Widget (Component): draw(). Button/Label (Leaf). Panel/Window (Composite: widgets ka container).
# Window.draw() = andar ke sab widgets draw. Tkinter/Qt/HTML sab aise.
class Widget(ABC):
    @abstractmethod
    def draw(self, indent=0) -> list: ...

class Button(Widget):
    def __init__(self, label): self.label = label
    def draw(self, indent=0): return [f"{' ' * indent}[Button: {self.label}]"]

class Label(Widget):
    def __init__(self, text): self.text = text
    def draw(self, indent=0): return [f"{' ' * indent}Label: {self.text}"]

class Panel(Widget):
    def __init__(self, title, *children):
        self.title, self.children = title, list(children)
    def draw(self, indent=0):
        lines = [f"{' ' * indent}<Panel {self.title}>"]
        for c in self.children:
            lines += c.draw(indent + 2)
        lines.append(f"{' ' * indent}</Panel>")
        return lines

ui = Panel("Login",
           Label("Username"),
           Panel("Actions", Button("OK"), Button("Cancel")))
print("\n".join(ui.draw()))
# Output:
# <Panel Login>
#   Label: Username
#   <Panel Actions>
#     [Button: OK]
#     [Button: Cancel]
#   </Panel>
# </Panel>

# ------------------------------------------------------------
# 5.2 Menus
# ------------------------------------------------------------
class MenuItem:                                      # Leaf (price wala item)
    def __init__(self, name, price): self.name, self.price = name, price
    def total(self): return self.price
    def lines(self, indent=0): return [f"{' ' * indent}{self.name} - Rs{self.price}"]

class Menu:                                          # Composite (submenu)
    def __init__(self, name, *items): self.name, self.items = name, list(items)
    def total(self): return sum(i.total() for i in self.items)
    def lines(self, indent=0):
        out = [f"{' ' * indent}{self.name}:"]
        for i in self.items:
            out += i.lines(indent + 2)
        return out

combo = Menu("Combo",
             MenuItem("Burger", 120),
             Menu("Drinks", MenuItem("Coke", 40), MenuItem("Water", 20)))
print("\n".join(combo.lines()))
# Output:
# Combo:
#   Burger - Rs120
#   Drinks:
#     Coke - Rs40
#     Water - Rs20
print(combo.total())                                 # Output: 180

# ------------------------------------------------------------
# 5.3 Org chart
# ------------------------------------------------------------
class Employee:                                      # Leaf
    def __init__(self, name, salary): self.name, self.salary = name, salary
    def total_salary(self): return self.salary
    def headcount(self): return 1

class Manager:                                       # Composite (khud bhi employee, reports bhi)
    def __init__(self, name, salary, *reports):
        self.name, self.salary, self.reports = name, salary, list(reports)
    def total_salary(self): return self.salary + sum(r.total_salary() for r in self.reports)
    def headcount(self): return 1 + sum(r.headcount() for r in self.reports)

ceo = Manager("Asha", 300,
              Manager("Ravi", 150, Employee("Neha", 80), Employee("Karan", 70)),
              Employee("Meera", 120))
print(ceo.total_salary(), ceo.headcount())           # Output: 720 5
print(ceo.reports[0].total_salary())                 # Output: 300      (Ravi ka subtree: 150 + 80 + 70)

# ------------------------------------------------------------
# 5.4 AST nodes (ast module, ASLI)
# ------------------------------------------------------------
# Python ka code parse hoke Abstract Syntax Tree banta hai: har node ek Composite (expression ke andar expression).
import ast

expr = ast.parse("(1 + 2) * 3 - x", mode="eval")
print(ast.dump(expr.body, indent=None)[:60])
# Output: BinOp(left=BinOp(left=BinOp(left=Constant(value=1), op=Add()
print([type(n).__name__ for n in ast.walk(expr)][:5])
# Output: ['Expression', 'BinOp', 'BinOp', 'Sub', 'Name']

# Recursive evaluation (Composite ka classic use): leaf = number, composite = operator + do bachche
class Num:
    def __init__(self, v): self.v = v
    def eval(self): return self.v

class BinOp:
    def __init__(self, op, left, right): self.op, self.left, self.right = op, left, right
    def eval(self):
        l, r = self.left.eval(), self.right.eval()          # bachchon ko delegate
        return {"+": l + r, "-": l - r, "*": l * r}[self.op]

formula = BinOp("-", BinOp("*", BinOp("+", Num(1), Num(2)), Num(3)), Num(4))     # (1+2)*3 - 4
print(formula.eval())                                # Output: 5

# Asli ast.parse se evaluate (sirf numeric + - * allow):
def eval_ast(node):
    if isinstance(node, ast.Constant): return node.value
    if isinstance(node, ast.BinOp):
        l, r = eval_ast(node.left), eval_ast(node.right)
        ops = {ast.Add: lambda: l + r, ast.Sub: lambda: l - r, ast.Mult: lambda: l * r}
        return ops[type(node.op)]()
    raise ValueError("support nahi")

print(eval_ast(ast.parse("(1 + 2) * 3 - 4", mode="eval").body))      # Output: 5
print(sum(1 for _ in ast.walk(ast.parse("a + b * c"))))              # Output: 12  (Module, Expr, 2 BinOp, 3 Name, Add, Mult, 3 Load: operators/context bhi nodes hain)

# ------------------------------------------------------------
# 5.5 HTML DOM (xml.etree, ASLI)
# ------------------------------------------------------------
# DOM = Composite: Element ke andar Elements. Har Element khud bhi tree ka root ho sakta hai.
import xml.etree.ElementTree as ET

html = ET.fromstring("<ul><li>One</li><li>Two<b>bold</b></li><li>Three</li></ul>")
print(html.tag, len(html))                           # Output: ul 3        (ul ke 3 bachche)
print([li.text for li in html])                      # Output: ['One', 'Two', 'Three']
print([e.tag for e in html.iter()])                  # Output: ['ul', 'li', 'li', 'b', 'li']    (poore tree par iterator)
print(html.find(".//b").text)                        # Output: bold        (kahin bhi gehre me)

# Naya element jodna: leaf ya subtree dono same tarah
new = ET.SubElement(html, "li")
new.text = "Four"
print(ET.tostring(html, encoding="unicode"))
# Output: <ul><li>One</li><li>Two<b>bold</b></li><li>Three</li><li>Four</li></ul>

# ------------------------------------------------------------
# 5.6 Aur jagah jahan Composite dikhta hai
# ------------------------------------------------------------
#   - File systems: folder/file; pathlib.Path.rglob; os.walk
#   - GUI: Tkinter/Qt/Swing widgets (Frame ke andar widgets), HTML DOM, React component tree
#   - Documents: Word (document -> section -> paragraph -> run), PDF structure, Markdown AST
#   - Compilers: AST (ast module), expression trees, parse trees
#   - Organizations: org chart, departments, categories/subcategories (e-commerce menu)
#   - Graphics: drawing groups (shape group, SVG <g>), scene graphs (3D engines, game objects)
#   - Python std lib: ast, xml.etree, argparse subparsers, unittest.TestSuite (suite ke andar suites),
#                     logging.Logger hierarchy, json (nested dict/list), typing.Union
#   - Games/UI: Unity GameObject (Transform parent-child), CSS box tree
#   - Testing: unittest.TestSuite me TestCase (leaf) aur TestSuite (composite) dono run()

# unittest.TestSuite (ASLI Composite): suite me test cases aur suites, ek hi run() se sab
import unittest

class T1(unittest.TestCase):
    def test_a(self): self.assertTrue(True)
    def test_b(self): self.assertEqual(1 + 1, 2)

class T2(unittest.TestCase):
    def test_c(self): self.assertIn(1, [1, 2])

inner = unittest.TestSuite([T1("test_a"), T1("test_b")])
outer = unittest.TestSuite([inner, T2("test_c")])             # suite ke andar suite
print(outer.countTestCases())                                 # Output: 3
res = unittest.TestResult()
outer.run(res)
print(res.testsRun, res.wasSuccessful())                      # Output: 3 True


# ============================================================
# 6. Composite + Visitor / Decorator
# ============================================================

# Composite akela "structure" deta hai. Naye operations (size, print, export, search) har bar Component me
# jodna OCP todta hai. Visitor: operations ko tree se bahar nikal do.

class VNode(ABC):
    @abstractmethod
    def accept(self, visitor): ...

class VFile(VNode):
    def __init__(self, name, size): self.name, self.size = name, size
    def accept(self, visitor): return visitor.visit_file(self)

class VFolder(VNode):
    def __init__(self, name, *children): self.name, self.children = name, list(children)
    def accept(self, visitor): return visitor.visit_folder(self)

class SizeVisitor:
    def visit_file(self, f): return f.size
    def visit_folder(self, d): return sum(c.accept(self) for c in d.children)

class NamesVisitor:
    def visit_file(self, f): return [f.name]
    def visit_folder(self, d): return [d.name + "/"] + [n for c in d.children for n in c.accept(self)]

vt = VFolder("root", VFile("a", 10), VFolder("sub", VFile("b", 5)))
print(vt.accept(SizeVisitor()))                      # Output: 15
print(vt.accept(NamesVisitor()))                     # Output: ['root/', 'a', 'sub/', 'b']
# Naya operation (ExtensionCount, Delete) = nayi Visitor class, tree ki classes nahi badli.
# Python me functools.singledispatch se bhi visitor ban jata hai.

# Composite + Decorator: ek hi interface hone ke karan decorator composite ko bhi wrap kar sakta hai
class CachedSize(VNode):                             # (component ko wrap karke size cache)
    def __init__(self, node): self.node, self._cache = node, None
    def accept(self, visitor):
        if isinstance(visitor, SizeVisitor):
            if self._cache is None:
                self._cache = self.node.accept(visitor)
            return self._cache
        return self.node.accept(visitor)

cs = CachedSize(vt)
print(cs.accept(SizeVisitor()), cs.accept(SizeVisitor()))     # Output: 15 15


# ============================================================
# 7. UML diagram
# ============================================================

#         +----------+          +-------------------+
#         |  Client  |--------->|  <<interface>>    |
#         +----------+          |  Component        |
#                               +-------------------+
#                               | + operation()     |
#                               +-------------------+
#                                    ^         ^
#                       +------------+         +------------------+
#                       |                                         |
#                +-------------+                       +--------------------+
#                |    Leaf     |                       |    Composite       |<>---+ children
#                +-------------+                       +--------------------+     | (0..*)
#                | + operation()|                      | - children: list   |-----+
#                +-------------+                       | + add(c) remove(c) |
#                                                      | + operation():     |
#                                                      |   for c in children:|
#                                                      |       c.operation() |
#                                                      +--------------------+
#
# Mermaid:
mermaid_composite = """
classDiagram
    class Component {
        <<interface>>
        +operation()
    }
    class Leaf {
        +operation()
    }
    class Composite {
        -children: Component[]
        +add(c)
        +remove(c)
        +operation()
    }
    class Client
    Component <|.. Leaf
    Component <|.. Composite
    Composite o--> "0..*" Component : children
    Client ..> Component : uses
"""
print(mermaid_composite.strip().splitlines()[0])     # Output: classDiagram

# Flow:  client -> composite.operation() -> for child in children: child.operation()
#        (child composite ho to recursion; leaf ho to base case)


# ============================================================
# 8. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Uniformity: leaf aur group same interface, client me isinstance ka jungle nahi
#   2. Recursion se arbitrary depth ke tree par ek jaisa code
#   3. Open/Closed: naya node type = nayi class, client safe
#   4. Tree banana aasan: composite ke andar composite
#   5. Client simple: sirf Component se baat
#   6. Operations (size, find, count) recursively khud ban jate hain
#
# --- Nuksan ---
#   1. Design "too general" ho sakta hai: leaf par add()/remove() ka matlab nahi (transparent style)
#   2. Type safety kam: sab Component hain, kisi group me sirf specific types allow karna mushkil
#   3. Cycles ka khatra (a -> b -> a) = infinite recursion
#   4. Gehre tree par recursion limit / performance (size() har baar poora tree traverse)
#   5. Parent references = memory/cycle/consistency ka bojh
#   6. Har naye operation Component me jodna = interface bhari (isi liye Visitor)
#   7. Debug: stack trace gehra aur recursion me kaunsa node tha dhundhna mushkil
#
# --- Kab USE karein ---
#   [ok] Data naturally tree/hierarchy hai (part-whole): files, UI, org, menu, AST, DOM
#   [ok] Client ko leaf aur group same tarah treat karna hai
#   [ok] Arbitrary depth ka nesting
#   [ok] Operations poore tree par recursively lagne hain (total, search, render)
#
# --- Kab NAHI karein ---
#   [x] Structure flat hai (list kaafi) ya depth fixed 2 level
#   [x] Leaf aur composite ke behaviour bahut alag hain (common interface zabardasti)
#   [x] Tree bahut bada aur har operation par poora traverse mehenga (cache/index socho)
#   [x] Ek hi object ko wrap karke behaviour jodna -> Decorator
#   [x] Sirf alag-alag objects ko ek saath treat (tree nahi) -> simple loop / Iterator


# ============================================================
# 9. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Leaf par add()/remove() chalane ki koshish (transparent design ka jaal)
#   2. Cycle (node ko apne descendant me add karna): infinite recursion
#   3. Parent reference update bhoolna (child.parent set na karna, detach par nikaalna bhoolna)
#   4. Composite me bachchon ka type check na karna (galat cheez add ho gayi)
#   5. Component me bahut saare operations (interface phool jata hai): Visitor use karo
#   6. isinstance(node, Folder) client me wapas aa jana (pattern ka point khatam)
#   7. Bahut gehre tree par recursion (RecursionError): iterative traversal
#   8. Mutable list ko bahar expose karna (client direct children modify kare)
#   9. size() har baar poora tree traverse (cache karo, par invalidate bhi)
#   10. Composite aur Decorator ko ek samajhna (tree vs ek-ek wrapper chain)
#   11. Iteration ke dauran tree modify karna (RuntimeError ya skip)
#   12. Leaf ke methods ko composite me bina soche forward karna (semantics: "kya group ka size = sum" sahi hai?)
#
# Interview Q&A:
#   Q1. Composite pattern kya hai?
#       A: Objects ko tree (part-whole) me jodna taaki client individual aur group ko ek hi interface se
#          uniform treat kare.
#
#   Q2. Participants?
#       A: Component (interface), Leaf (bachche nahi), Composite (bachche rakhta, delegate karta), Client.
#
#   Q3. Transparent vs Safe composite?
#       A: Transparent: add/remove Component me (uniform, par leaf par meaningless). Safe: add/remove sirf
#          Composite me (type-safe, par client ko type pata honi chahiye).
#
#   Q4. Composite aur Decorator me farak?
#       A: Dono recursive composition. Composite: ek parent ke KAI bachche (tree), operation combine karta.
#          Decorator: EK wrapped object (chain), behaviour jodta.
#
#   Q5. Composite aur Visitor ka rishta?
#       A: Composite tree structure deta hai; Visitor us tree par naye operations bina classes badle
#          lagane deta hai (double dispatch).
#
#   Q6. Composite aur Iterator?
#       A: Tree par for-loop chalane ke liye __iter__/generator (DFS/BFS).
#
#   Q7. Real-world examples?
#       A: File system, GUI widgets, HTML DOM, AST (ast module), org chart, unittest.TestSuite,
#          Markdown/Word documents, scene graphs.
#
#   Q8. Composite me cycle kaise roke?
#       A: add() me check karo ki child ke subtree me parent pehle se to nahi; ya visited set ke saath traverse.
#
#   Q9. Composite me parent reference kab?
#       A: Jab node ko upar chadhna ho (full path, delete-self). Dhyan: consistency aur cycle; weakref bhi.
#
#   Q10. Composite ki complexity?
#        A: Operation O(n) (n = tree ke nodes), recursion depth = tree ki height.
#
#   Q11. Composite SOLID ka kaun sa principle follow karta hai?
#        A: OCP (naya node type), LSP (leaf aur composite Component ki jagah), DIP (client Component par).
#
#   Q12. Python me composite ke tools?
#        A: ABC/Protocol, generators (yield from) se traversal, functools.singledispatch (visitor),
#           ast, xml.etree, unittest.TestSuite.


# ============================================================
# Quick Comparison
# ============================================================

# Composite -> TREE: leaf aur group same interface (part-whole)
# Decorator -> ek object ko wrap, behaviour jodo (chain)
# Iterator  -> collection/tree ke elements par ghoomna
# Visitor   -> tree par naye operations bina classes badle
# Flyweight -> bahut leaves ko share karna (aksar Composite ke saath)
#
# Composite = "folder aur file dono se size() poocho"


# ============================================================
# Quick Revision
# ============================================================

# Composite
#     -> part-whole tree; leaf aur composite same Component interface
#
# Participants
#     -> Component, Leaf, Composite, Client
#
# Core idea
#     -> composite operation ko bachchon ko delegate karke combine karta hai (recursion)
#
# Variants
#     -> Transparent (add/remove Component me) vs Safe (sirf Composite me)
#
# Dhyan
#     -> cycle, parent reference, recursion depth, interface bloat (Visitor)
#
# Python
#     -> ABC + recursion; generators (yield from) traversal; ast, xml.etree, unittest.TestSuite
#
# Real-world
#     -> files/folders, UI widgets, menus, org chart, AST, HTML DOM
#
# Principles
#     -> OCP, LSP, DIP


# ============================================================
# Easy Memory Trick
# ============================================================

# Composite       -> "FOLDER AUR FILE, DONO SE size() POOCHO"
# Leaf            -> "PATTA: BACHCHE NAHI"
# Composite       -> "DAAL: BACHCHE, DELEGATE KARO"
# Transparent/Safe-> "UNIFORMITY vs TYPE-SAFETY"
# Cycle           -> "A -> B -> A = RecursionError"
# Visitor         -> "NAYA OPERATION, TREE NAHI BADLO"
# vs Decorator    -> "COMPOSITE = KAI BACHCHE, DECORATOR = EK WRAPPED"
