# Behavioral Pattern: Visitor

# Intent (maqsad):
#   Represent an OPERATION to be performed on the ELEMENTS of an object structure. Visitor lets you define a NEW operation
#   WITHOUT CHANGING the classes of the elements on which it operates.
#   Matlab: Classes ka ek set (shapes, AST nodes, document parts) fix hai. Un par naye-naye operations (area, export,
#   print, optimize) lagte rehte hain. Har operation ko element classes me ghusane ki jagah ek alag "Visitor" class
#   me rakho. Element sirf "accept(visitor)" bolta hai, visitor apna kaam us element par karta hai.
#
# Real life: Tax inspector / health inspector. Restaurants, factories, shops (alag-alag type ki jagah) hain. Inspector
# (visitor) har jagah jata hai aur har type ke hisaab se alag checks karta hai. Naya inspector (fire safety) aaye to
# jagahon ko nahi badalna. Ya: taxi driver (visitor) alag-alag shehron ko "visit" karke apna kaam karta.
#
# Visitor = naya OPERATION jodna aasan, naya ELEMENT TYPE jodna mushkil. Normal OOP (polymorphism) = ulta: naya type aasan,
# naya operation mushkil. Isse "Expression Problem" kehte hain.

'''
  1. Intent aur Problem (operations element classes me thoos dena / isinstance chain)
  2. Structure (Visitor, ConcreteVisitor, Element, ObjectStructure)
  3. Double dispatch
     3.1 Shapes + visitors (area, perimeter, JSON, scale)
     3.2 Double dispatch kya hai (do baar dispatch)
     3.3 Naya operation (aasan) vs naya element type (mushkil)
  4. Object structure (tree) par visitor
     4.1 Expression tree: eval, print, depth, optimize
     4.2 File system (Composite + Visitor), stateful visitor
     4.3 Traversal kaun kare (element ya visitor)
  5. Pythonic: singledispatch, ast.NodeVisitor
     5.1 Reflective visitor (getattr "visit_<Type>")
     5.2 functools.singledispatch / singledispatchmethod
     5.3 match-case (structural pattern matching)
     5.4 ast.NodeVisitor / NodeTransformer (asli)
  6. Real-world examples
     6.1 AST processing (function collector, rename, constant folding)
     6.2 Document exporters (HTML / Markdown / Text)
     6.3 Tax calculator
     6.4 Aur jagah
  7. Visitor vs Iterator vs Strategy vs Interpreter vs Polymorphism
  8. Pitfalls
  9. UML diagram
  10. Fayde-Nuksan, kab use karein / kab nahi
  11. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem 1: har naya operation = har element class me naya method ---
class CircleBad:
    def __init__(self, r): self.r = r
    def area(self): return round(3.14159 * self.r ** 2, 2)
    def perimeter(self): return round(2 * 3.14159 * self.r, 2)
    def to_json(self): return {"type": "circle", "r": self.r}
    # def to_svg(self): ...   def draw(self): ...   def scale(self): ...    <- har naya operation yahin ghusega

class RectBad:
    def __init__(self, w, h): self.w, self.h = w, h
    def area(self): return self.w * self.h
    def perimeter(self): return 2 * (self.w + self.h)
    def to_json(self): return {"type": "rectangle", "w": self.w, "h": self.h}
    # yahan bhi wahi sab

# --- Problem 2: ya client me isinstance ka jungle ---
def area_bad(shape):
    if isinstance(shape, CircleBad):
        return round(3.14159 * shape.r ** 2, 2)
    elif isinstance(shape, RectBad):
        return shape.w * shape.h
    raise TypeError(shape)                           # naya shape = har function me naya elif

print(area_bad(CircleBad(2)), area_bad(RectBad(3, 4)))      # Output: 12.57 12

# NUKSAN:
# 1. Shape classes bhaari: unke asli kaam (geometry) ke saath export/draw/serialize/tax sab ghus gaya (SRP toota)
# 2. Naya operation = SAARI element classes badlo (OCP toota)
# 3. Related operation (area ka logic) saari classes me bikhra hua, ek jagah nahi
# 4. Third-party/frozen classes me method nahi jod sakte
# 5. isinstance chain: har function me type-checking, naya type = har chain badlo
#
# Chahiye: operation ek alag class (Visitor) me, saare element types ke liye ek jagah. Element me sirf accept().


# ============================================================
# 2. Structure (participants)
# ============================================================

#   Visitor            : har ConcreteElement type ke liye ek visit method (visit_circle, visit_rectangle)
#   ConcreteVisitor    : ek operation ka implementation, saare element types ke liye (AreaVisitor)
#   Element            : accept(visitor) method (visitor ko apna type batata)
#   ConcreteElement    : accept me `visitor.visit_<apna_type>(self)` bulata (yehi double dispatch hai)
#   ObjectStructure    : elements ka collection/tree jis par visitor ghumaya jaata (list, tree)
#
# Flow:  element.accept(visitor) -> visitor.visit_circle(element) -> operation us element par
#
# Kuncha: element ka type visitor ko element khud batata (accept ke andar); visitor ka type caller ne chuna.
#         Isliye (element type, visitor type) dono se sahi method chalta: DOUBLE DISPATCH.


# ============================================================
# 3. Double dispatch
# ============================================================

from abc import ABC, abstractmethod

# ------------------------------------------------------------
# 3.1 Shapes + visitors (area, perimeter, JSON, scale)
# ------------------------------------------------------------
class Shape(ABC):                                    # Element
    @abstractmethod
    def accept(self, visitor): ...

class Circle(Shape):                                 # ConcreteElements
    def __init__(self, r): self.r = r
    def accept(self, visitor): return visitor.visit_circle(self)       # <- dispatch #1 (apne type se)
    def __repr__(self): return f"Circle({self.r})"

class Rectangle(Shape):
    def __init__(self, w, h): self.w, self.h = w, h
    def accept(self, visitor): return visitor.visit_rectangle(self)
    def __repr__(self): return f"Rectangle({self.w}, {self.h})"

class ShapeVisitor(ABC):                             # Visitor
    @abstractmethod
    def visit_circle(self, c): ...
    @abstractmethod
    def visit_rectangle(self, r): ...

class AreaVisitor(ShapeVisitor):                     # ConcreteVisitors (har ek ek OPERATION)
    def visit_circle(self, c): return round(3.14159 * c.r ** 2, 2)
    def visit_rectangle(self, r): return r.w * r.h

class PerimeterVisitor(ShapeVisitor):
    def visit_circle(self, c): return round(2 * 3.14159 * c.r, 2)
    def visit_rectangle(self, r): return 2 * (r.w + r.h)

class JsonVisitor(ShapeVisitor):
    def visit_circle(self, c): return {"type": "circle", "r": c.r}
    def visit_rectangle(self, r): return {"type": "rectangle", "w": r.w, "h": r.h}

class ScaleVisitor(ShapeVisitor):                    # naya object banata (transform)
    def __init__(self, k): self.k = k
    def visit_circle(self, c): return Circle(c.r * self.k)
    def visit_rectangle(self, r): return Rectangle(r.w * self.k, r.h * self.k)

shapes = [Circle(2), Rectangle(3, 4)]                # ObjectStructure
print([s.accept(AreaVisitor()) for s in shapes])             # Output: [12.57, 12]
print([s.accept(PerimeterVisitor()) for s in shapes])        # Output: [12.57, 14]
print([s.accept(JsonVisitor()) for s in shapes])             # Output: [{'type': 'circle', 'r': 2}, {'type': 'rectangle', 'w': 3, 'h': 4}]
print([s.accept(ScaleVisitor(2)) for s in shapes])           # Output: [Circle(4), Rectangle(6, 8)]
# Circle/Rectangle me area/perimeter/json ka koi code nahi. Naya operation (SvgVisitor) = ek nayi class, shapes safe.

class SvgVisitor(ShapeVisitor):
    def visit_circle(self, c): return f'<circle r="{c.r}"/>'
    def visit_rectangle(self, r): return f'<rect width="{r.w}" height="{r.h}"/>'

print("".join(s.accept(SvgVisitor()) for s in shapes))
# Output: <circle r="2"/><rect width="3" height="4"/>

# ------------------------------------------------------------
# 3.2 Double dispatch kya hai (do baar dispatch)
# ------------------------------------------------------------
# Dispatch = "runtime pe type dekh ke sahi method chunna". Normal OOP me SINGLE dispatch: sirf object (receiver) ka type
# decide karta kaunsa method chalega (obj.method()). Hume chahiye ki METHOD DONO ke type se chune:
#   (kis element par) x (kaun sa visitor). Python me method overloading nahi (Java/C++ me visit(Circle) / visit(Rect)
#   overload se bhi dikhta par static type par chalta), isliye do baar dispatch:
#     1. shape.accept(visitor)          -> shape ka type decide karta accept ka version (Circle.accept / Rectangle.accept)
#     2. visitor.visit_circle(shape)    -> visitor ka type decide karta visit_circle ka version (Area / Perimeter)
trace = []

class TracingVisitor(ShapeVisitor):
    def visit_circle(self, c): trace.append(f"{type(self).__name__}.visit_circle"); return None
    def visit_rectangle(self, r): trace.append(f"{type(self).__name__}.visit_rectangle"); return None

for s in shapes:
    s.accept(TracingVisitor())
print(trace)                                         # Output: ['TracingVisitor.visit_circle', 'TracingVisitor.visit_rectangle']
# Do alag cheezein (element type, visitor type) milke ek hi (type1, type2) jodi ka code chalaya.
# Visitor ke bina, isinstance chain (single dispatch + type check): har jagah wohi chain.

# ------------------------------------------------------------
# 3.3 Naya operation (aasan) vs naya element type (mushkil)
# ------------------------------------------------------------
# Naya OPERATION: nayi Visitor class (upar SvgVisitor): shapes me ek line nahi badli.
# Naya ELEMENT: Triangle aaya: Visitor interface me visit_triangle chahiye aur SAARE visitors badlo.
class Triangle(Shape):
    def __init__(self, b, h): self.b, self.h = b, h
    def accept(self, visitor): return visitor.visit_triangle(self)
    def __repr__(self): return f"Triangle({self.b}, {self.h})"

try:
    Triangle(3, 4).accept(AreaVisitor())             # purane visitor ko visit_triangle nahi pata
except AttributeError as e:
    print(e)                                         # Output: 'AreaVisitor' object has no attribute 'visit_triangle'

class AreaVisitor2(AreaVisitor):                     # har visitor me visit_triangle jodna padega
    def visit_triangle(self, t): return t.b * t.h / 2

print(Triangle(3, 4).accept(AreaVisitor2()))         # Output: 6.0
# Yehi Visitor ka sabse bada nuksan: element types STABLE hone chahiye (jaise AST ke node types, tax slabs ke item types),
# aur operations badalte rehne wale. Ulta (types badhte, operations fixed) ho to normal polymorphism behtar.
#
# Expression Problem:
#                     naya OPERATION jodna     naya TYPE jodna
#   OOP polymorphism   mushkil (sab classes)   aasan (nayi class)
#   Visitor            aasan (nayi Visitor)    mushkil (sab Visitors)
# Dono ek saath aasan karne ke liye: singledispatch / protocols / multimethods (5.2).


# ============================================================
# 4. Object structure (tree) par visitor
# ============================================================

# ------------------------------------------------------------
# 4.1 Expression tree: eval, print, depth, optimize
# ------------------------------------------------------------
# Compilers/interpreters ka bunyadi udaharan: expression tree (AST) par kai operations: evaluate, pretty-print,
# type-check, optimize, compile. Har operation ek Visitor; tree ke node classes (Num, Add, Mul, Neg) fixed.
class Expr(ABC):
    @abstractmethod
    def accept(self, v): ...

class Num(Expr):
    def __init__(self, value): self.value = value
    def accept(self, v): return v.visit_num(self)

class Add(Expr):
    def __init__(self, left, right): self.left, self.right = left, right
    def accept(self, v): return v.visit_add(self)

class Mul(Expr):
    def __init__(self, left, right): self.left, self.right = left, right
    def accept(self, v): return v.visit_mul(self)

class Neg(Expr):
    def __init__(self, operand): self.operand = operand
    def accept(self, v): return v.visit_neg(self)

class EvalVisitor:                                   # recursion: visitor bachchon par accept(self) bulata
    def visit_num(self, n): return n.value
    def visit_add(self, n): return n.left.accept(self) + n.right.accept(self)
    def visit_mul(self, n): return n.left.accept(self) * n.right.accept(self)
    def visit_neg(self, n): return -n.operand.accept(self)

class PrintVisitor:
    def visit_num(self, n): return str(n.value)
    def visit_add(self, n): return f"({n.left.accept(self)} + {n.right.accept(self)})"
    def visit_mul(self, n): return f"({n.left.accept(self)} * {n.right.accept(self)})"
    def visit_neg(self, n): return f"-{n.operand.accept(self)}"

class DepthVisitor:
    def visit_num(self, n): return 1
    def visit_add(self, n): return 1 + max(n.left.accept(self), n.right.accept(self))
    def visit_mul(self, n): return 1 + max(n.left.accept(self), n.right.accept(self))
    def visit_neg(self, n): return 1 + n.operand.accept(self)

class FoldVisitor:                                   # optimizer: constants ko pehle hi jod do (naya tree return)
    def visit_num(self, n): return n
    def visit_neg(self, n):
        o = n.operand.accept(self)
        return Num(-o.value) if isinstance(o, Num) else Neg(o)
    def visit_add(self, n):
        l, r = n.left.accept(self), n.right.accept(self)
        return Num(l.value + r.value) if isinstance(l, Num) and isinstance(r, Num) else Add(l, r)
    def visit_mul(self, n):
        l, r = n.left.accept(self), n.right.accept(self)
        return Num(l.value * r.value) if isinstance(l, Num) and isinstance(r, Num) else Mul(l, r)

class Var(Expr):                                     # naya element: sirf kuch visitors ko pata (neeche dekho)
    def __init__(self, name): self.name = name
    def accept(self, v): return v.visit_var(self)

# (2 + 3) * -4
tree = Mul(Add(Num(2), Num(3)), Neg(Num(4)))
print(tree.accept(PrintVisitor()), "=", tree.accept(EvalVisitor()))      # Output: ((2 + 3) * -4) = -20
print(tree.accept(DepthVisitor()))                   # Output: 4          (Mul -> Neg -> Num = 3? ; Mul -> Add -> Num = 3 ... )
# Gino: Mul(1) + max(Add: 1 + max(Num=1, Num=1) = 2, Neg: 1 + Num(1) = 2) = 3. Neeche check:
print(tree.accept(DepthVisitor()) == 3)              # Output: True

# Optimizer: (2 + 3) * x ko (5) * x me badalna (Var chahiye: FoldVisitor ko visit_var do)
class FoldVisitorV(FoldVisitor):
    def visit_var(self, v): return v

expr = Mul(Add(Num(2), Num(3)), Var("x"))
folded = expr.accept(FoldVisitorV())
print(expr.accept(PrintVisitor.__new__(type("PV", (PrintVisitor,), {"visit_var": lambda self, v: v.name}))))     # Output: ((2 + 3) * x)
print(folded.accept(PrintVisitor.__new__(type("PV", (PrintVisitor,), {"visit_var": lambda self, v: v.name}))))   # Output: (5 * x)
# Ek tree, 4 alag operations (eval, print, depth, fold): koi node class nahi badli. Naya (TypeCheckVisitor) = ek class.

# ------------------------------------------------------------
# 4.2 File system (Composite + Visitor), stateful visitor
# ------------------------------------------------------------
class FsNode(ABC):
    @abstractmethod
    def accept(self, v): ...

class File(FsNode):
    def __init__(self, name, size): self.name, self.size = name, size
    def accept(self, v): return v.visit_file(self)

class Folder(FsNode):
    def __init__(self, name, *children): self.name, self.children = name, list(children)
    def accept(self, v): return v.visit_folder(self)          # traversal ka faisla visitor ka (4.3)

class SizeVisitor:
    def visit_file(self, f): return f.size
    def visit_folder(self, d): return sum(c.accept(self) for c in d.children)

class PathCollector:                                 # STATEFUL visitor: path jama karta
    def __init__(self): self.paths, self._stack = [], []
    def visit_file(self, f): self.paths.append("/".join(self._stack + [f.name]))
    def visit_folder(self, d):
        self._stack.append(d.name)
        for c in d.children:
            c.accept(self)
        self._stack.pop()

class ExtensionCount:
    def __init__(self): self.counts = {}
    def visit_file(self, f):
        ext = f.name.rsplit(".", 1)[-1] if "." in f.name else "(none)"
        self.counts[ext] = self.counts.get(ext, 0) + 1
    def visit_folder(self, d):
        for c in d.children:
            c.accept(self)

fs = Folder("root",
            File("a.py", 100), File("b.py", 50), File("README", 10),
            Folder("docs", File("guide.md", 30), File("notes.txt", 20)))

print(fs.accept(SizeVisitor()))                      # Output: 210
pc = PathCollector(); fs.accept(pc)
print(pc.paths)                                      # Output: ['root/a.py', 'root/b.py', 'root/README', 'root/docs/guide.md', 'root/docs/notes.txt']
ec = ExtensionCount(); fs.accept(ec)
print(ec.counts)                                     # Output: {'py': 2, '(none)': 1, 'md': 1, 'txt': 1}

# Stateful visitor ko dobara chalane se pehle naya banao (state purani bachi rehti):
fs.accept(ec)
print(ec.counts["py"])                               # Output: 4        (pehle 2 tha: reuse se double gin liya!)

# ------------------------------------------------------------
# 4.3 Traversal kaun kare (element ya visitor)
# ------------------------------------------------------------
#   (a) VISITOR traverse kare (upar): har visit_folder bachchon par accept(self) bulata.
#       + traversal alag-alag (pre/post-order, skip) har visitor khud decide kare. - recursion code duplicate.
#   (b) ELEMENT/ObjectStructure traverse kare: Folder.accept hi bachchon par accept bulaye, visitor sirf kaam kare.
#       + visitors chhote. - sabke liye ek hi traversal order.
#   (c) Alag ITERATOR (file 49): `for node in walk(tree): node.accept(visitor)` (traversal + operation alag).
class Folder2(Folder):
    def accept(self, v):
        result = v.visit_folder(self)                # pehle khud
        for c in self.children:                      # phir bachche element traverse karta
            c.accept(v)
        return result

class CountVisitor:                                  # ab visitor sirf gine (traversal nahi karta)
    def __init__(self): self.files = self.folders = 0
    def visit_file(self, f): self.files += 1
    def visit_folder(self, d): self.folders += 1

fs2 = Folder2("root", File("a", 1), Folder2("sub", File("b", 2)))
cv = CountVisitor(); fs2.accept(cv)
print(cv.files, cv.folders)                          # Output: 2 2


# ============================================================
# 5. Pythonic: singledispatch, ast.NodeVisitor
# ============================================================

# Java me accept() boilerplate double dispatch ke liye zaroori (overloading static hai). Python me type par
# runtime dispatch ke aasan tareeke hain, aksar accept() likhne ki zarurat nahi.

# ------------------------------------------------------------
# 5.1 Reflective visitor (getattr "visit_<Type>")
# ------------------------------------------------------------
# Element me accept nahi; visitor khud `visit_<ClassName>` method dhoondhta (ast.NodeVisitor yehi karta).
class NodeVisitor:
    def visit(self, node):
        method = getattr(self, f"visit_{type(node).__name__}", self.generic_visit)
        return method(node)
    def generic_visit(self, node):                   # jis type ka method nahi: default
        raise NotImplementedError(f"visit_{type(node).__name__} nahi hai")

from dataclasses import dataclass

@dataclass
class N:                                             # plain data nodes (accept ke bina)
    value: int
@dataclass
class Plus:
    left: object
    right: object
@dataclass
class Times:
    left: object
    right: object

class Evaluator(NodeVisitor):
    def visit_N(self, n): return n.value
    def visit_Plus(self, n): return self.visit(n.left) + self.visit(n.right)
    def visit_Times(self, n): return self.visit(n.left) * self.visit(n.right)

class Printer(NodeVisitor):
    def visit_N(self, n): return str(n.value)
    def visit_Plus(self, n): return f"({self.visit(n.left)} + {self.visit(n.right)})"
    def visit_Times(self, n): return f"({self.visit(n.left)} * {self.visit(n.right)})"

e = Times(Plus(N(2), N(3)), N(4))
print(Printer().visit(e), "=", Evaluator().visit(e))         # Output: ((2 + 3) * 4) = 20
try:
    Evaluator().visit("string node")
except NotImplementedError as ex:
    print(ex)                                        # Output: visit_str nahi hai
# Node classes (N, Plus, Times) saaf data classes: accept() nahi, Visitor ka koi izhaar nahi. Naya Visitor ek class.

# ------------------------------------------------------------
# 5.2 functools.singledispatch / singledispatchmethod
# ------------------------------------------------------------
# Function har type ke liye alag register hota: "operation = ek function, uske types ke versions". Naya type bhi
# kisi bhi jagah se register ho sakta (Expression Problem ka dono taraf aasan hal).
from functools import singledispatch, singledispatchmethod

@singledispatch
def to_text(node):                                   # default (fallback)
    raise TypeError(f"{type(node).__name__} support nahi")

@to_text.register
def _(node: N): return str(node.value)

@to_text.register
def _(node: Plus): return f"({to_text(node.left)} + {to_text(node.right)})"

@to_text.register
def _(node: Times): return f"({to_text(node.left)} * {to_text(node.right)})"

print(to_text(e))                                    # Output: ((2 + 3) * 4)

# Naya TYPE (Power) bina purane code ko chhue, kisi doosre module se bhi register
@dataclass
class Power:
    base: object
    exp: int

@to_text.register
def _(node: Power): return f"({to_text(node.base)} ** {node.exp})"

print(to_text(Power(Plus(N(1), N(2)), 3)))           # Output: ((1 + 2) ** 3)
# Naya OPERATION (evaluate) = ek naya singledispatch function. Dono taraf aasan (Visitor me type add mushkil tha).

@singledispatch
def evaluate(node): raise TypeError(type(node).__name__)
@evaluate.register
def _(node: N): return node.value
@evaluate.register
def _(node: Plus): return evaluate(node.left) + evaluate(node.right)
@evaluate.register
def _(node: Times): return evaluate(node.left) * evaluate(node.right)
@evaluate.register
def _(node: Power): return evaluate(node.base) ** node.exp

print(evaluate(Power(Plus(N(1), N(2)), 3)))          # Output: 27

# singledispatchmethod: class ke andar (visitor class me state ke saath)
class Stats:
    def __init__(self): self.counts = {}

    @singledispatchmethod
    def visit(self, node): raise TypeError(type(node).__name__)

    @visit.register
    def _(self, node: N): self._bump("N")
    @visit.register
    def _(self, node: Plus): self._bump("Plus"); self.visit(node.left); self.visit(node.right)
    @visit.register
    def _(self, node: Times): self._bump("Times"); self.visit(node.left); self.visit(node.right)

    def _bump(self, k): self.counts[k] = self.counts.get(k, 0) + 1

st = Stats(); st.visit(e)
print(st.counts)                                     # Output: {'Times': 1, 'Plus': 1, 'N': 3}
# Limit: singledispatch sirf PEHLE argument ke type par dispatch (single). Double dispatch (do argument types) chahiye
# to multipledispatch library ya Visitor ke accept-trick.

# ------------------------------------------------------------
# 5.3 match-case (structural pattern matching)
# ------------------------------------------------------------
# Python 3.10+: nodes par match-case: ek function me saare types (visitor jaisa, par ek jagah).
def evaluate_match(node):
    match node:
        case N(value=v):
            return v
        case Plus(left=l, right=r):
            return evaluate_match(l) + evaluate_match(r)
        case Times(left=l, right=r):
            return evaluate_match(l) * evaluate_match(r)
        case Power(base=b, exp=x):
            return evaluate_match(b) ** x
        case _:
            raise TypeError(type(node).__name__)

print(evaluate_match(Power(Plus(N(1), N(2)), 2)))    # Output: 9
# Chhote, ek-do operations: match saaf. Kai operations: har ek ka alag function/class (Visitor/singledispatch).
# match me type add karna = us function me case badlao (OCP nahi); singledispatch me bahar se register.

# ------------------------------------------------------------
# 5.4 ast.NodeVisitor / NodeTransformer (ASLI)
# ------------------------------------------------------------
import ast
# Python ka apna ast module Visitor ka best udaharan: ast.NodeVisitor (sirf padhna), ast.NodeTransformer (tree badalna).
# visit_<NodeClass>; generic_visit() bachchon par recursion.
tree_ast = ast.parse("x = 1 + 2")
class Names(ast.NodeVisitor):
    def __init__(self): self.names = []
    def visit_Name(self, node):
        self.names.append(node.id)
        self.generic_visit(node)                     # bachchon me bhi jao

nv = Names(); nv.visit(tree_ast)
print(nv.names)                                      # Output: ['x']


# ============================================================
# 6. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 6.1 AST processing (function collector, rename, constant folding) - ASLI
# ------------------------------------------------------------
source = '''
def total(price, qty):
    discount = 10 * 5
    return price * qty - discount

def greet(name):
    print("hello", name)
    return len(name)
'''
tree_src = ast.parse(source)

class FunctionInfo(ast.NodeVisitor):                 # NodeVisitor: info nikalna (tree nahi badalta)
    def __init__(self): self.functions, self.calls = [], []
    def visit_FunctionDef(self, node):
        self.functions.append((node.name, [a.arg for a in node.args.args]))
        self.generic_visit(node)
    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            self.calls.append(node.func.id)
        self.generic_visit(node)

info = FunctionInfo(); info.visit(tree_src)
print(info.functions)                                # Output: [('total', ['price', 'qty']), ('greet', ['name'])]
print(info.calls)                                    # Output: ['print', 'len']

class Rename(ast.NodeTransformer):                   # NodeTransformer: tree badalna (naya node return)
    def __init__(self, old, new): self.old, self.new = old, new
    def visit_Name(self, node):
        return ast.copy_location(ast.Name(id=self.new, ctx=node.ctx), node) if node.id == self.old else node
    def visit_arg(self, node):
        if node.arg == self.old:
            node.arg = self.new
        return node

class ConstFold(ast.NodeTransformer):
    def visit_BinOp(self, node):
        self.generic_visit(node)                     # pehle bachche fold
        if isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant):
            try:
                value = eval(compile(ast.Expression(node), "<fold>", "eval"))
            except Exception:
                return node
            return ast.copy_location(ast.Constant(value), node)
        return node

folded_tree = ConstFold().visit(ast.parse(source))
ast.fix_missing_locations(folded_tree)
print(ast.unparse(folded_tree).splitlines()[1])      # Output:     discount = 50         (10 * 5 compile time par fold)

renamed = Rename("price", "unit_price").visit(ast.parse(source))
ast.fix_missing_locations(renamed)
print(ast.unparse(renamed).splitlines()[:3])
# Output: ['def total(unit_price, qty):', '    discount = 10 * 5', '    return unit_price * qty - discount']
# Linters (flake8, pylint), formatters (black), refactoring tools (rope), type checkers (mypy), coverage, pytest
# assertion rewriting: sab AST Visitors/Transformers.

# ------------------------------------------------------------
# 6.2 Document exporters (HTML / Markdown / Text)
# ------------------------------------------------------------
# Document elements fixed (Heading, Paragraph, Link, Image); exporters badhte rehte (HTML, Markdown, PDF, plain, word count).
@dataclass
class Heading:
    text: str
    level: int = 1
@dataclass
class Paragraph:
    text: str
@dataclass
class Link:
    text: str
    url: str
@dataclass
class Image:
    src: str
    alt: str

class HtmlExporter(NodeVisitor):
    def visit_Heading(self, n): return f"<h{n.level}>{n.text}</h{n.level}>"
    def visit_Paragraph(self, n): return f"<p>{n.text}</p>"
    def visit_Link(self, n): return f'<a href="{n.url}">{n.text}</a>'
    def visit_Image(self, n): return f'<img src="{n.src}" alt="{n.alt}">'

class MarkdownExporter(NodeVisitor):
    def visit_Heading(self, n): return "#" * n.level + " " + n.text
    def visit_Paragraph(self, n): return n.text
    def visit_Link(self, n): return f"[{n.text}]({n.url})"
    def visit_Image(self, n): return f"![{n.alt}]({n.src})"

class WordCounter(NodeVisitor):                      # operation jo export nahi: gin-ti
    def __init__(self): self.words = 0
    def visit_Heading(self, n): self.words += len(n.text.split())
    def visit_Paragraph(self, n): self.words += len(n.text.split())
    def visit_Link(self, n): self.words += len(n.text.split())
    def visit_Image(self, n): pass

document = [Heading("Visitor Pattern"), Paragraph("Operations alag, elements fixed."),
            Link("docs", "https://example.com"), Image("v.png", "diagram")]

print([HtmlExporter().visit(n) for n in document])
# Output: ['<h1>Visitor Pattern</h1>', '<p>Operations alag, elements fixed.</p>', '<a href="https://example.com">docs</a>', '<img src="v.png" alt="diagram">']
md = MarkdownExporter()
print("\n".join(md.visit(n) for n in document))
# Output:
# # Visitor Pattern
# Operations alag, elements fixed.
# [docs](https://example.com)
# ![diagram](v.png)
wc = WordCounter()
for n in document: wc.visit(n)
print(wc.words)                                      # Output: 7
# Naya exporter (PDF, LaTeX) = ek nayi class; Heading/Paragraph/Link/Image nahi badle.

# ------------------------------------------------------------
# 6.3 Tax calculator
# ------------------------------------------------------------
@dataclass
class Food:
    price: float
@dataclass
class Electronics:
    price: float
@dataclass
class Book:
    price: float

class GstVisitor(NodeVisitor):                       # tax rule: type ke hisaab se
    def visit_Food(self, i): return round(i.price * 0.05, 2)
    def visit_Electronics(self, i): return round(i.price * 0.18, 2)
    def visit_Book(self, i): return 0.0

class LuxuryTaxVisitor(NodeVisitor):                 # doosra tax regime: naya visitor, items nahi badle
    def visit_Food(self, i): return 0.0
    def visit_Electronics(self, i): return round(i.price * 0.28 if i.price > 50000 else i.price * 0.18, 2)
    def visit_Book(self, i): return 0.0

cart = [Food(100), Electronics(1000), Book(200)]
print([GstVisitor().visit(i) for i in cart], sum(GstVisitor().visit(i) for i in cart))     # Output: [5.0, 180.0, 0.0] 185.0
print(LuxuryTaxVisitor().visit(Electronics(80000)), LuxuryTaxVisitor().visit(Electronics(1000)))     # Output: 22400.0 180.0
# Items (Food, Electronics, Book) sirf data; tax ke rules alag Visitors me, har tax regime ka alag.

# ------------------------------------------------------------
# 6.4 Aur jagah jahan Visitor dikhta hai
# ------------------------------------------------------------
#   - Python std lib: ast.NodeVisitor/NodeTransformer, lib2to3 fixers, json.JSONEncoder (type-wise default),
#                     xml.sax ContentHandler (startElement/endElement), pathlib/os.walk + operation, unittest
#                     (TestResult visitor-jaisa), functools.singledispatch, pickle reducers (copyreg)
#   - Compilers/tools: AST passes (optimize, type check, codegen), linters, formatters, refactoring, mypy, black
#   - Documents: Markdown/HTML parsers + renderers (markdown-it, docutils, mistune), Pandoc filters, Sphinx doctree
#   - Data: tree/graph algorithms (JSON/YAML tree walkers, schema validators, jsonschema visitors)
#   - Java: javax.lang.model ElementVisitor, ASM ClassVisitor, Eclipse JDT ASTVisitor, FileVisitor (Files.walkFileTree)
#   - Business: tax/pricing/shipping per item type, report generators, access-control checks per entity type
#   - Games: collision handling (type-pair dispatch), damage calculation per enemy type
#
# json.JSONEncoder.default (singledispatch-jaisa): type ke hisaab se serialize
import json, datetime, decimal

class Encoder(json.JSONEncoder):
    def default(self, o):
        return {datetime.date: lambda x: x.isoformat(),
                decimal.Decimal: lambda x: float(x),
                set: lambda x: sorted(x)}.get(type(o), super().default)(o)

print(json.dumps({"d": datetime.date(2026, 5, 6), "n": decimal.Decimal("2.5"), "s": {3, 1, 2}}, cls=Encoder))
# Output: {"d": "2026-05-06", "n": 2.5, "s": [1, 2, 3]}

# Collision (double dispatch on TWO types): (Ship, Asteroid) -> alag, (Ship, Ship) -> alag
@dataclass
class Ship:
    name: str
@dataclass
class Asteroid:
    size: int

COLLISIONS = {
    (Ship, Asteroid): lambda a, b: f"{a.name} damaged by asteroid({b.size})",
    (Asteroid, Ship): lambda a, b: f"{b.name} damaged by asteroid({a.size})",
    (Ship, Ship):     lambda a, b: f"{a.name} and {b.name} bounce",
    (Asteroid, Asteroid): lambda a, b: "asteroids merge",
}
def collide(a, b): return COLLISIONS[(type(a), type(b))](a, b)

print(collide(Ship("S1"), Asteroid(3)))              # Output: S1 damaged by asteroid(3)
print(collide(Asteroid(5), Ship("S2")))              # Output: S2 damaged by asteroid(5)
print(collide(Ship("S1"), Ship("S2")))               # Output: S1 and S2 bounce
# Dono arguments ke type par dispatch (double dispatch) ka seedha tareeka: (type1, type2) key ka dict.


# ============================================================
# 7. Visitor vs Iterator vs Strategy vs Interpreter vs Polymorphism
# ============================================================

# | Point            | Visitor                                   | Iterator                         | Strategy                       | Polymorphism (normal methods)       |
# |------------------|-------------------------------------------|----------------------------------|--------------------------------|-------------------------------------|
# | Maqsad           | Elements par naya OPERATION (type-wise)   | Elements ek-ek karke de          | Ek algorithm swap              | Type ke hisaab se behaviour class me |
# | Naya operation   | AASAN (nayi Visitor)                      | n/a                              | Aasan                          | Mushkil (sab classes badlo)         |
# | Naya element type| MUSHKIL (sab Visitors)                    | Aasan                            | n/a                            | AASAN (nayi class)                  |
# | Type-wise logic  | Haan (visit_circle, visit_rect)           | Nahi                             | Nahi (ek algorithm)            | Haan (method override)              |
# | Traversal        | Alag (Iterator/Composite ke saath)        | Haan (iteration hi)              | Nahi                           | Nahi                                |
# | Example          | AST passes, exporters, tax                | for loop, generator              | sorted(key=)                   | shape.area()                        |
#
# Ek line: Visitor = "type-wise OPERATION bahar se (elements fixed)". Iterator = "elements ek-ek". Polymorphism = "type-wise
#          behaviour andar se (operations fixed)".
#
# Visitor + Composite: Composite tree banata, Visitor us par operation (file 39 section 6). Visitor + Iterator: Iterator tree
# traverse kare, Visitor har node par kaam (file 49). Visitor vs Interpreter: Interpreter (file 56) grammar ke har rule ka
# eval khud node me; kai Interpreter ek tree par alag operations (print, optimize) chahiye to Visitor.
#
# Visitor vs pattern matching: match-case ek function me type-wise branches (ek-do operations ke liye behtar).


# ============================================================
# 8. Pitfalls
# ============================================================

# --- 8.1 Naya element type = saare Visitors tootte hain ---
# (3.3) Fix: element types stable rakho; ya generic_visit/default (reflective visitor), singledispatch (type bahar se register).
class SafeVisitor(NodeVisitor):
    def generic_visit(self, node): return f"<skipped {type(node).__name__}>"      # default: crash nahi, skip
    def visit_N(self, n): return n.value
print([SafeVisitor().visit(x) for x in (N(5), Power(N(1), 2))])           # Output: [5, '<skipped Power>']

# --- 8.2 Encapsulation: Visitor ko elements ki internals chahiye ---
# Visitor element ke attributes padhta: elements ko public data/getters dikhane padte (encapsulation kamzor).
# Data-like elements (dataclass, AST nodes) ke liye theek; behaviour-rich objects ke liye nahi.

# --- 8.3 accept() boilerplate (Java style) ---
# Har element me `def accept(self, v): return v.visit_x(self)`. Python me reflective visitor ya singledispatch se hat jata.

# --- 8.4 Return type/ state ka jhamela ---
# Kuch visitors value return karte (eval), kuch state jama (collector), kuch naya tree (transform). Consistency rakho;
# stateful visitor ko har baar naya banao (4.2 ka reuse bug).

# --- 8.5 Recursion depth ---
# Bahut gehre tree (10,000+ level) par recursion limit: iterative traversal (explicit stack) ya Iterator.
def deep(n):
    node = N(0)
    for _ in range(n):
        node = Plus(node, N(1))
    return node
try:
    Evaluator().visit(deep(5000))
except RecursionError:
    print("RecursionError: tree bahut gehra")           # Output: RecursionError: tree bahut gehra

# --- 8.6 Visitor ko "sab kuch" karne wala bana dena ---
# Ek Visitor me bahut saare unrelated kaam (eval + print + optimize) mat daalo: ek visitor = ek operation.


# ============================================================
# 9. UML diagram
# ============================================================

#   +-------------------------+       +---------------------------+
#   |   <<interface>> Visitor |       |   <<interface>> Element   |
#   +-------------------------+       +---------------------------+
#   | + visitA(ElementA)      |<------| + accept(v: Visitor)      |
#   | + visitB(ElementB)      | uses  +---------------------------+
#   +-------------------------+                  ^
#              ^                       +---------+----------+
#      +-------+--------+       +--------------+   +--------------+
#      | ConcreteVisitor1|      | ElementA     |   | ElementB     |
#      | ConcreteVisitor2|      | accept(v):   |   | accept(v):   |
#      +-----------------+      |  v.visitA(this)  |  v.visitB(this)
#                               +--------------+   +--------------+
#
#   Client: for element in objectStructure: element.accept(visitor)
#
# Mermaid:
mermaid_visitor = """
classDiagram
    class Visitor {
        <<interface>>
        +visitElementA(a)
        +visitElementB(b)
    }
    class ConcreteVisitor1
    class ConcreteVisitor2
    class Element {
        <<interface>>
        +accept(v)
    }
    class ElementA {
        +accept(v)
    }
    class ElementB {
        +accept(v)
    }
    Visitor <|.. ConcreteVisitor1
    Visitor <|.. ConcreteVisitor2
    Element <|.. ElementA
    Element <|.. ElementB
    Element ..> Visitor : accept(v) calls v.visitX(this)
    Client ..> Element
    Client ..> Visitor
"""
print(mermaid_visitor.strip().splitlines()[0])         # Output: classDiagram

# Flow:  client -> element.accept(visitor) -> visitor.visitElementA(element) -> operation
#        (dispatch #1: element ka type, dispatch #2: visitor ka type)


# ============================================================
# 10. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Naya operation aasan: nayi Visitor class, element classes safe (OCP, operations ke liye)
#   2. Single Responsibility: ek operation ka poora logic ek jagah (saare element types ke liye)
#   3. Element classes saaf: sirf data/behaviour apna, export/print/tax jaisa bahari kaam nahi
#   4. Type-wise logic ek jagah dikhta (area ka formula saare shapes ka ek class me)
#   5. Visitor state jama kar sakta (accumulate: size, count, paths) tree par chalte hue
#   6. Third-party/frozen classes par bhi operation (agar accept/dispatch ho sake)
#   7. Alag-alag structures par ek hi visitor (agar interface same)
#
# --- Nuksan ---
#   1. Naya element type mushkil: saare Visitors badlo (Expression Problem)
#   2. Encapsulation kamzor: visitors ko elements ka internal data chahiye
#   3. Boilerplate: har element me accept() (Java style); double dispatch samajhna mushkil
#   4. Element hierarchy stable honi chahiye (design ke time par pata)
#   5. Visitor ko traversal order aur state sambhalna (stateful reuse bug)
#   6. Chhote problem ke liye over-engineering (match-case/singledispatch kaafi)
#   7. Debug: control flow accept -> visit ke beech ghoomta
#
# --- Kab USE karein ---
#   [ok] Object structure (tree/list) me kai alag type hain aur un par KAI alag operations chahiye
#   [ok] Operations badalte/badhte rehte hain, par element types STABLE hain (AST, document nodes, tax categories)
#   [ok] Related operations ek jagah rakhni hain, element classes ko clean rakhna hai
#   [ok] Operation type-wise alag hai (har type par alag logic) aur accumulate/transform karna hai
#
# --- Kab NAHI karein ---
#   [x] Naye element types baar-baar aate hain -> normal polymorphism / singledispatch (type bahar se register)
#   [x] Sirf ek-do operations -> match-case ya singledispatch
#   [x] Element types kam aur operations ek hi -> seedha method
#   [x] Operation type-wise nahi (ek hi algorithm) -> Strategy
#   [x] Sirf traversal chahiye -> Iterator / generator
#   [x] Behaviour-rich objects jinke internals bahar nahi dikhane -> methods andar (Visitor encapsulation todta)


# ============================================================
# 11. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Naya element type add karna bina saare Visitors update kiye (AttributeError/NotImplemented)
#   2. Stateful Visitor reuse karna (purana state jama): har traversal par naya
#   3. Visitor aur Iterator ko ek samajhna (operation vs traversal)
#   4. Elements ki internals ko visitor se bachane ke chakkar me getters ka bhaari boilerplate
#   5. accept() me galat visit method bulana (Circle ne visit_rectangle)
#   6. Bahut gehre tree par recursion (RecursionError): explicit stack
#   7. Ek Visitor me kai alag operations (SRP todna)
#   8. Chhote problem par full Visitor (match-case/singledispatch kaafi)
#   9. Tree transform me original tree mutate karna (NodeTransformer me naya node return karo ya copy)
#  10. generic_visit/default bhoolna (unknown node par crash ya skip ka faisla nahi)
#  11. Double dispatch ko overloading samajhna (Python me overloading nahi; accept trick/singledispatch)
#  12. Visitor ko traversal ka kaam bhi de dena aur element ko bhi (dono: bachche do baar visit)
#
# Interview Q&A:
#   Q1. Visitor pattern kya hai?
#       A: Element classes ko badle bina unpar naya operation jodna: operation alag Visitor class me, elements sirf
#          accept(visitor) bolte.
#
#   Q2. Double dispatch kya hai?
#       A: Method ka chunav do objects ke runtime type par (element + visitor): pehla dispatch accept() se element type,
#          doosra visit_x() se visitor type.
#
#   Q3. Visitor kab use karte hain?
#       A: Jab object structure ke element types stable hon aur un par kai naye operations aate rahein (AST, document
#          export, tax, tree processing).
#
#   Q4. Visitor ka sabse bada nuksan?
#       A: Naya element type add karna mushkil (saare Visitors badalne), aur encapsulation kamzor.
#
#   Q5. Expression Problem kya hai?
#       A: Naye operation aur naye type dono bina purana code badle jodna: OOP me type aasan operation mushkil;
#          Visitor me ulta. singledispatch/multimethods dono aasan.
#
#   Q6. Python me Visitor ke tareeke?
#       A: accept + visit_x (classic), reflective getattr(f"visit_{Type}") (ast.NodeVisitor), functools.singledispatch(
#          method), match-case, dict[(type1, type2)] for double dispatch.
#
#   Q7. ast.NodeVisitor aur NodeTransformer?
#       A: NodeVisitor tree par ghoom kar jaankari nikalta (visit_<Node>); NodeTransformer node ko replace/modify kar ke
#          naya tree deta. generic_visit bachchon par recursion.
#
#   Q8. Visitor aur Iterator me farak?
#       A: Iterator elements ek-ek deta (traversal). Visitor har element par type-wise operation karta. Dono saath chalte.
#
#   Q9. Visitor aur Strategy me farak?
#       A: Strategy ek algorithm swap (ek hi interface). Visitor type-wise operation (har element type ke liye alag
#          visit method).
#
#   Q10. Visitor aur normal polymorphism me farak?
#        A: Polymorphism type-wise logic element ke andar (naya type aasan, naya operation mushkil). Visitor logic bahar
#           (naya operation aasan, naya type mushkil).
#
#   Q11. Real-world examples?
#        A: ast module, compilers/linters/formatters, document exporters (HTML/Markdown/PDF), tax calculators,
#           Java FileVisitor, xml.sax ContentHandler, collision handling.
#
#   Q12. Visitor SOLID ka kaun sa principle follow karta hai?
#        A: OCP (naya operation bina elements badle), SRP (ek operation ek class me); par naya element type OCP todta.


# ============================================================
# Quick Comparison
# ============================================================

# Visitor        -> type-wise OPERATION bahar se (naya operation aasan, naya type mushkil)
# Polymorphism   -> type-wise logic andar se (naya type aasan, naya operation mushkil)
# Iterator       -> elements ek-ek (traversal)
# Composite      -> tree structure (Visitor/Iterator iske upar)
# Strategy       -> ek algorithm swap
# singledispatch -> type-wise function, naya type bahar se register (dono aasan)
#
# Visitor = "inspector jo har type ki jagah jaakar apna check karta"


# ============================================================
# Quick Revision
# ============================================================

# Visitor
#     -> element classes badle bina naya operation; operation alag Visitor class, element accept(visitor)
#
# Participants
#     -> Visitor, ConcreteVisitor, Element, ConcreteElement, ObjectStructure
#
# Double dispatch
#     -> accept (element type) + visit_x (visitor type)
#
# Trade-off
#     -> naya operation aasan, naya element type mushkil (Expression Problem)
#
# Python
#     -> reflective visit_<Type> (ast.NodeVisitor/Transformer), singledispatch/singledispatchmethod, match-case,
#        dict[(type1,type2)] double dispatch
#
# Dhyan
#     -> stateful visitor naya banao, generic_visit default, recursion depth, encapsulation, SRP
#
# Real-world
#     -> ast processing, exporters (HTML/Markdown), tax calculators, FileVisitor, collision handling
#
# vs Polymorphism / Iterator
#     -> bahar se operation vs andar se; operation vs traversal
#
# Principles
#     -> OCP (operations), SRP


# ============================================================
# Easy Memory Trick
# ============================================================

# Visitor          -> "INSPECTOR: HAR TYPE KI JAGAH JAKAR APNA CHECK"
# Double dispatch  -> "ACCEPT (ELEMENT) + VISIT (VISITOR)"
# Naya operation   -> "AASAN: NAYA VISITOR"
# Naya type        -> "MUSHKIL: SAB VISITORS BADLO"
# Expression Prob  -> "TYPE vs OPERATION: EK AASAN, EK MUSHKIL"
# Python           -> "singledispatch / NodeVisitor / match"
# Stateful         -> "HAR BAAR NAYA VISITOR"
# vs Iterator      -> "VISITOR = KAAM, ITERATOR = CHAL (TRAVERSAL)"
