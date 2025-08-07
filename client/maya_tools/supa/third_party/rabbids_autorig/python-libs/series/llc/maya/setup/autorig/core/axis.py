# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

#### Axis, tranlate, rotate, scale, xform ####

import maya.cmds as mc

def Pos(x, y, z, name, *args):
    mc.move(x, y, z, name)

def Posr(x, y, z, name, *args):
    mc.move(x, y, z, name, r=True)

def Rot(x, y, z, name, *args):
    mc.rotate(x, y, z, name)

def Rotr(x, y, z, name, *args):
    mc.rotate(x, y, z, name)

def Scal(x, y, z, name, *args):
    mc.scale(x, y, z, name)

def XfrmP(ElementsObj, *args):
    positions = mc.xform(ElementsObj, q=True, ws=True, translation=True)
    return positions

def XfrmPMulti(ElementsObj, *args):
    positions = [mc.xform(each, q=True, ws=True, translation=True) for each in ElementsObj]
    return positions

def XfrmR(name, *args):
    rotations = mc.xform(name, q=True, ws=True, ro=True)
    return rotations

def Xfrm(name, **kwargs):
    Xfor = mc.xform(name, **kwargs)
    return Xfor
