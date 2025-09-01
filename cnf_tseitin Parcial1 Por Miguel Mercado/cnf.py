import re
import sys
from typing import List, Optional, Tuple, Union


# 1) AST representation
class Node:
    def __init__(self, op: str, left: Optional['Node']=None, right: Optional['Node']=None):
        self.op = op
        self.left = left
        self.right = right
    def __repr__(self):
        if self.op.isalnum():
            return self.op
        elif self.right is None:
            return f"({self.op}{self.left})"
        else:
            return f"({self.left} {self.op} {self.right})"


# 2) Tokenizer & Parser (with precedence)
TOKEN_RE = re.compile(r'[A-Za-z][A-Za-z0-9_]*|->|<->|[()&v-]')

def tokenize(formula: str) -> List[str]:
    tokens = re.findall(r'->|<->|[()&v-]|[A-Za-z][A-Za-z0-9_]*', formula)
    if not tokens:
        raise ValueError("Empty or invalid formula.")
    return tokens


def parse(tokens: List[str]) -> Node:
    pos = 0

    def parse_equiv():
        nonlocal pos
        node = parse_impl()
        while pos < len(tokens) and tokens[pos] == '<->':
            op = tokens[pos]; pos += 1
            rhs = parse_impl()
            node = Node('<->', node, rhs)
        return node

    def parse_impl():
        nonlocal pos
        node = parse_or()
        while pos < len(tokens) and tokens[pos] == '->':
            op = tokens[pos]; pos += 1
            rhs = parse_or()
            node = Node('->', node, rhs)
        return node

    def parse_or():
        nonlocal pos
        node = parse_and()
        while pos < len(tokens) and tokens[pos] == 'v':
            pos += 1
            rhs = parse_and()
            node = Node('v', node, rhs)
        return node

    def parse_and():
        nonlocal pos
        node = parse_not()
        while pos < len(tokens) and tokens[pos] == '&':
            pos += 1
            rhs = parse_not()
            node = Node('&', node, rhs)
        return node

    def parse_not():
        nonlocal pos
        if pos < len(tokens) and tokens[pos] == '-':
            pos += 1
            return Node('-', parse_not())
        return parse_atom()

    def parse_atom():
        nonlocal pos
        if tokens[pos] == '(':
            pos += 1
            node = parse_equiv()
            if pos >= len(tokens) or tokens[pos] != ')':
                raise ValueError("Missing closing parenthesis")
            pos += 1
            return node
        elif re.match(r'[A-Za-z][A-Za-z0-9_]*', tokens[pos]):
            node = Node(tokens[pos]); pos += 1
            return node
        else:
            raise ValueError(f"Unexpected token: {tokens[pos]}")

    node = parse_equiv()
    if pos != len(tokens):
        raise ValueError(f"Unexpected trailing tokens: {' '.join(tokens[pos:])}")
    return node


# 3) CNF Conversion
def eliminate_equiv(node: Node) -> Node:
    if node.op == '<->':
        a = eliminate_equiv(node.left)
        b = eliminate_equiv(node.right)
        # (a <-> b) ≡ (a->b) & (b->a)
        return Node('&', Node('->', a, b), Node('->', b, a))
    elif node.left and node.right:
        return Node(node.op, eliminate_equiv(node.left), eliminate_equiv(node.right))
    elif node.left:
        return Node(node.op, eliminate_equiv(node.left))
    else:
        return node

def eliminate_impl(node: Node) -> Node:
    if node.op == '->':
        a = eliminate_impl(node.left)
        b = eliminate_impl(node.right)
        # (a -> b) ≡ (-a v b)
        return Node('v', Node('-', a), b)
    elif node.left and node.right:
        return Node(node.op, eliminate_impl(node.left), eliminate_impl(node.right))
    elif node.left:
        return Node(node.op, eliminate_impl(node.left))
    else:
        return node

def push_neg(node: Node) -> Node:
    if node.op == '-':
        child = node.left
        if child.op == '-':
            return push_neg(child.left)
        elif child.op == 'v':
            return Node('&', push_neg(Node('-', child.left)), push_neg(Node('-', child.right)))
        elif child.op == '&':
            return Node('v', push_neg(Node('-', child.left)), push_neg(Node('-', child.right)))
        else:
            return Node('-', push_neg(child))
    elif node.left and node.right:
        return Node(node.op, push_neg(node.left), push_neg(node.right))
    elif node.left:
        return Node(node.op, push_neg(node.left))
    else:
        return node

def distribute(node: Node) -> Node:
    if node.op == 'v':
        A = distribute(node.left)
        B = distribute(node.right)
        if A.op == '&':
            return Node('&', distribute(Node('v', A.left, B)), distribute(Node('v', A.right, B)))
        elif B.op == '&':
            return Node('&', distribute(Node('v', A, B.left)), distribute(Node('v', A, B.right)))
        else:
            return Node('v', A, B)
    elif node.op in ('&',):
        return Node('&', distribute(node.left), distribute(node.right))
    elif node.op in ('-',):
        return Node('-', distribute(node.left))
    else:
        return node


# 4) CNF printer (clauses)
def to_cnf(node: Node) -> Node:
    node = eliminate_equiv(node)
    node = eliminate_impl(node)
    node = push_neg(node)
    node = distribute(node)
    return node

def collect_clauses(node: Node):
    if node.op == '&':
        return collect_clauses(node.left) + collect_clauses(node.right)
    else:
        return [collect_literals(node)]

def collect_literals(node: Node):
    if node.op == 'v':
        return collect_literals(node.left) + collect_literals(node.right)
    elif node.op == '-':
        return ['-' + str(node.left)]
    else:
        return [str(node)]

# 5) Main
def main():
    if len(sys.argv) > 1:
        formula = sys.argv[1]
    else:
        formula = input("Formula: ")
    tokens = tokenize(formula)
    tree = parse(tokens)
    cnf_tree = to_cnf(tree)
    clauses = collect_clauses(cnf_tree)
    print("CNF clauses:")
    for cl in clauses:
        print("(" + " v ".join(cl) + ")")

if __name__ == "__main__":
    main()
