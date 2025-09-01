# CNF Converter and Tseitin Encoding  

Author: Miguel Mercado  

This repository has two small Python scripts to work with propositional logic formulas and convert them into Conjunctive Normal Form (CNF).  

The grammar that we are using is the one from the assignment:  


F ::= p | -F | F & F | F v F | F -> F | F <-> F




# Files included
- cnf.py: converts formulas into CNF using the classical method. This can make the formula grow a lot in size.  
- tseitin.py: converts formulas using Tseitin encoding, which introduces new variables but keeps the formula size polynomial.  
- README.md: this file.  



# Environment and Tools
- Operating System: Windows 11 (tested here)  
- Python version: 3.11  
- Interpreter: standard Python  
- Extra libraries: none, just the built-in ones (re, sys, typing)  



# Important note about input format
When writing formulas it is better to add spaces and parentheses so the parser does not confuse things.  

For example, instead of writing:  

(A->B)vC


you should write:  

( A -> B ) v C


Same for more complex formulas like:  

-( A & B ) -> ( C v D )


If you forget the spaces, sometimes the program will still work, but other times it will read something like vC as if it was a single variable.  



# Instructions for Running

# CNF Standard Conversion
To translate a formula using the standard method:  

python cnf.py "( A -> B ) v C"


It will print the CNF clauses. If you run it with no arguments, it will ask you to type a formula.  

# Tseitin Encoding
To use Tseitin transformation:  

python tseitin.py "( A -> B ) v C"


It will print:  
- The original AST (the parsed formula)  
- A list of auxiliary variables (p1, p2, …) and what they represent  
- The CNF clauses, one per line  


# Explanation of the Solution

# cnf.py  
Uses the usual step-by-step rules:  
1. Replace equivalences <->  
2. Replace implications ->  
3. Push negations inwards using De Morgan’s laws  
4. Distribute ORs over ANDs to reach CNF  

This produces the exact CNF, but sometimes it explodes in size.  

# tseitin.py  
This one uses Tseitin encoding.  
- Each subformula gets a new variable  
- Clauses are added to link the variable with its subformula  
- At the end, the top variable is forced to be true  

The result is equisatisfiable with the original formula, but usually much smaller.  


# References
- Mordechai Ben-Ari, Mathematical Logic for Computer Science, Springer, 2012  
- Class notes and some online tutorials about CNF and Tseitin  
- Python official docs: https://docs.python.org/3/  
