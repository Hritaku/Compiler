# Simple & Powerful Programming Language Specification

Simple & Powerful Programming Language Specification

---

Overview

This language is designed to be minimal, beginner-friendly, and powerful. It uses dynamic typing, a

clean line-based syntax, and readable structure.

---

1. No Data Types (Dynamic Typing)

Use `var` to declare any variable.

var x

var y = 10

---

2. Line-Based Termination

Each line is considered a separate statement.

No `;` or termination character is required.

---

3. Printing Output

print textVar             // prints variable if it exists, else prints text

print "Hello"             // prints string





print x, y, "done"        // joins values with comma

println                   // prints with newline at the end

To force interpret as a variable inside text, use:

print $[variableName]

---

4. Case Sensitivity

All variable names and keywords are case-sensitive.

---

5. Functions

fn myFunction(a, b)

BEGIN

    // content

    RETURN result

END

---

6. Blocks

Use BEGIN and END to define code blocks instead of {}

---





7. Comments

Single-line comment:

COMMENT this is a comment

Multi-line comment:

COMMENT BEGIN

multiple lines

COMMENT END

---

8. Arithmetic

Supports BODMAS precedence

+, -, *, /, %, ()

---

9. Loops

Range loop:

LOOP var i=0, 10, 1

BEGIN

    // content

END

Array or string loop:

LOOP var ch=strVar, 0, 5, 1

BEGIN





    // content

END

Identifier-based loop:

LOOP var i=someIndex, 100, 2

BEGIN

    // content

END

---

10. Conditionals

IF condition

BEGIN

    // content

END

ELSE IF otherCondition

BEGIN

    // content

END

ELSE

BEGIN

    // content

END

---





11. Logical Operators

NOT, AND, OR, XOR

---

12. Loop Control

NEXT -> continue

MOVEOUT -> break

---

13. Boolean Values

TRUE, FALSE

---

14. Arrays

var arr = [1, 2, 3]          // 1D static

var arr = [[1, 2], [3, 4]]   // 2D static

var arr[5]                   // 1D dynamic (default 0)

var arr[2][3]                // 2D dynamic (default 0)

Access values:

arr[0]

arr[1][1]

---





15. Variable Scope

Variables follow block scope.

Defined variables inside a BEGIN-END block are not accessible outside.

---

16. Input Handling

Read single/multiple variables:

READ x

READ a, b

Read array:

READ arr         // fills entire array

READ arr(3)      // takes 3 values only

---

This specification is clean and concise, making the language ideal for education, scripting, or rapid

prototyping.

