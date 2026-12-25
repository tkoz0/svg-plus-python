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
from svgpp2 import Vec2, Affine2

import copy
import math
import pickle
import pytest
