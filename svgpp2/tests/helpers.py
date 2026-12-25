'''
Helper functions for test case usage.
'''

import math
import sys

if sys.flags.optimize:
    raise AssertionError('svgpp2 tests use assert, run without -O')

def _assertNumNear(a: float, b: float, /, *, tol: float = 1e-15):
    '''
    Wrapper for math.isclose which passes tol for both relative and absolute.

    This is reasonable for most testing. Everything is based on simple math
    calculations whose accuracy is at machine precision or dependent on library
    math functions.
    '''
    assert math.isclose(a,b,rel_tol=tol,abs_tol=tol), \
        f'{a!r} and {b!r} are not near with tol={tol!r}'

def _assertNumClose(a: float, b: float, /, *, relTol: float = 1e-15, absTol: float = 0.0):
    '''
    Wrapper for math.isclose with both relative and absolute tolerances.

    If testing at tiny scale, this should be used instead.
    '''
    assert math.isclose(a,b,rel_tol=relTol,abs_tol=absTol), \
        f'{a!r} and {b!r} are not close with relTol={relTol!r} and absTol={absTol!r}'
