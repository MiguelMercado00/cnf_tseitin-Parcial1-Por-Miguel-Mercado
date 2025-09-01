import re
import sys
from typing import List, Optional


# AST and Parser (same grammar as cnf.py)
TOKEN_RE = re.compile(r'[A-Za-z][A-Za-z0-9_]*|->|<->|[()&v-]')

class Node:
    __slots__ = ("op", "left", "right")
    def __init__(self, op: str, left: Optional["Node"] = None, right: Optional["Node"] = None):
        self.op = op
        self.left = left
        self.right = right
    def __repr__(self):
        return self.__str__()
    def __str__(self):
        if self.op in {"&", "v", "->", "<->"}:
            return f"({self.left} {self.op} {self.right})"
        elif self.op == "-":
            return f"-{self.left}"
        else:
            return self.op

def tokenize(expr: str):
    tokens = re.findall(r'->|<->|[()&v-]|[A-Za-z][A-Za-z0-9_]*', expr)
    if not tokens:
        raise ValueError("Empty or invalid formula.")
    return tokens


def parse(tokens: List[str]) -> Node:
    pos = 0
    def peek():
        nonlocal pos
        return tokens[pos] if pos < len(tokens) else None
    def consume(tok=None):
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("Unexpected end of input")
        t = tokens[pos]
        if tok is not None and t != tok:
            raise ValueError(f"Expected {tok}, got {t}")
        pos += 1
        return t
    def parse_equiv():
        node = parse_impl()
        while peek() == "<->":
            consume("<->")
            right = parse_impl()
            node = Node("<->", node, right)
        return node
    def parse_impl():
        node = parse_or()
        while peek() == "->":
            consume("->")
            right = parse_or()
            node = Node("->", node, right)
        return node
    def parse_or():
        node = parse_and()
        while peek() == "v":
            consume("v")
            right = parse_and()
            node = Node("v", node, right)
        return node
    def parse_and():
        node = parse_not()
        while peek() == "&":
            consume("&")
            right = parse_not()
            node = Node("&", node, right)
        return node
    def parse_not():
        if peek() == "-":
            consume("-")
            return Node("-", parse_not())
        elif peek() == "(":
            consume("(")
            node = parse_equiv()
            consume(")")
            return node
        else:
            t = peek()
            if t is None:
                raise ValueError("Unexpected end where variable expected")
            consume()
            return Node(t)
    root = parse_equiv()
    if pos != len(tokens):
        raise ValueError(f"Unexpected trailing tokens: {tokens[pos:]}")
    return root


# Tseitin encoder
class TseitinEncoder:
    def __init__(self):
        self.counter = 1
        self.clauses = []  # list of clauses, each clause is list[str] of literals
        self.mapping = {}  # map Node -> auxiliary var name
        self.pretty = {}   # map aux var -> readable subformula

    def new_var(self):
        v = f"p{self.counter}"
        self.counter += 1
        return v

    def encode(self, node: Node) -> str:
        if node.op not in {"&", "v", "->", "<->", "-"}:  # atomic variable
            return node.op

        if node in self.mapping:
            return self.mapping[node]

        v = self.new_var()
        self.mapping[node] = v
        # Keep a readable mapping for output
        self.pretty[v] = str(node)

        if node.op == "-":
            x = self.encode(node.left)
            self.clauses.append([f"-{v}", f"-{x}"])
            self.clauses.append([v, x])

        elif node.op == "&":
            x = self.encode(node.left)
            y = self.encode(node.right)
            self.clauses.append([f"-{v}", x])
            self.clauses.append([f"-{v}", y])
            self.clauses.append([f"-{x}", f"-{y}", v])

        elif node.op == "v":
            x = self.encode(node.left)
            y = self.encode(node.right)
            self.clauses.append([f"-{x}", v])
            self.clauses.append([f"-{y}", v])
            self.clauses.append([f"-{v}", x, y])

        elif node.op == "->":
            x = self.encode(node.left)
            y = self.encode(node.right)
            self.clauses.append([x, v])
            self.clauses.append([f"-{y}", v])
            self.clauses.append([f"-{v}", f"-{x}", y])

        elif node.op == "<->":
            x = self.encode(node.left)
            y = self.encode(node.right)
            a = self.new_var()
            b = self.new_var()
            # Pretty names for the two implications inside equivalence
            self.pretty[a] = f"({node.left} -> {node.right})"
            self.pretty[b] = f"({node.right} -> {node.left})"
            self.clauses.append([x, a])
            self.clauses.append([f"-{y}", a])
            self.clauses.append([f"-{a}", f"-{x}", y])
            self.clauses.append([y, b])
            self.clauses.append([f"-{x}", b])
            self.clauses.append([f"-{b}", f"-{y}", x])
            self.clauses.append([f"-{v}", a])
            self.clauses.append([f"-{v}", b])
            self.clauses.append([f"-{a}", f"-{b}", v])

        return v

    def get_cnf(self, node: Node) -> List[List[str]]:
        top = self.encode(node)
        self.clauses.append([top])  # enforce formula truth
        return self.clauses


# CLI and pretty printing
def pretty_print_clauses(encoder: TseitinEncoder, clauses: List[List[str]]):
    print("Auxiliary variables mapping:")
    # Print all aux variables in order p1, p2, ... with their readable formula
    for var in sorted(encoder.pretty.keys(), key=lambda s: (len(s), s)):
        print(f"{var} ≡ {encoder.pretty[var]}")

    print("CNF clauses:")
    for i, c in enumerate(clauses, 1):
        print(f"{i}. (" + " v ".join(c) + ")")

def main():
    if len(sys.argv) > 1:
        formula = " ".join(sys.argv[1:])
    else:
        formula = input("Formula: ").strip()
    tokens = tokenize(formula)
    tree = parse(tokens)
    encoder = TseitinEncoder()
    clauses = encoder.get_cnf(tree)
    print("Original:", tree)
    pretty_print_clauses(encoder, clauses)

if __name__ == "__main__":
    main()
