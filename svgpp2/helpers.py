'''
Smaller utility functions
'''

import math
from typing import Callable

__all__ = [
    'formatNumber',
    'numberFormatter',
    'sincosRad',
    'sincosDeg'
]

# sentinel value for no argument provided
# only allow in arguments not provided, do not store in class members
class _UnsetType:
    __slots__ = ()
    _created = False
    def __new__(cls):
        if cls._created:
            raise TypeError('use _UNSET singleton')
        cls._created = True
        return super().__new__(cls)
    @classmethod
    def _create(cls):
        result = cls.__new__(cls)
        cls._created = True
        return result
    def __repr__(self) -> str: return '<_UNSET>'
    def __copy__(self): return self
    def __deepcopy__(self,memo): return self
    def __reduce__(self): return (_getUnset,())

_UNSET = _UnsetType()
def _getUnset(): return _UNSET

def _argFloatThrow(num: float, /) -> float:
    '''
    Return num converted to float.
    Raises TypeError if num is not an int or float.
    Raises ValueError if it is inf or nan.
    Raises OverflowError if given an int too big to convert to float.
    '''
    if isinstance(num,bool) or not isinstance(num,(int,float)):
        raise TypeError(f'expected a number (int or float), not {type(num).__name__}')
    num = float(num)
    if not math.isfinite(num):
        raise ValueError(f'expected a finite number, not {num!r}')
    return num

def _argTolThrow(tol: float, /) -> float:
    '''
    Return the tolerance converted to float.
    Raises TypeError if not a number convertible to float.
    Raises ValueError if it is inf/nan or negative.
    Raises OverflowError if given an int too big to convert to float.
    '''
    if isinstance(tol,bool) or not isinstance(tol,(int,float)):
        raise TypeError(f'tol must be a number (int or float), not {type(tol).__name__}')
    tol = float(tol)
    if not math.isfinite(tol) or tol < 0.0:
        raise ValueError(f'tol must be finite and >= 0, tol = {tol!r}')
    return tol

def _argTolAndScaleThrow(tol: float, scale: float, /) -> tuple[float,float]:
    '''
    Checks that tolerance and scale are >= 0.
    Return both tolerance and scale converted to float.
    Raises OverflowError if given an int too big to convert to float.
    '''
    if isinstance(tol,bool) or not isinstance(tol,(int,float)):
        raise TypeError(f'tol must be a number (int or float), not {type(tol).__name__}')
    if isinstance(scale,bool) or not isinstance(scale,(int,float)):
        raise TypeError(f'scale must be a number (int or float), not {type(scale).__name__}')
    tol = float(tol)
    scale = float(scale)
    if not math.isfinite(tol) or tol < 0.0:
        raise ValueError(f'tolerance must be finite and >= 0, tol = {tol!r}')
    if not math.isfinite(scale) or scale < 0.0:
        raise ValueError(f'scale must be finite and >= 0, scale = {scale!r}')
    return (tol,scale)

def formatNumber(num: float, *, precision: int|None = None,
        removeTrailingZeroes: bool = False) -> str:
    '''
    Format a number for SVG output.

    Precision supported:
    - None: to use python default (shortest round trip)
    - int: number of digits after decimal point (must be >= 0, <= 100)

    Trailing zeroes may be removed as well.

    Note that scientific notation may be used for huge or tiny values. Although
    this library tries to be robust for such scales, SVG diagram scales should
    prefer familiar numbers like 1-100.

    Raises TypeError if argument types are incorrect.
    Raises ValueError if precision is out of range (0-100)
    '''
    # validate inputs
    num = _argFloatThrow(num)
    if num == 0.0:
        num = 0.0 # avoid -0.0
    if not isinstance(removeTrailingZeroes,bool):
        raise TypeError('removeTrailingZeroes must be a bool')

    # convert to string
    if precision is None:
        result = str(num)
    elif isinstance(precision,bool) or not isinstance(precision,int):
        raise TypeError(f'precision must be an int, not {type(precision).__name__}')
    elif precision < 0:
        raise ValueError(f'precision must be an int >= 0, not {precision!r}')
    elif precision > 100:
        raise ValueError('precision cannot be over 100 to prevent resource overuse')
    else:
        result = f'{num:.{precision}f}'

    # handle trailing zeroes
    if removeTrailingZeroes and '.' in result and 'e' not in result:
        result = result.rstrip('0').rstrip('.')
    # possible we end up with -0 depending on precision if number is negative
    # normalize all forms: -0, -0.0, -0.00, etc
    if result.startswith('-') and result[1:].replace('.','').replace('0','') == '':
        result = result[1:]

    return result

def numberFormatter(*, precision: int|None = None, removeTrailingZeroes: bool = False) \
        -> Callable[[float],str]:
    '''
    Return a function that formats a number using formatNumber with chosen precision and
    removeTrailingZeroes setting.
    '''
    # first test that the precision and trailing zeroes option are valid
    formatNumber(0.0,precision=precision,removeTrailingZeroes=removeTrailingZeroes)
    # then make a function to return
    def formatter(n: float):
        return formatNumber(n,precision=precision,removeTrailingZeroes=removeTrailingZeroes)
    # setting a name can help with debugging
    formatter.__name__ = (f'numberFormatter(precision={precision!r},'
        f'removeTrailingZeroes={removeTrailingZeroes!r})')
    return formatter

def sincosRad(angleRad: float, /) -> tuple[float,float]:
    '''
    Simultaneously compute sine and cosine. Angle is in radians.

    Raises TypeError if argument is not a float or int.
    Raises ValueError if argument is not finite.
    Raises OverflowError if given an int too big to convert to float.
    '''
    angleRad = _argFloatThrow(angleRad)
    return (math.sin(angleRad),math.cos(angleRad))

def sincosDeg(angleDeg: float, /) -> tuple[float,float]:
    '''
    Simultaneously compute sine and cosine. Angle is in degrees.

    Raises TypeError if argument is not a float or int.
    Raises ValueError if argument is not finite.
    Raises OverflowError if given an int too big to convert to float.
    '''
    angleDeg = _argFloatThrow(angleDeg)
    return sincosRad(math.radians(angleDeg))
