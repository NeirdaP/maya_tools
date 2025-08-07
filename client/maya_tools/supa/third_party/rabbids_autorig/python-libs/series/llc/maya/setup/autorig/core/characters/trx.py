# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

from series.llc.maya.setup.autorig.core import axis, links

def trans(createMiddle, numb, valMove, valRotate, valScale, valOffSet, bufMasterName, grpMiddle, inspectElement, ValRandom, adjMasterName, *args):
    valOffsetIncrementation = 5
    recupMiddle = []
    ParentGrpMast = links.Connects(grpMiddle, adjMasterName)
    axis.Posr((valOffSet[0]), valOffSet[1], (valOffSet[2] - (valOffsetIncrementation * inspectElement)), bufMasterName)

    for i, each in enumerate(createMiddle):
        axis.Posr((i * valMove[0]), (i * valMove[1]), (i * valMove[2]), each)
        recupMiddle.append(each)
    # decalage elements
    if len(recupMiddle) > 2:
        newListe = recupMiddle[1:-1]
        for i, each in enumerate(newListe):
            if i % 2 == 0:
                TransVal = axis.XfrmP(each)
                axis.Pos((TransVal[0]) + ValRandom[0], (TransVal[1]) + ValRandom[1], (TransVal[2]) + ValRandom[2], each)
            else:
                TransVal = axis.XfrmP(each)
                axis.Pos((TransVal[0]) - ValRandom[0], (TransVal[1]) - ValRandom[1], (TransVal[2]) - ValRandom[2], each)
    return recupMiddle
