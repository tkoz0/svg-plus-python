'''
Tests for Affine2.
'''

from .helpers import _testNumNear, _testNumClose
from .test_vec2 import _testVecNear, _testVecClose

from svgpp2.affine2 import Affine2
from svgpp2.vec2 import Vec2

import copy
import math
import pickle
import pytest

def _testAffineNear(calc: Affine2, expected: Affine2, tol = 1e-15):
    '''
    Check that Affine2 vectors are near to what tests should expect.
    Uses math.isclose with provided tolerance for relative and absolute error.
    '''
    _testVecNear(calc.xAxis,expected.xAxis,tol)
    _testVecNear(calc.yAxis,expected.yAxis,tol)
    _testVecNear(calc.origin,expected.origin,tol)

def _testAffineClose(calc: Affine2, expected: Affine2, relTol = 1e-15, absTol = 0.0):
    '''
    Check that Affine2 vectors are close to what tests should expect.
    Uses math.isclose with provided relative and absolute tolerance.
    '''
    _testVecClose(calc.xAxis,expected.xAxis,relTol,absTol)
    _testVecClose(calc.yAxis,expected.yAxis,relTol,absTol)
    _testVecClose(calc.origin,expected.origin,relTol,absTol)
