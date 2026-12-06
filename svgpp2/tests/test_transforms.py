'''
Tests for Transforms.
'''

from svgpp2.transforms import (
    TransformBase,
    TransformTranslate,
    TransformRotate,
    TransformScale,
    TransformSkewX,
    TransformSkewY,
    TransformMatrix
)
from svgpp2.affine2 import Affine2
from svgpp2.vec2 import Vec2

import copy
import math
import pickle
import pytest
