'''
Vector types for points and directions in math calculations

Design notes:
- immutable to be reusable, avoid unexpected changes, and be hashable
- direction tolerances do not depend on scale, use nonzero vectors as is
- reasonably robust for huge and tiny coordinate scales in range 1e-150 to
  1e150 (due to multiplication and squaring as needed for some operations)
- coordinate scales beyond that range are considered pathalogical, unsupported
- strictly avoids infinity and nan to be SVG compatible (using exceptions)
- coordinate scales up to order 1e150 or 1e-150 may work fine since calculations
  require squaring/multiplying, but that is an unexpected use case, SVG scale
  should be much closer to unit scaling in practice
- never allow bool where numbers are expected
- we allow -0.0 for storage and calculations, but SVG should normalize to 0.0
  for minor niceness/consistency
- differentiate radians and degrees by naming of functions and variables where
  angles are involved (having separate types might have safety but it's a lot
  of extra code/inconvenience and incompatible with math library functions)

Possible ideas for later:
- Vec3 for 3D graphics that can be projected onto 2D
- Quat (quaternion) for 3D rotations
- VecN if a need for higher dimensions arises
- Mat2x2 if it helps a lot for some 2D calculations
- Mat3x3 for 3D calculations or rotations if need arises
'''

from .helpers import sincosRad, _checkTol

import math
from typing import Iterator,Union

__all__ = [
    'Vec2',
    'Vec2LikeType'
]

# Vec2 and related types that express its quantities.
Vec2LikeType = Union['Vec2',tuple,list]

def _argFloatThrow(num: float) -> float:
    '''
    Wrapper for functions arguments that should be a float.
    Do not use for tolerances. Use _checkTol for that.
    Raises TypeError if num is not an int or float.
    Raises ValueError if num is infinity or nan.
    Raises OverflowError if too large to convert to float.
    '''
    if isinstance(num,bool) or not isinstance(num,(int,float)):
        raise TypeError(f'expected a number (int or float), not {type(num).__name__}')
    result = float(num)
    if not math.isfinite(result):
        raise ValueError(f'float value is not finite: {result!r}')
    return result

def _argVec2Throw(arg: Vec2LikeType) -> Vec2:
    '''
    Wrapper for function arguments that should be Vec2.
    Raises TypeError if not convertible to Vec2 (not Vec2/tuple/list).
    Raises ValueError if constructor from tuple/list raises ValueError.
    '''
    if isinstance(arg,Vec2):
        return arg
    elif isinstance(arg,(tuple,list)):
        return Vec2(arg)
    else:
        raise TypeError(f'type not convertible to Vec2: {type(arg).__name__}')

def _returnVec2Throw(x: float, y: float) -> Vec2:
    '''
    Wrapper for returning a Vec2 after calculating a result.
    Raises OverflowError if construction fails (nan or inf present).
    '''
    if not math.isfinite(x) or not math.isfinite(y):
        raise OverflowError(f'calculation resulted in non finite float value: x={x!r}, y={y!r}')
    else:
        return Vec2(x,y)

# sentinel value for no argument provided
class _UnsetType:
    __slots__ = ()
_UNSET = _UnsetType()

class Vec2:
    '''
    An immutable 2D vector.

    Used for coordinates in math diagrams, SVG canvas coordinates, and
    calculations. Directions are handled independent of scaling, using nonzero
    vectors as is. Client code is responsible for detecting when a near zero
    vector resulting from calculations may have a meaningless direction.
    This is a generic vector that can reasonably tolerate huge/tiny coordinates.

    Construction
    - Supports Vec2 or length 2 tuple/list as a single argument
    - Otherwise 2 floats (or convertible to) must be provided
    - Cannot contain infinity or nan
    '''
    x: float
    y: float
    __slots__ = ('x','y')

    def __init__(self, x: float|Vec2LikeType|_UnsetType = _UNSET, y: float|_UnsetType = _UNSET):
        '''
        Construction supported from
        - 2 scalars which are converted to float, bool and str not allowed
        - another Vec2
        - tuple or list with 2 elements which are converted to float

        Raises ValueError if only 1 scalar is given, a scalar value is infinity
        or nan, or if tuple/list is not of length 2.
        Raises TypeError if argument types are invalid, such as str or bool.
        Raises OverflowError if a scalar is too large to convert to float.
        '''
        if x is None or y is None:
            raise TypeError('Vec2 init does not accept None')
        elif isinstance(x,bool) or isinstance(y,bool):
            raise TypeError('Vec2 init does not accept bool')
        elif isinstance(x,_UnsetType) and isinstance(y,_UnsetType):
            valueX = 0.0
            valueY = 0.0
        elif isinstance(x,Vec2):
            if not isinstance(y,_UnsetType):
                raise ValueError('Vec2 init from Vec2 only takes 1 argument')
            valueX = x.x
            valueY = x.y
        elif isinstance(x,(tuple,list)):
            if not isinstance(y,_UnsetType):
                raise ValueError('Vec2 init from tuple/list only takes 1 argument')
            if len(x) != 2:
                raise ValueError(f'Vec2 init from tuple/list requires length 2, provided {len(x)}')
            # note: if we get 2 elements, one inf/nan and one not int/float,
            # then the exception raised matches the first one
            valueX = _argFloatThrow(x[0])
            valueY = _argFloatThrow(x[1])
        elif ((isinstance(x,(int,float)) and isinstance(y,_UnsetType))
            or (isinstance(x,_UnsetType) and isinstance(y,(int,float)))):
            raise ValueError('Vec2 init from scalars requires 2 components')
        elif isinstance(x,(int,float)) and isinstance(y,(int,float)):
            # we allow -0.0 in storage, SVG outputs normalize it to 0.0
            valueX = _argFloatThrow(x)
            valueY = _argFloatThrow(y)
        else:
            raise TypeError(f'invalid types for Vec2 init: ({type(x).__name__},{type(y).__name__})')
        if not math.isfinite(valueX) or not math.isfinite(valueY):
            raise ValueError(f'Vec2 value contains inf or nan: x={valueX!r}, y={valueY!r}')
        # bypass the __setattr__ exception for construction
        # Vec2.__setattr__ throws to enforce immutability
        object.__setattr__(self,'x',valueX)
        object.__setattr__(self,'y',valueY)

    @staticmethod
    def fromPolarRad(r: float, thetaRad: float) -> Vec2:
        '''
        Construct from polar coordinates with theta in radians.
        theta=0 is at the +x axis.
        For y-up, the rotation is counterclockwise.
        For y-down, the rotation is clockwise.
        Note that this allows a negative radius.

        Raises TypeError if given values are not float or int.
        Raises ValueError if given infinity or nan.
        Raises OverflowError if int is too large to convert to float.
        '''
        r = _argFloatThrow(r)
        thetaRad = _argFloatThrow(thetaRad)
        return Vec2(r*math.cos(thetaRad), r*math.sin(thetaRad))

    @staticmethod
    def fromPolarDeg(r: float, thetaDeg: float) -> Vec2:
        '''
        Construct from polar coordinates with theta in degrees.
        theta=0 is at the +x axis.
        For y-up, the rotation is counterclockwise.
        For y-down, the rotation is clockwise.
        Note that this allows a negative radius.

        Raises TypeError if given values are not float or int.
        Raises ValueError if given infinity or nan.
        Raises OverflowError if int is too large to convert to float.
        '''
        r = _argFloatThrow(r)
        thetaDeg = _argFloatThrow(thetaDeg)
        return Vec2.fromPolarRad(r,math.radians(thetaDeg))

    def __setattr__(self, name, value):
        raise AttributeError('Vec2 is immutable')

    def __delattr__(self, name):
        raise AttributeError('Vec2 is immutable')

    def __repr__(self) -> str:
        return f'Vec2({self.x!r},{self.y!r})'

    def __str__(self) -> str:
        dispX = 0.0 if self.x == 0.0 else self.x
        dispY = 0.0 if self.y == 0.0 else self.y
        return f'({dispX},{dispY})'

    def __eq__(self, other):
        '''
        Compares Vec2 equality exactly. To avoid surprises with containers,
        we do not support comparing directly to tuple/list.
        '''
        if isinstance(other,Vec2):
            return self.x == other.x and self.y == other.y
        return NotImplemented

    def __ne__(self, other):
        '''
        True if other is not Vec2 or it is a Vec2 with a different value.
        '''
        eqResult = self == other
        return eqResult if eqResult is NotImplemented else not eqResult

    def asTuple(self) -> tuple[float,float]:
        '''
        Convert to a 2 element tuple.
        '''
        return (self.x,self.y)

    def asList(self) -> list[float]:
        '''
        Convert to a 2 element list.
        '''
        return [self.x,self.y]

    def __hash__(self) -> int:
        # this should work ok with +0.0 == -0.0 since hash(+0.0) == hash(-0.0)
        return hash((self.x,self.y))

    def __bool__(self):
        '''
        Vec2 is not convertible to bool. This raises TypeError.
        '''
        # this can be unintuitive so choosing to avoid bool conversion
        raise TypeError('Vec2 is not convertible to bool, consider using isZero()')

    def isZero(self) -> bool:
        '''
        True if this vector is exactly zero.

        Note: negative zero is considered exactly zero.
        '''
        return self.x == 0.0 and self.y == 0.0

    def __iter__(self) -> Iterator[float]:
        '''
        Yields the x and y coordinates.
        '''
        yield self.x
        yield self.y

    def __len__(self) -> int:
        '''
        Vec2 has x and y components.
        '''
        return 2

    def __getitem__(self, index: int) -> float:
        '''
        Vector components can be accessed at indexes 0 and 1.
        For the typical Python negative index behavior, -1 and -2 work too.

        Raises TypeError if index is not an int.
        Raises IndexError if index is out of range.
        '''
        if isinstance(index,bool) or  not isinstance(index,int):
            raise TypeError(f'index must be int, not {type(index).__name__}')
        if index == 0:
            return self.x
        if index == 1:
            return self.y
        if index == -1:
            return self.y
        if index == -2:
            return self.x
        raise IndexError(f'Vec2 has 2 components, invalid index: {index}')

    def __reduce__(self):
        '''
        How to reconstruct object, usually for pickle.
        '''
        return (Vec2,(self.x,self.y))

    def __copy__(self):
        '''
        Shallow copy (self because immutable).
        '''
        return self

    def __deepcopy__(self, memo):
        '''
        Deep copy (self because immutable).
        '''
        return self

    def copy(self) -> Vec2:
        '''
        Return self (since Vec2 is immutable).
        '''
        return self

    def withX(self, x: float) -> Vec2:
        '''
        Return a new Vec2 by changing the x coordinate.

        Raises TypeError if `x` is not int or float.
        Raises ValueError if `x` is infinity or nan.
        '''
        return Vec2(_argFloatThrow(x), self.y)

    def withY(self, y: float) -> Vec2:
        '''
        Return a new Vec2 by changing the y coordinate.

        Raises TypeError if `y` is not int or float.
        Raises ValueError if `y` is infinity or nan.
        '''
        return Vec2(self.x, _argFloatThrow(y))

    def __add__(self, other) -> Vec2:
        '''
        Vector addition.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            other = _argVec2Throw(other)
        except TypeError:
            return NotImplemented
        return _returnVec2Throw(self.x+other.x, self.y+other.y)

    def __radd__(self, other) -> Vec2:
        '''
        Vector addition.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            other = _argVec2Throw(other)
        except TypeError:
            return NotImplemented
        return _returnVec2Throw(other.x+self.x, other.y+self.y)

    def __sub__(self, other) -> Vec2:
        '''
        Vector subtraction.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            other = _argVec2Throw(other)
        except TypeError:
            return NotImplemented
        return _returnVec2Throw(self.x-other.x, self.y-other.y)

    def __rsub__(self, other) -> Vec2:
        '''
        Vector subtraction.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            other = _argVec2Throw(other)
        except TypeError:
            return NotImplemented
        return _returnVec2Throw(other.x-self.x, other.y-self.y)

    def __mul__(self, other) -> Vec2:
        '''
        Vector multiplication by a scalar.

        Raises TypeError if `other` is not int or float.
        Raises ValueError if `other` is not finite.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            k = _argFloatThrow(other)
        except TypeError:
            return NotImplemented
        if not math.isfinite(k):
            raise OverflowError(f'Vec2 multiplication scalar must be finite, not {k!r}')
        return _returnVec2Throw(self.x*k, self.y*k)

    def __rmul__(self, other) -> Vec2:
        '''
        Vector multiplication by a scalar.

        Raises TypeError if `other` is not int or float.
        Raises ValueError if `other` is not finite.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            k = _argFloatThrow(other)
        except TypeError:
            return NotImplemented
        if not math.isfinite(k):
            raise OverflowError(f'Vec2 multiplication scalar must be finite, not {k!r}')
        return _returnVec2Throw(k*self.x, k*self.y)

    def __truediv__(self, other) -> Vec2:
        '''
        Vector division by a scalar.

        Raises TypeError if divisor is not int or float.
        Raises ZeroDivisionError if divisor is zero.
        Raises OverflowError if divisor is infinity or nan or if calculation
        results in a non finite value.
        '''
        try:
            k = _argFloatThrow(other)
        except TypeError:
            return NotImplemented
        if k == 0.0:
            raise ZeroDivisionError('cannot divide a Vec2 by zero')
        return _returnVec2Throw(self.x/k, self.y/k)

    def __matmul__(self, other) -> float:
        '''
        Computes the dot product of 2 vectors.
        The `other` value must be convertible to Vec2.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            other = _argVec2Throw(other)
        except TypeError:
            return NotImplemented
        result = math.fma(self.x, other.x, self.y*other.y)
        if not math.isfinite(result):
            # note: unsupported pathological case
            # coordinate scales roughly 10^-150 to 10^150 should be ok
            # possibly more robust by normalizing then multiplying scales
            raise OverflowError(f'Vec2 dot product result is inf/nan: '
                f'{self!r} @ {other!r} = {result!r}')
        return result

    def __rmatmul__(self, other) -> float:
        '''
        Computes the dot product of 2 vectors.
        The `other` value must be convertible to Vec2.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        try:
            other = _argVec2Throw(other)
        except TypeError:
            return NotImplemented
        result = math.fma(other.x, self.x, other.y*self.y)
        if not math.isfinite(result):
            # note: unsupported pathological case
            # coordinate scales roughly 10^-150 to 10^150 should be ok
            # possibly more robust by normalizing then multiplying scales
            raise OverflowError(f'Vec2 dot product result is inf/nan: '
                f'{self!r} @ {other!r} = {result!r}')
        return result

    @staticmethod
    def dot(left: Vec2LikeType, right: Vec2LikeType) -> float:
        '''
        Dot product of 2 vectors. Alternative to the `@` operator.=

        Raises TypeError or ValueError if args cannot be converted to Vec2.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if calculation results in a non finite value.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        return left @ right

    def __neg__(self) -> Vec2:
        '''
        Negation of a vector (opposite direction).
        '''
        return Vec2(-self.x, -self.y)

    def __pos__(self) -> Vec2:
        '''
        Equal to the same vector.
        '''
        return self

    def __abs__(self) -> float:
        '''
        Euclidean magnitude of the vector.

        Raises Overflow for huge unsupported vector sizes.
        '''
        # note: this can overflow in unsupported pathological cases
        return self.magnitude()

    def magnitude(self) -> float:
        '''
        Euclidean vector magnitude.

        Raises Overflow for huge unsupported vector sizes.
        '''
        result = math.hypot(self.x,self.y)
        if not math.isfinite(result):
            # note: unsupported pathological case
            raise OverflowError(f'Vec2 magnitude overflowed: {self!r}')
        return result

    def magnitudeSquared(self) -> float:
        '''
        Squared Euclidean vector magnitude.

        Raises Overflow for huge unsupported vector sizes.

        Note: this can be zero for extremely tiny vectors.
        '''
        result = math.fma(self.x, self.x, self.y*self.y)
        if not math.isfinite(result):
            # note: unsupported pathological case
            # coordinate scales roughly 10^-150 to 10^150 should be ok
            raise OverflowError(f'Vec2 squared magnitude overflowed: {self!r}')
        return result

    def normalize(self) -> Vec2:
        '''
        Return a new Vec2 unit vector with the same direction.

        Raises ZeroDivisionError if self is zero.
        Raises OverflowError if self cannot be normalized due to huge scale.

        This is not reliable if self is nearly zero due to roundoff error.
        '''
        if self.isZero():
            raise ZeroDivisionError('cannot normalize the zero vector')
        # note: can overflow in unsupported pathological cases, which is fine
        # the largest numbers can be handled by first dividing the max norm
        return self / abs(self)

    @staticmethod
    def cross(left: Vec2LikeType, right: Vec2LikeType) -> float:
        '''
        Cross product (a scalar for 2D vectors).
        This value is the z coordinate when thinking of Vec2 in the x-y plane.

        Raises TypeError or ValueError if args cannot be converted to Vec2.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if calculation results in a non finite value.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        result = math.fma(left.x, right.y, -left.y*right.x)
        if not math.isfinite(result):
            # note: this is an unsupported pathological case, which is fine
            # coordinate scales roughly 10^-150 to 10^150 should be ok
            # possibly more robust by normalizing then multiplying scales
            raise OverflowError(f'Vec2 cross product result is inf or nan: '
                f'{left!r} x {right!r} = {result!r}')
        return result

    @staticmethod
    def distance(left: Vec2LikeType, right: Vec2LikeType) -> float:
        '''
        Distance between 2 vectors. This is the magnitude of their difference.

        Raises TypeError or ValueError if args cannot be converted to Vec2.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if difference is a huge unsupported vector size.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        # note: can overflow in unsupported pathological cases, which is fine
        return abs(left-right)

    @staticmethod
    def lerp(left: Vec2LikeType, right: Vec2LikeType, t: float) -> Vec2:
        '''
        Linear interpolation of 2 vectors.
        Generally we would use `t` in [0,1] but it is not restricted to that.

        Raises TypeError or ValueError if args cannot be converted to Vec2.
        Raises ValueError if t is not finite.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if calculation results in a non finite value.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        t = _argFloatThrow(t)
        # note: can overflow in unsupported pathological cases, which is fine
        diff = right - left
        lerpX = math.fma(diff.x, t, left.x)
        lerpY = math.fma(diff.y, t, left.y)
        return _returnVec2Throw(lerpX,lerpY)

    @staticmethod
    def midpoint(left: Vec2LikeType, right: Vec2LikeType) -> Vec2:
        '''
        Midpoint of 2 vectors.

        Raises TypeError or ValueError if args cannot be converted to Vec2.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if calculation results in a non finite value.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        # note: can overflow in unsupported pathological cases, which is fine
        # we choose to use 1 multiplication instead of the alternative robust
        # formula with 2 multiplications: (0.5*left + 0.5*right)
        return _returnVec2Throw((left.x+right.x)*0.5, (left.y+right.y)*0.5)

    def perp(self) -> Vec2:
        '''
        Rotate 90 degrees in the positive direction.
        For y-up, this is counterclockwise.
        For y-down, this is clockwise.
        '''
        return Vec2(-self.y, self.x)

    # Some operations can benefit from being able to check if a vector is
    # close to zero to avoid accidental meaningless operations on something
    # that is very likely the zero vector. This requires knowing the scale,
    # and complicates the interface, so it would be better in the SVG classes
    # where the scale is known. The following operations are relevant:
    # - angle between
    # - plane angle
    # - normalizing
    # - projection
    # - rejection
    # - reflection

    def angleRad(self) -> float:
        '''
        Polar angle in radians from 0 to 2pi.

        Raises ValueError if vector is zero.

        This is not reliable if self is close to zero due to roundoff error.
        Note that 2.0*math.pi exactly is a possible return value.
        '''
        if self.isZero():
            raise ValueError('angle is undefined for the zero vector')
        angle = math.atan2(self.y,self.x)
        if angle < 0.0:
            angle += 2.0*math.pi
        return angle

    def angleDeg(self) -> float:
        '''
        Polar angle in degrees from 0 to 360.

        Raises ValueError if vector is zero.

        This is not reliable if self is close to zero due to roundoff error.
        Note that 360.0 exactly is a possible return value.
        '''
        return math.degrees(self.angleRad())

    def signedAngleRad(self) -> float:
        '''
        Polar angle in radians from -pi to +pi.

        Raises ValueError if vector is zero.

        This is not reliable if self is close to zero due to roundoff error.
        '''
        if self.isZero():
            raise ValueError('angle is undefined for the zero vector')
        return math.atan2(self.y,self.x)

    def signedAngleDeg(self) -> float:
        '''
        Polar angle in degrees from -180 to +180.

        Raises ValueError if vector is zero.

        This is not reliable if self is close to zero due to roundoff error.
        '''
        return math.degrees(self.signedAngleRad())

    def toPolarRad(self) -> tuple[float,float]:
        '''
        Convert to polar form. Returns (radius,theta) where
        radius is the magnitude and theta is the plane angle (in radians).
        The plane angle is between 0 and 2*pi.

        Raises ValueError if self is zero.
        Raises OverflowError if self cannot be normalized due to huge
        unsupported scale.
        '''
        return (self.magnitude(),self.angleRad())

    def toPolarDeg(self) -> tuple[float,float]:
        '''
        Convert to polar form. Returns (radius,theta) where
        radius is the magnitude and theta is the plane angle (in degrees).
        The plane angle is between 0 and 360.

        Raises ValueError if self is zero.
        Raises OverflowError if self cannot be normalized due to huge
        unsupported scale.
        '''
        return (self.magnitude(),self.angleDeg())

    def rotateRad(self, thetaRad: float, center: Vec2LikeType|_UnsetType = _UNSET) -> Vec2:
        '''
        Rotate by theta radians. Optionally provide a center point.
        If a center is provided, rotation is around it. Otherwise, rotation
        is around the origin.
        For y-up and positive theta, this is counterclockwise.
        For y-down and positive theta, this is clockwise.

        Raises ValueError if rotation angle is not finite or center is
        a tuple/list with inf/nan or incorrect length.
        Raises TypeError if rotation angle is not int or float or center is not
        a type convertible to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        thetaRad = _argFloatThrow(thetaRad)
        if isinstance(center,_UnsetType):
            cx,cy = 0.0,0.0
        else:
            center = _argVec2Throw(center)
            cx,cy = center
        if thetaRad == 0.0:
            return self
        qx = self.x - cx
        qy = self.y - cy
        s,c = sincosRad(thetaRad)
        rx = math.fma(qx, c, math.fma(qy, -s, cx))
        ry = math.fma(qx, s, math.fma(qy, c, cy))
        return _returnVec2Throw(rx,ry)

    def rotateDeg(self, thetaDeg: float, center: Vec2LikeType|_UnsetType = _UNSET) -> Vec2:
        '''
        Rotate by theta degrees. Optionally provide a center point.
        If a center is provided, rotation is around it. Otherwise, rotation
        is around the origin.
        For y-up and positive theta, this is counterclockwise.
        For y-down and positive theta, this is clockwise.

        Raises ValueError if rotation angle is not finite or center is
        a tuple/list with inf/nan or incorrect length.
        Raises TypeError if rotation angle is not int or float or center is not
        a type convertible to Vec2.
        Raises OverflowError if calculation results in a non finite value.
        '''
        thetaDeg = _argFloatThrow(thetaDeg)
        return self.rotateRad(math.radians(thetaDeg),center)

    def directionAndMagnitude(self) -> tuple[Vec2,float]:
        '''
        Simultaneously compute the direction and magnitude.
        The direction is equivalent to calling .normalize().

        Raises ZeroDivisionError if self is zero.
        Raises OverflowError if magnitude cannot be computed due to huge
        unsupported scale.

        This is not reliable if self is nearly zero due to roundoff error.
        '''
        if self.isZero():
            raise ZeroDivisionError('cannot normalize the zero vector')
        # note: magnitude can overflow in unsupported pathological cases, which is fine
        mag = abs(self)
        return (self/mag, mag)

    def sincos(self) -> tuple[float,float]:
        '''
        Simultaneously compute the sine and cosine of the plane angle.
        Returns (sin(theta),cos(theta)) where theta is the plane angle.

        Raises ZeroDivisionError if self is zero.
        Raises OverflowError if self cannot be normalized due to huge
        unsupported scale.
        '''
        if self.isZero():
            raise ZeroDivisionError('angle is undefined for the zero vector')
        v = self.normalize()
        return (v.y,v.x)

    def sincosRadius(self) -> tuple[float,float,float]:
        '''
        Simultaneously compute the sine, cosine, and radius.
        Returns (sin(theta),cos(theta),radius) where theta is the plane angle
        and radius is the euclidean magnitude.

        Raises ZeroDivisionError if self is zero.
        Raises OverflowError if self cannot be normalized due to huge
        unsupported scale.
        '''
        if self.isZero():
            raise ZeroDivisionError('angle is undefined for the zero vector')
        v,mag = self.directionAndMagnitude()
        return (v.y,v.x,mag)

    @staticmethod
    def angleBetweenRad(left: Vec2LikeType, right: Vec2LikeType) -> float:
        '''
        Angle between 2 vectors in radians from 0 to pi.

        Raises TypeError or ValueError if args cannot be converted to Vec2.
        Raises ValueError if either arg is zero.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if args cannot be normalized due to huge
        unsupported scales or calculation results in a non finite value.

        This is not reliable if either vector is nearly zero due to roundoff
        error. It is fine if a vector is intentionally used for direction only.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        if left.isZero() or right.isZero():
            raise ValueError('cannot compute angle with a zero vector')
        # numerically stable atan2 method instead of standard:
        #     acos( (left@right) / (left.magnitude()*right.magnitude()) )
        # also normalize vectors first to mitigate overflow
        left = left.normalize()
        right = right.normalize()
        return math.atan2(abs(Vec2.cross(left,right)), left@right)

    @staticmethod
    def angleBetweenDeg(left: Vec2LikeType, right: Vec2LikeType) -> float:
        '''
        Angle between 2 vectors in degrees from 0 to 180.

        Raises TypeError or ValueError if args cannot be converted to Vec2.
        Raises ValueError if either arg is zero.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if args cannot be normalized due to huge
        unsupported scales or calculation results in a non finite value.

        This is not reliable if either vector is nearly zero due to roundoff
        error. It is fine if a vector is intentionally used for direction only.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        return math.degrees(Vec2.angleBetweenRad(left,right))

    def projectOnto(self, other: Vec2LikeType) -> Vec2:
        '''
        Projection of self onto other vector.
        This is the component parallel to `other`.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises ZeroDivisionError if `other` is zero.
        Raises ValueError if arg is tuple/list with inf/nan or bad length.
        Raises OverflowError if `other` cannot be normalized due to huge
        unsupported scales or calculation results in a non finite value.

        This is not reliable if other vector is nearly zero due to roundoff
        error. It is fine if a vector is intentionally used for direction only.
        '''
        other = _argVec2Throw(other)
        if other.isZero():
            raise ZeroDivisionError('Vec2.projectOnto requires a nonzero vector')
        other = other.normalize()
        return (self@other)*other

    def rejectFrom(self, other: Vec2LikeType) -> Vec2:
        '''
        Rejection of self from other vector.
        This is the component orthogonal to `other`.

        Raises TypeError or ValueError if `other` cannot be converted to Vec2.
        Raises ZeroDivisionError if `other` is zero.
        Raises ValueError if arg is tuple/list with inf/nan or bad length.
        Raises OverflowError if `other` cannot be normalized due to huge
        unsupported scales or calculation results in a non finite value.

        This is not reliable if other vector is nearly zero due to roundoff
        error. It is fine if a vector is intentionally used for direction only.
        '''
        other = _argVec2Throw(other)
        if other.isZero():
            raise ZeroDivisionError('Vec2.rejectFrom requires a nonzero vector')
        return self - self.projectOnto(other)

    def reflectAcrossPlane(self, normal: Vec2LikeType) -> Vec2:
        '''
        Reflect across a plane given by its normal vector.
        This keeps the same orthogonal component and negates the parallel component.

        Raises TypeError or ValueError if `normal` cannot be converted to Vec2.
        Raises ZeroDivisionError if `normal` is zero.
        Raises ValueError if arg is tuple/list with inf/nan or bad length.
        Raises OverflowError if `normal` cannot be normalized due to huge
        unsupported scales or calculation results in a non finite value.

        This is not reliable if normal vector is nearly zero due to roundoff
        error. It is fine if a vector is intentionally used for direction only.
        '''
        normal = _argVec2Throw(normal)
        if normal.isZero():
            raise ZeroDivisionError('Vec2.reflectAcrossPlane requires a nonzero normal vector')
        return self - 2.0*self.projectOnto(normal)

    def reflectAlongAxis(self, axis: Vec2LikeType) -> Vec2:
        '''
        Reflect along an axis vector.
        This keeps the same parallel component and negates the orthogonal component.

        Raises TypeError or ValueError if `axis` cannot be converted to Vec2.
        Raises ZeroDivisionError if `axis` is zero.
        Raises ValueError if arg is tuple/list with inf/nan or bad length.
        Raises OverflowError if `axis` cannot be normalized due to huge
        unsupported scales or calculation results in a non finite value.

        This is not reliable if axis vector is nearly zero due to roundoff
        error. It is fine if a vector is intentionally used for direction only.
        '''
        axis = _argVec2Throw(axis)
        if axis.isZero():
            raise ZeroDivisionError('Vec2.reflectAlongAxis requires a nonzero axis vector')
        return 2.0*self.projectOnto(axis) - self

    @staticmethod
    def areNearlyEqual(left: Vec2LikeType, right: Vec2LikeType, *,
            relTol: float = 1e-9, absTol: float = 0.0) -> bool:
        '''
        Check if 2 vectors are almost equal with provided tolerances.
        Uses the max of the vector magnitudes as the scale for relative error.

        Raises TypeError if tols are not int/float or vectors are wrong type.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if either vector is at huge unsupported scale which
        cannot be normalized or if calculation results in a non finite value.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        relTol = _checkTol(relTol)
        absTol = _checkTol(absTol)
        # note: can overflow in unsupported pathological cases, which is fine
        dist = Vec2.distance(left,right)
        if dist <= absTol:
            return True
        scale = max(left.magnitude(),right.magnitude())
        return dist <= scale*relTol

    @staticmethod
    def areNearlyParallel(left: Vec2LikeType, right: Vec2LikeType, *, tol: float = 1e-9) -> bool:
        '''
        Check if 2 vectors are parallel up to a given tolerance.
        Note that this includes opposite direction (anti parallel) vectors.
        If either vector is zero, False is returned.

        This handles normalized direction only for any nonzero vectors. If an
        input can be close enough to zero to be meaningless, then client code
        must check for and handle that.

        Raises TypeError if tol is not int/float or vectors are wrong type.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if either vector is at huge unsupported scale which
        cannot be normalized or if calculation results in a non finite value.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        tol = _checkTol(tol)
        if left.isZero() or right.isZero():
            return False
        # note: can overflow in unsupported pathological cases, which is fine
        left = left.normalize()
        right = right.normalize()
        return abs(Vec2.cross(left,right)) <= tol

    @staticmethod
    def areNearlyOrthogonal(left: Vec2LikeType, right: Vec2LikeType, *, tol: float = 1e-9) -> bool:
        '''
        Check if 2 vectors are orthogonal up to a given tolerance.
        If either vector is zero, False is returned.

        This handles normalized direction only for any nonzero vectors. If an
        input can be close enough to zero to be meaningless, then client code
        must check for and handle that.

        Raises TypeError if tol is not int/float or vectors are wrong type.
        Raises ValueError if args are tuple/list with inf/nan or bad length.
        Raises OverflowError if either vector is at huge unsupported scale which
        cannot be normalized or if calculation results in a non finite value.
        '''
        left = _argVec2Throw(left)
        right = _argVec2Throw(right)
        tol = _checkTol(tol)
        if left.isZero() or right.isZero():
            return False
        # note: can overflow in unsupported pathological cases, which is fine
        left = left.normalize()
        right = right.normalize()
        return abs(left@right) <= tol
