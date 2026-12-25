'''
Tests for Affine2.
'''

from .helpers import (
    _assertNumNear,
    _assertNumClose,
    _assertVecNear,
    _assertVecClose,
    _assertAffineNear,
    _assertAffineClose
)

from svgpp2 import Affine2
from svgpp2 import Vec2

import copy
import math
import pickle
import pytest

class TestInit:
    # __init__

    def testDefaultCtor(self):
        pass

    def testCtorVecs(self):
        pass

    def testCtorPairs(self):
        # vector pairs
        pass

    def testCtorSequence(self):
        # 6 numbers
        pass

    def testCtorAffine(self):
        pass

    def testCtorTypeError(self):
        pass

    def testCtorValueError(self):
        pass

    def testCtorNone(self):
        pass

class TestImmutable:
    # __setattr__, __delattr__

    def testSetAttr(self):
        pass

    def testDelAttr(self):
        pass

    def testBadAttr(self):
        pass

class TestBasics:
    # __getattr__ (.xAxis, .yAxis, .origin)
    # __repr__, __str__, __eq__, __ne__
    # __hash__, __bool__

    def testAttrs(self):
        pass

class TestCopy:
    # __copy__, __deepcopy__, copy
    pass

class TestPickle:
    # __reduce__
    pass

class TestApply:
    # apply, __call__
    pass

class TestDeterminant:
    # determinant
    pass

class TestIsSingular:
    # isSingular
    pass

class TestInverse:
    # inverse
    pass

class TestIsUniform:
    # isUniform
    pass

class TestCompose:
    # compose
    pass

class TestFactories:
    # fromBasis, translate, scale, rotateRad, rotateDeg,
    # skewXRad, skewXDeg, skewYRad, skewYDeg
    pass
