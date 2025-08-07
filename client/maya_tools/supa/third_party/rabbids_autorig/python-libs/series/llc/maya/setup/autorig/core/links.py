# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.library import mathLib
from series.llc.maya.setup.autorig.core.characters import modulesLinks

def Connects(child1, parent1):
    mc.parent(child1, parent1, a=True)

def ConnectsR(child1, parent1):
    mc.parent(child1, parent1, r=True)

def SelectObj(name, *args):
    mc.select(name)

def SelectObjClear(*args):
    mc.select(cl=True)

def DeleteObj(name, *args):
    mc.delete(name)

def SkinObj(EnvSkin, CrvName, *args):
    mc.skinCluster(EnvSkin, CrvName, tsb=True)

def SetAttribut(name, name2, val, *args):
    if len(name[0]) == 1:
        mc.setAttr(name + '.%s' % (name2), val)
    else:
        for each in name:
            mc.setAttr(each + '.%s' % (name2), val)

def GetAttribut(name, name2, *args):
    if len(name[0]) == 1:
        getAttrib = mc.getAttr(name + '.%s' % (name2))
    else:
        for each in name:
            getAttrib = mc.getAttr(each + '.%s' % (name2))
    return getAttrib

def PointConst(father, child, **kwargs):
    mc.pointConstraint(father, child, **kwargs)

def ParentConst(father, child, **kwargs):
    prtCnst = mc.parentConstraint(father, child, **kwargs)
    return prtCnst[0]

def ScaleConst(father, child, **kwargs):
    mc.scaleConstraint(father, child, **kwargs)

def getConstraint(self, obj):
    dict = {}
    lConn = list(set(mc.listConnections(obj, type='constraint')))
    recupCons = [];
    recupTypeCons = [];
    recupSlaveCons = [];
    recupMasterCons = [];
    for con in lConn:
        typeCns = mc.objectType(con)
        lChilds = list(set(mc.listConnections(con, d=True, s=False)))
        if con in lChilds:
            lChilds.remove(con)
        lDrivers = list(set(mc.listConnections(con, d=False, s=True)) - set(lChilds))
        if con in lDrivers:
            lDrivers.remove(con)
        recupCons.append(con)
        recupTypeCons.append(typeCns)
        recupSlaveCons.append(lChilds[0])
        recupMasterCons.append(lDrivers[0])

    dict[0] = recupCons;
    dict[1] = recupTypeCons;
    dict[2] = recupSlaveCons;
    dict[3] = recupMasterCons
    return (dict)

def getParentTPL(nspaceTPL):
    driverTPL = mc.listConnections(nspaceTPL + '*.driver', s=True, d=True, plugs=False)
    return driverTPL


def getParentRIG(parentTPL):
    ## DKATZ
    lHooks = modulesLinks.getLHooks(parentTPL)
    parentRIG = mathLib.getNearestTrans(parentTPL, lHooks)
    return parentRIG


def getCnstGraph(node):
    ## DKATZ
    dicLCnst = {}
    lCnst = node
    if not mc.nodeType(node, i='constraint'):
        lCnst = list(set(mc.listConnections(node, type='constraint')))
    for cnst in lCnst:
        dicCnst = {}
        dicDrivers = {}
        dicCnst['type'] = mc.objectType(cnst)
        dicCnst['driven'] = list(set(mc.listConnections(cnst, d=True, s=False, type='transform')))
        if cnst in dicCnst['driven']:
            dicCnst['driven'].remove(cnst)
        incTrgt = mc.getAttr(cnst + '.target', size=True)
        for i in range(0, incTrgt):
            attr = mc.connectionInfo(cnst + '.target[' + str(i) + '].targetWeight', sfd=True).split('.')[-1]
            driver = mc.connectionInfo(cnst + '.target[' + str(i) + '].targetParentMatrix', sfd=True).split('.')[0]
            dicDrivers[driver] = attr
        dicCnst['drivers'] = dicDrivers.keys()
        dicCnst['driverAttr'] = dicDrivers
        dicLCnst[cnst] = dicCnst
    return dicLCnst

#getCnstGraph(mc.ls(sl=True)[0])


######WIP##################################################



