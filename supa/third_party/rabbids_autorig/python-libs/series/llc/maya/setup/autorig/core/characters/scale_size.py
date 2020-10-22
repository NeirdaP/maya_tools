# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"


import maya.cmds as mc
from series.llc.maya.setup.autorig.core import links, naming


def __initAdjustSize__(father, obj, *args):
    #OLD VERSION
    # connection.ScaleConst(GrpBase, ElementConnect, n=("%s_%s_" % (naming.prefixName[5], naming.oScale) + str(ElementConnect)), mo=False, w=True)
    #connection.ParentConst(GrpBase, ElementConnect, n=("%s_%s_" % (naming.prefixName[5], naming.oParent) + str(ElementConnect)), mo=False, w=True)
    links.ScaleConst(father, obj, mo=False, w=True)
    parCnst=links.ParentConst(father, obj, mo=False, w=True)

    #add plug on parentConstraint for easy get driver and driven in HI connection
    mc.addAttr(parCnst, ln='driver', dt="string")
    mc.addAttr(parCnst, ln='driven', dt="string")
    mc.connectAttr(father + '.message', parCnst + '.driver', f=True)
    mc.connectAttr(obj + '.message', parCnst + '.driven', f=True)




