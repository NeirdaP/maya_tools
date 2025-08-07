# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import re
import maya.cmds as mc

import inspection

from series.llc.maya.setup.autorig.core import naming, namespace, inspection
#from series.llc.maya.setup.autorig.modules.characters.base import base_rig


#### class Elements types for creation ####
class Elements(object):
    @staticmethod
    def ShapeType(ElType, Elname):
        obj = ''
        if ElType == "El_Locator":
            obj = mc.spaceLocator(n=Elname)
        elif ElType == "El_Joint":
            obj = mc.joint(n=Elname)
        elif ElType == "El_Group":
            obj = mc.group(n=Elname, em=True)
        elif ElType == "El_Group2":
            obj = mc.group(n=Elname, em=False)
        elif ElType == "El_Set":
            obj = mc.sets(n=Elname)
        elif ElType == "El_Cluster":
            obj = mc.cluster(n=Elname)
        elif ElType == "El_Square":
            obj = mc.curve(n=Elname, d=True, k=[0, 1, 2, 3, 4],
                     p=[(-1, 0, -1), (-1, 0, 1), (1, 0, 1), (1, 0, -1), (-1, 0, -1)])
        elif ElType == "El_Circle":
            obj = mc.curve(n=Elname, d=3, k=[-2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
                     p=[(0.783, 1.260e-016, -0.783), (1.108, 2.460e-016, 1.264e-016),
                        (0.783, 2.219e-016, 0.783), (3.211e-016, 6.785e-017, 1.108), (-0.783, -1.260e-016, 0.783),
                        (-1.108, -2.460e-016, 3.339e-016),
                        (-0.783, -2.219e-016, -0.783), (-5.952e-016, -6.785e-017, -1.108), (0.783, 1.260e-016, -0.783),
                        (1.108, 2.460e-016, 1.264e-016), (0.783, 2.219e-016, 0.783)])
        elif ElType == "El_Circle2":
            obj = mc.curve(n=Elname, d=3, k=[-2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
                     p=[(0.783, 0.783, -4.786092565629952e-17),
                        (1.108, -1.2639999999999994e-16, 2.4600000000000005e-16),
                        (0.783, -0.783, 3.957609256562995e-16), (3.211e-16, -1.108, 3.138754222569347e-16),
                        (-0.783, -0.783, 4.786092565629952e-17),
                        (-1.108, -3.3390000000000006e-16, -2.459999999999999e-16),
                        (-0.783, 0.783, -3.957609256562995e-16), (-5.952e-16, 1.108, -3.138754222569347e-16),
                        (0.783, 0.783, -4.786092565629952e-17),
                        (1.108, -1.2639999999999994e-16, 2.4600000000000005e-16),
                        (0.783, -0.783, 3.957609256562995e-16)])
        elif ElType == "El_Pin":
            obj = mc.curve(n=Elname, d=True, k=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
                     p=[(0, 0, 0), (-2, 0, 0), (-2.292893, 0, 0.707107), (-3, 0, 1), (-3.707107, 0, 0.707107),
                        (-4, 0, 0), (-3.707107, 0, -0.707107), (-3, 0, -1), (-2.292893, 0, -0.707107), (-2, 0, 0),
                        (-2.292893, 0, 0.707107), (-3.707107, 0, -0.707107), (-4, 0, 0), (-3.707107, 0, 0.707107),
                        (-2.292893, 0, -0.707107)])
        elif ElType == "El_PinDb":
            obj = mc.curve(n=Elname, d=True,
                     k=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25,
                        26, 27, 28, 29, 30, 31, 32],
                     p=[(0, 0, 0), (-2, 0, 0), (-2.292893, 0, -0.707107), (-3, 0, -1), (-3.707107, 0, -0.707107),
                        (-4, 0, 0), (-3.707107, 0, 0.707107), (-3, 0, 1),
                        (-2.292893, 0, 0.707107), (-2, 0, 0), (-2.292893, 0, 0.707107), (-3.707107, 0, -0.707107),
                        (-3, 0, -1), (-2.292893, 0, -0.707107), (-3.707107, 0, 0.707107), (-3, 0, 1),
                        (-2.292893, 0, 0.707107), (-2, 0, 0), (0, 0, 0), (2, 0, 0), (2.292893, 0, -0.707107),
                        (3, 0, -1),
                        (3.707107, 0, -0.707107), (4, 0, 0), (3.707107, 0, 0.707107), (3, 0, 1),
                        (2.292893, 0, 0.707107), (2, 0, 0), (2.292893, 0, 0.707107), (3.707107, 0, -0.707107),
                        (3, 0, -1), (2.292893, 0, -0.707107), (3.707107, 0, 0.707107)])
        elif ElType == "El_Cross":
            obj = mc.curve(n=Elname, d=True, k=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
                     p=[(-0.5, 0, -1.5), (-0.5, 0, -0.5), (-1.5, 0, -0.5), (-1.5, 0, 0.5),
                        (-0.5, 0, 0.5), (-0.5, 0, 1.5), (0.5, 0, 1.5), (0.5, 0, 0.5), (1.5, 0, 0.5), (1.5, 0, -0.5),
                        (0.5, 0, -0.5), (0.5, 0, -1.5), (-0.5, 0, -1.5)])
        elif ElType == "El_ArrowCircle":
            obj = mc.curve(n=Elname, d=1,
                     k=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25,
                        26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48],
                     p=[(-0.56, -6.82e-018, 0.11), (-0.71, 0, 0.14), (-0.71, 0, 0.28), (-1.00, 0, 0), (-0.71, 0, -0.28),
                        (-0.71, 0, -0.14), (-0.56, 6.82e-018, -0.11), (-0.52, 1.33e-017, -0.21),
                        (-0.47, 1.94e-017, -0.31), (-0.40, 2.47e-017, -0.40), (-0.31, 2.90e-017, -0.47),
                        (-0.21, 3.23e-017, -0.52), (-0.11, 3.43e-017, -0.56), (-0.14, 0, -0.71), (-0.28, 0, -0.71),
                        (0, 0, -1.00), (0.28, 0, -0.71), (0.14, 0, -0.71), (0.11, 3.43e-017, -0.56),
                        (0.21, 3.23e-017, -0.52), (0.31, 2.90e-017, -0.47), (0.40, 2.47e-017, -0.40),
                        (0.47, 1.94e-017, -0.31), (0.52, 1.33e-017, -0.21), (0.56, 6.82e-018, -0.11), (0.71, 0, -0.14),
                        (0.71, 0, -0.28), (1.00, 0, 0), (0.71, 0, 0.28), (0.71, 0, 0.14), (0.56, -6.82e-018, 0.11),
                        (0.52, -1.33e-017, 0.21),
                        (0.47, -1.94e-017, 0.31), (0.40, -2.47e-017, 0.40), (0.31, -2.908e-017, 0.47),
                        (0.21, -3.23e-017, 0.52), (0.11, -3.43e-017, 0.560), (0.14, 0, 0.71), (0.28, 0, 0.71),
                        (0, 0, 1.00), (-0.28, 0, 0.71), (-0.14, 0, 0.71), (-0.11, -3.43e-017, 0.56),
                        (-0.21, -3.23e-017, 0.52), (-0.31, -2.90e-017, 0.47), (-0.40, -2.47e-017, 0.40),
                        (-0.47, -1.94e-017, 0.31), (-0.52, -1.33e-017, 0.21), (-0.56, -6.82e-018, 0.11)])
        elif ElType == "El_Cross2":
            obj = mc.curve(n=Elname, d=1, k=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
                     p=[(0.0, 0.0, 6.384381694420072), (1.2768763388840147, 0.0, 5.107505355536059),
                        (1.2768763388840147, 0.0, 1.2768763388840147), (5.107505355536059, 0.0, 1.2768763388840147),
                        (6.384381694420072, 0.0, 0.0), (5.107505355536059, 0.0, -1.2768763388840147),
                        (1.2768763388840147, 0.0, -1.2768763388840147), (1.2768763388840147, 0.0, -5.107505355536059),
                        (0.0, 0.0, -6.384381694420072), (-1.2768763388840147, 0.0, -5.107505355536059),
                        (-1.2768763388840147, 0.0, -1.2768763388840147), (-5.107505355536059, 0.0, -1.2768763388840147),
                        (-6.384381694420072, 0.0, 0.0), (-5.107505355536059, 0.0, 1.2768763388840147),
                        (-1.2768763388840147, 0.0, 1.2768763388840147), (-1.2768763388840147, 0.0, 5.107505355536059),
                        (0.0, 0.0, 6.384381694420072)])
        elif ElType == "El_Fly":
            obj = mc.curve(n=Elname, d=1, k=[0, 1, 2, 3, 4, 5, 6, 7, 8],
                     p=[(0.006607414000000001, 0, -5.11610165), (-2.425082195071425, 0, -3.765670113728473),
                        (-2.425082195071425, 0, -3.379832531936608),
                        (-1.7303137353367315, 0, -3.379832531936608), (0.006607414000000219, 0, -4.34442648641627),
                        (1.743528563336733, 0, -3.379832531936608),
                        (2.4382970230714256, 0, -3.379832531936608), (2.4382970230714256, 0, -3.765670113728473),
                        (0.006607414000000001, 0, -5.11610165)])
        elif ElType == "El_Sphere":
            obj = mc.curve(n=Elname, d=1,
                     k=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25,
                        26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49,
                        50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72],
                     p=[(-0.5516852041218385, 1.2249872320599346e-16, 3.3779860318769525e-17),
                        (-0.5516852041218385, 1.6754339132521696e-16, -0.07175229609489962),
                        (-0.522976181362027, 2.522441254784203e-16, -0.21682763164029545),
                        (-0.400199570153494, 3.4009950673819203e-16, -0.400199570153494),
                        (-0.21682763164029545, 3.764594781030858e-16, -0.522976181362027),
                        (-0.07175229609489962, 3.6226923761293003e-16, -0.5516852041218385),
                        (3.7696170803876873e-16, -3.3779860318769525e-17, -0.5516852041218385),
                        (0.07175229609489962, -4.971207056340359e-17, -0.5516852041218385),
                        (0.21682763164029545, -8.016740351620466e-17, -0.522976181362027),
                        (0.400199570153494, -1.1336650225525883e-16, -0.400199570153494),
                        (0.522976181362027, -1.294004643259079e-16, -0.21682763164029545),
                        (0.5516852041218385, -1.2689213908264545e-16, -0.07175229609489962),
                        (0.5516852041218385, -1.2249872320599346e-16, 3.4633702736829574e-16),
                        (0.5516852041218385, -2.406040305077513e-16, 0.07175229609489962),
                        (0.522976181362027, -2.1897165434502608e-16, 0.21682763164029545),
                        (0.400199570153494, -1.5321996406886848e-16, 0.400199570153494),
                        (0.21682763164029545, -6.426881387819034e-17, 0.522976181362027),
                        (0.07175229609489962, 1.9154398416384547e-18, 0.5516852041218385),
                        (6.440454109957967e-17, 3.3779860318769525e-17, 0.5516852041218385),
                        (-6.871391926560425e-18, -0.07175229609489962, 0.5516852041218385),
                        (-9.082166342524466e-17, -0.21682763164029545, 0.522976181362027),
                        (-2.0222865770582927e-16, -0.400199570153494, 0.400199570153494),
                        (-2.8301564977197735e-16, -0.522976181362027, 0.21682763164029545),
                        (-3.0816375114529033e-16, -0.5516852041218385, 0.07175229609489962),
                        (2.0683515785493396e-33, -0.5516852041218385, 1.0133958092872432e-16),
                        (-4.393415884926965e-18, -0.5516852041218385, -0.07175229609489962),
                        (-1.3276424768010323e-17, -0.522976181362027, -0.21682763164029545),
                        (-2.4504346818480514e-17, -0.400199570153494, -0.400199570153494),
                        (-3.2021997727267725e-17, -0.21682763164029545, -0.522976181362027),
                        (-3.3779860318769525e-17, -0.07175229609489962, -0.5516852041218385),
                        (-3.3779860318769525e-17, -1.3196426173711875e-16, -0.5516852041218385),
                        (3.4633702736829574e-16, 0.07175229609489962, -0.5516852041218385),
                        (3.2831407225898023e-16, 0.21682763164029545, -0.522976181362027),
                        (2.512373513427905e-16, 0.400199570153494, -0.400199570153494),
                        (1.361200859122475e-16, 0.522976181362027, -0.21682763164029545),
                        (4.504466811922321e-17, 0.5516852041218385, -0.07175229609489962),
                        (-2.1206326210829125e-32, 0.5516852041218385, 3.3779860318769525e-17),
                        (-0.07175229609489962, 0.5516852041218385, 5.136931995198325e-17),
                        (-0.21682763164029545, 0.522976181362027, 1.5523249555671265e-16),
                        (-0.400199570153494, 0.400199570153494, 2.865131971481792e-16),
                        (-0.522976181362027, 0.21682763164029545, 3.74412140657792e-16),
                        (-0.5516852041218385, 0.07175229609489962, 3.9496567083324737e-16),
                        (-0.5516852041218385, 6.440454109957967e-17, 3.9496567083324737e-16),
                        (-0.5516852041218385, -0.07175229609489962, -3.337163092164592e-16),
                        (-0.522976181362027, -0.21682763164029545, -3.1635012099883495e-16),
                        (-0.400199570153494, -0.400199570153494, -2.420821195194389e-16),
                        (-0.21682763164029545, -0.522976181362027, -1.3115979263465982e-16),
                        (-0.07175229609489962, -0.5516852041218385, -4.340321482966622e-17),
                        (1.0133958092872432e-16, -0.5516852041218385, 6.80338716720624e-32),
                        (0.07175229609489962, -0.5516852041218385, 1.1538794351431818e-17),
                        (0.21682763164029545, -0.522976181362027, 3.4868981029201874e-17),
                        (0.400199570153494, -0.400199570153494, 6.435780861829779e-17),
                        (0.522976181362027, -0.21682763164029545, 8.410204183890502e-17),
                        (0.5516852041218385, -0.07175229609489962, 8.871886288722418e-17),
                        (0.5516852041218385, -1.3196426173711875e-16, 8.871886288722418e-17),
                        (0.5516852041218385, 0.07175229609489962, 1.5627858349717889e-16),
                        (0.522976181362027, 0.21682763164029545, 1.4814603729344044e-16),
                        (0.400199570153494, 0.400199570153494, 1.1336650225525883e-16),
                        (0.21682763164029545, 0.522976181362027, 6.142183057625621e-17),
                        (0.07175229609489962, 0.5516852041218385, 2.032562612128575e-17),
                        (2.0683515785493396e-33, 0.5516852041218385, -3.3779860318769525e-17),
                        (-4.393415884926965e-18, 0.5516852041218385, 0.07175229609489962),
                        (-1.3276424768010323e-17, 0.522976181362027, 0.21682763164029545),
                        (-2.4504346818480514e-17, 0.400199570153494, 0.400199570153494),
                        (-3.2021997727267725e-17, 0.21682763164029545, 0.522976181362027),
                        (-3.3779860318769525e-17, 0.07175229609489962, 0.5516852041218385),
                        (-3.3779860318769525e-17, 6.440454109957967e-17, 0.5516852041218385),
                        (-0.07175229609489962, -1.784765007689387e-17, 0.5516852041218385),
                        (-0.21682763164029545, 1.6123408078219716e-17, 0.522976181362027),
                        (-0.400199570153494, 6.435780861829779e-17, 0.400199570153494),
                        (-0.522976181362027, 1.0284761477885348e-16, 0.21682763164029545),
                        (-0.5516852041218385, 1.1810530730175777e-16, 0.07175229609489962),
                        (-0.5516852041218385, 1.2249872320599346e-16, -3.3779860318769525e-17)])
        elif ElType == "El_CircleArrow":
            obj = mc.curve(n=Elname, d=1, k=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
                     p=[(-0.56, -6.82e-18, 0.11), (-0.56, 6.82e-18, -0.11), (-0.47, 1.94e-17, -0.31),
                        (-0.31, 2.9e-17, -0.47), (-0.11, 3.43e-17, -0.56), (0.11, 3.43e-17, -0.56),
                        (0.31, 2.9e-17, -0.47), (0.47, 1.94e-17, -0.31), (0.56, 6.82e-18, -0.11),
                        (0.56, -6.82e-18, 0.11), (0.47, -1.94e-17, 0.31), (0.31, -2.908e-17, 0.47),
                        (0.11, -3.43e-17, 0.56), (0.14, 0.0, 0.71), (0.28, 0.0, 0.71), (0.0, 0.0, 0.9533219904815904),
                        (-0.28, 0.0, 0.71), (-0.14, 0.0, 0.71), (-0.11, -3.43e-17, 0.56),
                        (-0.31, -2.9e-17, 0.47), (-0.47, -1.94e-17, 0.31), (-0.56, -6.82e-18, 0.11)])
        elif ElType == "El_Pyramide":
            obj = mc.curve(n=Elname, d=1, k=[0, 1, 2, 3, 4],
                     p=[(0.006607413999999712, 0, 2.415377953300063), (0.006607413999999712, 0, 2.415377953300063),
                        (-0.28000884294086004, 0, 0), (0.2932236709408601, 0, 0),
                        (0.006607413999999712, 0, 2.415377953300063)])

        return obj

    @staticmethod
    def CreateCurve(name, positions, *args):
        Objcurve = mc.curve(n=name, p=positions, d=1)
        return Objcurve

    @staticmethod
    def CreateJoint(name, positions, *args):
        ObjJoint = mc.joint(n=name, p=positions, ch=False)
        return ObjJoint

    @staticmethod
    def CreateLoft(name1, name2, namet, *args):
        ObjLoft = mc.loft(name1, name2, n=namet, ch=True, rn=True, ar=True)
        return ObjLoft


### class Elements Rename ###
class RenameRig(object):
    @staticmethod
    def NewNameRig(selObj, namepart, newnamepart):
        node = selObj
        if ':' in selObj:
            node = namespace.getNodeName(selObj)
        Eclatement = node.split("_")
        Recup = []
        for eachObj2 in Eclatement:
            if eachObj2 == namepart:
                eachObj2 = eachObj2.replace(namepart, newnamepart)
            Recup.append(eachObj2)
        NewName = "_".join(Recup)
        return NewName

    @staticmethod
    def NewNameStringOnly(selObj, namepart, newnamepart, suppNumb):
        ListNumber = (('1', '2', '3', '4', '5', '6', '7', '8', '9', '0'))
        node = selObj
        if ':' in selObj:
            node = namespace.getNodeName(selObj)
        Eclatement = node.split("_")
        for stringElement in Eclatement[1]:
            if not stringElement in ListNumber:
                newName = Eclatement[1]
            else:
                numb = re.findall('\d+', Eclatement[1])[0]
                if suppNumb == 0:
                    newName = Eclatement[1].replace(numb, '')
                    Eclatement = node.split("_")
                    Recup = []
                    for eachObj2 in Eclatement:
                        if newName == namepart:
                            eachObj2 = eachObj2.replace(newName, newnamepart)
                        Recup.append(eachObj2)
                    NewName2 = "_".join(Recup)
                else:
                    newName = Eclatement[1].replace(numb, '')
                    Eclatement = node.split("_")
                    newNameFull = Eclatement[1]
                    Recup = []
                    for eachObj2 in Eclatement:
                        if newName == namepart:
                            eachObj2 = eachObj2.replace(newNameFull, newnamepart)
                        Recup.append(eachObj2)
                    NewName2 = "_".join(Recup)
                return NewName2


### class Elements Filter ###
class FilterE(object):
    DicFilterE = None

    @staticmethod
    def InspectE(NameGuide, Side, *args):
        # inspecter la scene
        FilterE.DicFilterE = []
        """
        Obj = inspection.InspectObj(tr=True)
        recupE = []
        for i, eachE in enumerate(Obj):
            if Side == "":
                les_mots = set(("%s" % naming.prefixName[0], NameGuide, "1"))
            else:
                les_mots = set(("%s" % naming.prefixName[0], NameGuide, "1", Side))
            if set(re.findall('|'.join(les_mots), eachE)) == les_mots:
                recupE.append(str(eachE))
        recupSuffix = []
        if recupE == []:
            pass
        else:
            for each in recupE:
                Eclatement = each.split("_")
                recupSuffix.append(int(Eclatement[-1]))
        if recupSuffix == []:
            FilterE.DicFilterE = []
        else:
            FilterE.DicFilterE = max(recupSuffix)
        """
        return FilterE.DicFilterE

'''

OLD

class FilterGuideE(object):
    inspection.InspectObj
    naming.sideName


    @staticmethod
    def InspectE(self, InitElem, nspceTPL, *args):
        # inspecter la scene
        recupOjFK = []
        recupOjIK = []
        recupLookAt = []
        recupPoleVector = []
        recupFootBank = []
        lNodes = []
        # filtrer par type de partie et recup listeFK et ListeIK  for the specifieed namespace
        tplNodes = inspection.InspectObj(nspceTPL+':*', r=False, tr=True)
        for node in tplNodes:
            if mc.objectType(node, i='transform') or mc.objectType(node, i='joint') :
                lNodes.append(node)
        for i, eachE in enumerate(lNodes):
            if self.side == "":
                les_mots = set((self.Prefix, self.name))
                les_mots2 = set(("cAdj", self.name))
                les_mots3 = set((self.Prefix, self.name, "lookAt"))
                les_mots4 = set((self.Prefix, self.name, "poleVector"))
                les_mots5 = set((self.Prefix, "bank"))
                #mot1_a_virer = set(('aimConstraint1'));
                #mot2_a_virer = set(('pointConstraint'));
                mot3_a_virer = set(('cAdjUV'));
                mot4_a_virer = set(('cs'));
                mot5_a_virer = set(('lookAt'));
                mot6_a_virer = set(('poleVector'));
                mot7_a_virer = set(('Rootbank'))
            else:
                les_mots = set((self.Prefix, self.name, self.side))
                les_mots2 = set(("cAdj", self.name, self.side))
                les_mots3 = set((self.Prefix, self.name, self.side, "lookAt"))
                les_mots4 = set((self.Prefix, self.name, self.side, "poleVector"))
                les_mots5 = set((self.Prefix, "bank", self.side))
                #mot1_a_virer = set(('aimConstraint1'));
                #mot2_a_virer = set(('pointConstraint'));
                mot3_a_virer = set(('cAdjUV'));
                mot4_a_virer = set(('cs'));
                mot5_a_virer = set(('lookAt'));
                mot6_a_virer = set(('poleVector'));
                mot7_a_virer = set(('Rootbank'))

            if set(re.findall('|'.join(les_mots), eachE)) == les_mots:
                if set(re.findall('|'.join(mot4_a_virer), eachE)) == mot4_a_virer or set(
                        re.findall('|'.join(mot5_a_virer), eachE)) == mot5_a_virer or set(
                        re.findall('|'.join(mot6_a_virer), eachE)) == mot6_a_virer:
                    pass
                else:
                    recupOjFK.append(str(eachE))

            if set(re.findall('|'.join(les_mots2), eachE)) == les_mots2:
                """set(re.findall('|'.join(mot1_a_virer), eachE)) == mot1_a_virer or set(
                        re.findall('|'.join(mot2_a_virer), eachE)) == mot2_a_virer or """
                if set(re.findall('|'.join(mot3_a_virer), eachE)) == mot3_a_virer:
                    pass
                else:
                    recupOjIK.append(str(eachE))

            if set(re.findall('|'.join(les_mots3), eachE)) == les_mots3:
                if set(re.findall('|'.join(mot4_a_virer), eachE)) == mot4_a_virer:
                    pass
                else:
                    recupLookAt.append(str(eachE))

            if set(re.findall('|'.join(les_mots4), eachE)) == les_mots4:
                if set(re.findall('|'.join(mot4_a_virer), eachE)) == mot4_a_virer:
                    pass
                else:
                    recupPoleVector.append(str(eachE))

            if set(re.findall('|'.join(les_mots5), eachE)) == les_mots5:
                if set(re.findall('|'.join(mot7_a_virer), eachE)) == mot7_a_virer:
                    pass
                else:
                    recupFootBank.append(str(eachE))

        # filtrer par incrementation
        self.DicFK = {};
        self.DicJt = {};
        self.DicLookAt = {};
        self.DicPoleVector = {};
        self.DicFootBank = {}
        lIncFK = [];
        lIncIK = [];
        lIncLookAt = [];
        lIncPoleVector = [];
        lIncFootBank = []
        if recupOjFK == [] and recupOjIK == []:
            pass
        else:
            if self.nspaceTPL+':'+self.name == self.nspaceTPL+':'+naming.wor:
                self.DicFK[1] = recupOjFK
            else:
                # FK
                for each in recupOjFK:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncFK.append(int(Eclatement[-1]))

                lIncFK.sort()
                lIncFK = (set(lIncFK))  # set incrementation
                for incFK in lIncFK:
                    self.DicFK[str(incFK)] = []
                for each in recupOjFK:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        self.DicFK[Eclatement[-1]].append(each)
                # IK
                for each in recupOjIK:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncIK.append(int(Eclatement[-1]))
                lIncIK.sort()
                lIncIK = (set(lIncIK))  # set incrementation
                for incIK in lIncIK:
                    self.DicJt[str(incIK)] = []
                for each in recupOjIK:
                    nspace = namespace.getNspaceFromObj(each)
                    Eclatement = nspace.split("_")
                    self.DicJt[Eclatement[-1]].append(each)
                # LookAt
                for each in recupLookAt:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncLookAt.append(int(Eclatement[-1]))
                lIncLookAt.sort();
                lIncLookAt = (set(lIncLookAt))  # set incrementation
                for incLookAt in lIncLookAt:
                    self.DicLookAt[str(incLookAt)] = []
                for each in recupLookAt:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        self.DicLookAt[Eclatement[-1]].append(each)
                    # PoleVector
                for each in recupPoleVector:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncPoleVector.append(int(Eclatement[-1]))
                lIncPoleVector.sort();
                lIncPoleVector = (set(lIncPoleVector))  # set incrementation
                for incPoleVector in lIncPoleVector:
                    self.DicPoleVector[str(incPoleVector)] = []
                for each in recupPoleVector:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                    self.DicPoleVector[Eclatement[-1]].append(each)
                    # FootBank
                for each in recupFootBank:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncFootBank.append(int(Eclatement[-1]))
                lIncFootBank.sort();
                lIncFootBank = (set(lIncFootBank))  # set incrementation
                for incFootBank in lIncFootBank:
                    self.DicFootBank[str(incFootBank)] = []
                for each in recupFootBank:
                    Eclatement = each.split("_")
                    self.DicFootBank[Eclatement[-1]].append(each)


        return self.DicFK, self.DicJt, self.DicLookAt, self.DicPoleVector, self.DicFootBank
'''


class FilterGuideE(object):
    inspection.InspectObj
    naming.sideName


    @staticmethod
    def InspectE(self, InitElem, nspceTPL, *args): # rename self --> rigObject
        # inspecter la scene
        recupOjFK = []
        recupOjIK = []
        recupLookAt = []
        recupPoleVector = []
        recupFootBank = []
        recupCns = [];
        recupHandMain = []
        lNodes = []
        # filtrer par type de partie et recup listeFK et ListeIK  for the specifieed namespace
        tplNodes = inspection.InspectObj(nspceTPL + ':*', r=False, tr=True)
        for node in tplNodes:
            if mc.objectType(node, i='transform') or mc.objectType(node, i='joint') :
                lNodes.append(node)
        for i, eachE in enumerate(lNodes):
            les_mots = [self.Prefix, self.name]
            les_mots2 = ["cTpl", self.name]
            les_mots3 = [self.Prefix, self.name, "lookAt"]
            les_mots4 = [self.Prefix, self.name, "poleVector"]
            les_mots5 = [self.Prefix, "bank"]
            les_mots6 = ["cns", self.name]
            les_mots7 = [self.Prefix, "main"]

            mot3_a_virer = ['cTplUV']
            mot4_a_virer = ['cs']
            mot5_a_virer = ['lookAt']
            mot6_a_virer = ['poleVector']
            mot7_a_virer = ['Rootbank']
            mot8_a_virer = ['Parent']

            if self.ui_side != "":
                les_mots = [self.Prefix, self.name, self.ui_side]
                les_mots2 = ["cTpl", self.name, self.ui_side]
                les_mots3 = [self.Prefix, self.name, self.ui_side, "lookAt"]
                les_mots4 = [self.Prefix, self.name, self.ui_side, "poleVector"]
                les_mots5 = [self.Prefix, "bank", self.ui_side]
                les_mots6 = ["cns", self.name]
                les_mots7 = [self.Prefix, "main", self.ui_side]

                mot3_a_virer = ['cTplUV'];
                mot4_a_virer = ['cs'];
                mot5_a_virer = ['lookAt'];
                mot6_a_virer = ['poleVector'];
                mot7_a_virer = ['Rootbank']
                mot8_a_virer = ['Parent']

            if set(re.findall('|'.join(les_mots), eachE)) == set(les_mots):
                if set(re.findall('|'.join(mot4_a_virer), eachE)) == set(mot4_a_virer) or \
                   set(re.findall('|'.join(mot5_a_virer), eachE)) == set(mot5_a_virer) or \
                   set(re.findall('|'.join(mot6_a_virer), eachE)) == set(mot6_a_virer):
                    pass
                else:
                    recupOjFK.append(str(eachE))

            if set(re.findall('|'.join(les_mots2), eachE)) == set(les_mots2):
                if set(re.findall('|'.join(mot3_a_virer), eachE)) == set(mot3_a_virer):
                    pass
                else:
                    recupOjIK.append(str(eachE))

            if set(re.findall('|'.join(les_mots3), eachE)) == set(les_mots3):
                if set(re.findall('|'.join(mot4_a_virer), eachE)) == set(mot4_a_virer):
                    pass
                else:
                    recupLookAt.append(str(eachE))

            if set(re.findall('|'.join(les_mots4), eachE)) == set(les_mots4):
                if set(re.findall('|'.join(mot4_a_virer), eachE)) == set(mot4_a_virer):
                    pass
                else:
                    recupPoleVector.append(str(eachE))

            if set(re.findall('|'.join(les_mots5), eachE)) == set(les_mots5):
                if set(re.findall('|'.join(mot7_a_virer), eachE)) == set(mot7_a_virer):
                    pass
                else:

                    recupFootBank.append(str(eachE))

            if set(re.findall('|'.join(les_mots6), eachE)) == set(les_mots6):
                if set(re.findall('|'.join(mot8_a_virer), eachE)) == set(mot8_a_virer):
                    pass
                else:
                    recupCns.append(str(eachE))

            if set(re.findall('|'.join(les_mots7), eachE)) == set(les_mots7):
                if set(re.findall('|'.join(mot7_a_virer), eachE)) == set(mot7_a_virer):
                    pass
                else:
                    recupHandMain.append(str(eachE))

                        # filtrer par incrementation
        self.DicFK = {};
        self.DicJt = {};
        self.DicLookAt = {};
        self.DicPoleVector = {};
        self.DicFootBank = {}
        self.DicCns = {};
        self.DicHandMain = {}

        lIncFK = [];
        lIncIK = [];
        lIncLookAt = [];
        lIncPoleVector = [];
        lIncFootBank = []
        lIncCns = [];
        lIncHandMain = []

        if recupOjFK == [] and recupOjIK == []:
            pass
        else:
            if self.nspaceTPL+':'+self.name == self.nspaceTPL+':'+naming.wor:
                self.DicFK[1] = recupOjFK
            else:
                # FK
                for each in recupOjFK:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncFK.append(int(Eclatement[-1]))

                lIncFK.sort()
                lIncFK = (set(lIncFK))  # set incrementation
                for incFK in lIncFK:
                    self.DicFK[str(incFK)] = []
                for each in recupOjFK:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        self.DicFK[Eclatement[-1]].append(each)
                # IK
                for each in recupOjIK:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncIK.append(int(Eclatement[-1]))
                lIncIK.sort()
                lIncIK = (set(lIncIK))  # set incrementation
                for incIK in lIncIK:
                    self.DicJt[str(incIK)] = []
                for each in recupOjIK:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                    self.DicJt[Eclatement[-1]].append(each)
                # LookAt
                for each in recupLookAt:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncLookAt.append(int(Eclatement[-1]))
                lIncLookAt.sort();
                lIncLookAt = (set(lIncLookAt))  # set incrementation
                for incLookAt in lIncLookAt:
                    self.DicLookAt[str(incLookAt)] = []
                for each in recupLookAt:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        self.DicLookAt[Eclatement[-1]].append(each)
                # PoleVector
                for each in recupPoleVector:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                        lIncPoleVector.append(int(Eclatement[-1]))
                lIncPoleVector.sort();
                lIncPoleVector = (set(lIncPoleVector))  # set incrementation
                for incPoleVector in lIncPoleVector:
                    self.DicPoleVector[str(incPoleVector)] = []
                for each in recupPoleVector:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                    self.DicPoleVector[Eclatement[-1]].append(each)


                # FootBank
                for each in recupFootBank:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                    lIncFootBank.append(int(Eclatement[-1]))
                lIncFootBank.sort();
                lIncFootBank = (set(lIncFootBank))  # set incrementation


                for incFootBank in lIncFootBank:
                    self.DicFootBank[str(incFootBank)] = []
                for each in recupFootBank:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_")
                    self.DicFootBank[Eclatement[-1]].append(each)

                # Cns
                for each in recupCns:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_");
                    lIncCns.append(int(Eclatement[-1]))
                lIncCns.sort();
                lIncCns = (set(lIncCns))  # set incrementation
                for incCns in lIncCns:
                    self.DicCns[str(incCns)] = []
                for each in recupCns:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_");
                    self.DicCns[Eclatement[-1]].append(each)

                # HandMain
                for each in recupHandMain:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_");
                    lIncHandMain.append(int(Eclatement[-1]))
                lIncHandMain.sort();
                lIncHandMain = (set(lIncHandMain))  # set incrementation
                for incHandMain in lIncHandMain:
                    self.DicHandMain[str(incHandMain)] = []
                for each in recupHandMain:
                    nspace = namespace.getNspaceFromObj(each)
                    if '_' in nspace:
                        Eclatement = nspace.split("_");
                    self.DicHandMain[Eclatement[-1]].append(each)

        return self.DicFK, self.DicJt, self.DicLookAt, self.DicPoleVector, self.DicFootBank, self.DicCns, self.DicHandMain

