# coding: utf8

# Copyright (c) 2016-2021 Karlab
# This file is part of "Karlab IK FK Switch", a Python Maya tool and covered by the MIT License.


from __future__ import unicode_literals

"""
Script to switch and snap FK to IK and Ik to FK.

# USAGE :
---------

- Select the character's namespace in the UI
- Select a limb via the UI or by selecting any control on a limb in the viewport
- Hit the [ IK < > FK switch ]  button.

NB : the [ Make ALL Keyable ]  and [ NON-Keyable ] buttons are optional, and allow user to choose if the IK/FK blend control will be keyable or not


# RULES :
---------

User should NOT put any manual keyframe on the 'IKBlend' control
because it's key tangents are stepped and must stay that way to let the switch work.
If not, it will create an interpolation on the blend, between previous keyframe and current one,
thus generating strange and unwanted behavior...

>> workaround 1 :
make the attribute non-keyable so user can not make mistakes

>> workaround 2 :
remove any "hand made" keyframe or set inTangentType to "stepnext" and outTangentType to "step"


# UNSUPPORTED FEATURES :
------------------------

# for an FK > IK switch :

- Translates on FK ctrls are lost when switching to IK,
especially if they make the limb longer or 'un-centers' the elbow.
- Elbow (FK) rotation must stay within the natural 'arm plane' (only in rotate Z usually),
the other axes are ignored.
- Toes (FK) can swivel up and down (rotate Z usually), but sides and twist are ignored.
"""


import math
from functools import partial, wraps
from maya import cmds
from maya import OpenMaya as om


__version__ = "2.5"
__author__ = "Karlab"
__contact__ = "contact@karlab.fr"
__copyright__ = "Copyright 2016-2021, Karlab"


# TODO : use message attributes rather than defining all names >> https://vimeo.com/45110586
#
CTRL_SFX = "_ctrl"
IKFK_CTRL_SFX = "_IKBlend" + CTRL_SFX
IKBLEND_ATTR = "blend"
IK_FOOT_CTRL_SFX = "_IK" + CTRL_SFX
IK_WRIST_CTRL_SFX = "_wristIK" + CTRL_SFX
IK_FOOT_OFFSET_SFX = "_footOffset" + CTRL_SFX
IK_WRIST_OFFSET_SFX = "_wristIK_offset" + CTRL_SFX
IK_LOCAL_SFX = "_localIK" + CTRL_SFX
IK_ROLL_OFFSET_SFX = ["_rollHeel" + CTRL_SFX, "_rollToes" + CTRL_SFX, "_rollToesEnd" + CTRL_SFX]
IK_PV_SFX = "_poleVector" + CTRL_SFX
IK_SNAPPER_SFX = "_snapper"
IK_FOOT_POS = "_ankle_pos"
IK_WRIST_POS = "_wrist_pos"
IK_JNT_BASENAMES = ["_hip_jntIK", "_shoulder_jntIK", "_shoulder_jnt"]
# NOTE : on prend le shoulder unroll pour que l'epaule et le coude FK matchent l'IK (qd le elbowFK n'est pas lock en rotateX et Z)
# NOTE : on prend le _wristIK_offset_ctrl (et non _hand_jnt) pour eviter les soucis de scale*-1
IK_ARM_JNT_BASENAME = ["_shoulderUnroll_jnt", "_elbow_jnt", "_wristIK_offset_ctrl"]
# IK_ARM_JNT_BASENAME = ["_shoulder_jnt", "_elbow_jnt", "_hand_jnt"]
IK_SWIVEL_ATTR = ".toesSwivel"
IK_TWIST_ATTR = ".twist"
IK_ATTRS = [
    ".tip",
    ".roll",
    ".heelPivot",
    ".BallPivot",
    ".toesPivot",
    ".bank",
    IK_SWIVEL_ATTR,
    IK_TWIST_ATTR,
]
FK_TOES_ROTAXE = ".rotateZ"
WIN_NAME = "win_klab_ikFkSwitch"


###########################################
# - Generic procs
###########################################


def undoChunk(func):
    """
    Decorator to put all given code in one undo chunk.

    @param func : function that will be decorated
    """

    @wraps(func)
    def decorFunc(*args, **kwargs):
        cmds.undoInfo(openChunk=True)
        try:
            resFunc = func(*args, **kwargs)
        finally:
            cmds.undoInfo(closeChunk=True)
        return resFunc

    return decorFunc


def snapRotate(driver_list=None, driven_list=None):
    """
    Having 2 lists snap and key each driven element to matching driver element.

    - will use matchTransform cmd if possible, else use orient constraint
    """
    if len(driver_list) != len(driven_list):
        cmds.warning("#! driver & driven lists must have the same number of elements !")
        return

    constraints = []
    try:
        for index, driver in enumerate(driver_list):
            driven = driven_list[index]
            cmds.matchTransform(driven, driver, rot=True, pos=True, scl=False)
    except:
        cmds.warning("#! Couldn't use matchTransform methos >> using constraints instead !")
        for index, driver in enumerate(driver_list):
            driven = driven_list[index]

            # skip locked rotation axes
            toSkip = []
            if not cmds.getAttr((driven + ".rx"), settable=True):
                toSkip.append("x")
            if not cmds.getAttr((driven + ".ry"), settable=True):
                toSkip.append("y")
            if not cmds.getAttr((driven + ".rz"), settable=True):
                toSkip.append("z")

            nameConstraint = cmds.orientConstraint(driver, driven, weight=1.0, sk=toSkip)[0]
            constraints.append(nameConstraint)

    cmds.setKeyframe(driven_list)
    if constraints:
        cmds.delete(constraints, cn=True)


def angleBtwVec(vector1, vector2):
    """Get the angle in degrees between 2 vectors."""
    try:
        dot = vector1.normal() * vector2.normal()
    except:
        return None

    return math.acos(dot) * 180 / math.pi


def getNames(ns=None, limb_name=None, side=None):
    """Define all the needed names (Ik/fk controls, joints...)."""
    result = {
        "fkIkSwitch": "",
        "fkIkSwchPlug": "",
        "ikJnts": [],
        "fkJnts": [],
        "fkCtrls": [],
        "ikCtrl": "",
        "ikCtrlSwivel": "",
        "ikCtrlTwist": "",
        "ikLocalCtrl": "",
        "ikRollCtrls": [],
        "ikPvCtrl": "",
        "ikOffsetCtrl": "",
        "hipIkHandle": "",
        "ankPos": "",
        "ikSnapper": "",
        "ikLocalSnapper": "",
        "limbType": "",
    }

    # define names
    limbType = "leg"
    ikCtrl = ns + limb_name + side + IK_FOOT_CTRL_SFX
    ikWristCtrl = ns + limb_name + side + IK_WRIST_CTRL_SFX
    if cmds.objExists(ikWristCtrl):
        limbType = "arm"
        ikCtrl = ikWristCtrl
    result["limbType"] = limbType

    fkIkSwchNode = ns + limb_name + side + IKFK_CTRL_SFX
    fkIkSwchPlug = fkIkSwchNode + "." + IKBLEND_ATTR
    ikCtrlSwivel = ikCtrl + IK_SWIVEL_ATTR
    ikCtrlTwist = ikCtrl + IK_TWIST_ATTR
    ikLocalCtrl = ns + limb_name + side + IK_LOCAL_SFX
    ikPvCtrl = ns + limb_name + side + IK_PV_SFX
    ikSnapper = ikCtrl.replace(CTRL_SFX, IK_SNAPPER_SFX)
    ikLocalSnapper = ikLocalCtrl.replace(CTRL_SFX, IK_SNAPPER_SFX)

    ikRollCtrls = [ns + limb_name + side + sfx for sfx in IK_ROLL_OFFSET_SFX]

    ikFootOffsetCtrl = ns + limb_name + side + IK_FOOT_OFFSET_SFX
    ikWristOffsetCtrl = ns + limb_name + side + IK_WRIST_OFFSET_SFX

    ikAnklePos = ns + limb_name + side + IK_FOOT_POS
    ikWristPos = ns + limb_name + side + IK_WRIST_POS

    # assign ctrls
    if cmds.objExists(fkIkSwchNode):
        result["fkIkSwitch"] = fkIkSwchNode
    if cmds.objExists(fkIkSwchPlug):
        result["fkIkSwchPlug"] = fkIkSwchPlug
    if cmds.objExists(ikCtrl):
        result["ikCtrl"] = ikCtrl
    if cmds.objExists(ikCtrlSwivel):
        result["ikCtrlSwivel"] = ikCtrlSwivel
    if cmds.objExists(ikCtrlTwist):
        result["ikCtrlTwist"] = ikCtrlTwist
    if cmds.objExists(ikLocalCtrl):
        result["ikLocalCtrl"] = ikLocalCtrl
    if cmds.objExists(ikPvCtrl):
        result["ikPvCtrl"] = ikPvCtrl
    if cmds.objExists(ikSnapper):
        result["ikSnapper"] = ikSnapper
    if cmds.objExists(ikLocalSnapper):
        result["ikLocalSnapper"] = ikLocalSnapper

    for ikRollCtrl in ikRollCtrls:
        if cmds.objExists(ikRollCtrl):
            result["ikRollCtrls"].append(ikRollCtrl)

    if cmds.objExists(ikFootOffsetCtrl):
        result["ikOffsetCtrl"] = ikFootOffsetCtrl
    elif cmds.objExists(ikWristOffsetCtrl):
        result["ikOffsetCtrl"] = ikWristOffsetCtrl

    # IK joints
    # NOTE : take all IK joints while ignoring the jorig and the 'toes end' joint
    for baseName in IK_JNT_BASENAMES:
        firstIkJnt = ns + limb_name + side + baseName
        if cmds.objExists(firstIkJnt):
            ikJntsList = cmds.ls(firstIkJnt, dag=True, type="joint")
            result["ikJnts"] = [jnt for jnt in ikJntsList if "End_jntIK" not in jnt]

    # FK joints
    result["fkJnts"] = []

    # FK ctrls
    fkCtrls = []
    for ikJnt in result["ikJnts"]:
        ikJntNoSfx = "_".join(ikJnt.split("_")[:-1])
        fkCtrl = ikJntNoSfx + CTRL_SFX
        if cmds.objExists(fkCtrl):
            fkCtrls.append(fkCtrl)

    result["fkCtrls"] = fkCtrls

    # ankle/wrist pos (will give the ankle's neutral position)
    if cmds.objExists(ikAnklePos):
        result["ankPos"] = ikAnklePos
    elif cmds.objExists(ikWristPos):
        result["ankPos"] = ikWristPos

    # Main IK Handle (shoulder/hip)
    # should have the shoulder IK joint connected as 'startJoint'
    ikh = cmds.listConnections(result["ikJnts"][0], s=False, d=True, type="ikHandle")
    if len(ikh):
        result["hipIkHandle"] = ikh[0]

    # OVERRIDE for Arm case - take the shoulder unroll and hand joint
    # NOTE : do not assign this before as we would not find FK Ctrls and IK handle
    if limbType == "arm":
        result["ikJnts"] = []
        for baseName in IK_ARM_JNT_BASENAME:
            ikJnt = ns + limb_name + side + baseName
            if cmds.objExists(ikJnt):
                result["ikJnts"].append(ikJnt)

    return result


def getIkFkInfoFromLimb():
    """Get the IK Blend control and other info from any selected limb object."""
    ikFkSwchDict = {
        "switch": None,
        "blendVal": None,
        "namespace": None,
        "limb": None,
        "side": None,
    }

    try:
        obj = cmds.ls(sl=1)[0]
    except IndexError:
        cmds.inViewMessage(
            amg="Please Select <hl>ONE Limb controler</hl> on the character !",
            pos="midCenterTop",
            fade=True,
        )
        cmds.warning("Please Select ONE Limb controler on the character !")
        return ikFkSwchDict
    except:
        raise

    # get limb IK switch ctrl
    objnsSplit = obj.split(":")
    if len(objnsSplit) == 1:
        # no namespace
        objNameSplit = obj.split("_")
        ns = ""
    elif len(objnsSplit) > 1:
        # sel object's namespace
        objNameSplit = objnsSplit[-1].split("_")
        ns = objnsSplit[0] + ":"

    ikFkSwchDict["namespace"] = ns

    if len(objNameSplit) < 2:
        cmds.inViewMessage(
            amg="Please Select a <hl>LIMB controler</hl> on the character !",
            pos="midCenterTop",
            fade=True,
        )
        cmds.warning("Please Select a LIMB controler on the character !")
        return ikFkSwchDict

    limb_name = objNameSplit[0]  # ie. frontLeg
    side = "_" + objNameSplit[1]  # ie. _L

    ikFkSwchCtrl = "{}{}{}{}".format(ns, limb_name, side, IKFK_CTRL_SFX)

    # fill dict
    ikFkSwchDict["limb"] = limb_name
    ikFkSwchDict["side"] = side

    if not cmds.objExists(ikFkSwchCtrl):
        cmds.inViewMessage(
            amg="The <hl>'{}'</hl> IkFK switch controler does not exist !".format(ikFkSwchCtrl),
            pos="midCenterTop",
            fade=True,
        )
        cmds.warning("The '{}' IkFK switch controler does not exist !".format(ikFkSwchCtrl))
        return ikFkSwchDict

    ikFkSwchDict["switch"] = ikFkSwchCtrl

    # get the Ik Fk switch's blend value
    try:
        ikFkSwchDict["blendVal"] = cmds.getAttr(ikFkSwchCtrl + "." + IKBLEND_ATTR)
    except ValueError:
        cmds.inViewMessage(
            amg="Could not find the <hl>Ik Blend attribute</hl> on the IKFK switch control !",
            pos="midCenterTop",
            fade=True,
        )
        cmds.warning("Could not find the Ik Blend attribute on the IKFK switch control  !")
    except:
        raise
    finally:
        return ikFkSwchDict


def _getMMatrixAsList(matrix):
    """
    Return the specified matrix as a list.

    @param matrix: Matrix to return list for
    @type matrix: maya.OpenMaya.MMatrix
    """
    return [
        matrix(0, 0),
        matrix(0, 1),
        matrix(0, 2),
        matrix(0, 3),
        matrix(1, 0),
        matrix(1, 1),
        matrix(1, 2),
        matrix(1, 3),
        matrix(2, 0),
        matrix(2, 1),
        matrix(2, 2),
        matrix(2, 3),
        matrix(3, 0),
        matrix(3, 1),
        matrix(3, 2),
        matrix(3, 3),
    ]


def _makeIkFkBlendAttrKeyable(ik_switch_ctrl, is_keyable=True):
    """
    Make Blend attribute Keyable on given IK/FK switch ctrl.

    @param ik_switch_ctrl : the IK/FK switch ctrl name
    @param is_keyable     : True to make it keyable, False otherwise
    """
    if not ik_switch_ctrl or not cmds.objExists(ik_switch_ctrl):
        cmds.warning("#! Could not find the IK Switch control [" + ik_switch_ctrl + "] !")
        return

    fkIkSwitchPlug = ik_switch_ctrl + "." + IKBLEND_ATTR
    if not cmds.objExists(fkIkSwitchPlug):
        cmds.warning("#! Could not find the blend attribute on [" + ik_switch_ctrl + "] !")
        return

    if is_keyable:
        try:
            cmds.setAttr(fkIkSwitchPlug, keyable=is_keyable)
        except:
            raise
    else:
        try:
            cmds.setAttr(fkIkSwitchPlug, keyable=is_keyable, channelBox=True)
        except:
            raise

    return is_keyable


###########################################
# - Switcher
###########################################


@undoChunk
def switchIkToFk(ns=None, limb_name=None, side=None):
    """
    Switch from Ik > Fk and snap FK controls.

    @param ns : namespace if any
    @param limb_name : the first prefix (ie. 'leg', 'arm'...)
    @param side : the second prefix (ie. 'L', 'R')
    """
    namesInfos = getNames(ns, limb_name, side)

    # avoid cycle by creating a proxy with the same position that the 1st Ik jnt,
    # and use it to constrain Fk ctrl
    firstIkJntPxy = cmds.createNode("transform", n="firstIkJntPxy", p=namesInfos["ikJnts"][0])

    # NOTE : keep firstIkJntPxy in hierarchy near the FK ctrl to avoid scale*-1 issues
    fkPar = cmds.listRelatives(namesInfos["fkCtrls"][0], p=True, pa=True)[0]
    firstIkJntPxy = cmds.parent(firstIkJntPxy, fkPar)[0]
    namesInfos["ikJnts"][0] = firstIkJntPxy

    # orient FK ctrls like the IK joints
    try:
        snapRotate(namesInfos["ikJnts"], namesInfos["fkCtrls"])
    finally:
        cmds.delete(firstIkJntPxy)

    # key FK ctrls
    fkIkSwitch = namesInfos["fkIkSwitch"]
    fkIkSwitchPlug = namesInfos["fkIkSwchPlug"]
    attrName = fkIkSwitchPlug[len(fkIkSwitch) :]
    cmds.setAttr(fkIkSwitchPlug, 0)
    cmds.setKeyframe(
        fkIkSwitch, attribute=attrName, value=0, inTangentType="stepnext", outTangentType="step",
    )
    cmds.currentTime(cmds.currentTime(q=1))


# TODO : re-adapter les preferred angles de l'IK pour supporter des coudes "casses"
@undoChunk
def switchFkToIk(ns=None, limb_name=None, side=None, snap_pv=True):
    """
    Switch from Fk > Ik and snap IK controls.

    @param ns : namespace if any
    @param limb_name : the first prefix (ie. 'leg', 'arm'...)
    @param side : the second prefix (ie. 'L', 'R')
    @param snap_pv : snap pole vector if True, else use IK twist angle attribute
    """
    namesInfos = getNames(ns, limb_name, side)

    # - Define elems
    #
    limbType = namesInfos["limbType"]
    fkIkSwitch = namesInfos["fkIkSwitch"]
    fkIkSwitchPlug = namesInfos["fkIkSwchPlug"]

    ikCtrl = namesInfos["ikCtrl"]
    ikCtrlSwivel = namesInfos["ikCtrlSwivel"]
    ikCtrlTwist = namesInfos["ikCtrlTwist"]

    ikLocalCtrl = namesInfos["ikLocalCtrl"]
    ikRollCtrls = namesInfos["ikRollCtrls"]
    ikPvCtrl = namesInfos["ikPvCtrl"]
    ikOffsetCtrl = namesInfos["ikOffsetCtrl"]
    hipIkHandle = namesInfos["hipIkHandle"]

    ankPos = namesInfos["ankPos"]
    ikSnapper = namesInfos["ikSnapper"]
    ikLocalSnapper = namesInfos["ikLocalSnapper"]
    kneeIkJnt = namesInfos["ikJnts"][1]

    hipFkCtrl = namesInfos["fkCtrls"][0]
    kneeFkCtrl = namesInfos["fkCtrls"][1]
    ankFkCtrl = namesInfos["fkCtrls"][2]
    ank2FkCtrl = None
    toesFkCtrl = None

    if len(namesInfos["fkCtrls"]) == 4:
        # plantigrade leg
        toesFkCtrl = namesInfos["fkCtrls"][3]
    elif len(namesInfos["fkCtrls"]) == 5:
        # digitigrade leg
        ank2FkCtrl = namesInfos["fkCtrls"][3]
        toesFkCtrl = namesInfos["fkCtrls"][4]

    # - Get positions from fk
    #
    fkwRaw = cmds.xform(ankFkCtrl, ws=True, q=True, t=True)
    fkwPos = om.MVector(fkwRaw[0], fkwRaw[1], fkwRaw[2])

    fkeRaw = cmds.xform(kneeFkCtrl, ws=True, q=True, t=True)
    fkePos = om.MVector(fkeRaw[0], fkeRaw[1], fkeRaw[2])

    fksRaw = cmds.xform(hipFkCtrl, ws=True, q=True, t=True)
    fksPos = om.MVector(fksRaw[0], fksRaw[1], fksRaw[2])

    # - Reset IK ctrl/attrs
    #
    for ikAttr in IK_ATTRS:
        # TODO : TMP - to remove once leg_plant module is conformed with ".ballPivot"
        if "BallPivot" in ikAttr and not cmds.objExists(ikCtrl + ikAttr):
            ikAttr = ikAttr.lower()[0:2] + ikAttr[2:]

        if not cmds.objExists(ikCtrl + ikAttr):
            continue
        try:
            cmds.setAttr((ikCtrl + ikAttr), 0)
        except:
            cmds.warning("#! Could not reset the IK '" + ikAttr + "' attributes !")

    for ikRollCtrl in ikRollCtrls:
        try:
            cmds.setAttr((ikRollCtrl + ".rotateX"), 0)
        except:
            pass
        try:
            cmds.setAttr((ikRollCtrl + ".rotateY"), 0)
        except:
            pass
        try:
            cmds.setAttr((ikRollCtrl + ".rotateZ"), 0)
        except:
            pass

    try:
        cmds.setAttr(ikOffsetCtrl + ".rotate", 0, 0, 0)
    except:
        cmds.warning("#! Could not reset the IK offset ctrl !")

    try:
        cmds.setAttr(ikPvCtrl + ".translate", 0, 0, 0)
    except:
        pass

    # - Set position of IK wrist/ankle ctrl
    #
    if ankPos:
        ikCtrlPar = cmds.listRelatives(ikCtrl, pa=True, p=True)[0]
        ikCtrlOrig = cmds.listRelatives(ikCtrlPar, pa=True, p=True)[0]

        # get offset between IK and FK ctrl in neutral pose
        util = om.MScriptUtil()

        ikCtrlOrig_mtx = cmds.xform(ikCtrlOrig, q=True, ws=True, m=True)
        ankPos_invmtx = cmds.getAttr(ankPos + ".worldInverseMatrix[0]")
        ankFk_mtx = cmds.xform(ankFkCtrl, q=True, ws=True, m=True)

        ikCtrlOrig_mMtx = om.MMatrix()
        util.createMatrixFromList(ikCtrlOrig_mtx, ikCtrlOrig_mMtx)

        ankPos_invmMtx = om.MMatrix()
        util.createMatrixFromList(ankPos_invmtx, ankPos_invmMtx)

        ankFk_mMtx = om.MMatrix()
        util.createMatrixFromList(ankFk_mtx, ankFk_mMtx)

        ikFkCtrlOffset_mMtx = ikCtrlOrig_mMtx * ankPos_invmMtx * ankFk_mMtx

        # snap IK ctrl on FK ctrl with offsets
        mtxAsList = _getMMatrixAsList(ikFkCtrlOffset_mMtx)
        cmds.xform(ikCtrl, ws=True, m=mtxAsList)
    else:
        cmds.warning("#! Could not find the 'Ankle Pos' >> using ikSnapper !")
        cmds.matchTransform(ikCtrl, ikSnapper, pos=True, rot=True)

    # - Set position of IK local ctrl (for quadrupedes)
    #
    if ikLocalCtrl:
        cmds.matchTransform(ikLocalCtrl, ikLocalSnapper, rot=True)

    if limbType == "arm":
        pass
    elif not ikCtrlSwivel:
        cmds.warning("#! Could not find IK swivel to snap the toes !")
    else:
        toeSwivel = cmds.getAttr(toesFkCtrl + FK_TOES_ROTAXE)
        cmds.setAttr(ikCtrlSwivel, (toeSwivel * -1))

    # - Set elbow/knee via Twist or via PV
    #
    if not ikPvCtrl and not ikCtrlTwist:
        cmds.warning("#! Could not find IK twist or PoleVector to snap the elbow !")
    elif ikPvCtrl and snap_pv:
        # avg (midpoint) of shoulder and wrist
        midpoint = (fkwPos + fksPos) / 2

        # PV direction (vector from midPoint > elbow)
        pvDir = fkePos - midpoint

        # PV position (elbow pos + extend)
        pvPos = fkePos + pvDir

        # place PV
        cmds.move(pvPos.x, pvPos.y, pvPos.z, ikPvCtrl)
    elif ikCtrlTwist:
        # avg (midpoint) of shoulder and wrist
        midpoint = (fkwPos + fksPos) / 2

        # fk elbow (PV) direction
        fkeDir = fkePos - midpoint

        # ik elbow (base) direction
        ikeRaw = cmds.xform(kneeIkJnt, ws=True, q=True, t=True)
        ikePos = om.MVector(ikeRaw[0], ikeRaw[1], ikeRaw[2])
        ikeDir = ikePos - midpoint

        # twist angle
        angle = angleBtwVec(ikeDir, fkeDir)
        cmds.setAttr(ikCtrlTwist, angle * -1)
    else:
        cmds.matchTransform(ikPvCtrl, kneeFkCtrl, pos=True)

    # - Key IK ctrls
    #
    cmds.setKeyframe([ikCtrl, ikOffsetCtrl])

    if ikLocalCtrl:
        cmds.setKeyframe(ikLocalCtrl)
    if ikRollCtrls:
        cmds.setKeyframe(ikRollCtrls)

    if not ikPvCtrl:
        # cmds.setKeyframe([(hipIkHandle + '.pvx'), (hipIkHandle + '.pvy'), (hipIkHandle + '.pvz')])
        pass
    else:
        cmds.setKeyframe(ikPvCtrl)

    attrName = fkIkSwitchPlug[len(fkIkSwitch) :]
    cmds.setAttr(fkIkSwitchPlug, 1)
    cmds.setKeyframe(
        fkIkSwitch, attribute=attrName, value=1, inTangentType="stepnext", outTangentType="step",
    )
    cmds.currentTime(cmds.currentTime(q=1))


@undoChunk
def autoSwitch(snap_pv=True):
    """
    Switch automatically from Fk>Ik or Ik>Fk.

    - Select a control on a limb and launch the script.
    """
    # get the IK FK switch control
    ikFkSwchDict = getIkFkInfoFromLimb()
    ikFkSwchCtrl = ikFkSwchDict["switch"]
    if not ikFkSwchCtrl or not cmds.objExists(ikFkSwchCtrl):
        return

    ikFkSwchPlug = ikFkSwchCtrl + "." + IKBLEND_ATTR

    # get more infos
    ns = ikFkSwchDict["namespace"]
    side = ikFkSwchDict["side"]
    limbName = ikFkSwchDict["limb"]
    blendVal = ikFkSwchDict["blendVal"]

    prevTime = cmds.currentTime(q=True) - 1

    if not cmds.keyframe(ikFkSwchPlug, q=True, keyframeCount=True):
        cmds.setKeyframe(
            ikFkSwchCtrl,
            attribute=IKBLEND_ATTR,
            value=blendVal,
            inTangentType="stepnext",
            outTangentType="step",
            time=prevTime,
        )

    if blendVal == 0:
        # Fk > Ik
        switchFkToIk(ns, limbName, side, snap_pv)
    else:
        # Ik > Fk
        switchIkToFk(ns, limbName, side)

    cmds.select(ikFkSwchCtrl, r=True)


###########################################
# - UI procs
###########################################


def helpUICmd(*args):
    """Print a dialog with tool information and usage."""
    scriptAbout = " Author    :   " + __author__ + "\n"
    scriptAbout += " Version   :   " + __version__ + "\n"
    scriptAbout += " \n"
    scriptAbout += " \n"
    scriptAbout += " Script to switch and snap FK to IK and Ik to FK.\n"
    scriptAbout += " \n"
    scriptAbout += " \n"
    scriptAbout += " USAGE : \n"
    scriptAbout += " \n"
    scriptAbout += (
        "    - Select any control on a limb and hit the 'IK < > FK switch' button (red one). \n"
    )
    scriptAbout += " \n"
    scriptAbout += " \n"
    scriptAbout += " FEATURES : \n"
    scriptAbout += " \n"
    scriptAbout += "    - Switches automatically to Ik or Fk (auto-detected)  \n"
    scriptAbout += " \n"
    scriptAbout += (
        "    - Will also key all the needed controls, and key (step) the 'blend' attribute \n"
    )
    scriptAbout += " \n"
    scriptAbout += "    - The switch will happen on the same frame \n"
    scriptAbout += "      >> meaning that it doesn't need 2 frames to switch, \n"
    scriptAbout += "      >> thus making the animation/transition perfectly smooth \n"
    scriptAbout += " \n"
    scriptAbout += " \n"
    scriptAbout += " UNSUPPORTED FEATURES : \n"
    scriptAbout += " \n"
    scriptAbout += "    For an FK > IK switch  \n"
    scriptAbout += " \n"
    scriptAbout += "    - Translates on FK ctrls are lost when switching to IK,  \n"
    scriptAbout += "      especially if they make the limb longer or 'un-centers' the elbow.  \n"
    scriptAbout += " \n"
    scriptAbout += "    - Elbow/Knee (FK) rotation must stay within the natural 'arm plane'  \n"
    scriptAbout += "      (only in rotate Z usually), other axes are ignored.  \n"
    scriptAbout += " \n"
    scriptAbout += "    - Toes (FK) can swivel up and down (rotate Z usually),  \n"
    scriptAbout += "      but sides and twist are ignored.  \n"
    scriptAbout += " \n"
    scriptAbout += " \n"

    cmds.confirmDialog(
        title="CreateHairTubes", button="OK", defaultButton="OK", message=scriptAbout
    )


def refreshCharsOptUICmd(*args):
    """Fill the Namespace OptionMenu list."""
    charOptMen = WIN_NAME + "_charOptMen"
    charOptMenMenu = charOptMen + "|OptionMenu"

    # list all root namespaces
    allNs = cmds.namespaceInfo(lon=True)
    allNs.remove("shared")
    allNs.remove("UI")

    # add all ns to option menu
    cmds.menuItem(label=":", p=charOptMenMenu)
    for ns in allNs:
        cmds.menuItem(label=ns, p=charOptMenMenu)


def selIkFkSwitchUICmd(zone, side, *args):
    """Select the IKBlend ctrl."""
    # get ns from UI
    charOptMen = WIN_NAME + "_charOptMen"
    ns = cmds.optionMenuGrp(charOptMen, q=True, v=True)

    if not ns == ":":
        ns += ":"

    # define limb name (from UI)
    limbName = zone

    if zone == "arm":
        limbName = "arm"
        limbName2 = "legFront"
    elif zone == "leg":
        limbName = "leg"
        limbName2 = "legBack"

    # check IK FK switch control existance
    ikCtrl = ns + limbName + side + IKFK_CTRL_SFX
    ikCtrl2 = ns + limbName2 + side + IKFK_CTRL_SFX
    if cmds.objExists(ikCtrl):
        pass
    elif cmds.objExists(ikCtrl2):
        ikCtrl = ikCtrl2
    else:
        msg = "Could not find IK ctrl : "
        cmds.warning("#! [WARN] ", msg, ikCtrl)
        cmds.inViewMessage(amg="{}<hl>{}</hl>".format(msg, ikCtrl), pos="midCenterTop", fade=True)
        return

    # select the IK FK switch control
    cmds.select(ikCtrl, r=True)

    # check the IK FK switch control
    ikFkSwchDict = getIkFkInfoFromLimb()


@undoChunk
def makeAllIkFkBlendAttrsKeyable(is_keyable, *args):
    """Make Blend attribute Keyable on ALL IK/FK switch ctrls."""
    # get ns from UI
    charOptMen = WIN_NAME + "_charOptMen"
    ns = cmds.optionMenuGrp(charOptMen, q=True, v=True)

    if not ns == ":":
        ns += ":"

    # get all IK/FK switch ctrls
    allSwitchCtrls = cmds.ls(ns + "*" + IKFK_CTRL_SFX)

    for ctrl in allSwitchCtrls:
        _makeIkFkBlendAttrKeyable(ctrl, is_keyable=is_keyable)

    state = "Keyable"
    if not is_keyable:
        state = "NON-Keyable"
    msg = "Blend attributes are now <hl>" + state + "</hl> on <hl>ALL</hl> IK/FK switch ctrls"
    cmds.inViewMessage(amg="{}".format(msg), pos="midCenterTop", fade=True)

    return allSwitchCtrls


def autoSwitchUICmd(*args):
    """Command to launch the main script."""
    # get snap option from UI
    r_pvSnap = WIN_NAME + "r_pvSnap"

    sel = cmds.radioButtonGrp(r_pvSnap, q=True, sl=True)
    snapPv = True
    if sel == 2:
        snapPv = False

    # launch command with options
    autoSwitch(snap_pv=snapPv)


###########################################
# - User Interface
###########################################


def ikFkSwitchUi(*arg):
    """UI LAUNCH - Open user interface."""
    # -- Delete window if already running
    if cmds.window(WIN_NAME, ex=True):
        cmds.deleteUI(WIN_NAME, window=True)

    # -- Uses windowPref command to keep Window's position and to reset it's size
    if cmds.windowPref(WIN_NAME, ex=True):
        winTopEdge = cmds.windowPref(WIN_NAME, q=True, topEdge=True)
        winLeftEdge = cmds.windowPref(WIN_NAME, q=True, leftEdge=True)
        cmds.windowPref(WIN_NAME, remove=True)

        winUI = cmds.window(
            WIN_NAME,
            title=("klab Ik Fk Switch " + __version__),
            topEdge=winTopEdge,
            leftEdge=winLeftEdge,
            iconName="k.ikFkSwitch",
            width=150,
            height=150,
            sizeable=True,
        )
    else:
        winUI = cmds.window(
            WIN_NAME,
            title=("klab Ik Fk Switch " + __version__),
            iconName="k.ikFkSwitch",
            width=150,
            height=150,
            sizeable=True,
        )

    # ---------------------------------------------------
    # -- MAIN Form Layout to contain window's body --
    # --
    parentFrmLyt = cmds.formLayout((WIN_NAME + "_mainLyt"), numberOfDivisions=100)

    # Create a Column Layout to contain the menu
    parentCoLyt = cmds.columnLayout((WIN_NAME + "_menuLyt"), adjustableColumn=True)
    # Create a menu for the window
    menuBarLayout = cmds.menuBarLayout()
    cmds.setParent("..")
    cmds.setParent("..")

    # ---------------------------------------------------
    # -- Select Limb Layout --
    # --
    limbFramLyt = cmds.frameLayout(
        (WIN_NAME + "_limbFramLyt"),
        l="Select IK/FK Switch",
        cll=True,
        cl=False,
        bgc=[0.29, 0.31, 0.67],
    )
    cmds.columnLayout(adjustableColumn=True)

    # list of namespaces
    cmds.separator(height=5, style="none")
    charOptMen = cmds.optionMenuGrp(
        (WIN_NAME + "_charOptMen"),
        label=" Character Namespace",
        columnWidth2=(120, 100),
        cal=[1, "left"],
    )

    # select arm/front ctrls
    cmds.separator(height=5, style="none")
    cmds.rowLayout(
        numberOfColumns=2,
        columnWidth2=(50, 50),
        adjustableColumn=1,
        columnAttach=[(1, "both", 5), (2, "both", 5)],
    )
    b_selIkFkSwc_fr_R = cmds.button(
        (WIN_NAME + "b_selIkFkSwc_fr_R"),
        label="Right ARM",
        w=100,
        bgc=[0.54, 0.73, 0.89],
        ann="Select the Right Arm's IKFK switch control.",
        command=partial(selIkFkSwitchUICmd, "arm", "_R"),
    )
    b_selIkFkSwc_fr_L = cmds.button(
        (WIN_NAME + "b_selIkFkSwc_fr_L"),
        label="Left ARM",
        w=100,
        bgc=[0.54, 0.73, 0.89],
        ann="Select the Left Arm's IKFK switch control.",
        command=partial(selIkFkSwitchUICmd, "arm", "_L"),
    )
    cmds.setParent("..")

    # select legs/back ctrls
    cmds.separator(height=5, style="none")
    cmds.rowLayout(
        numberOfColumns=2,
        columnWidth2=(50, 50),
        adjustableColumn=1,
        columnAttach=[(1, "both", 5), (2, "both", 5)],
    )
    b_selIkFkSwc_bk_R = cmds.button(
        (WIN_NAME + "b_selIkFkSwc_bk_R"),
        label="Right LEG",
        w=100,
        bgc=[0.5, 0.5, 0.9],
        ann="Select the Right Leg's IKFK switch control.",
        command=partial(selIkFkSwitchUICmd, "leg", "_R"),
    )
    b_selIkFkSwc_bk_L = cmds.button(
        (WIN_NAME + "b_selIkFkSwc_bk_L"),
        label="Left LEG",
        w=100,
        bgc=[0.5, 0.5, 0.9],
        ann="Select the Left Leg's IKFK switch control.",
        command=partial(selIkFkSwitchUICmd, "leg", "_L"),
    )
    cmds.setParent("..")

    # make ik blend ctrls Keyable
    cmds.separator(height=7, style="none")
    cmds.columnLayout(adjustableColumn=True, columnAttach=("both", 5))

    b_makeKeybale = cmds.button(
        (WIN_NAME + "b_makeKeybale"),
        label="Make ALL Keyable",
        w=100,
        bgc=[0.95, 0.57, 0.71],
        ann="Make ALL the IK/FK switch ctrls Keyable",
        command=partial(makeAllIkFkBlendAttrsKeyable, True),
    )

    cmds.separator(height=5, style="none")

    b_makeNonKeybale = cmds.button(
        (WIN_NAME + "b_makeNonKeybale"),
        label="Make ALL NON-Keyable",
        w=100,
        bgc=[0.75, 0.37, 0.51],
        ann="Make ALL the IK/FK switch ctrls NON-Keyable",
        command=partial(makeAllIkFkBlendAttrsKeyable, False),
    )
    cmds.setParent("..")

    # separator
    separ1 = cmds.separator(height=5, style="none")

    cmds.setParent("..")
    cmds.setParent("..")

    # ---------------------------------------------------
    # -- IK Snap Options --
    # --
    ikOptFramLyt = cmds.frameLayout(
        (WIN_NAME + "_ikOptFramLyt"), l="IK Snap Options", cll=True, cl=True, bgc=[0.2, 0.5, 0.6],
    )
    cmds.columnLayout(adjustableColumn=True)

    # cmds.rowLayout(numberOfColumns=2, columnWidth2=(50, 50), adjustableColumn=1, columnAttach=[(1, "both", 5), (2, "both", 5)])
    # b_ikToFk = cmds.button((WIN_NAME + "b_ikToFk"), label="Ik > Fk", w=100, bgc=[0.95, 0.57, 0.71],
    #                         ann='Switch to FK ctrls, and snap them to the IK ctrls'
    #                         # command=ht_HairTubeDupli_CB
    #                         )
    # b_fkToIk = cmds.button((WIN_NAME + "b_fkToIk"), label="Fk > Ik", w=100, bgc=[0.2, 0.6, 0.7],
    #                         ann='Switch to IK ctrs, and snap them to the FK ctrls'
    #                         # command=ht_HairTubeDupli_CB
    #                         )
    # cmds.setParent('..')

    r_pvSnap = cmds.radioButtonGrp(
        (WIN_NAME + "r_pvSnap"),
        label="Snap    ",
        labelArray2=["PoleVector", "Twist"],
        numberOfRadioButtons=2,
        select=1,
        cw=[1, 40],
        ann="Snap IK pole vector OR use IK twist angle attribute",
    )
    separ2 = cmds.separator(height=5, style="none")

    cmds.setParent("..")
    cmds.setParent("..")

    # ---------------------------------------------------
    # -- IK FK Switch Button --
    # --
    b_switch = cmds.button(
        (WIN_NAME + "b_switch"),
        label="Ik <> Fk Switch",
        w=100,
        bgc=[0.95, 0.57, 0.71],
        ann="Switch automatically from Fk>Ik or Ik>Fk., and snap the ctrls",
        command=autoSwitchUICmd,
    )

    # ---------------------------------------------------
    # -- Edits the MAIN FORM layout --
    # --
    cmds.formLayout(
        parentFrmLyt,
        edit=True,
        attachForm=[
            (parentCoLyt, "top", 0),
            (parentCoLyt, "left", 0),
            (parentCoLyt, "right", 0),

            (limbFramLyt, "left", 5),
            (limbFramLyt, "right", 5),

            (ikOptFramLyt, "left", 5),
            (ikOptFramLyt, "right", 5),

            (b_switch, "left", 5),
            (b_switch, "right", 5),
            (b_switch, "bottom", 5),
        ],
        attachControl=[
            (limbFramLyt, "top", 0, parentCoLyt),
            (ikOptFramLyt, "top", 5, limbFramLyt),
            (b_switch, "top", 5, ikOptFramLyt),
        ]
        # attachNone=(ikOptFramLyt, "bottom"),
    )

    # -- Edits the window's menu
    cmds.setParent(menuBarLayout)
    cmds.menu(label="Help", helpMenu=True)
    cmds.menuItem("helpMit", label="About...", c=helpUICmd)
    cmds.setParent("..")

    # -- Update the character namespace optionMenu
    refreshCharsOptUICmd()

    # -- Launch the window
    cmds.showWindow(winUI)
