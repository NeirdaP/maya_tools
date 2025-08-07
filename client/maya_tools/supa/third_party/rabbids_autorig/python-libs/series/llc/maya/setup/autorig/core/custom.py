# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import maya.cmds as mc

import links

def Renamers(name, newName):
    mc.rename(name, newName)

def Duplic(name, newName):
    val = mc.duplicate(name, n=newName, rc=True)
    return val

def El_Color(ElementTyp, valColor):
    mc.setAttr(ElementTyp + ".overrideEnabled", True)
    val = 0
    if valColor == "Green":
        val = 14
    elif valColor == "Green2":
        val = 23
    elif valColor == "Green3":
        val = 19
    elif valColor == "Orange":
        val = 21
    elif valColor == "RedMedium":
        val = 31
    elif valColor == "Red":
        val = 13
    elif valColor == "RedDark":
        val = 4
    elif valColor == "Yellow":
        val = 17
    elif valColor == "Caca":
        val = 24
    elif valColor == "Smab":
        val = 11
    elif valColor == "Blue":
        val = 6
    elif valColor == "BlueDark":
        val = 5
    elif valColor == "BlueMedium":
        val = 15
    mc.setAttr(ElementTyp + ".overrideColor", val)

def freezeScale(name, *args):
    if len(name[0]) == 1:
        links.SelectObj(name)
        mc.makeIdentity(apply=True, jo=True, r=1, s=1, n=1)
    else:
        for each in name:
            for each2 in each:
                links.SelectObj(each2)
                mc.makeIdentity(apply=True, jo=True, r=1, s=1, n=1)

def HiddenObj(name, *args):
    mc.hide(name)

def VisibJts(self, val, *args):
    for each in args:
        mc.setAttr(each + ".drawStyle", val)

def VisibElem(self, val, *args):
    for each in args:
        mc.setAttr(each + ".visibility", val)