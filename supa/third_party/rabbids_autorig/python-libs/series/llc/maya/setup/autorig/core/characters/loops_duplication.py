# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, inspection, links, custom, shape_scale, axis
from series.llc.maya.setup.autorig.core.elements import Elements, FilterE, RenameRig

def ElementsType(name, numb, ElType, valColor, createGrp_Base, valScale, valRot, valColorEnd, valColorMaster, valRotMaster, valScaleMast, GrpBase, side, valStartNumb, nspace, *args):
    NameFilterE = FilterE.DicFilterE
    recupInspectName = [NameFilterE]
    dict = {}
    recupElem = []
    recupGrp = []
    recupMaster = []
    recupGrp2 = []
    recupMasterBuf = []
    if nspace != '':
        nspace = nspace + ':'

    if NameFilterE == []:
        countLetter = 1
        NameFilterE = 0
    else:
        countLetter = NameFilterE + 1

    ## creation grp et master
    Grpname = naming.prefixName[9] + "_" + name + "%s" % (side)
    CreateGrp = Elements.ShapeType("El_Group", Grpname)
    ParentGrpBase = links.Connects(nspace + Grpname, createGrp_Base)
    Mastername = naming.prefixName[0] + "_" + name + "%s" % (side) + "_" + naming.prefixName[11]
    CreateMaster = Elements.ShapeType("El_Circle", Mastername)
    custom.El_Color(nspace + Mastername, valColorMaster)
    shape_scale.ShapeSize(nspace + Mastername, valScaleMast[0], valScaleMast[1], valScaleMast[2])
    axis.Rot(valRotMaster[0], valRotMaster[1], valRotMaster[2], nspace + Mastername)
    GrpnameMaster2 = naming.prefixName[3] + "_" + name + "%s" % (side) + "_" + naming.prefixName[11]
    CreateGrpMaster2 = Elements.ShapeType("El_Group", GrpnameMaster2)
    grpBufWorldName = naming.prefixName[14] + "_" + name + "%s" % (side)
    CreateGrpBufWorldName = Elements.ShapeType("El_Group", grpBufWorldName)
    mc.addAttr(nspace + grpBufWorldName, ln="HookMaster", at="message")
    ParentGrpMaster = links.Connects(nspace + Mastername, nspace + GrpnameMaster2)
    ParentBuf2 = links.Connects(nspace + grpBufWorldName, createGrp_Base)
    ParentBuf3 = links.Connects(nspace + GrpnameMaster2, nspace + grpBufWorldName)
    recupSelLoc = []
    recupGrpInt2 = []
    recupMaster.append(nspace + Mastername)
    recupMasterBuf.append(nspace + GrpnameMaster2)
    recupGrp.append(nspace + Grpname)
    for each in range(numb):
        if each == 0 and name == "%s" % naming.polV:
            padding = ""
        elif each == 0 and name == "%s" % naming.hea:
            padding = ""
        else:
            padding = "%d".zfill(2) % (each + valStartNumb)
        Elname = naming.prefixName[0] + "_" + name + "%s" % (padding) + "%s" % (side)
        createLoc = Elements.ShapeType(ElType, Elname)
        shape_scale.ShapeSize(nspace + Elname, valScale[0], valScale[1], valScale[2])
        axis.Rot(valRot[0], valRot[1], valRot[2], nspace + Elname)
        ParentBuf = links.Connects(nspace + Elname, nspace + Grpname)
        PaintColor = custom.El_Color(nspace + Elname, valColor)
        Grpname2 = naming.prefixName[3] + "_" + name + "%s" % (padding) + "%s" % (side)
        CreateGrp2 = Elements.ShapeType("El_Group2", Grpname2)
        recupSelLoc.append(nspace + Elname)
        recupGrpInt2.append(nspace + Grpname2)

    recupElem.append(recupSelLoc)
    recupGrp2.append(recupGrpInt2)


    ### rename shapes
    for j, eachRecup in enumerate(recupElem[0]):
        #OLD namming shapes
        #NameShape = RenameRig.NewNameRig(recupElem[0][j], nspace +':'+naming.prefixName[0], "%s_%s" % (nspace +':'+naming.prefixName[0], nspace +':'+ naming.oShape))
        NameShape =  recupElem[0][j]+'Shape'
        NameShapeListe = inspection.ListRelative(recupElem[0][j], "shape")
        custom.Renamers(NameShapeListe, NameShape)

    dict[0] = recupElem
    dict[1] = recupMaster
    dict[2] = recupGrp
    dict[3] = NameFilterE
    dict[4] = recupGrp2
    dict[5] = recupMasterBuf
    dict[6] = CreateGrpBufWorldName
    # color extremite
    [[custom.El_Color(each2[0], valColorEnd), custom.El_Color(each2[-1], valColorEnd)] for each2 in dict[0]]
    return (dict)