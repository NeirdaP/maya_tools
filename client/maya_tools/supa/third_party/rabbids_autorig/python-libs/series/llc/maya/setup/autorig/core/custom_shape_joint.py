# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import shape_scale, custom, namespace
from elements import Elements


#import Elements
"""
def HiddeAttributShape(obj):
    lShp = mc.listRelatives(obj, s=True, ni=True) or []
    for shp in lShp:
        for attr in lAttr:
            if mc.attributeQuery()
        mc.setAttr(shp + ".rcurve", l=True, k=False, cb=False)
        mc.setAttr(shp + ".cwdth", l=True, k=False, cb=False)
        mc.setAttr(shp + ".srate", l=True, k=False, cb=False)
        mc.setAttr(shp + ".ai_curve_shaderr", l=True, k=False, cb=False)
        mc.setAttr(shp + ".ai_curve_shaderg", l=True, k=False, cb=False)
        mc.setAttr(shp + ".ai_curve_shaderb", l=True, k=False, cb=False)

"""

def HiddeAttributShape(obj):
    if not mc.objectType(obj, isa='shape'):
        obj = mc.listRelatives(obj, s=True, ni=True)[0]
    lAttrs = mc.listAttr(obj) or []
    lUserAttrs = mc.listAttr(obj, ud=True) or []
    lDefaultAttrs = lAttrs
    if lUserAttrs:
        lDefaultAttrs = list(set(lAttrs)-set(lUserAttrs))
    for attr in lDefaultAttrs:
        if '.' in attr:
            pass
        else:
            #mc.setAttr(obj+'.'+attr, l=True, k=False, cb=False)
            mc.setAttr(obj + '.' + attr, k=False, cb=False)
#HiddeAttributShape('WORLD:curveShape2')

def FusionJointShape(Guide, Joint, val, ShapeVis, ShapeColor, rotShape, *arg):
    obj = Joint
    nspace = ''
    if ':' in Joint :
        obj = namespace.getNodeName(Joint)
        nspace = namespace.getNspaceFromObj(Joint)
    createShape = Elements.ShapeType(ShapeVis, obj + "Shp")
    GuideShape = mc.listRelatives(Guide, type="shape") or []
    shape_scale.ShapeSize(createShape, val * (mc.getAttr(Guide + ".scaleX")), val * (mc.getAttr(Guide + ".scaleY")), val * (mc.getAttr(Guide + ".scaleZ")), rotShape)
    recupShape = mc.listRelatives(createShape, s=True)
    mc.parent(recupShape, Joint, r=True, s=True)
    custom.El_Color(Joint, ShapeColor)
    if mc.attributeQuery('drawStyle', node=Joint, ex=True):
        mc.setAttr(Joint + ".drawStyle", 2)
    if mc.attributeQuery('radius', node=Joint, ex=True):
        mc.setAttr(Joint + ".radius", cb=False)
    HiddeAttributShape(Joint)
    mc.delete(createShape)

def FusionJointShapeRot(Guide, Joint, val, ShapeVis, ShapeColor, rotShape):
    createShape = Elements.ShapeType(ShapeVis, Joint + "Shp")
    GuideShape = mc.listRelatives(Guide, type="shape")
    shape_scale.ShapeSizeRot(createShape, val * (mc.getAttr(Guide + ".scaleX")), val * (mc.getAttr(Guide + ".scaleY")), val * (mc.getAttr(Guide + ".scaleZ")), rotShape)
    recupShape = mc.listRelatives(createShape, s=True)
    mc.parent(recupShape, Joint, r=True, s=True)
    custom.El_Color(Joint, ShapeColor)
    if mc.attributeQuery('drawStyle', node=Joint, ex=True):
        mc.setAttr(Joint + ".drawStyle", 2)
    if mc.attributeQuery('radius', node=Joint, ex=True):
        mc.setAttr(Joint + ".radius", cb=False)
    HiddeAttributShape(Joint)
    mc.delete(createShape)

def GrpP(elem, name, *args):
    ##Creation d'un group, pivot au centre des l'objets select
    TransValM = mc.xform(elem, query=True, t=True, worldSpace=True)
    RotValM = mc.xform(elem, query=True, ro=True, worldSpace=True)
    GroupRoot = mc.group(n=name, em=True)
    mc.xform(GroupRoot, t=TransValM, worldSpace=True)
    mc.xform(GroupRoot, ro=RotValM, worldSpace=True)
    mc.parent(elem, GroupRoot)
    return GroupRoot

def GrpEmpty(elem, name, *args):
    ##Creation d'un group, pivot au centre des l'objets select
    TransValM = mc.xform(elem, query=True, t=True, worldSpace=True)
    RotValM = mc.xform(elem, query=True, ro=True, worldSpace=True)
    GroupRoot = mc.group(n=name, em=True)
    mc.xform(GroupRoot, t=TransValM, worldSpace=True)
    mc.xform(GroupRoot, ro=RotValM, worldSpace=True)
    return GroupRoot

def RootAndCtr(Elem, nameRoot, nameCtr, customShape, shapeType, shapeSize, valColor, rotShapeFK, *args):
    ##Creation d'un joint root et de son controleur
    mc.select(cl=True)
    createRootFK = mc.duplicate(Elem, n=nameRoot, po=True)
    for attr in ['.translateX', '.translateY', '.translateZ', '.rotateX', '.rotateY', '.rotateZ', '.scaleX', '.scaleY', '.scaleZ']:
        if mc.getAttr(createRootFK[0]+attr, lock=True) == 1:
            mc.setAttr(createRootFK[0]+attr, lock=False, k=True)
    mc.parent(createRootFK[0], w=True)
    mc.setAttr(createRootFK[0] + ".radius", 0.05)
    mc.setAttr(createRootFK[0] + ".drawStyle", 2)
    mc.makeIdentity(createRootFK[0], apply=True, t=1, r=1, s=1, n=0, pn=1)
    mc.select(cl=True)
    createFK = mc.duplicate(Elem, n=nameCtr, po=True)
    for attr in ['.translateX', '.translateY', '.translateZ', '.rotateX', '.rotateY', '.rotateZ', '.scaleX', '.scaleY', '.scaleZ']:
        if mc.getAttr(createFK[0]+attr, lock=True) == 1:
            mc.setAttr(createFK[0]+attr, lock=False, k=True)
    mc.parent(createFK[0], createRootFK[0])
    mc.setAttr(createFK[0] + ".radius", 0.3)
    mc.setAttr(createFK[0] + ".drawStyle", 0)
    mc.setAttr(createFK[0] + ".rotateOrder", 0, l=False, k=True)
    mc.select(cl=True)
    if customShape == 1:
        FusionJointShape(Elem, createFK[0], shapeSize, shapeType, valColor, rotShapeFK)
        mc.makeIdentity(createFK[0], apply=True, t=1, r=1, s=1, n=0, pn=1)
    else:
        pass
    mc.select(cl=True)
    return createRootFK, createFK

def objMatch(source='', target='', father=None, child=None, *args, **kwargs):
    ## match Obj and create Ctr
    pos = mc.xform(source, q=True, ws=True, translation=True)
    rot = mc.xform(source, q=True, ws=True, ro=True)
    mc.xform(target, t=pos, worldSpace=True)
    mc.xform(target, ro=rot, worldSpace=True)
    # check if name for parent object
    if father == None:
        pass
    else:
        mc.parent(child, father)

def objCreate(typeElem, Match=None, fatherEl=None, childEl=None, typeFunction=None, *args, **kwargs):
    mc.select(cl=True)
    ## Function
    createCtr = typeElem()
    ## get position and rotation
    if Match == None:
        pass
    else:
        pos = mc.xform(Match["Pos"], q=True, ws=True, translation=True)
        rot = mc.xform(Match["Rot"], q=True, ws=True, ro=True)

    # if createCtr is a list, convert to string or value
    if type(createCtr) == type([]):
        nameCreate = createCtr[0]
    else:
        nameCreate = createCtr
    ## match Obj
    if Match == None:
        pass
    else:
        mc.xform(nameCreate, worldSpace=True, t=pos)
        mc.xform(nameCreate, worldSpace=True, ro=rot)

    # check if name for parent object
    if fatherEl == None:
        pass
    else:
        mc.parent(nameCreate, fatherEl)
    # check if name for child object
    if childEl == None:
        pass
    else:
        mc.parent(childEl, nameCreate)
    # check if obj Type is a joint
    if type(typeFunction) is dict:
        if typeFunction.keys()[0] == "joint":
            for i, each in enumerate(typeFunction["joint"].keys()):
                mc.makeIdentity(nameCreate, apply=True, t=1, r=1, s=1, n=0, pn=1)
                mc.setAttr(nameCreate + ".%s" % each, typeFunction["joint"].values()[i])
        elif typeFunction.keys()[0] != "joint":
            val = typeFunction.keys()[0]
            for i, each in enumerate(typeFunction[val].keys()):
                mc.setAttr(nameCreate + ".%s" % each, typeFunction[val].values()[i])
    else:
        if typeFunction == "joint":
            mc.makeIdentity(nameCreate, apply=True, t=1, r=1, s=1, n=0, pn=1)
        else:
            pass

    mc.select(cl=True)
    return nameCreate

