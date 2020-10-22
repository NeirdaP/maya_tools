# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import maya.cmds as mc

def ListRelative(name, typeName, *args, **kwargs):
    ListeR = mc.listRelatives(name, type=typeName)
    return ListeR

def ListRelative2(name, etat, *args, **kwargs):
    ListeR = mc.listRelatives(name, s=etat)
    return ListeR

def ObjExist(name):
    ObjExi = mc.objExists(name)
    return ObjExi

def PickObj(Name, Direc):
    PickDir = mc.pickWalk(Name, direction=Direc)
    return PickDir

def InspectObj(*arg, **kwargs):
    ObjInspect = mc.ls(*arg, **kwargs)
    return ObjInspect

def InspectObj2(name, **kwargs):
    ObjInspect = mc.ls(name, **kwargs)
    return ObjInspect
