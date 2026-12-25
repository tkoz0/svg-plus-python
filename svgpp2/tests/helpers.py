'''
Helper functions for test case usage.
'''

from svgpp2 import Vec2, Affine2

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

def _assertVecNear(calc: Vec2, expected: Vec2, tol = 1e-15):
    '''
    Check that Vec2 components are near to what tests should expect.
    Uses math.isclose with provided tolerance for relative and absolute.
    '''
    _assertNumNear(calc.x,expected.x,tol=tol)
    _assertNumNear(calc.y,expected.y,tol=tol)

def _assertVecClose(calc: Vec2, expected: Vec2, relTol = 1e-15, absTol = 0.0):
    '''
    Check that Vec2 components are close to what tests should expect.
    Uses math.isclose with provided relative and absolute tolerance.
    '''
    _assertNumClose(calc.x,expected.x,relTol=relTol,absTol=absTol)
    _assertNumClose(calc.y,expected.y,relTol=relTol,absTol=absTol)

def _assertAffineNear(calc: Affine2, expected: Affine2, tol = 1e-15):
    '''
    Check that Affine2 vectors are near to what tests should expect.
    Uses math.isclose with provided tolerance for relative and absolute error.
    '''
    _assertVecNear(calc.xAxis,expected.xAxis,tol)
    _assertVecNear(calc.yAxis,expected.yAxis,tol)
    _assertVecNear(calc.origin,expected.origin,tol)

def _assertAffineClose(calc: Affine2, expected: Affine2, relTol = 1e-15, absTol = 0.0):
    '''
    Check that Affine2 vectors are close to what tests should expect.
    Uses math.isclose with provided relative and absolute tolerance.
    '''
    _assertVecClose(calc.xAxis,expected.xAxis,relTol,absTol)
    _assertVecClose(calc.yAxis,expected.yAxis,relTol,absTol)
    _assertVecClose(calc.origin,expected.origin,relTol,absTol)
