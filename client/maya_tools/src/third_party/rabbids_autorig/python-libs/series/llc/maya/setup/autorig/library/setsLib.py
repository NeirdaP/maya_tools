# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, inspection


def optionSet(name,side,setNameType,setAttribut = False,**kwargs):
    if setAttribut == False:
        setAttribut = ""
    else:
        if side == "":
            setAttribut = naming.prefixName["set"]+ "_" + setNameType + "_" + name
        else:
            setAttribut = naming.prefixName["set"]+ "_" + setNameType + "_" + name + "_"+ side
    return setAttribut

def createSet(name,setNameType,inc,nspace,attribut = "",  *args):

    concatName = attribut + "_" + inc
    nameSetSkin = naming.prefixName["set"] + "_" + setNameType

    setSkin = nspace + nameSetSkin
    createSet = nspace+concatName
    if mc.objExists(setSkin):
        pass
    else:
        setSkin = mc.sets(n=nameSetSkin, em=True)

    if attribut == "":
        mc.sets(name, edit=True, forceElement=setSkin)
    else:
        if not mc.objExists(createSet):
            createSet = mc.sets(n=concatName)

        mc.sets(name, edit=True, forceElement=createSet)
        mc.sets(createSet, edit=True, forceElement=setSkin)



def createSetProps(name, setNameType, inc, attribut="", *args):
    dicSet = {}
    concatName = attribut + "_" + inc
    nameSetSkin = setNameType

    if attribut == "":
        createSetFather = mc.sets(name, edit=True, forceElement=nameSetSkin)
        createSetChild =''
    else:
        if mc.objExists(concatName):
            pass
        else:
            createSet = mc.sets(n=concatName)
        createSetChild = mc.sets(name, edit=True, forceElement=concatName)
        # create set global and concat obj
        if mc.objExists(nameSetSkin):
            pass
        else:
            createSet = mc.sets(n=nameSetSkin, em=True)
        createSetFather = mc.sets(concatName, edit=True,
                                  forceElement=nameSetSkin)

    dicSet["setFather"] = createSetFather
    dicSet["setChild"] = createSetChild
    return dicSet



def get_all_descendants_set(nameSet, lDescendentsSets=[]):
    lMemberSet = mc.sets(nameSet, nodesOnly=True, query=True) or []
    if not lDescendentsSets:
        lDescendentsSets = []
    for member in lMemberSet:
        if mc.nodeType(member) == 'objectSet':
            lDescendentsSets.append(member)
            get_all_descendants_set(member, lDescendentsSets=lDescendentsSets)
    return lDescendentsSets