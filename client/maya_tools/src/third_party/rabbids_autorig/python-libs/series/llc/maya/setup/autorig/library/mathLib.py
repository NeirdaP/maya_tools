# coding: utf-8
import maya.cmds as mc
import math as math


""" OLD
def getNearestTrans(trs, lObj):
    nearestObj = lObj[0]
    pivTrs = mc.xform(trs, query=True, rp=True, worldSpace=True)
    initDiff = mc.xform(nearestObj, query=True, t=True, worldSpace=True)
    diff = math.sqrt(pow(pivTrs[0]-initDiff[0], 2)+pow(pivTrs[1]-initDiff[1], 2)+pow(pivTrs[2]-initDiff[2], 2))
    for obj in lObj :
        pivObj = mc.xform(obj, query=True, t=True, worldSpace=True)
        if math.sqrt(pow(pivTrs[0]-pivObj[0], 2)+pow(pivTrs[1]-pivObj[1], 2)+pow(pivTrs[2]-pivObj[2], 2)) < diff :
            diff = math.sqrt(pow(pivTrs[0]-pivObj[0], 2)+pow(pivTrs[1]-pivObj[1], 2)+pow(pivTrs[2]-pivObj[2], 2))
            nearestObj = obj

    return nearestObj

#getNearestTrs('null1')
"""
def getNearestTrans(trs, lObj):
    #DKatz
    nearestObj = lObj[0]
    pivTrs = mc.xform(trs, query=True, rp=True, worldSpace=True)
    initDiff = mc.xform(nearestObj, query=True, t=True, worldSpace=True)
    diff = math.sqrt(pow(pivTrs[0]-initDiff[0], 2)+pow(pivTrs[1]-initDiff[1], 2)+pow(pivTrs[2]-initDiff[2], 2))
    for obj in lObj :
        if mc.objectType(obj, i='nurbsCurve') or mc.objectType(obj, i='nurbsSurface') or mc.objectType(obj, i='mesh'):
            getPiv = mc.xform(obj, q=True, ws=True, t=True)
            if len(getPiv) > 3:
                lPivX = []
                lPivY = []
                lPivZ = []
                x = 0
                y = 1
                z = 2
                for i in range(0, len(getPiv) / 3):
                    lPivX.append(getPiv[x])
                    lPivY.append(getPiv[y])
                    lPivZ.append(getPiv[z])
                    x += 3
                    y += 3
                    z += 3
                pivX = 0
                pivY = 0
                pivZ = 0
                for i in range(0, len(getPiv) / 3):
                    pivX += lPivX[i]
                    pivY += lPivY[i]
                    pivZ += lPivZ[i]
                    pivObj = [pivX / (len(getPiv) / 3), pivY / (len(getPiv) / 3), pivZ / (len(getPiv) / 3)]
            else:
                pivObj = getPiv
        else:
            pivObj = pivObj = mc.xform(obj, q=True, ws=True, rp=True)
        if math.sqrt(pow(pivTrs[0]-pivObj[0], 2)+pow(pivTrs[1]-pivObj[1], 2)+pow(pivTrs[2]-pivObj[2], 2)) < diff :
            diff = math.sqrt(pow(pivTrs[0]-pivObj[0], 2)+pow(pivTrs[1]-pivObj[1], 2)+pow(pivTrs[2]-pivObj[2], 2))
            nearestObj = obj
    return nearestObj


def setRange(oldMin, oldMax, min, max, val):
    # DKatz
    ##be sure to give FLOAT in the arguments values -> 1.0, 3.5, 2.5, 7.0, 6.23)
    newVal = min + ((max - min) * (((val / (oldMax - oldMin)) * 100.0) / 100.0))
    return newVal
# setRange(2.0, 4.0, 3.0, 6.0, 1.0)

#getNearestTrs('null1')


def averageVectors(lObj):
    # DKatz
    dicMat = {}
    averagePiv = []
    ratio = len(lObj)
    for obj in lObj:
        if mc.objectType(obj, i='nurbsCurve') or mc.objectType(obj, i='nurbsSurface') or mc.objectType(obj, i='mesh'):
            getPiv = mc.xform(obj, q=True, ws=True, t=True)
            if len(getPiv)>3:
                #ratio += (len(getPiv)/3)-1
                lPivX=[]
                lPivY=[]
                lPivZ=[]
                x = 0
                y = 1
                z = 2
                for i in range(0, len(getPiv)/3):
                    lPivX.append(getPiv[x])
                    lPivY.append(getPiv[y])
                    lPivZ.append(getPiv[z])
                    x += 3
                    y += 3
                    z += 3
                pivX = 0
                pivY = 0
                pivZ = 0
                for i in range(0, len(getPiv)/3):
                    pivX += lPivX[i]
                    pivY += lPivY[i]
                    pivZ += lPivZ[i]
                dicMat[obj] = [pivX/(len(getPiv)/3), pivY/(len(getPiv)/3), pivZ/(len(getPiv)/3)]
            else :
                dicMat[obj] = getPiv
        else:
            dicMat[obj] = mc.xform(obj, q=True, ws=True, rp=True)
        pivX = 0
        pivY = 0
        pivZ = 0
        for obj in  dicMat.keys():
            pivX += dicMat[obj][0]
            pivY += dicMat[obj][1]
            pivZ += dicMat[obj][2]
        averagePiv = [pivX/ratio, pivY/ratio, pivZ/ratio]
    return averagePiv

#averagePiv(mc.ls(sl=True, fl=True))  be sure the list of obj you are guiving is flatten turned on


def getNormal(vecA, vecB, vecC):
    # DKatz
    obj = vecA
    if not isinstance(obj, list):
        mat = mc.xform(obj, query=True, ws=True, matrix=True)
        vecA = [mat[12], mat[13], mat[14]]
    obj = vecB
    if not isinstance(obj, list):
        mat = mc.xform(obj, query=True, ws=True, matrix=True)
        vecB = [mat[12], mat[13], mat[14]]
    obj = vecC
    if not isinstance(obj, list):
        mat = mc.xform(obj, query=True, ws=True, matrix=True)
        vecC = [mat[12], mat[13], mat[14]]
    vAB = [vecB[0] - vecA[0], vecB[1] - vecA[1], vecB[2] - vecA[2]]
    vAC = [vecC[0] - vecA[0], vecC[1] - vecA[1], vecC[2] - vecA[2]]
    vN = [(vAB[1] * vAC[2]) - (vAB[2] * vAC[1]), (vAB[2] * vAC[0]) - (vAB[0] * vAC[2]),
          (vAB[0] * vAC[1]) - (vAB[1] * vAC[0])]
    ##get lenght of vercor vN
    length = math.sqrt(vN[0] * vN[0] + vN[1] * vN[1] + vN[2] * vN[2])
    ##normalize vector vN
    vN = [vN[0] / length, vN[1] / length, vN[2] / length]
    # loc = mc.spaceLocator()[0]
    # mc.xform(loc, ws=True, m=[vAB[0], vAB[1], vAB[2], 0, vAC[0], vAC[1], vAC[2], 0, vN[0], vN[1], vN[2], 0, (vecA[0]+vecB[0]+vecC[0])/3, (vecA[1]+vecB[1]+vecC[1])/3, (vecA[2]+vecB[2]+vecC[2])/3, 1])
    return vN
#getNormal('WORLD:LEG_7:locator1', 'WORLD:LEG_7:joint1', [1, 3, 6])


def getVectorInObjSpace(obj, vec):
    # DKatz
    objInvMat = mc.getAttr(obj + '.inverseMatrix')
    vecInObjSpace = []
    for i in range(0, 3):
        vecInObjSpace.append(
            objInvMat[4 * 0 + i] * vec[0] + objInvMat[4 * 1 + i] * vec[1] + objInvMat[4 * 2 + i] * vec[2] + objInvMat[
                4 * 3 + i] * 1.0)
    return vecInObjSpace


def getBBoxCenter(node):
    bBCenter=[]
    bBMin = mc.getAttr(node+'.boundingBoxMin')
    bBMax = mc.getAttr(node+'.boundingBoxMax')
    bBWorld = mc.exactWorldBoundingBox(node)
    bBCenter.append(setRange(0, 1, bBWorld[0], bBWorld[3], .5))
    bBCenter.append(setRange(0, 1, bBWorld[1], bBWorld[4], .5))
    bBCenter.append(setRange(0, 1, bBWorld[2], bBWorld[5], .5))
    return bBCenter

def compareFloats(refFloat, currentFloat, precision):
    # DKatz
    return math.fabs(refFloat - currentFloat) < precision
# compareFloats(0.5, 0.48952999, 0.000001)

