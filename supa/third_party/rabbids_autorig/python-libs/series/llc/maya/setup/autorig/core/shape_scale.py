# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import inspection, links, axis
from series.llc.maya.setup.autorig.core import namespace


def ShapeSize(masterName, valScale1, valScale2, valScale3, *args):
    #selShape = inspection.ListRelative2(shpName, True)[0]
    recCv = inspection.InspectObj2(masterName + '.cv[*]', fl=True)
    links.SelectObj(recCv)
    axis.Scal(valScale1, valScale2, valScale3, recCv)
    links.SelectObjClear()

def ShapeSizeRot(masterName, valScale1, valScale2, valScale3, rotShape, *args):
    selShape = inspection.ListRelative2(masterName, True)[0]
    recCv = inspection.InspectObj2(selShape + '.cv[*]', fl=True)
    links.SelectObj(recCv)
    axis.Scal(valScale1, valScale2, valScale3, recCv)
    axis.Rot(rotShape[0], rotShape[1], rotShape[2], recCv)
    links.SelectObjClear()