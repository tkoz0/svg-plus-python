'''
Tests for helper functions.
'''

from .helpers import _assertNumNear

from svgpp2.helpers import (
    _UnsetType,
    _UNSET,
    _argFloatThrow,
    _argTolThrow,
    _argTolAndScaleThrow,
    formatNumber,
    numberFormatter,
    sincosRad,
    sincosDeg
)

import copy
import math
import pickle
import pytest
import re

_SVG_NUM_RE = re.compile(r'^-?\d+(\.\d+)?([eE][+-]?\d+)?')

class TestUnsetType:

    def testUnsetType(self):
        assert isinstance(_UNSET,_UnsetType)
        assert _UnsetType.__slots__ == ()

    def testIdentity(self):
        assert copy.copy(_UNSET) is _UNSET
        assert copy.deepcopy(_UNSET) is _UNSET
        # we should never pickle it but here is a test anyway
        assert pickle.loads(pickle.dumps(_UNSET)) is _UNSET

    def testAttributes(self):
        with pytest.raises(AttributeError):
            _UNSET.b # type:ignore
        with pytest.raises(AttributeError):
            _UNSET.a = 5 # type:ignore

    def testRepr(self):
        assert repr(_UNSET) == '<_UNSET>'

    def testSingleton(self):
        with pytest.raises(TypeError):
            _UnsetType()

class TestArgFloatThrow:

    def testTypeError(self):
        for value in (True,False,'','0','3.6','-5.8'):
            with pytest.raises(TypeError):
                _argFloatThrow(value) # type:ignore

    def testValueError(self):
        for value in (math.inf,-math.inf,math.nan):
            with pytest.raises(ValueError):
                _argFloatThrow(value)

    def testValid(self):
        for value in (0,-5,1.1,-6.0):
            result = _argFloatThrow(value)
            assert result == value
            assert type(result) is float

    # pathological size numbers
    def testOverflowError(self):
        for value in (10**400,-10**500):
            with pytest.raises(OverflowError):
                _argFloatThrow(value)

    def testZeroSign(self):
        p = _argFloatThrow(+0.0)
        n = _argFloatThrow(-0.0)
        assert p == +0.0
        assert n == -0.0
        assert math.copysign(1.0,p) == +1.0
        assert math.copysign(1.0,n) == -1.0

class TestArgTolThrow:

    def testTypeError(self):
        for tol in ('a','False','True',False,True,'0.1',''):
            with pytest.raises(TypeError):
                _argTolThrow(tol) # type:ignore

    def testValueError(self):
        for tol in (-1,-2.0,math.inf,math.nan,-math.inf,-42,-1e-6):
            with pytest.raises(ValueError):
                _argTolThrow(tol)

    def testValid(self):
        for tol in (0.0,1e-300,1e-30,1e-15,1e-9,1e-6,1e-3,1.0,1e3,1e6,-0.0,0,1,1000):
            result = _argTolThrow(tol)
            assert result == tol
            assert type(result) is float

class TestArgTolAndScaleThrow:

    def testTypeError(self):
        for tol,scale in (
            (False,'a'),
            ('b',True),
            (True,True),
            ('0','0'),
            ('','')
        ):
            with pytest.raises(TypeError):
                _argTolAndScaleThrow(tol,scale) # type:ignore

    def testValueError(self):
        for tol,scale in (
            (-0.1,0.1),
            (0.1,-0.1),
            (-1,1),
            (1,-1),
            (math.nan,1e-9),
            (1e-9,-math.inf),
            (math.inf,math.inf)
        ):
            with pytest.raises(ValueError):
                _argTolAndScaleThrow(tol,scale)

    def testValid(self):
        for tol,scale in (
            (0.0,0.0),
            (0,0),
            (1,0.3),
            (1e-9,42),
            (1e-300,1e300),
            (1e-9,1e-9),
            (1e-12,1e-9),
            (0.0,1e-6),
            (1e-12,0),
            (1,0.1)
        ):
            rTol,rScale = _argTolAndScaleThrow(tol,scale)
            assert rTol == tol
            assert rScale == scale
            assert type(rTol) is float
            assert type(rScale) is float

class TestFormatNumber:

    def testNumTypeError(self):
        for num in ('',True,False,'-5.5','0','1.0'):
            with pytest.raises(TypeError):
                formatNumber(num) # type:ignore

    def testNumValueError(self):
        for num in (math.inf,-math.inf,math.nan):
            with pytest.raises(ValueError):
                formatNumber(num)

    def testPrecTypeError(self):
        for prec in (True,False,'','1',0.1,0.5,1.0,2.0):
            with pytest.raises(TypeError):
                formatNumber(0.0,precision=prec) # type:ignore

    def testPrecValueError(self):
        for prec in (-1,-2):
            with pytest.raises(ValueError):
                formatNumber(0.0,precision=prec)

    def testRemoveZeroesTypeError(self):
        for removeZeroes in (2,3,-1.1,1.0,'','1','True','False'):
            with pytest.raises(TypeError):
                formatNumber(0.0,removeTrailingZeroes=removeZeroes) # type:ignore

    def testDefault(self):
        # default uses str(num) except -0.0 converts to +0.0
        assert formatNumber(0.0) == '0.0'
        assert formatNumber(-0.0) == '0.0'
        assert formatNumber(3.14) == '3.14'
        assert formatNumber(-0.01) == '-0.01'
        assert formatNumber(0.00009) == '9e-05'
        assert formatNumber(0.0001) == '0.0001'
        assert formatNumber(999.999) == '999.999'
        assert formatNumber(3.141592653589793) == '3.141592653589793'
        assert formatNumber(-0.000001) == '-1e-06'
        assert formatNumber(-1e-12) == '-1e-12'
        assert formatNumber(9e15) == '9000000000000000.0'
        assert formatNumber(1e16) == '1e+16'
        assert formatNumber(7) == '7.0'
        assert formatNumber(-42) == '-42.0'
        assert formatNumber(1e307) == '1e+307'
        assert formatNumber(1e-307) == '1e-307'

    def testDefaultRemoveTrailing(self):
        for num,result in (
            (0.0,'0'),
            (-0.0,'0'),
            (-9,'-9'),
            (-9.0,'-9'),
            (42.0,'42'),
            (10.0,'10'),
            (-100,'-100'),
            (4.2,'4.2'),
            (-8.1,'-8.1'),
            (3.1416,'3.1416'),
            (-42.42,'-42.42')
        ):
            assert formatNumber(num,removeTrailingZeroes=True) == result, (num,result)

    def testDefaultRemoveTrailingWithExponent(self):
        # ensure exponent zeroes are not removed
        for num,result in (
            (1e20,'1e+20'),
            (1.23e120,'1.23e+120'),
            (4.56e300,'4.56e+300'),
            (8.2e-10,'8.2e-10'),
            (5.41e-140,'5.41e-140'),
            (1e-200,'1e-200')
        ):
            assert formatNumber(num,removeTrailingZeroes=True) == result, (num,result)

    def testPrecision(self):
        assert formatNumber(5.0,precision=0) == '5'
        assert formatNumber(6.1,precision=0) == '6'
        assert formatNumber(6.9,precision=0) == '7'
        assert formatNumber(0.4,precision=0) == '0'
        assert formatNumber(-0.4,precision=0) == '0'
        assert formatNumber(1.5,precision=0) == '2'
        assert formatNumber(2.5,precision=0) == '2'
        assert formatNumber(42,precision=0) == '42'
        assert formatNumber(-5.89,precision=1) == '-5.9'
        assert formatNumber(-5.99,precision=1) == '-6.0'
        assert formatNumber(42.42,precision=1) == '42.4'
        assert formatNumber(18,precision=1) == '18.0'
        assert formatNumber(1.333,precision=2) == '1.33'
        assert formatNumber(1.667,precision=2) == '1.67'
        assert formatNumber(-0.003,precision=2) == '0.00'
        assert formatNumber(0.007,precision=2) == '0.01'
        assert formatNumber(0.0001,precision=2) == '0.00'
        assert formatNumber(2.71828,precision=3) == '2.718'
        assert formatNumber(-1.05946,precision=3) == '-1.059'
        assert formatNumber(1010.7179,precision=3) == '1010.718'
        assert formatNumber(-996.1604,precision=3) == '-996.160'
        assert formatNumber(0.0001,precision=3) == '0.000'

    def testPrecisionRemoveTrailing(self):
        assert formatNumber(5,precision=1,removeTrailingZeroes=True) == '5'
        assert formatNumber(89,precision=1,removeTrailingZeroes=True) == '89'
        assert formatNumber(-62.0,precision=2,removeTrailingZeroes=True) == '-62'
        assert formatNumber(-62.13,precision=2,removeTrailingZeroes=True) == '-62.13'
        assert formatNumber(-62.503,precision=2,removeTrailingZeroes=True) == '-62.5'
        assert formatNumber(123.4,precision=3,removeTrailingZeroes=True) == '123.4'
        assert formatNumber(123.456,precision=3,removeTrailingZeroes=True) == '123.456'
        assert formatNumber(123,precision=3,removeTrailingZeroes=True) == '123'

    def testNegativeZero(self):
        assert formatNumber(-0.0) == '0.0'
        assert formatNumber(-0.4,precision=0) == '0'
        assert formatNumber(-0.04,precision=1) == '0.0'
        assert formatNumber(-0.003,precision=2) == '0.00'
        assert formatNumber(-0.0002,precision=3) == '0.000'
        assert formatNumber(-0.00001,precision=4) == '0.0000'

    def testRemoveTrailing(self):
        # zero and negative zero
        assert formatNumber(0.0,precision=None,removeTrailingZeroes=True) == '0'
        assert formatNumber(-0.0,precision=None,removeTrailingZeroes=True) == '0'
        assert formatNumber(-0.4,precision=0,removeTrailingZeroes=True) == '0'
        assert formatNumber(-0.04,precision=1,removeTrailingZeroes=True) == '0'
        assert formatNumber(-0.003,precision=2,removeTrailingZeroes=True) == '0'
        assert formatNumber(-0.0002,precision=3,removeTrailingZeroes=True) == '0'
        assert formatNumber(-0.00001,precision=4,removeTrailingZeroes=True) == '0'
        # some actual numbers
        assert formatNumber(1.17,precision=5,removeTrailingZeroes=True) == '1.17'
        assert formatNumber(8.713,precision=5,removeTrailingZeroes=True) == '8.713'
        assert formatNumber(-1.6,precision=4,removeTrailingZeroes=True) == '-1.6'
        assert formatNumber(-2.718,precision=4,removeTrailingZeroes=True) == '-2.718'

    def testNoStripIntegerPart(self):
        assert formatNumber(150,precision=0,removeTrailingZeroes=True) == '150'
        assert formatNumber(1000,precision=0,removeTrailingZeroes=True) == '1000'
        assert formatNumber(-400,precision=0,removeTrailingZeroes=True) == '-400'
        assert formatNumber(-9e5,precision=0,removeTrailingZeroes=True) == '-900000'
        assert formatNumber(0.0,precision=0,removeTrailingZeroes=True) == '0'
        assert formatNumber(-0.0,precision=0,removeTrailingZeroes=True) == '0'
        assert formatNumber(100.1,precision=0,removeTrailingZeroes=True) == '100'
        assert formatNumber(999.9,precision=0,removeTrailingZeroes=True) == '1000'

    def testStripKeepsInteger(self):
        for num,prec,result in (
            (150,1,'150'),
            (150,3,'150'),
            (1000,2,'1000'),
            (1e2,6,'100'),
            (-400,4,'-400'),
            (-9e5,5,'-900000'),
            (10,1,'10'),
            (0.0,9,'0'),
            (-0.0,9,'0'),
            (1.5,1,'1.5'),
            (10.5,3,'10.5'),
            (-20.25,4,'-20.25')
        ):
            assert formatNumber(num,precision=prec,removeTrailingZeroes=True) == result, \
                (num,prec,result)

    def testPrecisionBound(self):
        assert formatNumber(1,precision=5) == '1.00000'
        assert formatNumber(1,precision=50) == '1.' + '0'*50
        assert formatNumber(1,precision=100) == '1.' + '0'*100
        with pytest.raises(ValueError):
            formatNumber(1,precision=101)
        with pytest.raises(ValueError):
            formatNumber(1,precision=-1)

    def testKeywordOnly(self):
        with pytest.raises(TypeError):
            formatNumber(8.9,3) # type:ignore

    def testOutputIsSvgSafe(self):
        for num in (0.0,-0.0,1,-1,0.5,-0.5,2.675,1/3,-1/3,
                5e-324,1.7976931348623157e308,1e-308,0.1+0.2,
                1e-100,1e100,1e16,9e15,-0.0001,math.pi,math.exp(1)):
            for prec in (None,0,1,2,3,5,10,15,16,17,100):
                for strip in (False,True):
                    s = formatNumber(num,precision=prec,removeTrailingZeroes=strip)
                    assert _SVG_NUM_RE.fullmatch(s), (num,prec,strip,s)

    def testDefaultUsesPythonStr(self):
        # note: -0.0 is excluded because we normalize to +0.0 before conversion
        for num in (0.0,1,-1,0.5,-0.5,2.675,1/3,-1/3,
                5e-324,1.7976931348623157e308,1e-308,0.1+0.2,
                1e-100,1e100,1e16,9e15,-0.0001,math.pi,math.exp(1)):
            # internally this conversion happens, otherwise str(1) != str(1.0)
            num = float(num)
            assert formatNumber(num) == str(num), num

    def testRoundTrip(self):
        for num in (0.0,-0.0,1/3,-1/3,5e-324,1.7976931348623157e308,
                1e-308,math.pi,2.675,9e15,1e16,5.5,6.0,0.1,0.2):
            assert float(formatNumber(num)) == num, num

    def testRemoveTrailingZeroesSameValue(self):
        for num in (0.2,1.0,-100,350,-6000,1e12,-1.61e14,5.4321e20):
            for prec in (0,1,2,3,4):
                a = formatNumber(num,precision=prec)
                b = formatNumber(num,precision=prec,removeTrailingZeroes=True)
                assert float(a) == float(b), (num,prec,a,b)

    def testOverflowError(self):
        for num in (-3*10**350,5*10**420):
            with pytest.raises(OverflowError):
                formatNumber(num)

    def testNoNegativeZeroOutput(self):
        for num in (-0.0,-1e-320,-5e-324,-1e-400,-0.4,-0.04,-0.003,-0.0002,
                -0.00001,-0.000001,-2.5e-10,-1e-100,-1e100):
            for prec in (None,0,1,2,3,4,5,10,17,100):
                for strip in (False,True):
                    s = formatNumber(num,precision=prec,removeTrailingZeroes=strip)
                    v = float(s)
                    assert not (v == 0.0 and math.copysign(1.0,v) < 0.0), (num,prec,strip,s)

    def testRemoveTrailingZeroesSameValueWithDefaultPrecision(self):
        for num in (0.2,1.0,-100,350,-6000,1e12,-1.61e14,5.4321e20):
            a = formatNumber(num)
            b = formatNumber(num,removeTrailingZeroes=True)
            assert float(a) == float(b), (num,a,b)

class TestNumberFormatter:

    def testDefault(self):
        formatter = numberFormatter()
        for num in (0.0,-0.0,1.0,-1.0,5.13,1.7e12,2.6e50,-1e308,-6.126):
            assert formatter(num) == formatNumber(num)

    def testWithPrec(self):
        formatter = numberFormatter(precision=2)
        assert formatter(3.1415926) == '3.14'
        assert formatter(2.718281828) == '2.72'

    def testRemoveTrailing(self):
        formatter = numberFormatter(removeTrailingZeroes=True)
        assert formatter(0.0) == '0'
        assert formatter(-3) == '-3'

    def testExceptions(self):
        for prec in ('',True,False,1.0,-1.0):
            with pytest.raises(TypeError):
                numberFormatter(precision=prec) # type:ignore
        for prec in (-1,-2):
            with pytest.raises(ValueError):
                numberFormatter(precision=prec)
        for removeZeroes in (1,2,1.0,2.0,'','0'):
            with pytest.raises(TypeError):
                numberFormatter(removeTrailingZeroes=removeZeroes) # type:ignore

    def testKeywordOnly(self):
        with pytest.raises(TypeError):
            numberFormatter(0) # type:ignore

    def testArgCheck(self):
        formatter = numberFormatter(precision=2,removeTrailingZeroes=True)
        for v in ('',True,False,None,object()):
            with pytest.raises(TypeError):
                formatter(v) # type:ignore
        for v in (math.inf,-math.inf,math.nan):
            with pytest.raises(ValueError):
                formatter(v)
        with pytest.raises(OverflowError):
            formatter(10**400)

class TestSinCos:

    # create several arguments
    # this is just convenience for a tuple of (sin(arg),cos(arg))
    # so we can just use math.sin and math.cos directly in the test
    # this is really just a reimplementation of the functions in a way
    # for now we just test that it exactly matches math standard library
    positiveArgs = [ 0.1, 0.2, 0.5, 1, 3, 5, *range(10,361,10) ]
    testArgs = [ 0.0, -0.0, *(a for a in positiveArgs), *(-a for a in positiveArgs) ]

    def testRad(self):
        for argDeg in TestSinCos.testArgs:
            argRad = math.radians(argDeg)
            assert sincosRad(argRad) == (math.sin(argRad),math.cos(argRad))

    def testDeg(self):
        for argDeg in TestSinCos.testArgs:
            argRad = math.radians(argDeg)
            assert sincosDeg(argDeg) == (math.sin(argRad),math.cos(argRad))

    def testHypot(self):
        # sin^2(theta) + cos^2(theta) == 1
        # tight tolerance is fine for math.sin and math.cos
        for argDeg in TestSinCos.testArgs:
            s,c = sincosDeg(argDeg)
            hypot = math.hypot(s,c)
            _assertNumNear(hypot,1.0,tol=1e-15)

    def testEvenOdd(self):
        # sin is odd and cos is even
        for argDeg in TestSinCos.testArgs:
            sp,cp = sincosDeg(argDeg)
            sm,cm = sincosDeg(-argDeg)
            assert sp == -sm
            assert cp == cm

    def testDoubleAngle(self):
        # double angle formulas
        for argDeg in TestSinCos.testArgs:
            s,c = sincosDeg(argDeg)
            s2,c2 = sincosDeg(2.0*argDeg)
            _assertNumNear(s2, 2.0*s*c, tol=1e-15)
            _assertNumNear(s2, (s+c)*(s+c)-1.0, tol=1e-15)
            _assertNumNear(c2, c*c-s*s, tol=1e-15)
            _assertNumNear(c2, 2.0*c*c-1.0, tol=1e-15)
            _assertNumNear(c2, 1.0-2.0*s*s, tol=1e-15)

    def testTripleAngle(self):
        # triple angle formulas
        for argDeg in TestSinCos.testArgs:
            s,c = sincosDeg(argDeg)
            s3,c3 = sincosDeg(3.0*argDeg)
            _assertNumNear(s3, 3.0*s-4.0*s*s*s, tol=5e-15)
            _assertNumNear(c3, 4.0*c*c*c-3.0*c, tol=5e-15)

    def testSpecialAngles(self):
        sqrt = math.sqrt
        pi = math.pi
        for angleRad,angleDeg,eSin,eCos in (
            (0.0,0,0.0,1.0),
            (pi/6,30,0.5,sqrt(3)/2),
            (pi/4,45,sqrt(2)/2,sqrt(2)/2),
            (pi/3,60,sqrt(3)/2,0.5),
            (pi/2,90,1.0,0.0),
            (2*pi/3,120,sqrt(3)/2,-0.5),
            (3*pi/4,135,sqrt(2)/2,-sqrt(2)/2),
            (5*pi/6,150,0.5,-sqrt(3)/2),
            (pi,180,0.0,-1.0),
            (7*pi/6,210,-0.5,-sqrt(3)/2),
            (5*pi/4,225,-sqrt(2)/2,-sqrt(2)/2),
            (4*pi/3,240,-sqrt(3)/2,-0.5),
            (3*pi/2,270,-1.0,0.0),
            (5*pi/3,300,-sqrt(3)/2,0.5),
            (7*pi/4,315,-sqrt(2)/2,sqrt(2)/2),
            (11*pi/6,330,-0.5,sqrt(3)/2)
        ):
            cSin,cCos = sincosRad(angleRad)
            _assertNumNear(cSin,eSin,tol=1e-15)
            _assertNumNear(cCos,eCos,tol=1e-15)
            cSin,cCos = sincosDeg(angleDeg)
            _assertNumNear(cSin,eSin,tol=1e-15)
            _assertNumNear(cCos,eCos,tol=1e-15)

    def testTypeError(self):
        for v in ('','5.0',False,object()):
            with pytest.raises(TypeError):
                sincosRad(v) # type:ignore
            with pytest.raises(TypeError):
                sincosDeg(v) # type:ignore

    def testValueError(self):
        for v in (math.nan,math.inf,-math.inf):
            with pytest.raises(ValueError):
                sincosRad(v)
            with pytest.raises(ValueError):
                sincosDeg(v)

    def testNoKeywordArg(self):
        with pytest.raises(TypeError):
            sincosDeg(angleDeg=0.0) # type:ignore
        with pytest.raises(TypeError):
            sincosRad(angleRad=0.0) # type:ignore
