#!/usr/bin/env python3
# Generated code from PBL Compiler

import sys
import math

# PBL runtime functions
def pbl_read(*args):
    values = input().split()
    result = []
    for i, arg in enumerate(args):
        if i >= len(values):
            raise RuntimeError("Not enough input values")
        if isinstance(arg, bool):
            result.append(values[i].lower() == "true")
        elif isinstance(arg, int):
            result.append(int(values[i]))
        elif isinstance(arg, float):
            result.append(float(values[i]))
        elif isinstance(arg, str):
            result.append(values[i])
        elif isinstance(arg, list):
            # Handle array reads later
            result.append(values[i])
    return result[0] if len(result) == 1 else tuple(result)

# PBL array functions
def pbl_init_array(size, default=0):
    return [default] * size

def pbl_init_2d_array(rows, cols, default=0):
    return [[default for _ in range(cols)] for _ in range(rows)]

# PBL built-in functions
def LEN(arr):
    return len(arr)

# Main program

if __name__ == "__main__":
    x = 10
    y = 20
    z = (x + y)
    print("x =", x)
    print("y =", y)
    print("z = x + y =", z)
    return z
