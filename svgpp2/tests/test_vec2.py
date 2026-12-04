'''
Tests for Vec2.
'''

from svgpp2.vec2 import Vec2, _argFloatThrow, _argVec2Throw, _returnVec2Throw

import copy
import math
import pickle
import pytest

# Check that values are close with components, or single float values.
# Using the same tolerance for relative and absolute is fine for most cases.
# Everything is based on simple math calculations whose accuracy is at machine
# precision or dependent on math library functions. We strive for numerical
# stability, but things being off by a bit more than is possible to guarantee
# is not critical for as SVG library where visual accuracy is most important.
#
# Tests at extreme large scale can use these where absolute tolerance will be
# meaningless. Tests at extremely small scale cannot use these because absolute
# checks will trivially pass with O(1e-15) tolerances.

def _checkNumNear(a: float, b: float, tol = 1e-15):
    '''
    Wrapper for math.isclose which passes tol for both relative and absolute.

    This is reasonable for most testing. Everything is based on simple math
    calculations whose accuracy is at machine precision or dependent on library
    math functions.
    '''
    assert math.isclose(a,b,rel_tol=tol,abs_tol=tol)

def _checkVecNear(calc: Vec2, expected: Vec2, tol = 1e-15):
    '''
    Check that Vec2 components are near to what tests should expect.
    Uses math.isclose with provided tolerance for relative and absolute.
    '''
    _checkNumNear(calc.x,expected.x,tol)
    _checkNumNear(calc.y,expected.y,tol)

def _checkNumClose(a: float, b: float, relTol = 1e-15, absTol = 0.0):
    '''
    Wrapper for math.isclose with both relative and absolute tolerances.

    If testing at tiny scale, this should be used instead.
    '''
    assert math.isclose(a,b,rel_tol=relTol,abs_tol=absTol)

def _checkVecClose(calc: Vec2, expected: Vec2, relTol = 1e-15, absTol = 0.0):
    '''
    Check that Vec2 components are close to what tests should expect.
    Uses math.isclose with provided relative and absolute tolerance.
    '''
    _checkNumClose(calc.x,expected.x,relTol,absTol)
    _checkNumClose(calc.y,expected.y,relTol,absTol)

class TestHelpers:
    # _argFloatThrow, _argVec2Throw, _returnVec2Throw

    def testArgFloatTypeError(self):
        for num in (True,False,'','0.5'):
            with pytest.raises(TypeError):
                _argFloatThrow(num) # type:ignore

    def testArgFloatValid(self):
        for num in (1,2,3,10**100,-42.0,-1e100):
            assert _argFloatThrow(num) == float(num)

    def testArgVec2Overflow(self):
        for num in (10**400,-11**500,41*10**310+61):
            with pytest.raises(OverflowError):
                _argVec2Throw((num,0.0))

    def testArgVec2TypeError(self):
        for num in (True,False,'xyz','',object(),set(),dict()):
            with pytest.raises(TypeError):
                _argVec2Throw(num) # type:ignore

    def testArgVec2Valid(self):
        for num in (Vec2(-8.1,-6.4),(7,8),[-7,-8]):
            assert _argVec2Throw(num) == Vec2(num)

    def testReturnVec2Error(self):
        for x,y in ((math.inf,math.inf),(math.nan,-math.inf)):
            with pytest.raises(OverflowError):
                _returnVec2Throw(x,y)

    def testReturnVec2Valid(self):
        for x,y in ((1e308,-1e308),(68.0,70.0),(-1.0,-2.0),(-3,-4)):
            assert _returnVec2Throw(x,y) == Vec2(x,y)

class TestInit:
    # construction

    def testDefaultCtor(self):
        v = Vec2()
        assert isinstance(v.x,float)
        assert isinstance(v.y,float)
        assert v.x == 0.0
        assert v.y == 0.0

    def testScalarCtorFloats(self):
        for x,y in ((0.0,0.0),(1.0,5.0),(-1.1e308,1.2e308)): # float
            v = Vec2(x,y)
            assert isinstance(v.x,float)
            assert isinstance(v.y,float)
            assert v.x == x
            assert v.y == y

    def testScalarCtorInts(self):
        for x,y in ((1,2),(3,4),(-5,-6)): # int
            v = Vec2(x,y)
            assert isinstance(v.x,float)
            assert isinstance(v.y,float)
            assert v.x == float(x)
            assert v.y == float(y)

    def testScalarCtorMixed(self):
        for x,y in ((4.5,5),(5.5,6),(1e5,-4),(3,-1e-5)): # mix
            v = Vec2(x,y)
            assert isinstance(v.x,float)
            assert isinstance(v.y,float)
            assert v.x == float(x)
            assert v.y == float(y)

    def testTupleCtor(self):
        for s in ((12,15),(1.5,6.5)):
            v = Vec2(s)
            assert isinstance(v.x,float)
            assert isinstance(v.y,float)
            assert v.x == s[0]
            assert v.y == s[1]

    def testListCtor(self):
        for s in ([-1,-2],[-3.0,-4.0]):
            v = Vec2(s)
            assert isinstance(v.x,float)
            assert isinstance(v.y,float)
            assert v.x == s[0]
            assert v.y == s[1]

    def testVec2Ctor(self):
        v1 = Vec2(21,22)
        v2 = Vec2(v1)
        assert v1.x == v2.x
        assert v1.y == v2.y
        assert v1 == v2
        assert v1.x == 21.0
        assert v2.y == 22.0

    def testCtorWrongType(self):
        for s in (dict(),set(),object()):
            with pytest.raises(TypeError):
                Vec2(s) # type:ignore

    def testCtorSequenceWithBadType(self):
        for s in ([True,''],['1','2'],('3.0',False),(None,None)):
            with pytest.raises(TypeError):
                Vec2(s)

    def testCtorScalarsWithBadType(self):
        for x,y in ((True,15.1),(-8.9,False),('',16.0),('u','v'),(object(),object())):
            with pytest.raises(TypeError):
                Vec2(x,y) # type:ignore

    def testCtorNone(self):
        for x,y in ((0,None),(None,1),(7.55,None),(None,6.75)):
            with pytest.raises(TypeError):
                Vec2(x,y) # type:ignore

    def testCtorSingleScalar(self):
        for num in (0.0,1.0):
            with pytest.raises(ValueError):
                Vec2(x=num)
            with pytest.raises(ValueError):
                Vec2(y=num)

    def testCtorSequenceWrongLength(self):
        for s in ([1,2,3],[''],('abc',),(True,False,True),(),[]):
            with pytest.raises(ValueError):
                Vec2(s)

    def testCtorInfOrNan(self):
        for x,y in ((3.0,math.inf),(-75.31,-math.inf),(math.nan,math.nan)):
            with pytest.raises(ValueError):
                Vec2(x,y)

    def testNegativeZero(self):
        # store negative zero as is
        v = Vec2(-0.0,-0.0)
        assert math.copysign(1.0,v.x) == -1.0
        assert math.copysign(1.0,v.y) == -1.0

class TestFromPolar:
    # fromPolarRad, fromPolarDeg

    def testRadZero(self):
        def test(r,t,x,y,tol=1e-15):
            _checkVecNear(Vec2.fromPolarRad(r,t),Vec2(x,y),tol)
        test(0.0,0.0,0.0,0.0)
        test(0.0,-1.0,0.0,0.0)
        test(0.0,1.0,0.0,0.0)

    def testRadSpecial(self):
        def test(r,t,x,y,tol=1e-15):
            _checkVecNear(Vec2.fromPolarRad(r,t),Vec2(x,y),tol)
        # special angles
        pi = math.pi
        test(1.0,0.0,1.0,0.0)
        test(2.0,pi,-2.0,0.0)
        test(pi,2*pi,pi,0.0)
        test(5.55,pi/2,0.0,5.55)
        test(6.66,-pi/2,0.0,-6.66)
        test(3.0,pi/3,1.5,1.5*math.sqrt(3))
        test(4.6,3*pi/4,-2.3*math.sqrt(2),2.3*math.sqrt(2))
        test(-9.0,2*pi/3,4.5,-4.5*math.sqrt(3))
        test(-3.0,5*pi/2,0.0,-3.0)
        test(8.0,51*pi+pi/2,0.0,-8.0,2e-13)
        test(220.0,6*pi-pi/4,110*math.sqrt(2),-110*math.sqrt(2),2e-15)

    def testDegZero(self):
        def test(r,t,x,y,tol=1e-15):
            _checkVecNear(Vec2.fromPolarDeg(r,t),Vec2(x,y),tol)
        test(0.0,0.0,0.0,0.0)
        test(0.0,-1.0,0.0,0.0)
        test(0.0,1.0,0.0,0.0)

    def testDegSpecial(self):
        def test(r,t,x,y,tol=1e-15):
            _checkVecNear(Vec2.fromPolarDeg(r,t),Vec2(x,y),tol)
        # special angles
        test(4.56,0.0,4.56,0.0)
        test(1.23,90.0,0.0,1.23)
        test(-3.2,180.0,3.2,0.0)
        test(6.5,270.0,0.0,-6.5,2e-15)
        test(500,30,250*math.sqrt(3),250)
        test(86,-120,-43,-43*math.sqrt(3))
        test(2.0,-135.0,-math.sqrt(2),-math.sqrt(2))
        test(750,750,375*math.sqrt(3),375,2e-15)
        test(-120,-990,0,-120,2e-13)
        test(2.0,3825,-math.sqrt(2),-math.sqrt(2),2e-15)

    def testTypeError(self):
        for r,t in ((True,90),(1,''),(5,'3.14')):
            with pytest.raises(TypeError):
                Vec2.fromPolarRad(r,t) # type:ignore
            with pytest.raises(TypeError):
                Vec2.fromPolarDeg(r,t) # type:ignore

    def testValueError(self):
        for r,t in ((-5,math.inf),(math.nan,180),(math.inf,-1.57)):
            with pytest.raises(ValueError):
                Vec2.fromPolarRad(r,t)
            with pytest.raises(ValueError):
                Vec2.fromPolarDeg(r,t)

    def testOverflowError(self):
        for r,t in ((2**1200,30.0),(5.0,-3**1000)):
            with pytest.raises(OverflowError):
                Vec2.fromPolarRad(r,t)
            with pytest.raises(OverflowError):
                Vec2.fromPolarDeg(r,t)

class TestImmutable:
    # __setattr__, __delattr__

    def testSetAttr(self):
        v = Vec2(73,-2)
        with pytest.raises(AttributeError):
            v.x = 71
        with pytest.raises(AttributeError):
            v.y = -3

    def testDelAttr(self):
        v = Vec2(4.5,5.5)
        with pytest.raises(AttributeError):
            del v.x
        with pytest.raises(AttributeError):
            del v.y

    def testBadAttr(self):
        v = Vec2(-5,5)
        with pytest.raises(AttributeError):
            v.z # type:ignore
        with pytest.raises(AttributeError):
            del v.z

class TestBasics:
    # getattr (.x,.y), bool, isZero, iter, len,
    # hash, eq, ne,
    # asTuple, asList,
    # repr, str,
    # getitem

    def testAttrs(self):
        v = Vec2(-4.321, -6.789)
        assert isinstance(v.x,float)
        assert isinstance(v.y,float)
        assert v.x == -4.321
        assert v.y == -6.789
        u = Vec2(-5,5)
        assert isinstance(u.x,float)
        assert isinstance(u.y,float)
        assert u.x == -5
        assert u.y == 5

    def testBool(self):
        v = Vec2()
        with pytest.raises(TypeError):
            bool(v)
        v = Vec2(-0.1,-0.2)
        with pytest.raises(TypeError):
            bool(v)

    def testIsZero(self):
        assert Vec2().isZero()
        assert Vec2(0.0,0.0).isZero()
        assert Vec2(-0.0,-0.0).isZero()
        assert not Vec2(0.0,1.0).isZero()
        assert not Vec2(-1.0,-0.0).isZero()
        assert not Vec2(86,86).isZero()

    def testIter1(self):
        v = Vec2(5.4321,5.6789)
        i = iter(v)
        assert next(i) == 5.4321
        assert next(i) == 5.6789
        with pytest.raises(StopIteration):
            next(i)

    def testIter2(self):
        v = Vec2(-1,-2)
        i = iter(v)
        x = next(i)
        y = next(i)
        with pytest.raises(StopIteration):
            next(i)
        assert isinstance(x,float)
        assert isinstance(y,float)
        assert x == -1.0
        assert y == -2.0

    def testIterUnpack(self):
        x,y = Vec2(1e23,2e46)
        assert isinstance(x,float)
        assert isinstance(y,float)
        assert x == 1e23
        assert y == 2e46

    def testIterIn(self):
        v = Vec2(27,81)
        assert 27 in v
        assert 81 in v
        assert 26 not in v
        assert 82 not in v
        assert 27.0 in v
        assert 81.0 in v
        assert 27.1 not in v
        assert 80.9 not in v
        v = Vec2()
        assert 0 in v
        assert 0.0 in v
        assert -0.0 in v

    def testLen(self):
        assert len(Vec2()) == 2
        assert len(Vec2(1e250,1e-250)) == 2

    def testHashZero(self):
        assert hash(Vec2()) == hash(Vec2(-0.0,-0.0))
        assert hash(Vec2(0.0,-0.0)) == hash(Vec2(-0.0,0.0))

    def testHashConsistency(self):
        assert hash(Vec2(1,2)) == hash(Vec2(1.0,2.0))
        assert hash(Vec2(53,57)) == hash(Vec2(53,57))
        assert hash(Vec2(1.1,1.2)) == hash(Vec2(1.1,1.2))

    def testHashSet(self):
        s = set()
        A = Vec2(0,0)
        B = Vec2(1,0)
        C = Vec2(0,1)
        s.add(A)
        s.add(B)
        s.add(C)
        assert len(s) == 3
        assert A in s
        assert B in s
        assert C in s

    def testHashSetZero(self):
        s = {Vec2(0.0,0.0)}
        assert Vec2(-0.0,-0.0) in s
        assert len(s) == 1
        assert s == {Vec2(-0.0,0.0),Vec2(0.0,-0.0)} # same element, set size 1

    def testHashDict(self):
        d = dict()
        A = Vec2(0,0)
        B = Vec2(1,0)
        C = Vec2(0,1)
        d[A] = 'A'
        d[B] = 'B'
        d[C] = 'C'
        assert len(d) == 3
        assert d[A] == 'A'
        assert d[B] == 'B'
        assert d[C] == 'C'
        assert A in d
        assert B in d
        assert C in d

    def testEqNeZero(self):
        v1 = Vec2(0.0,0.0)
        v2 = Vec2(-0.0,-0.0)
        assert v1 == v2
        assert v2 == v1

    def testEqNe(self):
        v1 = Vec2(2.7,6.4)
        v2 = v1
        assert v1 == v2
        assert v2 == v1
        v2 = Vec2(6.4,2.7)
        assert v1 != v2
        assert v2 != v1
        assert Vec2(41,42) == Vec2(41,42)
        assert Vec2(43,42) != Vec2(41,42)
        assert Vec2(42,42) != Vec2(41,43)
        assert Vec2(41,43) != Vec2(41,42)

    def testEqNeSequence(self):
        # comparing to tuple/list not supported
        assert Vec2(8,3) != (8,3)
        assert Vec2(3.3,4.4) != (3.3,4,4)
        assert Vec2(1.1,2.1) != [1.1,2.1]
        assert Vec2(-3.5,-4.5) != [-3.5,-4.5]
        assert Vec2() != [0,0]
        assert Vec2() != (0,0)
        assert Vec2(51,52) != [53,54]
        assert Vec2(55,56) != (55,56)
        assert Vec2(-63,-64) != (-64.0,-63.0)
        assert Vec2(-61,-62) != [-62.0,-61.0]
        assert Vec2(1e20,1e30) != []
        assert Vec2(1e40,1e50) != ()
        assert () != Vec2(1e60,1e70)
        assert [] != Vec2(1e80,1e90)
        assert (7.1,7.2) != Vec2(7.1,7.2)
        assert (7.3,7.4) != Vec2(7.1,7.2)
        assert [8.1,8.2] != Vec2(8.1,8.2)
        assert [8.3,8.4] != Vec2(8.1,8.2)

    def testAsTuple1(self):
        t = Vec2().asTuple()
        assert t == (0.0,0.0)
        assert isinstance(t[0],float)
        assert isinstance(t[1],float)
        assert isinstance(t,tuple)
        assert len(t) == 2

    def testAsTuple2(self):
        t = Vec2(55,66).asTuple()
        assert t == (55,66)
        assert t[0] == 55
        assert t[1] == 66
        assert isinstance(t[0],float)
        assert isinstance(t[1],float)
        assert isinstance(t,tuple)
        assert len(t) == 2

    def testAsList1(self):
        l = Vec2().asList()
        assert isinstance(l,list)
        assert len(l) == 2
        assert isinstance(l[0],float)
        assert isinstance(l[1],float)
        assert l == [0.0,0.0]

    def testAsList2(self):
        l = Vec2(-17.0,3.5).asList()
        assert isinstance(l,list)
        assert len(l) == 2
        assert isinstance(l[0],float)
        assert isinstance(l[1],float)
        assert l == [-17,3.5]

    def testRepr(self):
        assert repr(Vec2(1.5,-3.0)) == 'Vec2(1.5,-3.0)'
        assert repr(Vec2(0.0,0.0)) == 'Vec2(0.0,0.0)'
        assert repr(Vec2(3.4,-0.0)) == 'Vec2(3.4,-0.0)'
        assert repr(Vec2(-0.0,8.6)) == 'Vec2(-0.0,8.6)'
        assert repr(Vec2(-0.0,-0.0)) == 'Vec2(-0.0,-0.0)' # repr keeps -0.0
        assert repr(Vec2(1e16,-10**16+2)) == 'Vec2(1e+16,-9999999999999998.0)'
        assert repr(Vec2(1e-4,9e-5)) == 'Vec2(0.0001,9e-05)'

    def testStr(self):
        assert str(Vec2(3.14159,2.71828)) == '(3.14159,2.71828)'
        assert str(Vec2()) == '(0.0,0.0)'
        assert str(Vec2(-0.0,-0.0)) == '(0.0,0.0)' # str normalizes 0.0
        assert str(Vec2(-1e16,10**16-2)) == '(-1e+16,9999999999999998.0)'
        assert str(Vec2(-1e-4,-9e-5)) == '(-0.0001,-9e-05)'

    def testGetItemValid(self):
        v = Vec2(58,85)
        assert v[0] == 58
        assert v[1] == 85
        assert v[-1] == 85
        assert v[-2] == 58

    def testGetItemTypeError(self):
        v = Vec2()
        for i in (True,False,'','1','-1',object()):
            with pytest.raises(TypeError):
                v[i] # type:ignore

    def testGetItemIndexError(self):
        v = Vec2()
        for i in (-3,2,3,10**15,-10**15):
            with pytest.raises(IndexError):
                v[i]

class TestCopy:
    # copy and deecopy

    def testCopy(self):
        v = Vec2(5.0,4.9)
        assert v.copy() is v
        assert v.copy() == v
        assert copy.copy(v) is v
        assert copy.copy(v) == v

    def testDeepCopy(self):
        v = Vec2(4.9,5.0)
        assert copy.deepcopy(v) is v
        assert copy.deepcopy(v) == v

class TestPickle:
    # reduce

    def testPickleRoundTrip1(self):
        u = Vec2(1.7,3.6)
        uu = pickle.loads(pickle.dumps(u))
        assert isinstance(uu,Vec2)
        assert uu.x == 1.7
        assert uu.y == 3.6
        assert uu == u
        assert uu is not u

    def testPickleRoundTrip2(self):
        v = Vec2(0,-1)
        vv = pickle.loads(pickle.dumps(v))
        assert isinstance(vv,Vec2)
        assert vv.x == 0
        assert vv.y == -1
        assert vv == v
        assert vv is not v

    def testPickleNegativeZero(self):
        z = Vec2(-0.0,1.0)
        zz = pickle.loads(pickle.dumps(z))
        assert isinstance(zz,Vec2)
        assert zz.y == 1.0
        assert zz.x == 0.0
        assert math.copysign(1.0,zz.x) == -1.0

class TestWithXY:
    # withX, withY

    def testWithX(self):
        assert Vec2(1,2).withX(2) == Vec2(2,2)
        assert Vec2(-51,-52).withX(-53) == Vec2(-53,-52)
        assert Vec2(5.3,6.4).withX(-5.3) == Vec2(-5.3,6.4)
        assert Vec2(12.5,-3.5).withX(-2.5) == Vec2(-2.5,-3.5)

    def testWithY(self):
        assert Vec2(3,4).withY(-1) == Vec2(3,-1)
        assert Vec2(71,81).withY(-11) == Vec2(71,-11)
        assert Vec2(0.54,-0.74).withY(-0.94) == Vec2(0.54,-0.94)
        assert Vec2(-15.7,-5.7).withY(5.7) == Vec2(-15.7,5.7)

    def testWithValueError(self):
        with pytest.raises(ValueError):
            Vec2(0,-1).withX(math.nan)
        with pytest.raises(ValueError):
            Vec2(-2,-3).withX(-math.inf)
        with pytest.raises(ValueError):
            Vec2(-1,0).withY(math.inf)
        with pytest.raises(ValueError):
            Vec2(-3,-2).withY(math.nan)

class TestAdd:
    # add, radd

    def testAddVec(self):
        assert Vec2(42,12) + Vec2(-16,-12) == Vec2(26,0)
        assert Vec2(-17,0) + Vec2(11,10) == Vec2(-6,10)
        _checkVecNear(Vec2(1.7,2.1)+Vec2(1.5,2.1), Vec2(3.2,4.2))
        _checkVecNear(Vec2(0.4,0.3)+Vec2(0.3,-0.3), Vec2(0.7,0.0))

    def testAddHuge(self):
        _checkVecNear(Vec2(6.1e300,8.2e298)+Vec2(1.5e300,-0.4e298),Vec2(7.6e300,7.8e298))
        _checkVecNear(Vec2(-7.3e91,-6.11e90)+Vec2(3.2e91,6.12e90),Vec2(-4.1e91,1e88),1e-13)

    def testAddTiny(self):
        _checkVecClose(Vec2(1e-100,-3e-101)+Vec2(1e-100,3e-101),Vec2(2e-100,0.0))
        _checkVecClose(Vec2(-4e-61,1.6e-66)+Vec2(4.4e-61,1.7e-66),Vec2(4e-62,3.3e-66))

    def testAddSeq(self):
        assert Vec2(1,2) + (3,8) == Vec2(4,10)
        assert Vec2(-16,32) + [32,32] == Vec2(16,64)
        _checkVecNear(Vec2(4.1,-3.9)+(-0.3,0.3), Vec2(3.8,-3.6))
        _checkVecNear(Vec2(-9.0,2.3)+[2.3,-1.6], Vec2(-6.7,0.7))

    def testAddZero(self):
        assert Vec2() + Vec2() == Vec2()
        assert Vec2(9,6) + Vec2() == Vec2(9,6)
        assert Vec2(48.8,71.1) + Vec2() == Vec2(48.8,71.1)

    def testRAdd(self):
        assert (-4,0) + Vec2(3,-1) == Vec2(-1,-1)
        assert [5,-7] + Vec2(12,12) == Vec2(17,5)
        assert (1,3) + Vec2(2,4) + [5,5] == Vec2(8,12)
        _checkVecNear((1.1,1.2)+Vec2(1.3,1.4), Vec2(2.4,2.6))
        _checkVecNear([-4.8,-5.6]+Vec2(0.8,0.8), Vec2(-4.0,-4.8))
        _checkVecNear([5.3,6.3]+Vec2(-0.6,-0.9)+(1.1,0.55), Vec2(5.8,5.95))

    def testOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2(1.4e308,-1.4e308) + Vec2(0.8e308,-0.8e308) # type:ignore
        with pytest.raises(OverflowError):
            Vec2(-0.0,1.51e308) + (3.6,0.5e308) # type:ignore
        with pytest.raises(OverflowError):
            [6.1e307,48.0] + Vec2(1.23e308,-96.0) # type:ignore

    def testTypeError(self):
        for v in (True,'6',dict(),5,5.0,(4,True),['',4.0],object()):
            with pytest.raises(TypeError):
                Vec2() + v # type:ignore
            with pytest.raises(TypeError):
                v + Vec2() # type:ignore

    def testValueError(self):
        for v in ((math.inf,-math.inf),[math.nan,math.nan],(1,2,3),[5],(),[]):
            with pytest.raises(ValueError):
                Vec2() + v # type:ignore
            with pytest.raises(ValueError):
                v + Vec2() # type:ignore

class TestSub:
    # sub, rsub

    def testSubVec(self):
        assert Vec2(6,3) - Vec2(8,-4) == Vec2(-2,7)
        assert Vec2(8,-42) - Vec2(-16,1) == Vec2(24,-43)
        _checkVecNear(Vec2(9.51,3.17)-Vec2(-0.02,3.17), Vec2(9.53,0.0))
        _checkVecNear(Vec2(-6.2,0.3)-Vec2(-0.4,0.4), Vec2(-5.8,-0.1))

    def testSubHuge(self):
        _checkVecNear(Vec2(8.51e58,1.22e59)-Vec2(4.52e58,-5.3e58),Vec2(3.99e58,1.75e59))
        _checkVecNear(Vec2(8.9e267,-4.21e268)-Vec2(8.1e267,-5.31e268),Vec2(8e266,1.1e268),2e-15)

    def testSubTiny(self):
        _checkVecClose(Vec2(-7.03e-128,4.98e-128)-Vec2(4.11e-128,-6.2e-129),Vec2(-1.114e-127,5.6e-128))
        _checkVecClose(Vec2(1.81e-222,6.02e-223)-Vec2(1.83e-222,-3e-223),Vec2(-2e-224,9.02e-223),1e-14)

    def testSubSeq(self):
        assert Vec2(12,7) - (8,0) == Vec2(4,7)
        assert Vec2(6,88) - [0,-12] == Vec2(6,100)
        _checkVecNear(Vec2(0.5,1.5)-(1.5,2.5), Vec2(-1.0,-1.0))
        _checkVecNear(Vec2(11.1,8.4)-[-0.8,0.2], Vec2(11.9,8.2))

    def testSubZero(self):
        assert Vec2() - Vec2() == Vec2()
        assert Vec2(86,87) - Vec2() == Vec2(86,87)
        assert Vec2(-1.1,-1.3) - Vec2() == Vec2(-1.1,-1.3)

    def testRSub(self):
        assert (36,35) - Vec2(18,12) == Vec2(18,23)
        assert [-61,19] - Vec2(-78,23) == Vec2(17,-4)
        assert [8,0] - Vec2(4,4) - (0,7) == Vec2(4,-11)
        _checkVecNear((7.2,-0.33)-Vec2(-4.3,1.0), Vec2(11.5,-1.33))
        _checkVecNear([4.4,5.5]-Vec2(0.18,-0.03), Vec2(4.22,5.53))
        _checkVecNear((0.1,0.2)-Vec2(-0.03,0.14)-[1.5,-1.5], Vec2(-1.37,1.56))

    def testOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2(-1.66e308,1e200) - Vec2(1e308,1e200) # type:ignore
        with pytest.raises(OverflowError):
            Vec2(9.9e307,5) - [-9.9e307,6] # type:ignore
        with pytest.raises(OverflowError):
            (42,9.8e307) - Vec2(42,-9.7e307) # type:ignore

    def testTypeError(self):
        for v in ('',False,'18',set(),object(),0,0.1,('',3.5)):
            with pytest.raises(TypeError):
                Vec2() - v # type:ignore
            with pytest.raises(TypeError):
                v - Vec2() # type:ignore

    def testValueError(self):
        for v in ((),[],(7.5,),[8.1,8.2,8.3],(math.inf,0.0),(-math.inf,-0.0),(3,math.nan)):
            with pytest.raises(ValueError):
                Vec2() - v # type:ignore
            with pytest.raises(ValueError):
                v - Vec2() # type:ignore

class TestMul:
    # mul, rmul

    def testMul(self):
        assert Vec2(5,-3) * 3 == Vec2(15,-9)
        assert Vec2(-10,0) * 6 == Vec2(-60,0)
        assert Vec2(8,3) * 0 == Vec2()
        _checkVecNear(Vec2(-0.0,3.7)*0.1, Vec2(-0.0,0.37))
        _checkVecNear(Vec2(0.8,-0.3)*0.8, Vec2(0.64,-0.24))

    def testMulHuge(self):
        _checkVecNear(Vec2(1e40,1e200)*1e100, Vec2(1e140,1e300))
        _checkVecNear(Vec2(50,10**100+1) * (10**100-1), Vec2(5*10**101-50, 10**200-1))

    def testMulTiny(self):
        _checkVecClose(Vec2(1e-30,-6e-80) * (-2e-100), Vec2(-2e-130,1.2e-179))
        _checkVecClose(Vec2(1.6e-189,-5.1e-116) * 4e-105, Vec2(6.4e-294,-2.04e-220))

    def testMulPolar(self):
        for r,t,k in (
            (73,101,52),
            (-14,-90,-0.02),
            (8225.6,-0.5,400),
            (6.1e6,-75,1.17e5),
            (-0.16,-199,4.2),
            (4e127,950,4.6e137)
        ):
            _checkVecNear(Vec2.fromPolarDeg(r,t) * k, Vec2.fromPolarDeg(r*k,t))
        for r,t,k in (
            (1e-88,480,1e-97),
            (1e-211,-60,1e44)
        ):
            _checkVecClose(Vec2.fromPolarDeg(r,t) * k, Vec2.fromPolarDeg(r*k,t))

    def testMulZero(self):
        assert Vec2() * 0 == Vec2()
        assert Vec2(7.1e100,7.2e110) * 0 == Vec2()
        assert Vec2(8.1e-120,8.2e-130) * 0 == Vec2()

    def testRMul(self):
        assert 6 * Vec2(4,20) == Vec2(24,120)
        assert -3 * Vec2(13,-3) == Vec2(-39,9)
        assert 3 * Vec2(4,5) * 6 == Vec2(72,90)
        _checkVecNear(2.1 * Vec2(1.1,0.6), Vec2(2.31,1.26))
        _checkVecNear(-0.5 * Vec2(0.3,-0.7), Vec2(-0.15,0.35))
        _checkVecNear(1.2 * Vec2(-1.2,-1.2) * 1.2, Vec2(-1.728,-1.728))

    def testRMulPolar(self):
        for r,t,k in (
            (77,103,53),
            (-103.7,114,47.6),
            (8.17,400,0.04),
            (4.44,-450,17),
            (0.0051,62,-14),
            (-9.8e220,112,1.4e-196)
        ):
            _checkVecNear(k * Vec2.fromPolarDeg(r,t), Vec2.fromPolarDeg(k*r,t))
        for r,t,k in (
            (1e-79,0.0,1e-79),
            (1.6e-256,45,1.6e128)
        ):
            _checkVecClose(k * Vec2.fromPolarDeg(r,t), Vec2.fromPolarDeg(k*r,t))

    def testOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2(1000,2000) * 1e306 # type:ignore
        with pytest.raises(OverflowError):
            Vec2(55.1,1.221) * (-7.654e307) # type:ignore
        with pytest.raises(OverflowError):
            1e90 * Vec2(0.0,-1e300) # type:ignore

    def testValueError(self):
        with pytest.raises(ValueError):
            math.nan * Vec2() # type:ignore
        with pytest.raises(ValueError):
            Vec2(1.0,2.0) * (-math.inf) # type:ignore

    def testTypeError(self):
        for v in (True,False,object(),Vec2(),Vec2(1.5,1.5),'',[1,2],(3,6)):
            with pytest.raises(TypeError):
                Vec2() * v # type:ignore
            with pytest.raises(TypeError):
                v * Vec2() # type:ignore

class TestDiv:
    # truediv

    def testDiv(self):
        assert Vec2(24,60) / 6 == Vec2(4,10)
        assert Vec2(64,8) / 8 == Vec2(8,1)
        _checkVecClose(Vec2(4,-5) / 5, Vec2(0.8,-1.0))
        _checkVecClose(Vec2(-18,4) / -6, Vec2(3.0,-2/3))

    def testDivTinyHuge(self):
        _checkVecClose(Vec2(1.5e-200,2.25e-210) / 1.5e-300, Vec2(1e100,1.5e90))
        _checkVecClose(Vec2(5e80,7.5e120) / 2.5e270, Vec2(2e-190,3e-150))
        _checkVecClose(Vec2(6.8e199,6.2e209) / 2e100, Vec2(3.4e99,3.1e109))
        _checkVecClose(Vec2(-7.2e-180,6e-145) / 3e-80, Vec2(-2.4e-100,2e-65))

    def testDivPolar(self):
        for r,t,k in (
            (0.01,60,1e-4),
            (1e250,-95,1e180),
            ##tiny(2.4866e-12,-180,1.6)
        ):
            _checkVecNear(Vec2.fromPolarDeg(r,t) / k, Vec2.fromPolarDeg(r/k,t))
        for r,t,k in (
            (9.87e-123,-140,5.5e24),
            (9.771e-199,145,5.4e-24)
        ):
            _checkVecClose(Vec2.fromPolarDeg(r,t) / k, Vec2.fromPolarDeg(r/k,t))

    def testZeroDivisionError(self):
        with pytest.raises(ZeroDivisionError):
            Vec2() / 0.0 # type:ignore
        with pytest.raises(ZeroDivisionError):
            Vec2(-1.0,1.0) / -0.0 # type:ignore

    def testOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2(10,-10) / 1e-308 # type:ignore
        with pytest.raises(OverflowError):
            Vec2(0.0,5e100) / 1e-220 # type:ignore
        with pytest.raises(OverflowError):
            Vec2(1e305,0.0) / 0.0001 # type:ignore

    def testValueError(self):
        with pytest.raises(ValueError):
            Vec2(3,-3) / math.nan # type:ignore
        with pytest.raises(ValueError):
            Vec2(-1e300,1e300) / math.inf # type:ignore

    def testTypeError(self):
        for v in (False,(),Vec2(),'1.0',True,set(),[10,11],(12,13),[14,15,16]):
            with pytest.raises(TypeError):
                Vec2() / v # type:ignore

class TestDot:
    # matmul, rmatmul, dot

    def testDotVec(self):
        assert Vec2(500,-399) @ Vec2() == 0
        assert Vec2(-3,5) @ Vec2(4,5) == 13
        assert Vec2(6,0) @ Vec2(-2,0) == -12
        _checkNumNear(Vec2(1.4,0.3)@Vec2(-1.1,4.0),-0.34)
        _checkNumNear(Vec2(-2.9,-1.7)@Vec2(3.0,-2.0),-5.3)
        _checkNumNear(Vec2(5.3,5.1)@Vec2(1.1,-1.1),0.22)

    def testDotHuge(self):
        _checkNumNear(Vec2(1.9e125,-2e180)@Vec2(2e75,1.5e20),8e199)
        _checkNumNear(Vec2(-4e116,2.0)@Vec2(2.5e121,2e238),3e238)

    def testDotTiny(self):
        _checkNumClose(Vec2(1.7e-80,1.5e-55)@Vec2(1.7e-30,-1.5e-55),6.4e-111)
        _checkNumClose(Vec2(5e-220,-3e-150)@Vec2(6e-80,-4e-150),4.2e-299)

    def testDotSeq(self):
        assert Vec2(15,-1) @ (-2,-4) == -26
        assert Vec2(-16,-20) @ [-5,4] == 0
        _checkNumNear(Vec2(0.6,0.8)@Vec2(-0.8,-0.6), -0.96)
        _checkNumNear(Vec2(8.143,-1.448)@Vec2(-1.448,-8.143), 0)
        _checkNumNear(Vec2(4.1,0.3)@(0.5,-2.0), 1.45)
        _checkNumNear(Vec2(-0.71,-0.41)@[2.0,2.0], -2.24)

    def testDotPolar(self):
        for r1,t1,r2,t2 in (
            (1.5,25,2.5,35),
            (61,121,51,179),
            (1061,175,4,185),
            (8.9,500,7.1,-200)
        ):
            # standard formula, not stable near parallel
            dot1 = Vec2.fromPolarDeg(r1,t1) @ Vec2.fromPolarDeg(r2,t2)
            dot2 = r1 * r2 * math.cos(math.radians(t1-t2))
            _checkNumNear(dot1,dot2)

    def testDotZero(self):
        assert Vec2() @ Vec2(1.8,3.4) == 0
        assert Vec2(1e100,1e200) @ Vec2() == 0
        assert Vec2(4e-80,5e-180) @ Vec2() == 0

    def testDotParallel(self):
        assert Vec2(5,9) @ Vec2(10,18) == 212
        assert Vec2(-36,-42) @ Vec2(6,7) == -510
        _checkNumNear(Vec2(1.2,-1.6)@Vec2(3,-4),10)
        _checkNumNear(Vec2(-1.2,1.6)@Vec2(3,-4),-10)

    def testDotOrthogonal(self):
        assert Vec2(14,25) @ Vec2(-25,14) == 0
        assert Vec2(10,10) @ Vec2(3,-3) == 0
        _checkNumNear(Vec2(6.4,-3.2)@Vec2(0.45,0.9),0.0)
        _checkNumNear(Vec2(0.69,0.92)@Vec2(0.92/3,-0.23),0.0)

    def testDotFunc(self):
        assert Vec2.dot(Vec2(1,2),Vec2(3,4)) == 11
        assert Vec2.dot(Vec2(5,6),(7,8)) == 83
        assert Vec2.dot((9,10),Vec2(11,12)) == 219
        assert Vec2.dot(Vec2(13,14),[15,16]) == 419
        assert Vec2.dot([17,18],Vec2(19,20)) == 683
        assert Vec2.dot([21,22],[23,24]) == 1011
        assert Vec2.dot((25,26),(27,28)) == 1403
        assert Vec2.dot([29,30],(31,32)) == 1859
        assert Vec2.dot((33,34),[35,36]) == 2379

    def testRDot(self):
        assert (7,-6) @ Vec2(7,8) == 1
        assert [14,5] @ Vec2(-4,10) == -6
        _checkNumNear((0.3,-0.9)@Vec2(0.6,-0.7), 0.81)
        _checkNumNear([-6.0,-5.0]@Vec2(0.5,-1.5), 4.5)

    def testRDotPolar(self):
        for r1,t1,r2,t2 in (
            (56,-65,46,64),
            #(27.0,190,14.0,250),
            #(4.8,-12,4.8,-6)
        ):
            # standard formula, not stable near parallel
            dot1 = r1 * r2 * math.cos(math.radians(t1-t2))
            dot2 = Vec2.fromPolarDeg(r1,t1).asTuple() @ Vec2.fromPolarDeg(r2,t2)
            dot3 = Vec2.fromPolarDeg(r2,t2).asList() @ Vec2.fromPolarDeg(r1,t1)
            _checkNumNear(dot1,dot2)
            _checkNumNear(dot1,dot3)

    def testOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2(1e160,0) @ Vec2(1e160,0) # type:ignore
        with pytest.raises(OverflowError):
            Vec2(1e160,-1e160) @ (1e160,1e160) # type:ignore
        with pytest.raises(OverflowError):
            [1e250,-1e-250] @ Vec2(1e100,-1e100) # type:ignore
        with pytest.raises(OverflowError):
            Vec2.dot((-1e212,-1e222),[1e222,1e212])

    def testTypeError(self):
        for v in (False,'8',5,-1.5,object(),'z',[1,set()],(dict(),2.1)):
            with pytest.raises(TypeError):
                Vec2() @ v # type:ignore
            with pytest.raises(TypeError):
                v @ Vec2() # type:ignore
            with pytest.raises(TypeError):
                Vec2.dot(Vec2(),v) # type:ignore
            with pytest.raises(TypeError):
                Vec2.dot(v,Vec2()) # type:ignore
            with pytest.raises(TypeError):
                Vec2.dot(v,v) # type:ignore

    def testValueError(self):
        for v in ((-math.inf,math.nan),(math.nan,math.inf),(1,2,3,4,5),[],[dict()]):
            with pytest.raises(ValueError):
                Vec2() @ v # type:ignore
            with pytest.raises(ValueError):
                v @ Vec2() # type:ignore
            with pytest.raises(ValueError):
                Vec2.dot(Vec2(),v)
            with pytest.raises(ValueError):
                Vec2.dot(v,Vec2())
            with pytest.raises(ValueError):
                Vec2.dot(v,v)

class TestSign:
    # neg, pos

    def testNeg(self):
        assert -Vec2(10.1,11.1) == Vec2(-10.1,-11.1)
        assert Vec2() == -Vec2()
        assert Vec2(140,-240) == -Vec2(-140,240)
        v = Vec2(1.8,1.9)
        assert -v is not v
        assert v is not -v

    def testNegZero(self):
        v = Vec2()
        vv = -v
        assert v is not vv
        assert vv is not v
        def sameSign(a,b):
            aa = math.copysign(1.0,a)
            bb = math.copysign(1.0,b)
            return aa == bb
        assert sameSign(v.x,0.0)
        assert sameSign(v.y,0.0)
        assert sameSign(vv.x,-0.0)
        assert sameSign(vv.y,-0.0)

    def testPos(self):
        assert +Vec2(-5.1,5.2) == Vec2(-5.1,5.2)
        assert Vec2() == +Vec2()
        assert Vec2(-7,19) == +Vec2(-7,19)
        v = Vec2(5.3,-5.4)
        assert +v is v
        assert v is +v

    def testPosZero(self):
        v = Vec2()
        vv = +v
        assert vv is v
        assert v is vv
        def sameSign(a,b):
            aa = math.copysign(1.0,a)
            bb = math.copysign(1.0,b)
            return aa == bb
        assert sameSign(v.x,0.0)
        assert sameSign(v.y,0.0)
        assert sameSign(vv.x,0.0)
        assert sameSign(vv.y,0.0)

class TestMagnitude:
    # abs, magnitude, magnitudeSquared

    def testMagnitude(self):
        for v,m in (
            (Vec2(-1.0,0.0),1.0),
            (Vec2(0.0,1.0),1.0),
            (Vec2(3.0,4.0),5.0),
            (Vec2(5e20,1.2e21),1.3e21),
            (Vec2(-17.0,0.0),17.0),
            (Vec2(-0.0,-12.0),12.0)
        ):
            _checkNumNear(v.magnitude(),m)
            _checkNumNear(abs(v),m)

    def testMagnitudeHuge(self):
        _checkNumNear(Vec2(-4e100,-4e100).magnitude(),4e100*math.sqrt(2))
        _checkNumNear(abs(Vec2(-8e295,1.5e296)),1.7e296)

    def testMagnitudeTiny(self):
        _checkNumClose(Vec2(-1e-112,1e-112).magnitude(),1e-112*math.sqrt(2))
        _checkNumClose(abs(Vec2(1e-199,-2.4e-199)),2.6e-199)

    def testMagnitudeZero(self):
        assert abs(Vec2()) == 0.0
        assert Vec2().magnitude() == 0.0

    def testMagnitudePolar(self):
        for r,t in (
            (0.06,14),
            (5.0,79),
            (16.0,180),
            (89.0,269)
        ):
            _checkNumClose(Vec2.fromPolarDeg(r,t).magnitude(),r)
            _checkNumClose(abs(Vec2.fromPolarDeg(r,t)),r)

    def testMagnitudeSquared(self):
        for v,mm in (
            (Vec2(1.5,2.0),6.25),
            (Vec2(-8.0,-6.0),100.0),
            (Vec2(3.0,-1.0),10.0),
            (Vec2(math.sqrt(17),-5.0),42.0),
            (Vec2(7.0,0.0),49.0),
            (Vec2(0.0,-9.0),81.0)
        ):
            _checkNumNear(v.magnitudeSquared(),mm)

    def testMagnitudeSquaredHuge(self):
        _checkNumNear(Vec2(2.4e121,1.4e120).magnitudeSquared(),5.7796e242)
        _checkNumNear(Vec2(3e140,1e140).magnitudeSquared(),1e281)

    def testMagnitudeSquaredTiny(self):
        _checkNumClose(Vec2(3e-140,4e-140).magnitudeSquared(),2.5e-279)
        assert Vec2(-1.89e-163,-7.16e-165).magnitudeSquared() == 0.0

    def testMagnitudeSquaredZero(self):
        assert Vec2().magnitudeSquared() == 0.0

    def testMagnitudeSquaredPolar(self):
        for r,t in (
            (-7.6,31),
            (21.0,70),
            (42.0,-135),
            (996.0,-179)
        ):
            _checkNumClose(Vec2.fromPolarDeg(r,t).magnitudeSquared(),r*r)

    def testOverflowError(self):
        with pytest.raises(OverflowError):
            abs(Vec2(-1.4e308,-1.5e308))
        with pytest.raises(OverflowError):
            Vec2(1.6e308,1.7e308).magnitude()
        with pytest.raises(OverflowError):
            Vec2(1e154,1e154).magnitudeSquared()

class TestNormalize:
    # normalize

    def testNormalize(self):
        for v,vhat in (
            (Vec2(1.0,1.0),Vec2(math.sqrt(2),math.sqrt(2))/2),
            (Vec2(-999,0),Vec2(-1,0)),
            (Vec2(0,768),Vec2(0,1)),
            (Vec2(303,404),Vec2(0.6,0.8))
        ):
            _checkVecNear(v.normalize(),vhat)

    def testNormalizeHuge(self):
        _checkVecNear(Vec2(5e103,1.2e104).normalize(),Vec2(5,12)/13)
        _checkVecNear(Vec2(-3e212,-4e212).normalize(),Vec2(-3,-4)/5)

    def testNormalizeTiny(self):
        _checkVecClose(Vec2(8e-250,1.5e-249).normalize(),Vec2(8.0,15.0)/17.0)
        _checkVecClose(Vec2(-4e-320,3e-320).normalize(),Vec2(-0.8,0.6))

    def testNormalizePolar(self):
        for r,t in (
            (1.0,120),
            (5.77,-80),
            (51.0,-99),
            (790.5,-221)
        ):
            _checkVecClose(Vec2.fromPolarDeg(r,t).normalize(),Vec2.fromPolarDeg(1.0,t))

    def testZeroDivisionError(self):
        with pytest.raises(ZeroDivisionError):
            Vec2().normalize()
        with pytest.raises(ZeroDivisionError):
            Vec2(-0.0,-0.0).normalize()

    def testOverflowError(self):
        # magnitude too large and overflows
        with pytest.raises(OverflowError):
            Vec2(-1.6e308,-1.55e308).normalize()
        with pytest.raises(OverflowError):
            Vec2(1.41e308,1.42e308).normalize()

class TestCross:
    # cross

    def testCross(self):
        assert Vec2.cross(Vec2(1,2),Vec2(3,4)) == -2
        assert Vec2.cross(Vec2(-4,6),Vec2(5,-3)) == -18
        assert Vec2.cross(Vec2(8,4),Vec2(-3,-1)) == 4
        _checkNumNear(Vec2.cross(Vec2(5.5,-2.0),Vec2(2.5,-3.0)),-11.5)
        _checkNumNear(Vec2.cross(Vec2(-4.3,-2.2),Vec2(2.2,-2.0)),13.44)
        _checkNumNear(Vec2.cross(Vec2(-0.4,1.6),Vec2(1.6,-0.4)),-2.4)

    def testCrossHuge(self):
        _checkNumNear(Vec2.cross(Vec2(1e108,1e97),Vec2(1e102,1e92)),9e199)
        _checkNumNear(Vec2.cross(Vec2(-1.5e161,5e125),Vec2(5e125,-1.5e90)),-2.5e250)

    def testCrossTiny(self):
        _checkNumClose(Vec2.cross(Vec2(6.4e-180,-5e-75),Vec2(5e-226,5e-121)),5.7e-300)
        _checkNumClose(Vec2.cross(Vec2(-1.4e-152,1.2e-300),Vec2(1.2e-4,-1.4e-152)),5.2e-305)

    def testCrossSeq(self):
        assert Vec2.cross(Vec2(8,-5),(-4,-3)) == -44
        assert Vec2.cross(Vec2(-6,-9),[9,4]) == 57
        assert Vec2.cross((8,-3),(-7,4)) == 11
        assert Vec2.cross([-12,-13],[-6,6]) == -150
        assert Vec2.cross((16,5),[10,5]) == 30
        assert Vec2.cross([-10,-11],(-12,-13)) == -2
        _checkNumNear(Vec2.cross(Vec2(1.5,3.5),(2.5,2.5)),-5.0)
        _checkNumNear(Vec2.cross(Vec2(1.8,-3.1),[2.0,1.4]),8.72)
        _checkNumNear(Vec2.cross((-4.2,0.75),Vec2(2.0,1.0)),-5.7)
        _checkNumNear(Vec2.cross([7.6,1.7],Vec2(1.7,-0.5)),-6.69)

    def testCrossPolar(self):
        for r1,t1,r2,t2 in (
            (16.5,75,3.1,80),
            (12.0,-30,6.0,45),
            (8.1,160,5.7,-135),
            (5.6,-380,4.1,620)
        ):
            cross1 = Vec2.cross(Vec2.fromPolarDeg(r1,t1),Vec2.fromPolarDeg(r2,t2))
            cross2 = r1 * r2 * math.sin(math.radians(t2-t1))
            _checkNumNear(cross1,cross2,1e-14)

    def testCrossZero(self):
        assert Vec2.cross(Vec2(),Vec2()) == 0
        assert Vec2.cross(Vec2(8.66e212,-4.61e211),Vec2()) == 0
        assert Vec2.cross(Vec2(),Vec2(-6.64e-104,5.16e-103)) == 0

    def testCrossParallel(self):
        assert Vec2.cross(Vec2(8,-11),Vec2(24,-33)) == 0
        assert Vec2.cross(Vec2(-6,-14),Vec2(15,35)) == 0
        _checkNumNear(Vec2.cross(Vec2(-0.3,0.8),Vec2(1.2,-3.2)),0.0)
        _checkNumNear(Vec2.cross(Vec2(1.56,-2.56),Vec2(-1.56,2.56)),0.0)

    def testCrossOrthogonal(self):
        assert Vec2.cross(Vec2(5,12),Vec2(-12,5)) == 169
        assert Vec2.cross(Vec2(-6,13),Vec2(13,6)) == -205
        _checkNumNear(Vec2.cross(Vec2(2.2,1.8),Vec2(-2.7,3.3)),12.12)
        _checkNumNear(Vec2.cross(Vec2(17.2,2.0),Vec2(1.0,-8.6)),-149.92)

    def testTypeError(self):
        for v in ('',True,set(),'0.0',3.5,-4,(0,True),['',1.9]):
            with pytest.raises(TypeError):
                Vec2.cross(v,Vec2()) # type:ignore
            with pytest.raises(TypeError):
                Vec2.cross(Vec2(),v) # type:ignore
            with pytest.raises(TypeError):
                Vec2.cross(v,v) # type:ignore

    def testValueError(self):
        for v in ((5.5,math.inf),(math.nan,-4),(),[],(dict(),set(),object())):
            with pytest.raises(ValueError):
                Vec2.cross(v,Vec2()) # type:ignore
            with pytest.raises(ValueError):
                Vec2.cross(Vec2(),v) # type:ignore
            with pytest.raises(ValueError):
                Vec2.cross(v,v) # type:ignore

    def testOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2.cross((1e300,-1.0),(1e308,1e8))
        with pytest.raises(OverflowError):
            Vec2.cross([1e155,1.0],[1.0,1e155])

class TestDistance:
    # distance

    def testDist(self):
        _checkNumNear(Vec2.distance(Vec2(5,-3),Vec2(3,0)),math.sqrt(13))
        _checkNumNear(Vec2.distance(Vec2(-8.5,6.3),Vec2(-5.5,2.3)),5.0)
        _checkNumNear(Vec2.distance(Vec2(5.1,8.8),Vec2(5.9,8.8)),0.8)
        _checkNumNear(Vec2.distance(Vec2(-0.2,0.3),Vec2(-0.2,-0.4)),0.7)

    def testDistHuge(self):
        _checkNumNear(Vec2.distance(Vec2(1.1e215,9.7e214),Vec2(2.1e215,-3e213)),1e215*math.sqrt(2))
        _checkNumNear(Vec2.distance(Vec2(4.8e104,-6.73e103),Vec2(4.83e104,-7.13e103)),5e102,2e-15)

    def testDistTiny(self):
        _checkNumClose(Vec2.distance(Vec2(-6e-111,-5e-111),Vec2(6e-111,0.0)),1.3e-110)
        _checkNumClose(Vec2.distance(Vec2(8e-241,5e-241),Vec2(1.6e-240,-1e-240)),1.7e-240)

    def testDistZero(self):
        assert Vec2.distance(Vec2(),Vec2()) == 0.0
        v1 = Vec2(1.86,-3.71)
        v2 = Vec2(-6.62,5.04)
        assert Vec2.distance(v1,Vec2()) == v1.magnitude()
        assert Vec2.distance(Vec2(),v2) == v2.magnitude()

    def testDistSeq(self):
        _checkNumNear(Vec2.distance(Vec2(6.2,0.0),(5.2,0.0)),1.0)
        _checkNumNear(Vec2.distance(Vec2(3.7,-4.1),[6.7,-8.1]),5.0)
        _checkNumNear(Vec2.distance((4,6),Vec2(0,9)),5.0)
        _checkNumNear(Vec2.distance([0,8],Vec2(0,86)),78.0)
        _checkNumNear(Vec2.distance((108,973),(113,961)),13.0)
        _checkNumNear(Vec2.distance([82,-41],[83,-42]),math.sqrt(2))
        _checkNumNear(Vec2.distance((50,60),[51,64]),math.sqrt(17))
        _checkNumNear(Vec2.distance([-6,-8],(-21,-16)),17.0)

    def testTypeError(self):
        for v in (object(),set(),'8',[5,dict()],False):
            with pytest.raises(TypeError):
                Vec2.distance(Vec2(),v) # type:ignore
            with pytest.raises(TypeError):
                Vec2.distance(v,Vec2()) # type:ignore
            with pytest.raises(TypeError):
                Vec2.distance(v,v) # type:ignore

    def testValueError(self):
        for v in ((),[],(math.nan,math.nan),(math.inf,0.5),(-0.5,-math.inf),(1,2,3)):
            with pytest.raises(ValueError):
                Vec2.distance(Vec2(),v)
            with pytest.raises(ValueError):
                Vec2.distance(v,Vec2())
            with pytest.raises(ValueError):
                Vec2.distance(v,v)

    def testOverflowError(self):
        # difference magnitude too large
        with pytest.raises(OverflowError):
            Vec2.distance(Vec2(1e308,1e308),Vec2(-1e308,-1e308))
        with pytest.raises(OverflowError):
            Vec2.distance(Vec2(),Vec2(1.5e308,-1.5e308))

class TestLerp:
    # lerp

    def testLerp(self):
        _checkVecNear(Vec2.lerp(Vec2(12,-6),Vec2(15,18),2/3),Vec2(14,10))
        _checkVecNear(Vec2.lerp(Vec2(4,4),Vec2(9,9),0.2),Vec2(5,5))
        _checkVecNear(Vec2.lerp(Vec2(1,7),Vec2(-1,-3),-0.5),Vec2(2,12))
        _checkVecNear(Vec2.lerp(Vec2(16,80),Vec2(36,-20),1.2),Vec2(40,-40))
        _checkVecNear(Vec2.lerp(Vec2(1.5,2.5),Vec2(2.0,3.0),0.25),Vec2(1.625,2.625))
        _checkVecNear(Vec2.lerp(Vec2(-7.1,8.2),Vec2(-7.7,7.0),1/6),Vec2(-7.2,8.0))
        _checkVecNear(Vec2.lerp(Vec2(5,10),Vec2(10,20),0.75),Vec2(8.75,17.5))
        _checkVecNear(Vec2.lerp(Vec2(46,-21),Vec2(53,4),0.1),Vec2(46.7,-18.5))

    def testLerpHuge(self):
        _checkVecNear(Vec2.lerp(Vec2(1e100,1e100),Vec2(-5e100,-5e100),1/3),Vec2(-1e100,-1e100))
        _checkVecNear(Vec2.lerp(Vec2(7.8e250,-4.4e298),Vec2(7.0e250,3.6e298),0.875),
            Vec2(7.1e250,2.6e298))

    def testLerpTiny(self):
        _checkVecNear(Vec2.lerp(Vec2(1.4e-207,7.61e-206),Vec2(8e-208,7.49e-206),1/3),
            Vec2(1.2e-207,7.57e-206))
        _checkVecNear(Vec2.lerp(Vec2(4.86e-114,1.71e-114),Vec2(5.81e-114,-2.9e-115),3/5),
            Vec2(5.43e-114,5.1e-115))

    def testLerpSeq(self):
        _checkVecNear(Vec2.lerp(Vec2(6,8),(6,8),3.1),Vec2(6,8))
        _checkVecNear(Vec2.lerp(Vec2(-4,-18),[12,-20],0.5),Vec2(4,-19))
        _checkVecNear(Vec2.lerp((16,-16),Vec2(38,6),7/11),Vec2(30,-2))
        _checkVecNear(Vec2.lerp([0.5,-0.7],Vec2(0.9,-1.1),0.25),Vec2(0.6,-0.8))
        _checkVecNear(Vec2.lerp((104,204),(99,229),0.8),Vec2(100,224))
        _checkVecNear(Vec2.lerp([-0.04,0.13],[-0.11,0.2],2/7),Vec2(-0.06,0.15))
        _checkVecNear(Vec2.lerp((1/13,5/13),[-5/13,11/13],5/6),Vec2(-4/13,10/13))
        _checkVecNear(Vec2.lerp([32/15,-6/11],(41/15,-24/11),2/9),Vec2(34/15,-10/11))

    def testLerpZero(self):
        _checkVecNear(Vec2.lerp(Vec2(),Vec2(),0.0),Vec2())
        _checkVecNear(Vec2.lerp(Vec2(),Vec2(),10.0),Vec2())
        _checkVecNear(Vec2.lerp(Vec2(4,6),Vec2(),0.5),Vec2(2,3))
        _checkVecNear(Vec2.lerp(Vec2(-12,-16),Vec2(),0.75),Vec2(-3,-4))

    def testLerpEnds(self):
        _checkVecNear(Vec2.lerp(Vec2(56,81),Vec2(44,72),0.0),Vec2(56,81))
        _checkVecNear(Vec2.lerp(Vec2(-77,-97),Vec2(18,12),1.0),Vec2(18,12))

    def testLerpOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2.lerp(Vec2(1e308,0),Vec2(1.5e308,0),2.0)
        with pytest.raises(OverflowError):
            Vec2.lerp(Vec2(42,-1e305),Vec2(-42,-2e305),1e4)

    def testLerpTypeError(self):
        for v in ('0.1',True,dict(),[set(),2.0],(object(),object())):
            with pytest.raises(TypeError):
                Vec2.lerp(Vec2(),v,0.0) # type:ignore
            with pytest.raises(TypeError):
                Vec2.lerp(v,Vec2(),0.0) # type:ignore
            with pytest.raises(TypeError):
                Vec2.lerp(v,v,0.0) # type:ignore
        for t in (True,False,'',object()):
            with pytest.raises(TypeError):
                Vec2.lerp(Vec2(),Vec2(),t) # type:ignore

    def testLerpValueError(self):
        for v in ((math.inf,25.4),[-math.inf,math.nan],[],(1,3,6)):
            with pytest.raises(ValueError):
                Vec2.lerp(Vec2(),v,0.0)
            with pytest.raises(ValueError):
                Vec2.lerp(v,Vec2(),0.0)
            with pytest.raises(ValueError):
                Vec2.lerp(v,v,0.0)
        for t in (math.nan,math.inf,-math.inf):
            with pytest.raises(ValueError):
                Vec2.lerp(Vec2(),Vec2(),t)

class TestMidpoint:
    # midpoint

    def testMidpoint(self):
        _checkVecNear(Vec2.midpoint(Vec2(-12,-27),Vec2(12,27)),Vec2())
        _checkVecNear(Vec2.midpoint(Vec2(15,-17),Vec2(22,-20)),Vec2(18.5,-18.5))
        _checkVecNear(Vec2.midpoint(Vec2(0.3,-0.06),Vec2(1.2,-0.07)),Vec2(0.75,-0.065))
        _checkVecNear(Vec2.midpoint(Vec2(-5.4,-12.21),Vec2(-2.2,-12.28)),Vec2(-3.8,-12.245))

    def testMidpointHuge(self):
        _checkVecNear(Vec2.midpoint(Vec2(1e200,-1e205),Vec2(1.5e200,-1.7e205)),
            Vec2(1.25e200,-1.35e205))
        _checkVecNear(Vec2.midpoint(Vec2(-8.5e106,4.6e106),Vec2(-1.4e106,-5.6e106)),
            Vec2(-4.95e106,-5e105))

    def testMidpointTiny(self):
        _checkVecNear(Vec2.midpoint(Vec2(1.8e-303,4.75e-297),Vec2(3e-303,4.25e-297)),
            Vec2(2.4e-303,4.5e-297))
        _checkVecNear(Vec2.midpoint(Vec2(9.2e-141,-1.1e-140),Vec2(-9.5e-141,5.7e-140)),
            Vec2(1.5e-142,2.8e-140))

    def testMidpointSeq(self):
        _checkVecNear(Vec2.midpoint(Vec2(42,43),(44,45)),Vec2(43,44))
        _checkVecNear(Vec2.midpoint(Vec2(-1,5),[1,4]),Vec2(0,4.5))
        _checkVecNear(Vec2.midpoint((-12,-21),Vec2(4,28)),Vec2(-4,3.5))
        _checkVecNear(Vec2.midpoint([0.6,4.8],Vec2(1.5,4.2)),Vec2(1.05,4.5))
        _checkVecNear(Vec2.midpoint((0.3,0.4),(0.1,0.1)),Vec2(0.2,0.25))
        _checkVecNear(Vec2.midpoint([-0.6,1.5],[0.3,1.65]),Vec2(-0.15,1.575))
        _checkVecNear(Vec2.midpoint((6.3,10.71),[-5.5,9.73]),Vec2(0.4,10.22))
        _checkVecNear(Vec2.midpoint([-5,-8],(-17,-13)),Vec2(-11,-10.5))

    def testMidpointZero(self):
        _checkVecNear(Vec2.midpoint(Vec2(),Vec2()),Vec2())
        _checkVecNear(Vec2.midpoint(Vec2(15,18),Vec2()),Vec2(7.5,9.0))
        _checkVecNear(Vec2.midpoint(Vec2(),Vec2(-6,10)),Vec2(-3.0,5.0))
        _checkVecNear(Vec2.midpoint(Vec2(-90,17),Vec2(90,-17)),Vec2())

    def testMidpointOverflowError(self):
        # addition overflows
        with pytest.raises(OverflowError):
            Vec2.midpoint(Vec2(1.2e308,100),Vec2(1.3e308,-100))
        with pytest.raises(OverflowError):
            Vec2.midpoint(Vec2(6e-101,-5e307),Vec2(2.1e-101,-1.4e308))

    def testMidpointTypeError(self):
        for v in ('3.0',object(),False,[2.0,True],(set(),-1.0)):
            with pytest.raises(TypeError):
                Vec2.midpoint(Vec2(),v) # type:ignore
            with pytest.raises(TypeError):
                Vec2.midpoint(v,Vec2()) # type:ignore
            with pytest.raises(TypeError):
                Vec2.midpoint(v,v) # type:ignore

    def testMidpointValueError(self):
        for v in ([math.nan,-71],(71.0,math.inf),(),[5],(0.1,0.2,0.3,0.4)):
            with pytest.raises(ValueError):
                Vec2.midpoint(Vec2(),v)
            with pytest.raises(ValueError):
                Vec2.midpoint(v,Vec2())
            with pytest.raises(ValueError):
                Vec2.midpoint(v,v)

class TestPerp:
    # perp

    def testPerp(self):
        assert Vec2(1,0).perp() == Vec2(0,1)
        assert Vec2(0,1).perp() == Vec2(-1,0)
        assert Vec2(-1,0).perp() == Vec2(0,-1)
        assert Vec2(0,-1).perp() == Vec2(1,0)
        assert Vec2(7,7).perp() == Vec2(-7,7)
        assert Vec2(-7,7).perp() == Vec2(-7,-7)
        assert Vec2(-7,-7).perp() == Vec2(7,-7)
        assert Vec2(7,-7).perp() == Vec2(7,7)
        assert Vec2(2,5).perp() == Vec2(-5,2)
        assert Vec2(-5,2).perp() == Vec2(-2,-5)
        assert Vec2(-2,-5).perp() == Vec2(5,-2)
        assert Vec2(5,-2).perp() == Vec2(2,5)

    def testPerpZero(self):
        v = Vec2().perp()
        def sameSign(a,b):
            aa = math.copysign(1.0,a)
            bb = math.copysign(1.0,b)
            return aa == bb
        assert v == Vec2()
        assert sameSign(v.x,-1.0)
        assert sameSign(v.y,1.0)
        v = v.perp()
        assert v == Vec2()
        assert sameSign(v.x,-1.0)
        assert sameSign(v.y,-1.0)
        v = v.perp()
        assert v == Vec2()
        assert sameSign(v.x,1.0)
        assert sameSign(v.y,-1.0)
        v = v.perp()
        assert v == Vec2()
        assert sameSign(v.x,1.0)
        assert sameSign(v.y,1.0)

    def testPerpDot(self):
        for v in (
            Vec2(0.6,0),
            Vec2(6.1,0.3),
            Vec2(-9.6,4.8),
            Vec2(1.71,2.73),
            Vec2(-16.1,-3.29),
            Vec2(4.62,-7.41)
        ):
            _checkNumNear(v @ v.perp(), 0.0, 5e-15)

class TestPlaneAngle:
    # angleRad, angleDeg, signedAngleRad, signedAngleDeg

    def testAngleRad(self):
        pi = math.pi
        for v,a in (
            (Vec2(0.02,0.0),0.0),
            (Vec2(0.0,87.0),pi/2),
            (Vec2(-1.0,0.0),pi),
            (Vec2(0.0,-9.5),3*pi/2),
            (Vec2(5,5*math.sqrt(3)),pi/3),
            (Vec2(-1,-1),5*pi/4),
            (Vec2(math.sqrt(3),-1.0),11*pi/6),
            (Vec2(1.0,-1e-20),2*pi)
        ):
            _checkNumClose(v.angleRad(),a)

    def testAngleRadPolar(self):
        for r,t in (
            (51,0.1),
            (37,6.2),
            (7.5,3.14),
            (0.04,4.1),
            (0.68,1.3),
            (3.7,5.01)
        ):
            _checkNumClose(Vec2.fromPolarRad(r,t).angleRad(),t)

    def testAngleDeg(self):
        for v,a in (
            (Vec2(3,3),45),
            (Vec2(-7,7),135),
            (Vec2(-1.3e100,-1.3e100),225),
            (Vec2(1e-4,-1e-4),315),
            (Vec2(-5,0),180),
            (Vec2(0,-6),270),
            (Vec2(math.sqrt(3),1),30),
            (Vec2(1.0,-1e-20),360)
        ):
            _checkNumClose(v.angleDeg(),a)

    def testAngleDegPolar(self):
        for r,t in (
            (1.81,20),
            (7.33,171),
            (12.6,350),
            (77,228),
            (38,301),
            (16,180)
        ):
            _checkNumClose(Vec2.fromPolarDeg(r,t).angleDeg(),t)

    def testSignedAngleRad(self):
        pi = math.pi
        for v,a in (
            (Vec2(0.0,1.0),pi/2),
            (Vec2(0.0,-1.0),-pi/2),
            (Vec2(1.0,0.0),0.0),
            (Vec2(9,9),pi/4),
            (Vec2(0.5,-math.sqrt(3)/2),-pi/3),
            (Vec2(-1.0,1e-20),pi),
            (Vec2(-1.0,-1e-20),-pi)
        ):
            _checkNumClose(v.signedAngleRad(),a)

    def testSignedAngleRadPolar(self):
        for r,t in (
            (5,-1.5),
            (7,1.56),
            (15.1,0.9),
            (12.5,0.0),
            (6.6,-1.0)
        ):
            _checkNumClose(Vec2.fromPolarRad(r,t).signedAngleRad(),t)

    def testSignedAngleDeg(self):
        for v,a in (
            (Vec2(2.0,0.0),0),
            (Vec2(0.0,4.0),90),
            (Vec2(-6.0,1e-20),180),
            (Vec2(-6.0,-1e-20),-180),
            (Vec2(0.0,-8.0),-90),
            (Vec2(1,1)*math.sqrt(2)/2,45),
            (Vec2(3*math.sqrt(3),-3),-30)
        ):
            _checkNumClose(v.signedAngleDeg(),a)

    def testSignedAngleDegPolar(self):
        for r,t in (
            (5,9),
            (15,80),
            (17,175),
            (42,-21),
            (18,-90),
            (22,-160)
        ):
            _checkNumClose(Vec2.fromPolarDeg(r,t).signedAngleDeg(),t)

    def testValueError(self):
        with pytest.raises(ValueError):
            Vec2().angleRad()
        with pytest.raises(ValueError):
            Vec2().angleDeg()
        with pytest.raises(ValueError):
            Vec2().signedAngleRad()
        with pytest.raises(ValueError):
            Vec2().signedAngleDeg()

class TestToPolar:
    # toPolarRad, toPolarDeg

    def testToPolarRad(self):
        pi = math.pi
        for v,r,t in (
            (Vec2(4.2,0.0),4.2,0.0),
            (Vec2(0.0,6.2),6.2,pi/2),
            (Vec2(-0.8,0.0),0.8,pi),
            (Vec2(0.0,-0.06),0.06,3*pi/2),
            (Vec2(3,3),3*math.sqrt(2),pi/4),
            (Vec2(1.5,-1.5*math.sqrt(3)),3.0,5*pi/3)
        ):
            rr,tt = v.toPolarRad()
            _checkNumNear(r,rr)
            _checkNumNear(t,tt)

    def testToPolarDeg(self):
        for v,r,t in (
            (Vec2(0,6),6,90),
            (Vec2(-4,4),4*math.sqrt(2),135),
            (Vec2(-9,-9),9*math.sqrt(2),225),
            (Vec2(1,math.sqrt(3)),2,60),
            (Vec2(86,0),86,0),
            (Vec2(0,-1000),1000,270)
        ):
            rr,tt = v.toPolarDeg()
            _checkNumNear(r,rr)
            _checkNumNear(t,tt)

    def testToPolarHuge(self):
        pi = math.pi
        for v,r,tr,td in (
            (Vec2(1.71e180,-1.71e180),1.71e180*math.sqrt(2),7*pi/4,315),
            (Vec2(0.0,9.61e159),9.61e159,pi/2,90)
        ):
            rr,tt = v.toPolarRad()
            _checkNumNear(r,rr)
            _checkNumNear(tr,tt)
            rr,tt = v.toPolarDeg()
            _checkNumNear(r,rr)
            _checkNumNear(td,tt)

    def testToPolarTiny(self):
        pi = math.pi
        for v,r,tr,td in (
            (Vec2(1.6e-202,0.0),1.6e-202,0,0),
            (Vec2(-1.9e-171,1.9e-171),1.9e-171*math.sqrt(2),3*pi/4,135)
        ):
            rr,tt = v.toPolarRad()
            _checkNumClose(r,rr)
            _checkNumNear(tr,tt)
            rr,tt = v.toPolarDeg()
            _checkNumClose(r,rr)
            _checkNumNear(td,tt)

    def testToPolarFromPolarRad(self):
        for r,t in (
            (7.1,6),
            (15.21,4.3),
            (1.776,3.14),
            (9.81,1.57),
            (3.66,0.2),
            (1.998,2.3)
        ):
            rr,tt = Vec2.fromPolarRad(r,t).toPolarRad()
            _checkNumNear(r,rr)
            _checkNumNear(t,tt)

    def testToPolarFromPolarDeg(self):
        for r,t in (
            (77.3,350),
            (88.1,30),
            (7.5,90),
            (1.1,42),
            (1.91,146),
            (7.23,200)
        ):
            rr,tt = Vec2.fromPolarDeg(r,t).toPolarDeg()
            _checkNumNear(r,rr)
            _checkNumNear(t,tt)

    def testOverflowError(self):
        # magnitude too large
        with pytest.raises(OverflowError):
            Vec2(-1.4e308,1.4e308).toPolarRad()
        with pytest.raises(OverflowError):
            Vec2(1.5e308,-1.5e308).toPolarDeg()

    def testValueError(self):
        with pytest.raises(ValueError):
            Vec2().toPolarRad()
        with pytest.raises(ValueError):
            Vec2().toPolarDeg()

class TestRotate:
    # rotateRad, rotateDeg

    def testRotateRadOrigin(self):
        pi = math.pi
        _checkVecNear(Vec2(1.7,0).rotateRad(pi/2),Vec2(0,1.7))
        _checkVecNear(Vec2(3.1,3.1).rotateRad(pi/2),Vec2(-3.1,3.1))
        _checkVecNear(Vec2(-0.3,1.99).rotateRad(pi),Vec2(0.3,-1.99))
        _checkVecNear(Vec2(math.sqrt(3),1).rotateRad(pi/6),Vec2(1,math.sqrt(3)))
        _checkVecNear(Vec2(math.sqrt(2),math.sqrt(2)).rotateRad(-7*pi/12),Vec2(1,-math.sqrt(3)))
        _checkVecNear(Vec2(-9.9,1.1).rotateRad(-pi),Vec2(9.9,-1.1),2e-15)

    def testRotateRadPolarOrigin(self):
        for r,t,a in (
            (5,1.4,1.9),
            (3,-0.6,-4),
            (-7.2,-2.8,4.2),
            (1.0,1.0,1.0),
            (17.5,-0.3,0.7),
            (3.61,0.13,-0.4)
        ):
            _checkVecNear(Vec2.fromPolarRad(r,t).rotateRad(a),Vec2.fromPolarRad(r,t+a))

    def testRotateDegOrigin(self):
        _checkVecNear(Vec2(4.0,0).rotateDeg(-90),Vec2(0,-4.0))
        _checkVecNear(Vec2(3*math.sqrt(3),-3).rotateDeg(30),Vec2(6,0))
        _checkVecNear(Vec2(-math.sqrt(2),-math.sqrt(2)).rotateDeg(-15),Vec2(-math.sqrt(3),-1))
        _checkVecNear(Vec2(0,3).rotateDeg(210),Vec2(1.5,-1.5*math.sqrt(3)))

    def testRotateDegPolarOrigin(self):
        for r,t,a in (
            (8.3,-61,48),
            (1.4,323,-180),
            (16.0,58,43),
            (9.234,-51,119),
            (6.602,-34,-123),
            (4.5,45,135)
        ):
            _checkVecNear(Vec2.fromPolarDeg(r,t).rotateDeg(a),Vec2.fromPolarDeg(r,t+a))

    def testRotateRadCenter(self):
        pi = math.pi
        _checkVecNear(Vec2(1.9,0.9).rotateRad(pi/4,(1.2,1.6)),Vec2(1.2+0.7*math.sqrt(2),1.6))
        _checkVecNear(Vec2(5,-5).rotateRad(-pi/2,[3,-3]),Vec2(1,-5))
        _checkVecNear(Vec2(12,-6).rotateRad(pi,Vec2(9,-6)),Vec2(6,-6))
        _checkVecNear(Vec2(4.3,1.4).rotateRad(-pi,Vec2(-3.6,1.2)),Vec2(-11.5,1.0))

    def testRotateRadPolarCenter(self):
        for r,t,a,c in (
            (1.6,0.35,0.36,(-10.4,-6.2)),
            (-3.7,1.41,-0.68,(14.5,-2.1)),
            (8.2,-3.07,1.66,(-6.4,0.0)),
            (3.6,0.1,0.1,(0.0,-4.9))
        ):
            _checkVecNear((c+Vec2.fromPolarRad(r,t)).rotateRad(a,c),c+Vec2.fromPolarRad(r,t+a))

    def testRotateDegCenter(self):
        _checkVecNear(Vec2(5,9).rotateDeg(90,Vec2(-8,-1)),Vec2(-18,12))
        _checkVecNear(Vec2(-6,-10).rotateDeg(-90,Vec2(-5,-10)),Vec2(-5,-9))
        _checkVecNear(Vec2(6,4).rotateDeg(-45,[4,4]),Vec2(4+math.sqrt(2),4-math.sqrt(2)))
        _checkVecNear(Vec2(3,7).rotateDeg(180,(16,-4)),Vec2(29,-15))

    def testRotateDegPolarCenter(self):
        for r,t,a,c in (
            (7.8,4.1,-0.3,[18.6,-4.14]),
            (3.91,1.57,3.14,[-6,4]),
            (5.05,0.6,-0.91,[-1.8,4.08]),
            (-6.1,-1.44,2.6,[-6.16,5.16])
        ):
            _checkVecNear((c+Vec2.fromPolarDeg(r,t)).rotateDeg(a,c),c+Vec2.fromPolarDeg(r,t+a))

    def testRotateZero(self):
        assert Vec2().rotateRad(0) == Vec2()
        assert Vec2().rotateRad(-2) == Vec2()
        assert Vec2().rotateDeg(0,(0,0)) == Vec2()
        assert Vec2().rotateDeg(50,[0,0]) == Vec2()

    def testRotateZeroCenter(self):
        _checkVecNear(Vec2(4,5).rotateRad(1,Vec2(4,5)),Vec2(4,5))
        _checkVecNear(Vec2(-1,-2).rotateDeg(30,Vec2(-1,-2)),Vec2(-1,-2))
        _checkVecNear(Vec2(8.53,7.66).rotateDeg(-80,(8.53,7.66)),Vec2(8.53,7.66))
        _checkVecNear(Vec2(-1.93,6.36).rotateRad(-1.4,[-1.93,6.36]),Vec2(-1.93,6.36))

    def testRotateHuge(self):
        _checkVecNear(Vec2(6.1e290,-1.4e288).rotateDeg(90),Vec2(1.4e288,6.1e290),5e-14)
        _checkVecNear(Vec2(-1e300,-1e300).rotateRad(math.pi,[1e300,1e300]),Vec2(3e300,3e300))

    def testRotateTiny(self):
        _checkVecClose(Vec2(1.5e-271,2e-271).rotateRad(-math.pi/2,(1.5e-271,1.5e-271)),
            Vec2(2e-271,1.5e-271))
        _checkVecClose(Vec2(-1.11e-111,2.34e-111).rotateDeg(180),Vec2(1.11e-111,-2.34e-111))

    def testTypeError(self):
        for a in (True,'',dict()):
            with pytest.raises(TypeError):
                Vec2().rotateRad(a) # type:ignore
            with pytest.raises(TypeError):
                Vec2().rotateDeg(a) # type:ignore
        for c in ('abc',set(),True,(True,0.0),[1,object()]):
            with pytest.raises(TypeError):
                Vec2().rotateRad(0.0,c) # type:ignore
            with pytest.raises(TypeError):
                Vec2().rotateDeg(0.0,c) # type:ignore

    def testValueError(self):
        for a in (math.inf,math.nan):
            with pytest.raises(ValueError):
                Vec2().rotateRad(a)
            with pytest.raises(ValueError):
                Vec2().rotateDeg(a)
        for c in ((math.nan,1.6),(-0.8,-math.inf),(),[7,8,9],(set(),dict(),object())):
            with pytest.raises(ValueError):
                Vec2().rotateRad(0.0,c)
            with pytest.raises(ValueError):
                Vec2().rotateDeg(0.0,c)

class TestMultivalue:
    # directionAndMagnitude, sincos, sincosRadius

    def testDirAndMag(self):
        v1 = Vec2(3,4)
        assert v1.directionAndMagnitude() == (v1.normalize(),v1.magnitude())
        v2 = Vec2(0.6,-1.1)
        assert v2.directionAndMagnitude() == (v2.normalize(),v2.magnitude())

    def testSinCos(self):
        for v in (Vec2(5,7),Vec2(-6.5,12.2),Vec2(7.9,-3.1)):
            a = v.angleRad()
            s,c = v.sincos()
            _checkNumNear(math.sin(a),s)
            _checkNumNear(math.cos(a),c)

    def testSinCosRadius(self):
        for v in (Vec2(1.5,-3),Vec2(10.1,9.4),Vec2(4.6,-1.4)):
            s,c = v.sincos()
            r = v.magnitude()
            assert v.sincosRadius() == (s,c,r)

    def testZeroDivisionError(self):
        with pytest.raises(ZeroDivisionError):
            Vec2().directionAndMagnitude()
        with pytest.raises(ZeroDivisionError):
            Vec2().sincos()
        with pytest.raises(ZeroDivisionError):
            Vec2().sincosRadius()

class TestAngleBetween:
    # angleBetweenRad, angleBetweenDeg

    def testAngleBetweenRad(self):
        pi = math.pi
        for u,v,a in (
            (Vec2(1.5,6.4),Vec2(3.0,12.8),0.0),
            (Vec2(0,1),Vec2(1,0),pi/2),
            (Vec2(-math.sqrt(3),1),Vec2(-math.sqrt(3),-1),pi/3),
            (Vec2(7,9),Vec2(-7,-9),pi),
            (Vec2(1,-1),Vec2(0,0.0001),3*pi/4),
            (Vec2(-6.81,-6.81),Vec2(-2.0,-2.0*math.sqrt(3)),pi/12)
        ):
            _checkNumNear(Vec2.angleBetweenRad(u,v),a)

    def testAngleBetweenDeg(self):
        for u,v,a in (
            (Vec2(1,-2),Vec2(3,-6),0),
            (Vec2(-1,0),Vec2(1,0),180),
            (Vec2(4,-4),Vec2(-4,-4),90),
            (Vec2(-6,6),Vec2(-0.5,0.5*math.sqrt(3)),15),
            (Vec2(0,0.017),Vec2(28.9,-28.9),135),
            (Vec2(1,math.sqrt(3)),Vec2(1,-math.sqrt(3)),120)
        ):
            _checkNumNear(Vec2.angleBetweenDeg(u,v),a)

    def testAngleBetweenHuge(self):
        _checkNumNear(Vec2.angleBetweenRad(Vec2(-1e104,0),Vec2(0,3e104)),math.pi/2)
        _checkNumNear(Vec2.angleBetweenDeg(
            Vec2(1e250*math.sqrt(3),1e250),Vec2(1e250*math.sqrt(3),-1e250)),60)

    def testAngleBetweenTiny(self):
        _checkNumNear(Vec2.angleBetweenRad(
            Vec2(-1e-183,1e-183*math.sqrt(3)),Vec2(-1e-183,-1e-183*math.sqrt(3))),2*math.pi/3)
        _checkNumNear(Vec2.angleBetweenDeg(Vec2(1e-95,0),Vec2(0,-1e-99)),90)

    def testAngleBetweenRadSeq(self):
        pi = math.pi
        _checkNumNear(Vec2.angleBetweenRad(Vec2(1,1),(0,6)),pi/4)
        _checkNumNear(Vec2.angleBetweenRad(Vec2(4,0),[-3,-3]),3*pi/4)
        _checkNumNear(Vec2.angleBetweenRad((6.8,9.1),Vec2(-6.8,-9.1)),pi)
        _checkNumNear(Vec2.angleBetweenRad([7.1,-3.8],Vec2(-3.8,-7.1)),pi/2)
        _checkNumNear(Vec2.angleBetweenRad((4.6,-4.6),(-3.1,-3.1)),pi/2)
        _checkNumNear(Vec2.angleBetweenRad([-6,6],[0,3.14]),pi/4)
        _checkNumNear(Vec2.angleBetweenRad((-3.63,0.02),[3.63,-0.02]),pi)
        _checkNumNear(Vec2.angleBetweenRad([0,-0.01],(-0.03,0.03)),3*pi/4)

    def testAngleBetweenDegSeq(self):
        _checkNumNear(Vec2.angleBetweenDeg(Vec2(-1.5,0),(0,-0.0001)),90)
        _checkNumNear(Vec2.angleBetweenDeg(Vec2(1.66,-3.66),[-3.32,7.32]),180)
        _checkNumNear(Vec2.angleBetweenDeg((1.1,-2.5),Vec2(2.2,-5.0)),0)
        _checkNumNear(Vec2.angleBetweenDeg([6.3,-6.3],Vec2(2.9,0)),45)
        _checkNumNear(Vec2.angleBetweenDeg((-2.51,7.06),(7.53,-21.18)),180)
        _checkNumNear(Vec2.angleBetweenDeg([-4.3,4.2],[-4.2,-4.3]),90)
        _checkNumNear(Vec2.angleBetweenDeg((7,7),[0,-0.000984]),135)
        _checkNumNear(Vec2.angleBetweenDeg([0.0,-4.8],(-3,-3)),45)

    def testAngleBetweenRadPolar(self):
        for r,t,a in (
            (6.2,-2.6,2.2),
            (3.91,0.6,0.41),
            (0.24,1.4,-0.2),
            (16.3,1.8,1.8),
            (3.41,-0.9,-2.81),
            (6.6,2.2,-1.1)
        ):
            _checkNumNear(Vec2.angleBetweenRad(Vec2.fromPolarRad(r,t),Vec2.fromPolarRad(r,t+a)),
                abs(a))

    def testAngleBetweenDegPolar(self):
        for r,t,a in (
            (4.12,61,79),
            (3.88,170,175),
            (71.2,33,-126),
            (0.0023,250,-90),
            (0.36,-66,42),
            (2.1,21,21)
        ):
            _checkNumNear(Vec2.angleBetweenDeg(Vec2.fromPolarDeg(r,t),Vec2.fromPolarDeg(r,t+a)),
                abs(a))

    def testAngleBetweenValueError(self):
        for v in (Vec2(),(17.0,math.inf),(math.nan,4.2),[],(),(1,2,3,4,5,6)):
            with pytest.raises(ValueError):
                Vec2.angleBetweenRad(Vec2(1,1),v)
            with pytest.raises(ValueError):
                Vec2.angleBetweenRad(v,Vec2(-1,-1))
            with pytest.raises(ValueError):
                Vec2.angleBetweenRad(v,v)
            with pytest.raises(ValueError):
                Vec2.angleBetweenDeg(Vec2(2,2),v)
            with pytest.raises(ValueError):
                Vec2.angleBetweenDeg(v,Vec2(-2,-2))
            with pytest.raises(ValueError):
                Vec2.angleBetweenDeg(v,v)

    def testAngleBetweenTypeError(self):
        for v in ('e',dict(),[set(),3.6],(4.5,object())):
            with pytest.raises(TypeError):
                Vec2.angleBetweenRad(Vec2(3,3),v) # type:ignore
            with pytest.raises(TypeError):
                Vec2.angleBetweenRad(v,Vec2(-3,-3)) # type:ignore
            with pytest.raises(TypeError):
                Vec2.angleBetweenRad(v,v) # type:ignore
            with pytest.raises(TypeError):
                Vec2.angleBetweenDeg(Vec2(4,4),v) # type:ignore
            with pytest.raises(TypeError):
                Vec2.angleBetweenDeg(v,Vec2(-4,-4)) # type:ignore
            with pytest.raises(TypeError):
                Vec2.angleBetweenDeg(v,v) # type:ignore

    def testAngleBetweenOverflowError(self):
        # if the normalize step cannot happen
        with pytest.raises(OverflowError):
            Vec2.angleBetweenRad(Vec2(5,5),Vec2(1.45e308,-1.45e308))
        with pytest.raises(OverflowError):
            Vec2.angleBetweenDeg(Vec2(-1.55e308,1.55e308),Vec2(4,3))

class TestProjection:
    # projectOnto

    def testProject(self):
        for onto,sPara,sPerp in (
            (Vec2(1,0),5,0),
            (Vec2(0,1),4,4),
            (Vec2(6.41,-2.98),1.71,0.31),
            (Vec2(-12.77,-8.92),-3.6,0.42),
            (Vec2(9,9),-3,-2),
            (Vec2(0.3,2.9),-2,1.5),
            (Vec2(3.5,0),-1.6,0),
            (Vec2(4.1,0),0,8.2),
            (Vec2(0,1.61),4.3,0),
            (Vec2(0,7.12),0,-4.8)
        ):
            perp = onto.perp()
            _checkNumNear(onto@perp,0.0,1e-14)
            v = sPara*onto + sPerp*perp
            _checkVecNear(v.projectOnto(onto),sPara*onto)

    def testProjectPolar(self):
        for r1,t1,r2,t2 in (
            (16.3,25,12.2,-72),
            (6,140,2,173),
            (0.02,35,0.07,21),
            (5.815,86,3.774,-54)
        ):
            v1 = Vec2.fromPolarDeg(r1,t1)
            v2 = Vec2.fromPolarDeg(r2,t2)
            _checkVecNear(v1.projectOnto(v2),v2.normalize()*r1*math.cos(math.radians(t1-t2)))
            _checkVecNear(v2.projectOnto(v1),v1.normalize()*r2*math.cos(math.radians(t1-t2)))

    def testProjectHuge(self):
        _checkVecNear(Vec2(3e240,6e240).projectOnto(Vec2(1e180,0)),Vec2(3e240,0))
        _checkVecNear(Vec2(-1.4e80,1.4e80).projectOnto(Vec2(0,1.61e92)),Vec2(0,1.4e80))

    def testProjectTiny(self):
        _checkVecClose(Vec2(5.2e-208,6.2e-209).projectOnto(Vec2(1e-99,0)),Vec2(5.2e-208,0))
        _checkVecClose(Vec2(1.6e-80,1.6e-80).projectOnto(Vec2(0,-3.14e-90)),Vec2(0,1.6e-80))

    def testProjectSeq(self):
        _checkVecNear(Vec2(5,8).projectOnto((2,-3)),(-14/13)*Vec2(2,-3))
        _checkVecNear(Vec2(-4,7).projectOnto([-3,-1]),(5/10)*Vec2(-3,-1))

    def testProjectZero(self):
        _checkVecNear(Vec2().projectOnto(Vec2(55,66)),Vec2())

    def testProjectZeroDivisionError(self):
        with pytest.raises(ZeroDivisionError):
            Vec2().projectOnto(Vec2())
        with pytest.raises(ZeroDivisionError):
            Vec2(10,20).projectOnto(Vec2())

    def testProjectValueError(self):
        for v in ([],(),(object(),object(),object()),(0,math.inf),[0,math.nan]):
            with pytest.raises(ValueError):
                Vec2().projectOnto(v)

    def testProjectTypeError(self):
        for v in (False,'(1,2)',set(),[0,True],(dict(),0),4.5):
            with pytest.raises(TypeError):
                Vec2().projectOnto(v) # type:ignore

    def testProjectOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2().projectOnto(Vec2(-1.53e308,-1.54e308))

class TestRejection:
    # rejectFrom

    def testReject(self):
        for from_,sPara,sPerp in (
            (Vec2(1,0),6.3,5.9),
            (Vec2(0,1),1.6,0),
            (Vec2(7.12,-4.33),1.008,-3.612),
            (Vec2(-6.901,-4.301),-4.77,9.81),
            (Vec2(-8,4),3,1.7),
            (Vec2(7.1,3.4),9.01,8.99),
            (Vec2(5.9,0),1.61,0),
            (Vec2(3.44,0),0,-2.69),
            (Vec2(0,-3.163),-1.99,0),
            (Vec2(0,-8.123),0,-2.8)
        ):
            perp = from_.perp()
            _checkNumNear(from_@perp,0.0,1e-14)
            v = sPara*from_ + sPerp*perp
            _checkVecNear(v.rejectFrom(from_),sPerp*perp)

    def testRejectPolar(self):
        for r1,t1,r2,t2 in (
            (14.2,37,6.4,104),
            (4.88,-52,3.902,12),
            (7.91,70,3.64,170),
            (5.7,-12,5.77,-144)
        ):
            v1 = Vec2.fromPolarDeg(r1,t1)
            v2 = Vec2.fromPolarDeg(r2,t2)
            _checkVecNear(v1.rejectFrom(v2),v2.perp().normalize()*r1*math.sin(math.radians(t1-t2)))
            _checkVecNear(v2.rejectFrom(v1),v1.perp().normalize()*r2*math.sin(math.radians(t2-t1)))

    def testRejectHuge(self):
        _checkVecNear(Vec2(5.92e199,6.41e199).rejectFrom(Vec2(0,3.33e198)),Vec2(5.92e199,0))
        _checkVecNear(Vec2(9.44e78,1.69e79).rejectFrom(Vec2(-6.12e79,0)),Vec2(0,1.69e79))

    def testRejectTiny(self):
        _checkVecClose(Vec2(2.43e-243,5.7e-245).rejectFrom(Vec2(0,6.12e-240)),Vec2(2.43e-243,0))
        _checkVecClose(Vec2(1.9e-82,4.9e-82).rejectFrom(Vec2(5.9e-82,0)),Vec2(0,4.9e-82))

    def testRejectSeq(self):
        _checkVecNear(Vec2(4,5).rejectFrom(Vec2(3,-2)),(4,5)-(2/13)*Vec2(3,-2))
        _checkVecNear(Vec2(-3,8).rejectFrom(Vec2(1,5)),(-3,8)-(37/26)*Vec2(1,5))

    def testRejectZero(self):
        _checkVecNear(Vec2().rejectFrom(Vec2(-3,-4)),Vec2())

    def testRejectZeroDivisionError(self):
        with pytest.raises(ZeroDivisionError):
            Vec2().rejectFrom(Vec2())
        with pytest.raises(ZeroDivisionError):
            Vec2(-5,-6).rejectFrom(Vec2())

    def testRejectValueError(self):
        for v in ([2],(),[set(),dict(),object()],(1,math.nan),(math.inf,-math.inf)):
            with pytest.raises(ValueError):
                Vec2().rejectFrom(v)

    def testRejectTypeError(self):
        for v in (True,'==',dict(),[object(),5.6],(0,True),1.6):
            with pytest.raises(TypeError):
                Vec2().rejectFrom(v) # type:ignore

    def testRejectOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2().rejectFrom(Vec2(-1.55e308,1.56e308))

class TestReflectionPlane:
    # reflectAcrossPlane

    def testReflectPlane(self):
        for normal,sPara,sPerp in (
            (Vec2(3,-4),1.81,4.71),
            (Vec2(-1.44,2.89),3.23,-0.46),
            (Vec2(-18,4.5),-3.5,-1.6),
            (Vec2(6.2,-12.4),1.8,1.8),
            (Vec2(3.34,4.14),1.414,2.135),
            (Vec2(-4,-9),6,8),
            (Vec2(-3.6,0),6.4,0),
            (Vec2(-9.1,0),0,-1.3),
            (Vec2(0,4.31),3.61,0),
            (Vec2(0,-9.99),0,1.62)
        ):
            perp = normal.perp()
            _checkNumNear(normal@perp,0.0,1e-14)
            v = sPara*normal + sPerp*perp
            _checkVecNear(v.reflectAcrossPlane(normal),sPerp*perp-sPara*normal)

    def testReflectPlanePolar(self):
        for r1,t1,r2,t2 in (
            (1.54,38,2.66,124),
            (1.64,-99,6.3,145),
            (4.44,-19,5.55,-109),
            (7.12,151,8.9,-22)
        ):
            v1 = Vec2.fromPolarDeg(r1,t1)
            v2 = Vec2.fromPolarDeg(r2,t2)
            _checkVecNear(v1.reflectAcrossPlane(v2),Vec2.fromPolarDeg(r1,t2+180-(t1-t2)))
            _checkVecNear(v2.reflectAcrossPlane(v1),Vec2.fromPolarDeg(r2,t1+180-(t2-t1)))

    def testReflectPlaneHuge(self):
        _checkVecNear(Vec2(6.5e175,-1.24e175).reflectAcrossPlane(Vec2(1e176,0)),
            Vec2(-6.5e175,-1.24e175))
        _checkVecNear(Vec2(1.32e68,3.71e68).reflectAcrossPlane(Vec2(0,-9.9e65)),
            Vec2(1.32e68,-3.71e68))

    def testReflectPlaneTiny(self):
        _checkVecClose(Vec2(-6.4e-193,-4.49e-193).reflectAcrossPlane(Vec2(-1.96e-196,0)),
            Vec2(6.4e-193,-4.49e-193))
        _checkVecClose(Vec2(-7.13e-89,1.65e-89).reflectAcrossPlane(Vec2(0,9.2e-92)),
            Vec2(-7.13e-89,-1.65e-89))

    def testReflectPlaneSeq(self):
        _checkVecNear(Vec2(6,2).reflectAcrossPlane((3,4)),(6,2)-2*(26/25)*Vec2(3,4))
        _checkVecNear(Vec2(7,-4).reflectAcrossPlane([-2,5]),[7,-4]-2*(-34/29)*Vec2(-2,5))

    def testReflectPlaneZero(self):
        _checkVecNear(Vec2().reflectAcrossPlane(Vec2(-1,2)),Vec2())

    def testReflectPlaneZeroDivisionError(self):
        with pytest.raises(ZeroDivisionError):
            Vec2().reflectAcrossPlane(Vec2())
        with pytest.raises(ZeroDivisionError):
            Vec2(1.4,-1.6).reflectAcrossPlane(Vec2())

    def testReflectPlaneValueError(self):
        for v in ((),(1,),(math.inf,2,True),[],[math.inf,-math.inf],(math.nan,0)):
            with pytest.raises(ValueError):
                Vec2().reflectAcrossPlane(v)

    def testReflectPlaneTypeError(self):
        for v in ((1,'.'),[True,set()],object(),'_',0.3,dict()):
            with pytest.raises(TypeError):
                Vec2().reflectAcrossPlane(v) # type:ignore

    def testReflectPlaneOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2().reflectAcrossPlane(Vec2(-1.61e308,-1.62e308))

class TestReflectionAxis:
    # reflectAlongAxis

    def testReflectAxis(self):
        for axis,sPara,sPerp in (
            (Vec2(11,-4),-3.6,2.843),
            (Vec2(6.12,3.9),1.55,6.02),
            (Vec2(5.43,12),-11,-5),
            (Vec2(-6.24,-1.61),4.3,-4.5),
            (Vec2(-1.99,2.99),-1.9,-4.9),
            (Vec2(1.63,10.02),1.02,-0.13),
            (Vec2(5.12,0),1.41,0),
            (Vec2(-8.2,0),0,6.88),
            (Vec2(0,-6.103),-8.2,0),
            (Vec2(0,6.203),0,-12.0)
        ):
            perp = axis.perp()
            _checkNumNear(axis@perp,0.0,1e-14)
            v = sPara*axis + sPerp*perp
            _checkVecNear(v.reflectAlongAxis(axis),sPara*axis-sPerp*perp)

    def testReflectAxisPolar(self):
        for r1,t1,r2,t2 in (
            (1.4,15,1.6,98),
            (6.33,82,4.34,165),
            (3.12,76,0.18,-162),
            (5.22,-140,2.02,-16)
        ):
            v1 = Vec2.fromPolarDeg(r1,t1)
            v2 = Vec2.fromPolarDeg(r2,t2)
            _checkVecNear(v1.reflectAlongAxis(v2),Vec2.fromPolarDeg(r1,t2-(t1-t2)))
            _checkVecNear(v2.reflectAlongAxis(v1),Vec2.fromPolarDeg(r2,t1-(t2-t1)))

    def testReflectAxisHuge(self):
        _checkVecNear(Vec2(-1.12e86,4.35e85).reflectAlongAxis(Vec2(1.7e80,0)),
            Vec2(-1.12e86,-4.35e85))
        _checkVecNear(Vec2(-7.88e205,1.36e206).reflectAlongAxis(Vec2(0,1.89e203)),
            Vec2(7.88e205,1.36e206))

    def testReflectAxisTiny(self):
        _checkVecClose(Vec2(1.366e-93,-1.466e-93).reflectAlongAxis(Vec2(0,4.32e-92)),
            Vec2(-1.366e-93,-1.466e-93))
        _checkVecClose(Vec2(3.12e-177,5.21e-178).reflectAlongAxis(Vec2(9.75e-177,0)),
            Vec2(3.12e-177,-5.21e-178))

    def testReflectAxisSeq(self):
        _checkVecNear(Vec2(7,-2).reflectAlongAxis(Vec2(5,10)),2*(3/25)*Vec2(5,10)-(7,-2))
        _checkVecNear(Vec2(6,5).reflectAlongAxis(Vec2(-4,-6)),2*(-27/26)*Vec2(-4,-6)-[6,5])

    def testReflectAxisZero(self):
        _checkVecNear(Vec2().reflectAlongAxis(Vec2(3,-4)),Vec2())

    def testReflectAxisZeroDivisionError(self):
        with pytest.raises(ZeroDivisionError):
            Vec2().reflectAlongAxis(Vec2())
        with pytest.raises(ZeroDivisionError):
            Vec2(3.5,-2.8).reflectAlongAxis(Vec2())

    def testReflectAxisValueError(self):
        for v in ([],[2,4,8],(set(),),(1,math.inf),(math.nan,math.nan)):
            with pytest.raises(ValueError):
                Vec2().reflectAlongAxis(v)

    def testReflectAxisTypeError(self):
        for v in (object(),'***',[True,math.inf],(set(),math.nan),dict()):
            with pytest.raises(TypeError):
                Vec2().reflectAlongAxis(v) # type:ignore

    def testReflectAxisOverflowError(self):
        with pytest.raises(OverflowError):
            Vec2().reflectAlongAxis(Vec2(1.7e308,1.7e308))

class TestAreNearlyEqual:
    # areNearlyEqual

    def testPass(self):
        assert Vec2.areNearlyEqual(Vec2(1,1),Vec2(1,1+9e-10),relTol=0.0,absTol=1e-9)
        assert Vec2.areNearlyEqual(Vec2(-1,-1),Vec2(-1+1e-9,-1),relTol=0.0,absTol=1e-9)
        assert Vec2.areNearlyEqual(Vec2(5.3,-3.3),Vec2(5.3-6e-9,-3.3),relTol=1e-9,absTol=0.0)
        assert Vec2.areNearlyEqual(Vec2(-1.6,4.2),Vec2(-1.6,4.2-4e-9),relTol=1e-9,absTol=0.0)

    def testFail(self):
        assert not Vec2.areNearlyEqual(Vec2(1,1),Vec2(1,1+1e-9),relTol=0.0,absTol=1e-9)
        assert not Vec2.areNearlyEqual(Vec2(-1,-1),Vec2(-1+1.1e-9,-1),relTol=0.0,absTol=1e-9)
        assert not Vec2.areNearlyEqual(Vec2(5.3,-3.3),Vec2(5.3-7e-9,-3.3),relTol=1e-9,absTol=0.0)
        assert not Vec2.areNearlyEqual(Vec2(-1.6,4.2),Vec2(-1.6,4.2-5e-9),relTol=1e-9,absTol=0.0)

class TestAreNearlyParallel:
    # areNearlyParallel

    def testPass(self):
        assert Vec2.areNearlyParallel(Vec2(-1.0,0.0),Vec2(1.0,1e-9),tol=1e-9)
        assert Vec2.areNearlyParallel(Vec2(0.1,1.3),Vec2(0.2,2.6+3e-8),tol=1e-9)
        assert Vec2.areNearlyParallel(Vec2(3.6,-5.1),Vec2(3.6-7e-9,-5.1),tol=1e-9)
        assert Vec2.areNearlyParallel(Vec2(-2.4,-3.3),Vec2(2.4-5e-9,3.3),tol=1e-9)

    def testFail(self):
        assert not Vec2.areNearlyParallel(Vec2(-1.0,0.0),Vec2(1.0,1.1e-9),tol=1e-9)
        assert not Vec2.areNearlyParallel(Vec2(0.1,1.3),Vec2(0.2,2.6+4e-8),tol=1e-9)
        assert not Vec2.areNearlyParallel(Vec2(3.6,-5.1),Vec2(3.6-8e-9,-5.1),tol=1e-9)
        assert not Vec2.areNearlyParallel(Vec2(-2.4,-3.3),Vec2(2.4-6e-9,3.3),tol=1e-9)

class TestAreNearlyOrthogonal:
    # areNearlyOrthogonal

    def testPass(self):
        assert Vec2.areNearlyOrthogonal(Vec2(1.5,2.5),Vec2(-2.5,1.5+3e-9),tol=1e-9)
        assert Vec2.areNearlyOrthogonal(Vec2(4.32,-1.05),Vec2(-1.05,-4.32-1.8e-8),tol=1e-9)
        assert Vec2.areNearlyOrthogonal(Vec2(-5.9,0),Vec2(5e-9,-5.9),tol=1e-9)
        assert Vec2.areNearlyOrthogonal(Vec2(-2.0,2.0),Vec2(2.0-3e-9,2.0),tol=1e-9)

    def testFail(self):
        assert not Vec2.areNearlyOrthogonal(Vec2(1.5,2.5),Vec2(-2.5,1.5+4e-9),tol=1e-9)
        assert not Vec2.areNearlyOrthogonal(Vec2(4.32,-1.05),Vec2(-1.05,-4.32-2e-8),tol=1e-9)
        assert not Vec2.areNearlyOrthogonal(Vec2(-5.9,0),Vec2(6e-9,-5.9),tol=1e-9)
        assert not Vec2.areNearlyOrthogonal(Vec2(-2.0,2.0),Vec2(2.0-4e-9,2.0),tol=1e-9)
