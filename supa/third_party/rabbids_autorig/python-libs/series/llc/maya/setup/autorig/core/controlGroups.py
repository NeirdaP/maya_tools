# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.rig_S3.rigFacial.core import control
from series.llc.maya.setup.autorig.core import namespace

def getCgParent(nspace):
    nsFather = namespace.getNspaceFather(nspace)
    cgFather = mc.ls(nsFather+':cg_*') or [0]
    return cgFather

def addCtrlToCg(lCtrl, nCg):
    nspaceRIG = namespace.getNspaceFromObj(lCtrl[0])
    namespace.setNspace(nspaceRIG)
    nspace = namespace.getNspaceFromObj(lCtrl[0]).split(':')[-1]
    module = namespace.getModuleFromeNspace(nspace)
    side = namespace.getSide(nspace)
    inc = namespace.getInc(nspace)
    if nCg == None:
        nCg = module.lower()
        if inc and inc.isdigit():
            nCg = nCg+inc
        if side:
            nCg = nCg+'_'+side
    if not mc.objExists(nspace+'cg_'+nCg):
        crtCg = control.ControlGroup(nCg)
    cgFather = getCgParent(nspaceRIG)[0]
    if cgFather:
        id = mc.getAttr(cgFather+'.children', s=True)
        cg = crtCg.getControlGroup()
        mc.connectAttr(cgFather+'.children['+str(id)+']', cg+'.parent')
    for ctrl in lCtrl:
        crtCg.addControl(ctrl)


def cgGetChildren(oldCgNode):
    """
    List the children of the old teamto control groups
    :param Maya network node oldCgNode: The maya node
    :return all the children of the oldCgNode
    :rtype: list
    """
    children = []
    if mc.objExists(oldCgNode):
        nodeType = mc.nodeType(oldCgNode)
        if 'network' == nodeType:
            if mc.attributeQuery('children', node=oldCgNode, exists=True):
                childrenIndices = mc.getAttr(oldCgNode + '.children', multiIndices=True) or []
                if childrenIndices:
                    for index in childrenIndices:
                        childCgPlug = mc.connectionInfo(oldCgNode + '.children[{0}]'.format(index), sfd=True)
                        if mc.objExists(childCgPlug):
                            childCgNode = childCgPlug.split('.')[0]
                            children.append(childCgNode)

    return children


def cgAllDescentants(oldCgNode):
    """
    List all the descendants of the old teamto control groups
    :param Maya network node oldCgNode: The maya node
    :return all the descendants of the oldCgNode
    :rtype: list
    """
    allDescendants = []
    if mc.objExists(oldCgNode):
        nodeType = mc.nodeType(oldCgNode)
        if 'network' == nodeType:
            cgChildren = cgGetChildren(oldCgNode)
            for childCgNode in cgChildren:
                allDescendants.append(childCgNode)
                allDescendants += cgAllDescentants(childCgNode)

    return allDescendants


#cgAllDescentants('cg_all')



