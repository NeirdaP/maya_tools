# -*- coding: utf-8 -*-
'''
Created on 22 juil. 2014

@author: ogeorges
'''

import math
import maya.OpenMaya as om


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"

kFloatEpsilon = 1.0e-5
kDoubleEpsilon = 1.0e-10


def getPointLineDistance(x1=om.MVector(), x2=om.MVector(), x0=om.MVector()):
    a = x2 - x1
    b = x1 - x0
    c = a ^ b
    d = x2 - x1

    distance = c.length() / d.length()
    return distance


def almostEqualRelative(A, B, maxRelativeError):
    '''
    '''
    if A == B:
        return True
    relativeError = 0.0
    if math.fabs(B) > math.fabs(A):
        relativeError = math.fabs((A - B) / B)
    else:
        relativeError = math.fabs((A - B) / A)

    if relativeError <= maxRelativeError:
        return True

    return False


def sign(x):
    return math.copysign(1, x)


def ceilTo(x, n=1):
    s = sign(x)
    x = abs(x)
    return s * (x if x % 10 ** n == 0 else x + 10 ** n - x % 10 ** n)


def equivalentTol(a, b, tol):
    """
    """
    return (math.fabs(a - b) <= tol)


def reRange(value, minimum, maximum, oldMinimum, oldMaximum):
    """
    Allows you to take values in one range, and map them into another range.
    :param value: This value will be mapped from the old range (Old Min to Old Max) into the new range (Min to Max)
    :param minimum: This parameter is the minimum value in the new range.
    :param maximum: This parameter is the maximum value in the new range.
    :param oldMinimum: This parameter is the minimum value in old range.
    :param oldMaximum: This parameter is the maximum value in old range.
    :return re-ranged value:
    """
    return minimum + (((value - oldMinimum) / (oldMaximum - oldMinimum)) * (maximum - minimum))


def barycentricCoord(a, b, c, p):
    '''
    Calculates barycentricInterpolation of a point in a triangle.
    Source: http://gamedev.stackexchange.com/questions/23743/whats-the-most-efficient-way-to-find-barycentric-coordinates
    http://www.djx.com.au/blog/2015/03/09/barycentric-coordinates-part-1/
    :param a: MPoint a, first point of the triangle abc.
    :param b: MPoint b, second point of the triangle abc.
    :param c: MPoint c, third point of the triangle abc.
    :param p: MPoint b to be interpolated.
    :Return list of 3 floats representing weight values per each point.
    '''
    v0 = b - a
    v1 = c - a
    v2 = p - a

    d00 = v0 * v0
    d01 = v0 * v1
    d11 = v1 * v1
    d20 = v2 * v0
    d21 = v2 * v1
    denom = d00 * d11 - d01 * d01
    v = (d11 * d20 - d01 * d21) / denom
    w = (d00 * d21 - d01 * d20) / denom
    u = 1.0 - v - w

    return [u, v, w]


def sameSide(p1, p2, a, b):
    """
    Source: http://www.blackpawn.com/texts/pointinpoly/
    :param p1: MPoint p1 of the line (p1p2)
    :param p2: MPoint p2 of the line (p1p2)
    :param a: MPoint a of the line (ba)
    :param b: MPoint b of the line (ba)
    :return boolean
    """
    cp1 = (b - a) ^ (p1 - a)
    cp2 = (b - a) ^ (p2 - a)
    if (cp1 * cp2) >= 0:
        return True
    else:
        return False


def pointInTriangle(p, a, b, c):
    """
    Source: http://www.blackpawn.com/texts/pointinpoly/
    :param p: MPoint p, point to test
    :param a: MPoint a, first point of the triangle abc
    :param b: MPoint b, second point of the triangle abc
    :param c: MPoint a, third point of the triangle abc
    """
    if sameSide(p, a, b, c) and sameSide(p, b, a, c) and sameSide(p, c, a, b):
        return True
    else:
        return False


def cotangent(a, b, c):
    """
    Compute the cotangente of the triangle abc
    :param a: openMaya MVector a
    :param b: openMaya MVector b
    :param c: openMaya MVector c
    """
    return (((c - b) * (a - b)) / ((c - b) ^ (a - b)).length())


def lengthSquared(a):
    """
    Compute the squared length of a vector
    :param a: openMaya MVector a
    """
    return (a.x * a.x + a.y * a.y + a.z * a.z)


def generalizedBarycentricCoord(p, q):
    """
    Computation of a generalized form of barycentric coordinates for irregular, convex n-sided polygons
    Source: http://geometry.caltech.edu/pubs/MHBD02.pdf
    :param p: openMaya MPoint p point on the face
    :param q: openMaya MPointArray define the polygon
    """
    nbPoints = q.length()
    w = [.0] * nbPoints
    weightSum = 0.0
    isOnEdge = False
    # first pass to detect the case of p is on an edge
    #
    for i in xrange(nbPoints):
        prv = (i + nbPoints - 1) % nbPoints
        nxt = (i + 1) % nbPoints

        e = lengthSquared((q[nxt] - q[i]) ^ (p - q[i]))
        l = lengthSquared(q[nxt] - q[i])
        if e <= kDoubleEpsilon * l:
            if l < kDoubleEpsilon:
                w[i] = 0.5
                w[nxt] = 0.5
                weightSum += 1.0
            else:
                di = (p - q[i]).length()
                w[nxt] = float(di / math.sqrt(l))
                w[i] = 1.0 - w[nxt]
                weightSum += 1.0

            isOnEdge = True
            break

    # Not on an edge, use the cotangent method
    #
    if not isOnEdge:
        for i in xrange(nbPoints):
            prv = (i + nbPoints - 1) % nbPoints
            nxt = (i + 1) % nbPoints

            lenSq = lengthSquared(p - q[i])
            w[i] = float((cotangent(p, q[i], q[prv]) + cotangent(p, q[i], q[nxt])) / lenSq)
            weightSum += w[i]

    # Normalize
    #
    if abs(weightSum) > kFloatEpsilon:
        for i in xrange(nbPoints):
            w[i] /= weightSum

    return w



