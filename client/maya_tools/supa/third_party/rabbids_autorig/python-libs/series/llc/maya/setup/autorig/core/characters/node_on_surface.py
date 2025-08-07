# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace
from series.llc.maya.setup.autorig.core.elements import RenameRig


def ConnectSurface(ObjLoft, obj, numbElem, numbElemPart,*args):
    valMove = round(((2 - 1) / float(numbElemPart - 1)), 4)
    if numbElem >= 1:

        node = namespace.getNodeName(obj)
        nspace = namespace.getNspaceFromObj(obj)

        # create nodes
        pointOnsurf = mc.createNode("pointOnSurfaceInfo", n=RenameRig.NewNameRig(node, naming.prefixName[3], "%s" % (naming.prefixName[23])))
        fourMatrix = mc.createNode("fourByFourMatrix", n=RenameRig.NewNameRig(node, naming.prefixName[3], "%s" % (naming.prefixName[24])))
        multMatrix = mc.createNode("multMatrix", n=RenameRig.NewNameRig(node, naming.prefixName[3], "%s" % (naming.prefixName[25])))
        decompMatrix = mc.createNode("decomposeMatrix", n=RenameRig.NewNameRig(node, naming.prefixName[3], "%s" % (naming.prefixName[26])))
        transformNode = mc.createNode("transform", n=RenameRig.NewNameRig(node, naming.prefixName[3], "%s" % (naming.prefixName[27])))

        # recup Shape Surface
        shapeSurf = ObjLoft
        if not mc.objectType(ObjLoft, i='nurbsSurface'):
            shapeSurf = mc.listRelatives(ObjLoft, s=True, ni=True)[0]
        # connect shapeSurf and Node poinOnsurfaceInfo
        mc.connectAttr((shapeSurf + ".worldSpace[0]"), (pointOnsurf + ".inputSurface"))

        # connect Node poinOnsurfaceInfo and Node fourByFourMatrix
        mc.connectAttr((pointOnsurf + ".normalizedTangentUX"), (fourMatrix + ".in00"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentUY"), (fourMatrix + ".in01"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentUZ"), (fourMatrix + ".in02"))
        mc.connectAttr((pointOnsurf + ".normalizedNormalX"), (fourMatrix + ".in10"))
        mc.connectAttr((pointOnsurf + ".normalizedNormalY"), (fourMatrix + ".in11"))
        mc.connectAttr((pointOnsurf + ".normalizedNormalZ"), (fourMatrix + ".in12"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentVX"), (fourMatrix + ".in20"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentVY"), (fourMatrix + ".in21"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentVZ"), (fourMatrix + ".in22"))
        mc.connectAttr((pointOnsurf + ".positionX"), (fourMatrix + ".in30"))
        mc.connectAttr((pointOnsurf + ".positionY"), (fourMatrix + ".in31"))
        mc.connectAttr((pointOnsurf + ".positionZ"), (fourMatrix + ".in32"))

        # connect Node fourByFourMatrix and Node fourByFourMatrix(multMatrix)
        mc.connectAttr((fourMatrix + ".output"), (multMatrix + ".matrixIn[0]"))

        # connect Node fourByFourMatrix and Node decomposeMatrix
        mc.connectAttr((multMatrix + ".matrixSum"), (decompMatrix + ".inputMatrix"))
        # connect Node decomposeMatrix and Node Transform Locator

        # create Attributs

        mc.addAttr(transformNode, ln="U", at="double")
        mc.setAttr(transformNode + ".U", e=True, k=True)
        mc.addAttr(transformNode, ln="V", at="double")
        mc.setAttr(transformNode + ".V", e=True, k=True)
        # connect Node decomposeMatrix and Node Transform Locator
        mc.connectAttr((decompMatrix + ".outputRotate"), (transformNode + ".rotate"))
        mc.connectAttr((decompMatrix + ".outputTranslate"), (transformNode + ".translate"))
        mc.connectAttr((transformNode + ".U"), (pointOnsurf + ".parameterU"))
        mc.connectAttr((transformNode + ".V"), (pointOnsurf + ".parameterV"))
        # connect Node Transform Locator and Node multMatrix
        mc.connectAttr((transformNode + ".parentInverseMatrix[0]"), (multMatrix + ".matrixIn[1]"))
        # CLOSETS POINT ON SURFACE
        shp = shapeSurf
        nLoc = transformNode
        cPOS = mc.createNode('closestPointOnSurface', n='SMAB')
        piv = mc.xform(obj, q=True, ws=True, t=True)
        mc.connectAttr(shp + '.worldSpace[0]', cPOS + '.inputSurface', f=True)
        mc.setAttr(cPOS + '.inPosition', *piv)
        mc.setAttr(nLoc + '.U', mc.getAttr(cPOS + '.parameterU'))
        mc.setAttr(nLoc + '.V', mc.getAttr(cPOS + '.parameterV'))
        mc.delete(cPOS)
        mc.parent(obj, transformNode)
        #create link between surface and sa
        mc.addAttr(transformNode, ln='nurbsPath', at='message')
        mc.connectAttr(shapeSurf+'.message', transformNode+'.nurbsPath', f=True)
        return transformNode
