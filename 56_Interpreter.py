# Behavioral Pattern: Interpreter

# Intent (maqsad):
#   Given a LANGUAGE, define a representation for its GRAMMAR along with an INTERPRETER that uses the representation
#   to interpret sentences in the language.
#   Matlab: Ek chhoti "bhasha" (rules, expressions, commands) ho, to uske grammar ke har rule ko ek class bana do
#   (Expression). Sentence ko un classes ke tree (AST) me badlo, aur har class ko pata ho ki apna matlab kaise nikalna
#   (interpret). Poora sentence evaluate = tree ka root.interpret().
#
# Real life: Sheet music ko padhne wala musician (notation = language, musician = interpreter), ya translator (Hindi
# vaakya ko samajh kar English). Calculator ("2 + 3 * 4" ko samajh ke 14 deta), regex engine, SQL engine, Excel formula,
# config rules ("age >= 18 and vip"), template engine.
#
# Interpreter = grammar ka har rule ek class (chhoti bhasha ke liye). Visitor = tree par alag-alag operations (file 55).
# Composite = tree structure (Interpreter ka AST Composite hota). Bade/complex bhasha ke liye parser generator.

'''
  1. Intent aur Problem (string rules, eval() ka khatra)
  2. Structure (AbstractExpression, Terminal, NonTerminal, Context, Client)
  3. Grammar -> Expression classes (Terminal / NonTerminal)
     3.1 Boolean rule language (AST haath se banake)
     3.2 Tokenizer + recursive-descent parser (text -> AST)
     3.3 Arithmetic expressions (precedence, parentheses)
     3.4 Roman numerals (classic GoF), RPN calculator
     3.5 Robot command DSL (REPEAT, loops)
  4. Python tools: ast, re, shlex, string.Template, parsing libs
     4.1 eval() ka khatra, ast.literal_eval
     4.2 Safe evaluator (ast se whitelist)
     4.3 re, shlex, string.Template, tomllib/configparser (asli)
     4.4 Parsing libraries (pyparsing, lark, ply)
  5. Real-world examples
     5.1 Expression evaluators / calculators
     5.2 Rule engines (discount, eligibility)
     5.3 Query DSL (filter string, Django Q jaisa)
     5.4 Template engine ({{ var|filter }})
     5.5 Aur jagah
  6. Interpreter vs Visitor vs Composite vs Strategy
  7. Pitfalls (precedence, error messages, performance, security)
  8. UML diagram
  9. Fayde-Nuksan, kab use karein / kab nahi
  10. Common galtiyan aur Interview Q&A
'''


# ============================================================
# 1. Intent aur Problem
# ============================================================

# --- Problem: rules strings me aate hain (config/DB/user se); har baar ad-hoc parsing ya eval() ---
def check_bad(rule, age, country):
    if rule == "adult":
        return age >= 18
    elif rule == "adult_in":
        return age >= 18 and country == "IN"
    elif rule == "minor":
        return age < 18
    raise ValueError(rule)                           # naya rule = naya elif; combos (adult and not IN) = aur elif

print(check_bad("adult_in", 20, "IN"))               # Output: True

# Doosra tareeka: eval() (user ka string seedha chalana):
print(eval("20 >= 18 and 'IN' == 'IN'"))             # Output: True
# eval() khatarnak: "__import__('os').system('rm -rf /')" jaisa string bhi chala deta (code injection). Kabhi bhi
# untrusted string par eval/exec mat chalao. (4.1)

# NUKSAN:
# 1. Rules hard-coded combinations (adult_in, minor...): har naya rule/combo = code badlo, deploy karo
# 2. Business team/user ko rules khud likhne do (config/UI) to code nahi, string/data chahiye
# 3. eval/exec: security hole, debug mushkil, error messages bekaar
# 4. Rules ka tree structure (and/or/not nesting, brackets) manually parse karna: bug-prone, duplicate
# 5. Rule ko print/optimize/validate karna (sirf chalana nahi) ho to string se mushkil
#
# Chahiye: ek chhoti bhasha ka grammar, uske liye safe parser aur interpreter (tree). Rules DATA ho, code nahi.


# ============================================================
# 2. Structure (participants)
# ============================================================

#   AbstractExpression   : interface (interpret(context))
#   TerminalExpression   : grammar ka patta (literal, variable): seedha value deta (Const, Var)
#   NonTerminalExpression: grammar ka rule jo doosri expressions se bana (And, Or, Not, Add): bachchon ko interpret
#                          karke combine karta
#   Context              : global jaankari (variables ke values, input, output) jo interpret me chahiye
#   Client               : sentence se AST (expression tree) banata (parser) aur root.interpret(context) chalata
#
# Flow:  text -> tokenizer -> parser -> AST (Composite of Expressions) -> root.interpret(context) -> result
#
# Kuncha: grammar ka har rule = ek class. Sentence = Composite tree. Interpret = recursion (Composite file 39 jaisa).
# Parser Interpreter pattern ka hissa nahi (GoF parsing nahi batata): par practical me parser + AST + interpret saath chahiye.


# ============================================================
# 3. Grammar -> Expression classes (Terminal / NonTerminal)
# ============================================================

from abc import ABC, abstractmethod
import operator
import re

# ------------------------------------------------------------
# 3.1 Boolean rule language (AST haath se banake)
# ------------------------------------------------------------
# Grammar (BNF jaisa):
#   rule       ::= or_expr
#   or_expr    ::= and_expr ( "or" and_expr )*
#   and_expr   ::= not_expr ( "and" not_expr )*
#   not_expr   ::= "not" not_expr | comparison
#   comparison ::= primary ( ("=="|"!="|">="|"<="|">"|"<") primary )?
#   primary    ::= NUMBER | STRING | IDENT | "true" | "false" | "(" or_expr ")"

class UndefinedVariable(Exception):
    pass

class Expr(ABC):                                     # AbstractExpression
    @abstractmethod
    def interpret(self, ctx: dict): ...

class Const(Expr):                                   # TerminalExpression
    def __init__(self, value): self.value = value
    def interpret(self, ctx): return self.value
    def __repr__(self): return repr(self.value)

class Var(Expr):                                     # TerminalExpression (context se value)
    def __init__(self, name): self.name = name
    def interpret(self, ctx):
        if self.name not in ctx:
            raise UndefinedVariable(f"variable '{self.name}' defined nahi")
        return ctx[self.name]
    def __repr__(self): return self.name

CMP_OPS = {"==": operator.eq, "!=": operator.ne, ">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt}

class Compare(Expr):                                 # NonTerminalExpression
    def __init__(self, op, left, right): self.op, self.left, self.right = op, left, right
    def interpret(self, ctx): return CMP_OPS[self.op](self.left.interpret(ctx), self.right.interpret(ctx))
    def __repr__(self): return f"({self.left} {self.op} {self.right})"

class And(Expr):
    def __init__(self, left, right): self.left, self.right = left, right
    def interpret(self, ctx): return bool(self.left.interpret(ctx)) and bool(self.right.interpret(ctx))
    def __repr__(self): return f"({self.left} and {self.right})"

class Or(Expr):
    def __init__(self, left, right): self.left, self.right = left, right
    def interpret(self, ctx): return bool(self.left.interpret(ctx)) or bool(self.right.interpret(ctx))
    def __repr__(self): return f"({self.left} or {self.right})"

class Not(Expr):
    def __init__(self, operand): self.operand = operand
    def interpret(self, ctx): return not self.operand.interpret(ctx)
    def __repr__(self): return f"not {self.operand}"

# Rule haath se: age >= 18 and (country == "IN" or vip)
rule = And(Compare(">=", Var("age"), Const(18)),
           Or(Compare("==", Var("country"), Const("IN")), Var("vip")))
print(rule)                                          # Output: ((age >= 18) and ((country == 'IN') or vip))
print(rule.interpret({"age": 20, "country": "IN", "vip": False}))      # Output: True
print(rule.interpret({"age": 16, "country": "IN", "vip": False}))      # Output: False
print(rule.interpret({"age": 30, "country": "US", "vip": True}))       # Output: True
print(rule.interpret({"age": 30, "country": "US", "vip": False}))      # Output: False
try:
    rule.interpret({"age": 30})
except UndefinedVariable as e:
    print(e)                                         # Output: variable 'country' defined nahi
# Har grammar rule ek class (Compare, And, Or, Not), tree ki recursion se evaluate. Naya operator (xor) = nayi class.

# ------------------------------------------------------------
# 3.2 Tokenizer + recursive-descent parser (text -> AST)
# ------------------------------------------------------------
# Text rule ko tree me badalna: pehle tokens (lexer), phir grammar ke hisaab se parser (har rule ka ek function).
TOKEN_RE = re.compile(r"""\s*(?:
    (?P<NUMBER>\d+(?:\.\d+)?) |
    (?P<STRING>'[^']*'|"[^"]*") |
    (?P<CMP>==|!=|>=|<=|>|<) |
    (?P<PAREN>[()]) |
    (?P<IDENT>[A-Za-z_]\w*)
)""", re.VERBOSE)

def tokenize(text):
    pos, tokens = 0, []
    text = text.rstrip()
    while pos < len(text):
        while pos < len(text) and text[pos].isspace():       # pehle whitespace chhodo: position sahi rahe
            pos += 1
        if pos >= len(text):
            break
        m = TOKEN_RE.match(text, pos)
        if not m or m.end() == pos:
            raise SyntaxError(f"position {pos}: unknown character {text[pos]!r}")
        kind = m.lastgroup
        tokens.append((kind, m.group(kind), pos))
        pos = m.end()
    return tokens

print([(k, v) for k, v, _ in tokenize("age >= 18 and name == 'amit'")])
# Output: [('IDENT', 'age'), ('CMP', '>='), ('NUMBER', '18'), ('IDENT', 'and'), ('IDENT', 'name'), ('CMP', '=='), ('STRING', "'amit'")]

class RuleParser:
    KEYWORDS = {"and", "or", "not", "true", "false"}

    def __init__(self, text):
        self.text, self.tokens, self.i = text, tokenize(text), 0

    # --- helpers ---
    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, None, len(self.text))
    def eat(self):
        tok = self.peek(); self.i += 1; return tok
    def at_keyword(self, word):
        k, v, _ = self.peek()
        return k == "IDENT" and v == word
    def error(self, msg):
        raise SyntaxError(f"position {self.peek()[2]}: {msg}")

    # --- grammar rules (har rule ka ek method) ---
    def parse(self):
        node = self.or_expr()
        if self.peek()[0] is not None:
            self.error(f"extra token {self.peek()[1]!r}")
        return node

    def or_expr(self):
        node = self.and_expr()
        while self.at_keyword("or"):
            self.eat(); node = Or(node, self.and_expr())
        return node

    def and_expr(self):
        node = self.not_expr()
        while self.at_keyword("and"):
            self.eat(); node = And(node, self.not_expr())
        return node

    def not_expr(self):
        if self.at_keyword("not"):
            self.eat(); return Not(self.not_expr())
        return self.comparison()

    def comparison(self):
        left = self.primary()
        if self.peek()[0] == "CMP":
            op = self.eat()[1]
            return Compare(op, left, self.primary())
        return left

    def primary(self):
        kind, value, _ = self.peek()
        if kind is None:
            self.error("rule adhura hai (expression chahiye)")
        if kind == "NUMBER":
            self.eat(); return Const(float(value) if "." in value else int(value))
        if kind == "STRING":
            self.eat(); return Const(value[1:-1])
        if kind == "PAREN" and value == "(":
            self.eat()
            node = self.or_expr()
            if self.peek()[1] != ")":
                self.error("')' chahiye")
            self.eat(); return node
        if kind == "IDENT":
            self.eat()
            if value == "true": return Const(True)
            if value == "false": return Const(False)
            if value in self.KEYWORDS: self.error(f"keyword {value!r} yahan nahi chalega")
            return Var(value)
        self.error(f"unexpected {value!r}")

def parse_rule(text):
    return RuleParser(text).parse()

r1 = parse_rule("age >= 18 and (country == 'IN' or vip)")
print(r1)                                            # Output: ((age >= 18) and ((country == 'IN') or vip))
print(r1.interpret({"age": 21, "country": "US", "vip": True}))        # Output: True
print(parse_rule("not (age < 18) and country != 'PK'").interpret({"age": 30, "country": "IN"}))    # Output: True

# Precedence: and, or se pehle (not sabse pehle): "a or b and c" = a or (b and c)
print(parse_rule("a or b and c"))                    # Output: (a or (b and c))
print(parse_rule("(a or b) and c"))                  # Output: ((a or b) and c)

# Errors (position ke saath)
for bad in ["age >=", "age >= 18 and", "(age > 5", "age > 5 )", "age @ 5"]:
    try:
        parse_rule(bad)
    except SyntaxError as e:
        print(f"{bad!r}: {e}")
# Output:
# 'age >=': position 6: rule adhura hai (expression chahiye)
# 'age >= 18 and': position 13: rule adhura hai (expression chahiye)
# '(age > 5': position 8: ')' chahiye
# 'age > 5 )': position 8: extra token ')'
# 'age @ 5': position 4: unknown character '@'

# Rules ab DATA hain: DB/config me string, bina deploy badle badal sakte.
RULES = {"can_vote": "age >= 18 and country == 'IN'", "vip_offer": "vip and not (age < 21)"}
compiled = {name: parse_rule(text) for name, text in RULES.items()}      # ek baar parse, baar-baar interpret
user = {"age": 25, "country": "IN", "vip": True}
print({name: rule.interpret(user) for name, rule in compiled.items()})   # Output: {'can_vote': True, 'vip_offer': True}

# ------------------------------------------------------------
# 3.3 Arithmetic expressions (precedence, parentheses)
# ------------------------------------------------------------
# Grammar:  expr ::= term (("+"|"-") term)*      term ::= factor (("*"|"/") factor)*
#           factor ::= NUMBER | IDENT | "(" expr ")" | "-" factor
class Num(Expr):
    def __init__(self, v): self.v = v
    def interpret(self, ctx): return self.v
    def __repr__(self): return str(self.v)

class Ref(Expr):
    def __init__(self, name): self.name = name
    def interpret(self, ctx):
        if self.name not in ctx: raise UndefinedVariable(f"variable '{self.name}' defined nahi")
        return ctx[self.name]
    def __repr__(self): return self.name

ARITH = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}

class BinOp(Expr):
    def __init__(self, op, l, r): self.op, self.l, self.r = op, l, r
    def interpret(self, ctx): return ARITH[self.op](self.l.interpret(ctx), self.r.interpret(ctx))
    def __repr__(self): return f"({self.l} {self.op} {self.r})"

class Neg(Expr):
    def __init__(self, e): self.e = e
    def interpret(self, ctx): return -self.e.interpret(ctx)
    def __repr__(self): return f"-{self.e}"

ARITH_TOKEN = re.compile(r"\s*(?:(\d+\.?\d*)|([A-Za-z_]\w*)|(.))")

class ArithParser:
    def __init__(self, text):
        self.tokens = []
        for num, ident, other in ARITH_TOKEN.findall(text.strip()):
            if num: self.tokens.append(("NUM", num))
            elif ident: self.tokens.append(("ID", ident))
            elif other.strip(): self.tokens.append(("OP", other))
        self.i = 0
    def peek(self): return self.tokens[self.i] if self.i < len(self.tokens) else (None, None)
    def eat(self): t = self.peek(); self.i += 1; return t

    def parse(self):
        node = self.expr()
        if self.peek()[0] is not None:
            raise SyntaxError(f"extra token {self.peek()[1]!r}")
        return node
    def expr(self):
        node = self.term()
        while self.peek() in (("OP", "+"), ("OP", "-")):
            op = self.eat()[1]; node = BinOp(op, node, self.term())      # left-associative
        return node
    def term(self):
        node = self.factor()
        while self.peek() in (("OP", "*"), ("OP", "/")):
            op = self.eat()[1]; node = BinOp(op, node, self.factor())
        return node
    def factor(self):
        kind, value = self.eat()
        if kind == "NUM": return Num(float(value) if "." in value else int(value))
        if kind == "ID": return Ref(value)
        if (kind, value) == ("OP", "-"): return Neg(self.factor())
        if (kind, value) == ("OP", "("):
            node = self.expr()
            if self.eat() != ("OP", ")"): raise SyntaxError("')' chahiye")
            return node
        raise SyntaxError(f"unexpected {value!r}" if kind else "expression adhura hai")

def calc(text, **ctx):
    return ArithParser(text).parse().interpret(ctx)

print(calc("2 + 3 * 4"))                             # Output: 14        (* pehle)
print(calc("(2 + 3) * 4"))                           # Output: 20
print(calc("2 + 3 * (4 - 1)"))                       # Output: 11
print(calc("-(2 + 3) * 2"))                          # Output: -10
print(calc("10 / 4"), calc("10 - 4 - 3"))            # Output: 2.5 3      (left-associative: (10-4)-3)
print(calc("x * 2 + y", x=5, y=1))                   # Output: 11
print(ArithParser("1 + 2 * 3 - 4").parse())          # Output: ((1 + (2 * 3)) - 4)
for bad in ["2 +", "2 * (3", "2 $ 3"]:
    try:
        calc(bad)
    except SyntaxError as e:
        print(f"{bad!r}: {e}")
# Output:
# '2 +': expression adhura hai
# '2 * (3': ')' chahiye
# '2 $ 3': extra token '$'
try:
    calc("1 / 0")
except ZeroDivisionError:
    print("ZeroDivisionError: runtime error")        # Output: ZeroDivisionError: runtime error

# ------------------------------------------------------------
# 3.4 Roman numerals (classic GoF), RPN calculator
# ------------------------------------------------------------
# GoF ka udaharan: Roman numeral "MCMXCIV" ka matlab. Grammar: thousands hundreds tens ones. Har digit-place ek
# NonTerminal jo string ka apna hissa khaa leta aur value jodta.
class RomanPlace:
    def __init__(self, one, four, five, nine, multiplier):
        self.one, self.four, self.five, self.nine, self.mult = one, four, five, nine, multiplier

    def interpret(self, ctx):                         # ctx = {"text": baaki string, "value": jodi hui value}
        text = ctx["text"]
        if text.startswith(self.nine):
            ctx["value"] += 9 * self.mult; ctx["text"] = text[len(self.nine):]; return
        if text.startswith(self.four):
            ctx["value"] += 4 * self.mult; ctx["text"] = text[len(self.four):]; return
        if text.startswith(self.five):
            ctx["value"] += 5 * self.mult; text = text[len(self.five):]
        while text.startswith(self.one):
            ctx["value"] += self.mult; text = text[len(self.one):]
        ctx["text"] = text

ROMAN_GRAMMAR = [                                      # order: thousands -> hundreds -> tens -> ones
    RomanPlace("M", "M!", "M!", "M!", 1000),           # (hazaar sirf M, 4/5/9 ke jode nahi: "!" kabhi match nahi)
    RomanPlace("C", "CD", "D", "CM", 100),
    RomanPlace("X", "XL", "L", "XC", 10),
    RomanPlace("I", "IV", "V", "IX", 1),
]

def roman_to_int(text):
    ctx = {"text": text.upper(), "value": 0}
    for place in ROMAN_GRAMMAR:
        place.interpret(ctx)
    if ctx["text"]:
        raise ValueError(f"galat roman numeral (bacha hua: {ctx['text']!r})")
    return ctx["value"]

print(roman_to_int("MCMXCIV"), roman_to_int("XLII"), roman_to_int("MMXXVI"), roman_to_int("iv"))
# Output: 1994 42 2026 4
try:
    roman_to_int("IIX")
except ValueError as e:
    print(e)                                           # Output: galat roman numeral (bacha hua: 'X')

# RPN (reverse polish) calculator: stack-based interpreter. "3 4 + 2 *" = (3+4)*2
RPN_OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}

def rpn(text):
    stack = []
    for token in text.split():
        if token in RPN_OPS:
            b, a = stack.pop(), stack.pop()
            stack.append(RPN_OPS[token](a, b))
        else:
            stack.append(float(token) if "." in token else int(token))
    return stack[0] if len(stack) == 1 else stack

print(rpn("3 4 + 2 *"), rpn("5 1 2 + 4 * + 3 -"), rpn("2 3 4"))      # Output: 14 14 [2, 3, 4]
# (Forth, PostScript, HP calculators, bytecode VMs: stack-based interpreters.)

# ------------------------------------------------------------
# 3.5 Robot command DSL (REPEAT, loops)
# ------------------------------------------------------------
# Mini programming language: "F 10 R 90 REPEAT 4 [ F 10 R 90 ]". Terminal: Forward, Turn. NonTerminal: Repeat, Program.
class Robot:                                           # Context
    def __init__(self): self.x, self.y, self.heading, self.path = 0, 0, 0, [(0, 0)]

class Command(ABC):
    @abstractmethod
    def interpret(self, robot: Robot): ...

class Forward(Command):                                # Terminal
    def __init__(self, n): self.n = n
    def interpret(self, robot):
        import math
        rad = math.radians(robot.heading)
        robot.x += round(math.sin(rad) * self.n)       # heading 0 = north (y+), 90 = east (x+)
        robot.y += round(math.cos(rad) * self.n)
        robot.path.append((robot.x, robot.y))

class Turn(Command):                                   # Terminal (R = +, L = -)
    def __init__(self, deg): self.deg = deg
    def interpret(self, robot): robot.heading = (robot.heading + self.deg) % 360

class Repeat(Command):                                 # NonTerminal
    def __init__(self, times, body): self.times, self.body = times, body
    def interpret(self, robot):
        for _ in range(self.times):
            for cmd in self.body:
                cmd.interpret(robot)

def parse_robot(text):
    tokens = text.replace("[", " [ ").replace("]", " ] ").split()
    pos = 0
    def block(until_bracket=False):
        nonlocal pos
        cmds = []
        while pos < len(tokens):
            t = tokens[pos]
            if t == "]":
                if not until_bracket: raise SyntaxError("extra ']'")
                pos += 1
                return cmds
            pos += 1
            if t == "F":   cmds.append(Forward(int(tokens[pos]))); pos += 1
            elif t == "R": cmds.append(Turn(int(tokens[pos]))); pos += 1
            elif t == "L": cmds.append(Turn(-int(tokens[pos]))); pos += 1
            elif t == "REPEAT":
                n = int(tokens[pos]); pos += 1
                if tokens[pos] != "[": raise SyntaxError("REPEAT ke baad '[' chahiye")
                pos += 1
                cmds.append(Repeat(n, block(True)))
            else:
                raise SyntaxError(f"unknown command {t!r}")
        if until_bracket: raise SyntaxError("']' band nahi hua")
        return cmds
    return block()

robot = Robot()
for cmd in parse_robot("F 10 R 90 F 5"):
    cmd.interpret(robot)
print((robot.x, robot.y, robot.heading), robot.path)   # Output: (5, 10, 90) [(0, 0), (0, 10), (5, 10)]

robot2 = Robot()
for cmd in parse_robot("REPEAT 4 [ F 10 R 90 ]"):      # square
    cmd.interpret(robot2)
print((robot2.x, robot2.y, robot2.heading), robot2.path)
# Output: (0, 0, 0) [(0, 0), (0, 10), (10, 10), (10, 0), (0, 0)]

robot3 = Robot()
for cmd in parse_robot("REPEAT 2 [ REPEAT 2 [ F 1 R 90 ] L 90 ]"):     # nested loops
    cmd.interpret(robot3)
print((robot3.x, robot3.y, robot3.heading))            # Output: (2, 0, 180)
for bad in ["F 10 JUMP", "REPEAT 3 [ F 1", "F 1 ]"]:
    try:
        parse_robot(bad)
    except SyntaxError as e:
        print(f"{bad!r}: {e}")
# Output:
# 'F 10 JUMP': unknown command 'JUMP'
# 'REPEAT 3 [ F 1': ']' band nahi hua
# 'F 1 ]': extra ']'
# Python ke "code" ke bajaye DATA (string) me program: user/config likhe, robot safe tarah chalaye (koi eval nahi).


# ============================================================
# 4. Python tools: ast, re, shlex, string.Template, parsing libs
# ============================================================

import ast

# ------------------------------------------------------------
# 4.1 eval() ka khatra, ast.literal_eval
# ------------------------------------------------------------
# eval(text) = poora Python interpreter: kuch bhi chala deta (file delete, network, import). Untrusted string par NAHI.
print(eval("2 + 3 * 4"))                               # Output: 14       (bhola example; par yehi door khula chhodta)
# `eval("__import__('os').listdir('/')")` jaise strings isi se chalte. `{"__builtins__": {}}` dene se bhi safe nahi
# (class hierarchy se bahar nikalne ke tareeke maujood). Isliye: apna parser (3.x), ya ast ka whitelist (4.2).

# ast.literal_eval: sirf literals (numbers, strings, list/dict/tuple/set/bool/None): safe
print(ast.literal_eval("[1, 2, {'a': (3, True, None)}]"))      # Output: [1, 2, {'a': (3, True, None)}]
for bad in ["1 + 2", "__import__('os')", "[x for x in range(3)]"]:
    try:
        ast.literal_eval(bad)
    except ValueError:
        print(f"literal_eval ne mana kiya: {bad!r}")
# Output:
# literal_eval ne mana kiya: '1 + 2'
# literal_eval ne mana kiya: "__import__('os')"
# literal_eval ne mana kiya: '[x for x in range(3)]'

# ------------------------------------------------------------
# 4.2 Safe evaluator (ast se whitelist)
# ------------------------------------------------------------
# Python ka apna parser (ast) use karo, par sirf WHITELISTED nodes chalao: yehi Interpreter pattern (har node type ka eval).
SAFE_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv}
SAFE_UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}
SAFE_CMP = {ast.Gt: operator.gt, ast.Lt: operator.lt, ast.GtE: operator.ge, ast.LtE: operator.le,
            ast.Eq: operator.eq, ast.NotEq: operator.ne}

def safe_eval(text, **names):
    def ev(node):                                      # har AST node type ka interpret
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, str, bool)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in names:
                raise UndefinedVariable(f"variable '{node.id}' defined nahi")
            return names[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_BIN:
            return SAFE_BIN[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_UNARY:
            return SAFE_UNARY[type(node.op)](ev(node.operand))
        if isinstance(node, ast.BoolOp):
            vals = (ev(v) for v in node.values)
            return all(vals) if isinstance(node.op, ast.And) else any(vals)
        if isinstance(node, ast.Compare) and all(type(o) in SAFE_CMP for o in node.ops):
            left = ev(node.left)
            for op, comp in zip(node.ops, node.comparators):
                right = ev(comp)
                if not SAFE_CMP[type(op)](left, right):
                    return False
                left = right
            return True
        raise ValueError(f"allowed nahi: {type(node).__name__}")       # whitelist ke bahar sab band
    return ev(ast.parse(text, mode="eval"))

print(safe_eval("2 + 3 * 4"))                          # Output: 14
print(safe_eval("(price * qty) - discount", price=100, qty=3, discount=20))      # Output: 280
print(safe_eval("age >= 18 and country == 'IN'", age=20, country="IN"))          # Output: True
print(safe_eval("0 < x < 10", x=5))                    # Output: True
for evil in ["__import__('os').system('echo hacked')", "open('/etc/passwd')", "[1, 2][0]", "(lambda: 1)()"]:
    try:
        safe_eval(evil)
    except ValueError as e:
        print(f"{evil!r} -> {e}")
# Output:
# "__import__('os').system('echo hacked')" -> allowed nahi: Call
# "open('/etc/passwd')" -> allowed nahi: Call
# '[1, 2][0]' -> allowed nahi: Subscript
# '(lambda: 1)()' -> allowed nahi: Call
# Call/Attribute/Subscript/Lambda allowed hi nahi: attack ka rasta band. (Whitelist > blacklist.)

# ------------------------------------------------------------
# 4.3 re, shlex, string.Template, tomllib/configparser (asli)
# ------------------------------------------------------------
# (a) regex: pattern ek chhoti bhasha ka program; re.compile usse parse karke internal tree banata, matcher interpret.
print(re.findall(r"\b(\w+)@(\w+)\.com\b", "mail amit@x.com or riya@y.com"))     # Output: [('amit', 'x'), ('riya', 'y')]
# Regex grammar: literals (terminal), concatenation, alternation |, repetition * + ?, groups (non-terminals).

# (b) shlex: shell jaisi command line ko tokens me (quotes ka dhyan)
import shlex
print(shlex.split('git commit -m "first commit" --amend'))     # Output: ['git', 'commit', '-m', 'first commit', '--amend']

# (c) string.Template: $naam substitution ki chhoti bhasha
from string import Template
print(Template("Hello $name, you owe $$${amt}").substitute(name="Amit", amt=50))      # Output: Hello Amit, you owe $50

# (d) tomllib (3.11+) / configparser: config language ka interpreter
import tomllib, configparser
cfg = tomllib.loads('[server]\nport = 8080\ndebug = true\nhosts = ["a", "b"]')
print(cfg)                                             # Output: {'server': {'port': 8080, 'debug': True, 'hosts': ['a', 'b']}}
ini = configparser.ConfigParser(); ini.read_string("[db]\nuser = admin\nport = 5432")
print(ini["db"]["user"], ini.getint("db", "port"))     # Output: admin 5432

# (e) operator module: expression ka matlab nikalne me (+, <) functions: Interpreter ki tables me use hua (CMP_OPS).

# ------------------------------------------------------------
# 4.4 Parsing libraries (pyparsing, lark, ply)
# ------------------------------------------------------------
# Haath se tokenizer+parser chhoti bhasha ke liye theek. Badi bhasha (JSON, SQL, config DSL) ke liye parser generator:
#   - pyparsing : Python code me grammar combinators (operatorPrecedence/infix_notation)
#   - lark      : EBNF grammar string se parser (Earley/LALR), AST transformer (visitor-jaisa)
#   - ply       : lex/yacc jaisa
#   - ANTLR     : grammar file se multi-language parser
#   - parsimonious / textX / Arpeggio : PEG based
# Lark ka ek udaharan (concept):
#   grammar = r'''
#     ?start: sum
#     ?sum: product | sum "+" product -> add
#     ?product: atom | product "*" atom -> mul
#     ?atom: NUMBER -> num | "(" sum ")"
#     %import common.NUMBER
#   '''
#   tree = Lark(grammar).parse("2+3*4")      # parse tree
#   class Calc(Transformer): ...             # tree par interpret (Visitor/Interpreter)
# Parser generator parsing sambhalta; Interpreter pattern (AST ka evaluate) tumhara.


# ============================================================
# 5. Real-world examples
# ============================================================

# ------------------------------------------------------------
# 5.1 Expression evaluators / calculators
# ------------------------------------------------------------
# 3.3 (ArithParser) aur 4.2 (safe_eval) me. Real: Excel formulas, spreadsheet cells, Grafana/Prometheus query
# expressions, SQL WHERE, Python `simpleeval` library, scientific calculators, game damage formulas ("atk * 1.5 - def").
damage = safe_eval("atk * 1.5 - defense", atk=40, defense=10)
print(damage)                                          # Output: 50.0
# Designer ne formula config me likha; game code me koi if-elif nahi.

# ------------------------------------------------------------
# 5.2 Rule engines (discount, eligibility)
# ------------------------------------------------------------
# Business rules DB/YAML me: (condition string, action). Engine har rule ko parse karke order se chalata.
DISCOUNT_RULES = [
    ("cart_total >= 5000 and is_member", 20),
    ("cart_total >= 5000", 10),
    ("is_member and items >= 3", 5),
]
compiled_rules = [(parse_rule(cond), pct) for cond, pct in DISCOUNT_RULES]

def best_discount(ctx):
    return max((pct for rule, pct in compiled_rules if rule.interpret(ctx)), default=0)

print(best_discount({"cart_total": 6000, "is_member": True, "items": 5}))     # Output: 20
print(best_discount({"cart_total": 6000, "is_member": False, "items": 5}))    # Output: 10
print(best_discount({"cart_total": 900, "is_member": True, "items": 4}))      # Output: 5
print(best_discount({"cart_total": 900, "is_member": False, "items": 1}))     # Output: 0
# Naya rule = ek string row (marketing team DB me daale): code deploy nahi. (Drools, Easy Rules, business rule engines.)

# ------------------------------------------------------------
# 5.3 Query DSL (filter string, Django Q jaisa)
# ------------------------------------------------------------
# (a) filter string: list of dicts par "price > 100 and category == 'book'"
products = [
    {"name": "novel", "price": 250, "category": "book"},
    {"name": "pen", "price": 20, "category": "stationery"},
    {"name": "atlas", "price": 900, "category": "book"},
    {"name": "laptop", "price": 55000, "category": "electronics"},
]

def where(rows, expr):
    rule = parse_rule(expr)
    return [r["name"] for r in rows if rule.interpret(r)]

print(where(products, "price > 100 and category == 'book'"))            # Output: ['novel', 'atlas']
print(where(products, "category == 'book' or price > 10000"))           # Output: ['novel', 'atlas', 'laptop']
print(where(products, "not (price > 100)"))                             # Output: ['pen']

# (b) Q objects: Python operators (& | ~) se expression tree banana (Django ORM jaisa): Interpreter + operator overloading
class Q:
    LOOKUPS = {"gte": operator.ge, "lte": operator.le, "gt": operator.gt, "lt": operator.lt, "eq": operator.eq}
    def __init__(self, **kw): self.kw = kw
    def interpret(self, row):
        for key, expected in self.kw.items():
            field, _, lookup = key.partition("__")
            if not self.LOOKUPS.get(lookup or "eq")(row[field], expected):
                return False
        return True
    def __and__(self, other): return QAnd(self, other)
    def __or__(self, other): return QOr(self, other)
    def __invert__(self): return QNot(self)

class QAnd(Q):
    def __init__(self, a, b): self.a, self.b = a, b
    def interpret(self, row): return self.a.interpret(row) and self.b.interpret(row)
class QOr(Q):
    def __init__(self, a, b): self.a, self.b = a, b
    def interpret(self, row): return self.a.interpret(row) or self.b.interpret(row)
class QNot(Q):
    def __init__(self, a): self.a = a
    def interpret(self, row): return not self.a.interpret(row)

query = (Q(price__gte=100) & Q(category="book")) | ~Q(price__lt=50000) 
print([p["name"] for p in products if query.interpret(p)])              # Output: ['novel', 'atlas', 'laptop']
# Django: Book.objects.filter(Q(price__gte=100) & Q(category="book") | ~Q(...)): SQL me compile hota; yahan python me interpret.

# ------------------------------------------------------------
# 5.4 Template engine ({{ var|filter }})
# ------------------------------------------------------------
# Template ek bhasha hai: text + {{ expression }}. Engine usse interpret karke output banata. (Jinja2, Django templates)
FILTERS = {"upper": str.upper, "lower": str.lower, "title": str.title, "len": len}
TAG = re.compile(r"\{\{\s*([\w.]+)\s*(?:\|\s*(\w+)\s*)?\}\}")

def render(template, ctx):
    def replace(m):
        path, filt = m.group(1), m.group(2)
        value = ctx
        for part in path.split("."):                    # dotted lookup: user.name
            value = value[part] if isinstance(value, dict) else getattr(value, part)
        if filt:
            if filt not in FILTERS:
                raise ValueError(f"unknown filter '{filt}'")
            value = FILTERS[filt](value)
        return str(value)
    return TAG.sub(replace, template)

print(render("Hello {{ user.name|title }}! You have {{ items|len }} items, city: {{ city|upper }}.",
             {"user": {"name": "amit kumar"}, "items": [1, 2, 3], "city": "delhi"}))
# Output: Hello Amit Kumar! You have 3 items, city: DELHI.
try:
    render("{{ x|reverse }}", {"x": "a"})
except ValueError as e:
    print(e)                                            # Output: unknown filter 'reverse'
# Real Jinja2 me tag/if/for/macros + autoescape: poora grammar, lexer, parser, AST (Composite) aur compile/interpret.

# ------------------------------------------------------------
# 5.5 Aur jagah jahan Interpreter dikhta hai
# ------------------------------------------------------------
#   - Language runtimes: Python bytecode VM, JS engines, Lua, shell interpreters (bash), Forth, Brainf*** interpreters
#   - Query/DSLs: SQL engines (parser -> plan -> execute), GraphQL, Elasticsearch query DSL, Django Q/ORM expressions,
#                 jq, XPath/CSS selectors, regex engines, glob patterns (fnmatch), cron expressions
#   - Config/data languages: JSON/YAML/TOML parsers, INI, Dockerfile/Makefile interpreters, Terraform HCL
#   - Rules/business: rule engines, access policy languages (AWS IAM, OPA Rego), feature-flag targeting rules,
#                     pricing/discount/eligibility rules, fraud rules
#   - Math/spreadsheets: calculators, Excel formulas, SymPy, expression libraries (simpleeval, numexpr)
#   - Templates: Jinja2, Django templates, Mustache, string.Template
#   - Commands/scripting: game scripting (Lua), robot/Turtle commands, chat bot command parsers, macro languages,
#                         build tools, CI YAML pipelines
#   - Python std lib: re, shlex, string.Template, ast.literal_eval, configparser, tomllib, json, argparse (CLI grammar),
#                     fnmatch, glob, email header parsing, urllib.parse, format-spec mini-language (str.format)
#
# format-spec mini-language (asli): f"{value:>10.2f}" ek chhoti bhasha jise Python interpret karta
print(f"{3.14159:>10.2f}|{42:08b}|{1234567:,}")        # Output:       3.14|00101010|1,234,567
# fnmatch / glob patterns: "*.py", "data_??.csv"
import fnmatch
print(fnmatch.filter(["a.py", "b.txt", "data_01.csv", "data_1.csv"], "data_??.csv"))      # Output: ['data_01.csv']
# cron expression ("*/15 9-17 * * 1-5") ek DSL hai: scheduler us ka interpreter.


# ============================================================
# 6. Interpreter vs Visitor vs Composite vs Strategy
# ============================================================

# | Point          | Interpreter                                  | Visitor                                   | Composite                        | Strategy                 |
# |----------------|----------------------------------------------|-------------------------------------------|----------------------------------|--------------------------|
# | Maqsad         | Chhoti bhasha ke sentence ka matlab nikalna  | Tree par naye OPERATIONS (bahar se)       | Tree structure (part-whole)      | Algorithm swap           |
# | Operation kahan| Har node ke andar (interpret())              | Alag Visitor class me                     | Component ke methods             | Strategy object me       |
# | Naya node type | Aasan (nayi class)                           | Mushkil (sab visitors)                    | Aasan                            | n/a                      |
# | Naya operation | Mushkil (sab nodes me interpret jaisa naya method) | Aasan (nayi visitor)                | Mushkil                          | Aasan                    |
# | Grammar        | Haan (rule = class)                          | Nahi zaruri                               | Nahi                             | Nahi                     |
# | Example        | Rule engine, calculator, DSL                 | AST passes (print/optimize)               | File system, UI widgets          | sorted(key=)             |
#
# Ek line: Interpreter = "bhasha ka har rule ek class, tree evaluate". Visitor = "tree par alag-alag operations bahar se".
# Interpreter ka AST Composite hai; ek hi AST par kai operations (eval, print, optimize, type-check) chahiye to
# nodes me interpret() ke saath Visitor (ya singledispatch) lagao (file 55).
#
# Interpreter vs bade parsers: Interpreter pattern CHHOTI, SIMPLE grammar ke liye. Bahut badi/complex bhasha ke liye:
# parser generator (lark/ANTLR) + AST + (Visitor/transformer). Class-per-rule bade grammar me classes ka dher.

# Same tree par do operations: eval (interpret) aur print (alag operation): Interpreter me print ke liye __repr__
# (har node me); naya operation (optimize) ke liye node classes badalni padti. Visitor se bahar:
class Optimizer:                                         # visitor-jaisa: constants fold
    def run(self, node):
        if isinstance(node, BinOp):
            l, r = self.run(node.l), self.run(node.r)
            if isinstance(l, Num) and isinstance(r, Num):
                return Num(ARITH[node.op](l.v, r.v))
            return BinOp(node.op, l, r)
        if isinstance(node, Neg):
            e = self.run(node.e)
            return Num(-e.v) if isinstance(e, Num) else Neg(e)
        return node

expr_tree = ArithParser("2 * 3 + x * (4 - 1)").parse()
print(expr_tree, "->", Optimizer().run(expr_tree))     # Output: ((2 * 3) + (x * (4 - 1))) -> (6 + (x * 3))


# ============================================================
# 7. Pitfalls (precedence, error messages, performance, security)
# ============================================================

# --- 7.1 Operator precedence / associativity galat ---
# "10 - 4 - 3" = (10-4)-3 = 3 (left-assoc), 10-(4-3) = 9 galat. Parser me left-associative loop (while) use karo (3.3),
# recursion se right-assoc ban jata. Power (2 ** 3 ** 2) right-assoc hota: grammar me alag rule.
print(calc("10 - 4 - 3"))                              # Output: 3
print(calc("2 + 3 * 4 - 5"))                           # Output: 9

# --- 7.2 Left recursion = infinite recursion ---
# Grammar `expr ::= expr "+" term | term` ko seedha recursive-descent karo to expr() khud ko bina kuch khaye bulata:
# infinite recursion. Fix: loop (term ("+" term)*) jaisa (3.3).
class BadParser:
    def expr(self):
        left = self.expr()                              # left recursion
        return left
try:
    BadParser().expr()
except RecursionError:
    print("RecursionError: left recursion")            # Output: RecursionError: left recursion

# --- 7.3 Achhe error messages (position) ---
# Parser ko position batani chahiye (3.2: "position 8: ')' chahiye"). Line/column aur source snippet user ke liye madadgaar.

# --- 7.4 Performance: baar-baar parse mat karo ---
# Rule ek baar parse (compile), baar-baar interpret (5.2 me compiled_rules). Badi bhasha ke liye bytecode/closure compile.
import time
text_rule = "age >= 18 and country == 'IN' and vip"
t0 = time.perf_counter()
for _ in range(300): parse_rule(text_rule).interpret({"age": 20, "country": "IN", "vip": True})
parse_every_time = time.perf_counter() - t0
compiled_once = parse_rule(text_rule)
t0 = time.perf_counter()
for _ in range(300): compiled_once.interpret({"age": 20, "country": "IN", "vip": True})
interpret_only = time.perf_counter() - t0
print(interpret_only < parse_every_time)               # Output: True     (parse ek baar: tez)

# --- 7.5 Security ---
# Sirf whitelisted nodes (4.2), eval/exec kabhi nahi, recursion/size/time limit (tree depth, rule length, timeout)
# taaki DoS na ho ("((((((...1)))))))" 100000 baar).
huge = "(" * 3000 + "1" + ")" * 3000
try:
    ArithParser(huge).parse()
except RecursionError:
    print("RecursionError: bahut gehra input (limit lagao)")      # Output: RecursionError: bahut gehra input (limit lagao)

# --- 7.6 Grammar bada ho gaya (50 rules = 50 classes) ---
# Interpreter pattern ka asli nuksan: bade grammar me class explosion, maintenance mushkil. Tab parser generator.

# --- 7.7 Evaluation order / short-circuit ---
# And/Or me short-circuit (python `and`/`or`): doosre operand me side effect/error ho to pehla false hone par chalta hi nahi.
print(parse_rule("false and boom").interpret({}))      # Output: False       (boom variable kabhi evaluate hi nahi hua)
print(parse_rule("true or boom").interpret({}))        # Output: True


# ============================================================
# 8. UML diagram
# ============================================================

#      +----------+   builds   +------------------------+        +-----------+
#      |  Client  |----------->| <<interface>>          |        |  Context  |
#      +----------+            | AbstractExpression     |<-------| (variables|
#                              +------------------------+  uses  |  input)   |
#                              | + interpret(context)   |        +-----------+
#                              +------------------------+
#                                 ^                  ^
#                      +----------+                  +------------+
#               +------------------+          +----------------------+
#               | TerminalExpression|         | NonTerminalExpression|<>---+ expressions
#               +------------------+          +----------------------+     | (children)
#               | + interpret(ctx) |          | - exprs: Expression  |-----+
#               +------------------+          | + interpret(ctx):    |
#                                             |   combine(children)  |
#                                             +----------------------+
#
#      Sentence = tree (Composite): root.interpret(context) -> recursion -> result
#
# Mermaid:
mermaid_interpreter = """
classDiagram
    class AbstractExpression {
        <<interface>>
        +interpret(context)
    }
    class TerminalExpression {
        +interpret(context)
    }
    class NonTerminalExpression {
        -children: AbstractExpression[]
        +interpret(context)
    }
    class Context {
        +variables
    }
    class Client
    AbstractExpression <|.. TerminalExpression
    AbstractExpression <|.. NonTerminalExpression
    NonTerminalExpression o--> "1..*" AbstractExpression : children
    Client ..> AbstractExpression : builds tree / interpret
    AbstractExpression ..> Context : reads
"""
print(mermaid_interpreter.strip().splitlines()[0])      # Output: classDiagram

# Flow:  text -> tokens -> parser -> AST (Terminal + NonTerminal tree) -> root.interpret(context)
#        NonTerminal.interpret -> child.interpret ... -> Terminal.interpret (patta: value) -> combine -> result


# ============================================================
# 9. Fayde-Nuksan, kab use karein / kab nahi
# ============================================================

# --- Fayde ---
#   1. Grammar ka seedha mapping: har rule ek class: samajhna aur badalna aasan (chhoti bhasha)
#   2. Naya rule/node type aasan (nayi class), purana code safe (OCP, types ke liye)
#   3. Rules DATA ban jate (string/DB/config): code deploy ke bina badlav
#   4. Safe: eval/exec ki jagah controlled interpreter (whitelist)
#   5. AST (Composite) par print/validate/optimize jaise operations bhi (Visitor se)
#   6. Testing: har node/rule ko alag test
#   7. Domain experts ko apni bhasha (DSL) me likhne dena
#
# --- Nuksan ---
#   1. Bade grammar me class explosion (har rule ek class): maintenance mushkil
#   2. Performance: AST walk (har baar recursion) compiled code se dheema
#   3. Parser alag banana padta (GoF parsing nahi deta): tokenizer, precedence, errors, recovery
#   4. Left recursion/precedence/associativity ke bugs
#   5. Naya OPERATION (print, optimize, type-check) har node me ya Visitor chahiye
#   6. Error reporting (position, message) khud likhna
#   7. Security: limit (depth/size/time) na rakho to DoS; eval kabhi nahi
#
# --- Kab USE karein ---
#   [ok] Chhoti, simple grammar ki bhasha (rules, filters, formulas, commands) jo baar-baar evaluate hoti
#   [ok] Rules/expressions config/DB/user se aate hain (code me hard-code nahi)
#   [ok] Safe evaluation chahiye (eval ki jagah)
#   [ok] Grammar ke rules ko classes me seedha map karna aasan lage
#
# --- Kab NAHI karein ---
#   [x] Badi/complex bhasha (SQL, full programming language) -> parser generator (lark/ANTLR) + AST visitors
#   [x] Sirf literal data parse karna (JSON, TOML) -> json/tomllib/ast.literal_eval
#   [x] Performance-critical (million evaluations) -> compile (closures/bytecode), numexpr, ya native code
#   [x] Rules bahut kam aur fixed -> seedha if/else ya Strategy
#   [x] Python hi expression likhwana hai aur source trusted hai -> seedha function/lambda
#   [x] Existing library kaafi (jinja2, simpleeval, json logic, pandas.eval, regex)


# ============================================================
# 10. Common galtiyan aur Interview Q&A
# ============================================================

# Galtiyan:
#   1. Untrusted string par eval()/exec() (security hole): apna parser ya ast whitelist
#   2. Parser ko Interpreter pattern ka hissa samajhna (GoF parsing nahi batata; alag zarurat)
#   3. Precedence/associativity galat (10-4-3 ko 9 nikalna): left-assoc loop, grammar levels (expr/term/factor)
#   4. Left recursion (expr ::= expr + term) ko seedha code karna (infinite recursion): loop me badlo
#   5. Har baar string parse karna (slow): ek baar parse, baar-baar interpret
#   6. Error messages bina position ke (debug mushkil)
#   7. Bade grammar ke liye hand-written classes ka dher (parser generator use karo)
#   8. Depth/size limit na lagana (DoS: gehra nesting, bada input)
#   9. Short-circuit semantics bhool jana (and/or me side effect/errors)
#  10. Context (variables) global dict bana dena (concurrency/test): har interpret par alag context
#  11. Interpreter aur Visitor ko ek samajhna (operation node ke andar vs bahar)
#  12. Chhoti si cheez (2 rules) ke liye poora DSL (over-engineering)
#
# Interview Q&A:
#   Q1. Interpreter pattern kya hai?
#       A: Ek chhoti bhasha ke grammar ka har rule ek class (expression) banana aur sentence ko expression tree
#          me badal kar interpret() se evaluate karna.
#
#   Q2. Terminal aur NonTerminal expression?
#       A: Terminal: grammar ka patta (literal, variable): seedha value. NonTerminal: rule jo doosri expressions se bana
#          (And, Add): bachchon ko interpret karke combine karta.
#
#   Q3. Interpreter kab use karte hain?
#       A: Chhoti, simple grammar jo baar-baar evaluate ho: rule engines, filters, calculators, config DSL, commands.
#          Badi bhasha ke liye parser generator.
#
#   Q4. Interpreter aur Composite me rishta?
#       A: Expression tree Composite hai: NonTerminal composite, Terminal leaf; interpret() recursion.
#
#   Q5. Interpreter aur Visitor me farak?
#       A: Interpreter me operation (interpret) har node class ke andar. Visitor me operation alag class me (kai
#          operations ek tree par). Kai operations (eval, print, optimize) chahiye to Visitor.
#
#   Q6. eval() kyun khatarnak? Alternative?
#       A: Arbitrary code chalata (injection). Alternative: ast.literal_eval (literals), ast whitelist evaluator,
#          apna parser+interpreter, simpleeval library.
#
#   Q7. Parser aur Interpreter me farak?
#       A: Parser text ko AST banata (syntax). Interpreter AST ko evaluate karta (semantics). Interpreter pattern ka focus
#          AST ke evaluation par.
#
#   Q8. Recursive-descent parser kya hai? Left recursion?
#       A: Har grammar rule ka ek function. Left recursion (rule apne se shuru) infinite recursion; loop se hatate.
#
#   Q9. Real-world examples?
#       A: SQL/regex/jq engines, rule engines, Jinja2, spreadsheet formulas, Django Q, shell, config parsers, cron.
#
#   Q10. Performance kaise badhayein?
#        A: Ek baar parse/compile (closures/bytecode), caching, simple optimizations (constant folding), ya
#           numexpr/native jaisi library.
#
#   Q11. Interpreter ke nuksan?
#        A: Bade grammar me class explosion, tree-walk dheema, parser alag, precedence/error handling ka kaam,
#           security limits.
#
#   Q12. Interpreter SOLID ka kaun sa principle follow karta hai?
#        A: OCP (naya rule/node nayi class), SRP (har rule ek class); par naya operation har node badalne se OCP kamzor.


# ============================================================
# Quick Comparison
# ============================================================

# Interpreter -> chhoti bhasha: grammar rule = class, AST evaluate (interpret)
# Visitor     -> AST par alag operations bahar se
# Composite   -> AST ka structure (tree)
# Strategy    -> ek algorithm swap
# Parser gen  -> badi bhasha (lark/ANTLR)
# eval/exec   -> unsafe (untrusted par kabhi nahi)
# ast whitelist -> safe python-expression evaluator
#
# Interpreter = "sheet music padhne wala musician"


# ============================================================
# Quick Revision
# ============================================================

# Interpreter
#     -> chhoti bhasha ka grammar -> expression classes -> AST -> interpret(context)
#
# Participants
#     -> AbstractExpression, TerminalExpression, NonTerminalExpression, Context, Client (parser + tree)
#
# Pipeline
#     -> text -> tokenizer -> parser (recursive descent) -> AST -> root.interpret(ctx)
#
# Python
#     -> classes per rule, operator overloading (Q objects), ast whitelist evaluator, ast.literal_eval, re, shlex,
#        string.Template, tomllib, lark/pyparsing
#
# Dhyan
#     -> eval khatarnak, precedence (left-assoc loop), left recursion, error positions, parse once, depth limits
#
# Real-world
#     -> rule engines, query DSLs, calculators, template engines, SQL/regex, config languages, cron
#
# vs Visitor
#     -> operation node ke andar vs bahar
#
# Principles
#     -> OCP (naya node), SRP (rule = class)


# ============================================================
# Easy Memory Trick
# ============================================================

# Interpreter    -> "SHEET MUSIC PADHNE WALA MUSICIAN"
# Grammar        -> "HAR RULE EK CLASS"
# Terminal       -> "PATTA (value)"
# NonTerminal    -> "DAAL (bachchon ko combine)"
# eval()         -> "KHATARNAK: apna parser ya ast whitelist"
# Parser         -> "TEXT -> TREE (Interpreter: TREE -> VALUE)"
# Left recursion -> "LOOP SE HATAO"
# Parse once     -> "EK BAAR PARSE, BAAR-BAAR INTERPRET"
