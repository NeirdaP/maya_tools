# coding: utf-8
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming

def guideRollLinkAttr(tpl, nAttr):
    mc.addAttr(tpl, ln=nAttr, at='bool', dv=True)

def all_base_attr(t=True, r=True, s=True, v=True):
    """
    author : Juline BRETON
    :param t: bool : attr translate x, y, z
    :param r: bool : attr rotate x, y, z
    :param s: bool : attr scale x, y, z
    :param v: bool : visibility
    :return: list of attribute selected
    """
    lBaseAttr = []
    if t:
        lBaseAttr.append('.tx')
        lBaseAttr.append('.ty')
        lBaseAttr.append('.tz')
    if r:
        lBaseAttr.append('.rx')
        lBaseAttr.append('.ry')
        lBaseAttr.append('.rz')
    if s:
        lBaseAttr.append('.sx')
        lBaseAttr.append('.sy')
        lBaseAttr.append('.sz')
    if v:
        lBaseAttr.append('.v')
    return lBaseAttr

def filter_attr(attrTarget='', searchList=None, typ='transform'):
    """
    author : Juline BRETON
    :param attrTarget: string : attribute name
    :param searchList: list
    :param typ: string : node type
    :return: list of all nodes with the attribute target
    """

    if not searchList:
        searchList = mc.ls(sl=False, type=typ)
    lAttrWanted = []
    for node in searchList:
        lAllAttr = mc.listAttr(node)
        if attrTarget in lAllAttr:
            lAttrWanted.append(node)
    return lAttrWanted

def get_attr_state(attrTarget, stateTarget):
    """
    author : Juline BRETON
    :param attrTarget: string
    :param stateTarget: string
    :return: list of transforms with the attribute target at a specific state
    """
    lAttrWanted = filter_attr(attrTarget)
    lStateWanted = []
    for obj in lAttrWanted:
        state = mc.getAttr(obj + '.' + attrTarget)
        if state == stateTarget:
            lStateWanted.append(obj)
    return lStateWanted