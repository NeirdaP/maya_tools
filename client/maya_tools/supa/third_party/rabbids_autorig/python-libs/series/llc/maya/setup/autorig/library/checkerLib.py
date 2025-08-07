# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace


def cubeOnSk(lSk):
    for i, sk in enumerate(lSk):
        nSk = namespace.getNodeName(sk)
        nCube = nSk.replace(nSk.split('_')[0], naming.prefixName['checker'])
        positions = mc.xform(sk, q=True, ws=True, translation=True)
        rotations = mc.xform(sk, q=True, ws=True, ro=True)
        creatCube = mc.polyCube(n=nCube, d=0.5, h=0.5, w=0.5)
        creatCubeShape = mc.pickWalk(creatCube[0], direction="down")
        mc.setAttr(creatCubeShape[0] + ".overrideEnabled", 1)
        mc.setAttr(creatCubeShape[0] + ".overrideDisplayType", 2)
        mc.move(positions[0], positions[1], positions[2], creatCube)
        mc.rotate(rotations[0], rotations[1], rotations[2], creatCube)
        mc.parent(creatCube[0], sk)


def coneOnSk(lSk):
    for sk in lSk:
        nSk = namespace.getNodeName(sk)
        nCone = nSk.replace(nSk.split('_')[0], naming.prefixName['checker'])
        polygon = mc.polyCone(n=nCone, ax=[0, 0, 1], r=0.2, h=1)
        mc.parent(polygon[0], sk)
        mc.move(0, 0, 0.5, ls=True)
        mc.rotate(0, 0, 0, os=True)




def generateCheckers(lSk, type):
    print 'suce'