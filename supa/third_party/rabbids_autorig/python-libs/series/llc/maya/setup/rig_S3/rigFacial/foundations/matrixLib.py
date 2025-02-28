# -*- coding: utf-8 -*-
'''
Created on 7 ao�t 2014

@author: ogeorges
'''
import math
import maya.api.OpenMaya as om
import maya.OpenMaya as openMaya
import maya.cmds as cmds


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"

import smks_core.src.python.maths.scalars.utils


def changeBasisMatrix44(origin, u, v, n):
    """Cette procédure construit la matrice de changement de base.
    Note: Pour une transformation de la base locale à la matrice-Monde, utiliser la matrice inverse
    :param origin:
    :param u:
    :param v:
    :param n:
    """
    # build matrix to transform from world (or whatever space $origin, $u, $v, $n are expressed in)
    # to ($origin, $u, $v, $n) space
    # To transform from the ($origin, $u, $v, $n) local space to world, you must use the inverse matrix
    #
    bMatrix = om.MMatrix.kIdentity

    # the world to custom transform matrix E = TB with T = translation matrix and B change of basis
    #

    # to be sure that the frame is orthogonal
    #
    smks_core.src.python.maths.scalars.utils.normalize()
    smks_core.src.python.maths.scalars.utils.normalize()

    n = u ^ v
    smks_core.src.python.maths.scalars.utils.normalize()
    v = n ^ u
    smks_core.src.python.maths.scalars.utils.normalize()

    bMatrix.setElement(0, 0, u.x)
    bMatrix.setElement(0, 1, u.y)
    bMatrix.setElement(0, 2, u.z)
    bMatrix.setElement(1, 0, v.x)
    bMatrix.setElement(1, 1, v.y)
    bMatrix.setElement(1, 2, v.z)
    bMatrix.setElement(2, 0, n.x)
    bMatrix.setElement(2, 1, n.y)
    bMatrix.setElement(2, 2, n.z)

    if origin != om.MVector.kZeroVector:
        tMatrix = om.MMatrix.kIdentity

        tMatrix.setElement(3, 0, -origin.x)
        tMatrix.setElement(3, 1, -origin.y)
        tMatrix.setElement(3, 2, -origin.z)

        bMatrix = tMatrix * bMatrix

    return bMatrix


def symmetryMatrix(axis=om.MVector().kXaxisVector, origin=om.MVector().kZeroVector):
    """Builds the plane symmetry (reflection) matrix for symmetry through the plane
    normal to the vector axis passed as argument, and including the point origin
    :param MVector axis: the symetry's plane normal
    :param MVector origin: the origin of the symetry's plane
    :param OpenMaya.MMatrix
    """
    sM = om.MMatrix()  # Symetry matrix
    if isinstance(axis, om.MVector) and isinstance(origin, om.MVector):
        tMa = om.MMatrix()  # Pre-translation
        tMb = om.MMatrix()  # Post-translation

        sM.setElement(0, 0, -(axis.x) * (axis.x) + (axis.y) * (axis.y) + (axis.z) * (axis.z))
        sM.setElement(0, 1, -2 * (axis.x) * (axis.y))
        sM.setElement(0, 2, -2 * (axis.x) * (axis.z))
        sM.setElement(1, 0, sM.getElement(0, 1))
        sM.setElement(1, 1, (axis.x) * (axis.x) - (axis.y) * (axis.y) + (axis.z) * (axis.z))
        sM.setElement(1, 2, -2 * (axis.y) * (axis.z))
        sM.setElement(2, 0, sM.getElement(0, 2))
        sM.setElement(2, 1, sM.getElement(1, 2))
        sM.setElement(2, 2, (axis.x) * (axis.x) + (axis.y) * (axis.y) - (axis.z) * (axis.z))

        if origin != om.MVector().kZeroVector:
            tMa.setElement(3, 0, -origin.x)
            tMa.setElement(3, 1, -origin.y)
            tMa.setElement(3, 2, -origin.z)

            tMb.setElement(3, 0, origin.x)
            tMb.setElement(3, 1, origin.y)
            tMb.setElement(3, 2, origin.z)

            sM = tMa * sM
            sM = sM * tMb
    else:
        raise ValueError('[symmetryMatrix] invalid parameters')
    return sM


def floatToMMatrix(floatMatrix):
    """Convert a mel/python style float[16] array matrix returned by the getAttr command on an attribute of type matrix to an OpenMaya.MMatrix
    :param float list: the float matrix
    :return OpenMaya.MMatrix
    """
    matrix = openMaya.MMatrix.identity
    if isinstance(floatMatrix, list) and all(isinstance(x, float) for x in floatMatrix):
        openMaya.MScriptUtil.createMatrixFromList(floatMatrix, matrix)

    return matrix


def MMatrixToFloat(matrix):
    """Convert an MMatrix to a mel/python style float[16] array matrix returned by the getAttr command on an attribute of type matrix
    :param float list: the float matrix
    :return OpenMaya.MMatrix
    """
    floatMatrix = []
    if isinstance(matrix, openMaya.MMatrix):
        for i in range(4):
            for j in range(0, 4):
                floatMatrix.append(matrix(i, j))
    elif isinstance(matrix, om.MMatrix):
        for i in range(4):
            for j in range(0, 4):
                floatMatrix.append(matrix.getElement(i, j))

    return floatMatrix


def printMMatrix(matrix):
    """Print an MMatrix for debug purpose
    :param MMatrix matrix: the matrix to print
    """
    if isinstance(matrix, openMaya.MMatrix):
        for i in range(4):
            for j in range(0, 4):
                print '|', round(matrix(i, j), 4),
            print '|'
    elif isinstance(matrix, om.MMatrix):
        for i in range(4):
            for j in range(0, 4):
                print '|', round(matrix.getElement(i, j), 4),
            print '|'


def printMEulerAsDegree(eulerRotation, message='', precision=4):
    """print an MMeuler rotation as degree
    :param eulerRotation MMeulerRotation: The rotation to print
    """
    orders = {0: 'XYZ', 3: 'XZY', 4: 'YXZ', 1: 'YZX', 2: 'ZXY', 5: 'ZYX'}
    if isinstance(eulerRotation, om.MEulerRotation):
        x = math.degrees(eulerRotation.x)
        y = math.degrees(eulerRotation.y)
        z = math.degrees(eulerRotation.z)
        order = orders[eulerRotation.order]
        print message, "[", round(x, precision), ",", round(y, precision), ",", round(z, precision), ", order:", order, "]"




