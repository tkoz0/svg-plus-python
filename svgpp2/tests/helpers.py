'''
Helper functions for test case usage.
'''

import math

def _testNumNear(a: float, b: float, tol = 1e-15):
    '''
    Wrapper for math.isclose which passes tol for both relative and absolute.

    This is reasonable for most testing. Everything is based on simple math
    calculations whose accuracy is at machine precision or dependent on library
    math functions.
    '''
    assert math.isclose(a,b,rel_tol=tol,abs_tol=tol)

def _testNumClose(a: float, b: float, relTol = 1e-15, absTol = 0.0):
    '''
    Wrapper for math.isclose with both relative and absolute tolerances.

    If testing at tiny scale, this should be used instead.
    '''
    assert math.isclose(a,b,rel_tol=relTol,abs_tol=absTol)
