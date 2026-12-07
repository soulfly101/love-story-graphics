"""2D transformations with 3x3 homogeneous matrices, written by hand.

A point (x, y) is treated as the column vector [x, y, 1]. Matrices are stored
as 3 rows of 3 numbers. Composite transforms are built by multiplying
matrices: `A @ B` means "apply B first, then A".
"""
import math


class Matrix:
    def __init__(self, rows=None):
        self.m = rows or [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

    # --- basic transforms -------------------------------------------------
    @staticmethod
    def identity():
        return Matrix()

    @staticmethod
    def translate(tx, ty):
        return Matrix([[1, 0, tx], [0, 1, ty], [0, 0, 1]])

    @staticmethod
    def scale(sx, sy=None):
        sy = sx if sy is None else sy
        return Matrix([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])

    @staticmethod
    def rotate(degrees):
        """Rotation about the origin. Positive angles turn clockwise on screen
        (because the screen's y axis points down)."""
        a = math.radians(degrees)
        c, s = math.cos(a), math.sin(a)
        return Matrix([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    @staticmethod
    def shear(shx, shy=0):
        return Matrix([[1, shx, 0], [shy, 1, 0], [0, 0, 1]])

    @staticmethod
    def reflect_x():
        """Mirror left-right (flip across the vertical axis)."""
        return Matrix.scale(-1, 1)

    # --- composite transforms ---------------------------------------------
    @staticmethod
    def rotate_about(degrees, px, py):
        """Rotate about a pivot: translate to origin, rotate, translate back."""
        return Matrix.translate(px, py) @ Matrix.rotate(degrees) @ Matrix.translate(-px, -py)

    @staticmethod
    def scale_about(sx, sy, px, py):
        return Matrix.translate(px, py) @ Matrix.scale(sx, sy) @ Matrix.translate(-px, -py)

    # --- matrix maths -----------------------------------------------------
    def __matmul__(self, other):
        a, b = self.m, other.m
        return Matrix([[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
                       for i in range(3)])

    def apply(self, x, y):
        m = self.m
        return (m[0][0] * x + m[0][1] * y + m[0][2],
                m[1][0] * x + m[1][1] * y + m[1][2])

    def apply_all(self, points):
        return [self.apply(x, y) for x, y in points]
