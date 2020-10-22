# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming

def ExpressionStretch(name, Key, ctrCog, newNameArclen, curvLen, lsSk, valAttrAdjust, numbJts, shapeAttrib,
                      lsBufJts, recupDistanceDim, valDist, side, *args):
    # names ###
    nameExpSquashElem = naming.nameFormat(naming.prefixName["exp"], "SquashElem" + name, side, Key,
                                                order=[0, 1, 2, 3], option=None)
    nameExpStretchElem = naming.nameFormat(naming.prefixName["exp"], "StretchElem" + name, side, Key,
                                                 order=[0, 1, 2, 3], option=None)
    nameDecomptMat = naming.nameFormat(naming.prefixName["matrixDecompCog"], name, side, Key,
                                             order=[0, 1, 2, 3], option=None)
    nameMultDivScale = naming.nameFormat(naming.prefixName["mltDiv"],
                                               name + str(1) + naming.prefixName["scaleGlobal"], side, Key,
                                               order=[0, 1, 2, 3], option=None)
    nameMultDivStretch = naming.nameFormat(naming.prefixName["mltDiv"],
                                                 name + str(1) + naming.prefixName["stretch"], side, Key,
                                                 order=[0, 1, 2, 3], option=None)
    nameMultDivPower = naming.nameFormat(naming.prefixName["mltDiv"],
                                               name + str(1) + naming.prefixName["power"], side, Key,
                                               order=[0, 1, 2, 3], option=None)
    nameMultDivInver = naming.nameFormat(naming.prefixName["mltDiv"],
                                               name + str(1) + naming.prefixName["invers"], side, Key,
                                               order=[0, 1, 2, 3], option=None)
    # create ###
    decompMatrixCog = mc.createNode("decomposeMatrix", n=nameDecomptMat)
    mc.connectAttr((ctrCog + ".worldMatrix[0]"), (decompMatrixCog + ".inputMatrix"))

    multiDivGlobalScale = mc.createNode("multiplyDivide", n=nameMultDivScale)
    mc.connectAttr((newNameArclen + ".arcLength"), (multiDivGlobalScale + ".input1X"))
    mc.connectAttr((decompMatrixCog + ".outputScaleY"), (multiDivGlobalScale + ".input2X"))
    mc.setAttr(multiDivGlobalScale + ".operation", 2)

    multiDiv = mc.createNode("multiplyDivide", n=nameMultDivStretch)
    mc.connectAttr((multiDivGlobalScale + ".outputX"), (multiDiv + ".input1X"))
    mc.setAttr(multiDiv + ".operation", 2)
    mc.setAttr(multiDiv + ".input2X", float(curvLen))

    multiDivStretchPow = mc.createNode("multiplyDivide", n=nameMultDivPower)
    mc.setAttr(multiDivStretchPow + ".operation", 3)
    mc.setAttr(multiDivStretchPow + ".input2X", 0.5)
    mc.connectAttr(multiDiv + ".outputX", (multiDivStretchPow + ".input1X"))

    multiDivStretchInvers = mc.createNode("multiplyDivide", n=nameMultDivInver)
    mc.setAttr(multiDivStretchInvers + ".operation", 2)
    mc.setAttr(multiDivStretchInvers + ".input1X", 1)
    mc.connectAttr(multiDivStretchPow + ".outputX", (multiDivStretchInvers + ".input2X"))

    valSquash = ""
    for k, each7 in enumerate(lsSk[:-1]):
        valStretchInvers = mc.getAttr("%s.outputX" % (multiDivStretchInvers))
        expressionSliddeScaleX = "$val = float(-(%s" % (k) + "*(float(%s)" % (valAttrAdjust) + "/float(%s))));\n" % (
        numbJts)
        expressionSliddeScaleX2 = "%s" % (expressionSliddeScaleX) + "%s.scaleX" % (
        each7) + "=" + "(" + shapeAttrib + ".squash" + "*(%s.outputX-%s" % (
        multiDivStretchInvers, valStretchInvers) + ")" + "/(1+abs($val+float(%s)))" % (
        shapeAttrib + ".slide") + ")" + "*(%s.outputX" % (multiDivStretchInvers) + ")+(1*%s)" % (
        decompMatrixCog + ".outputScaleX") + ";"
        expressionSliddeScaleY2 = "%s.scaleY" % (each7) + "=" + "(" + shapeAttrib + ".squash" + "*(%s.outputX-%s" % (
        multiDivStretchInvers, valStretchInvers) + ")" + "/(1+abs($val+float(%s)))" % (
        shapeAttrib + ".slide") + ")" + "*(%s.outputX" % (multiDivStretchInvers) + ")+(1*%s)" % (
        decompMatrixCog + ".outputScaleY") + ";"
        expressionSliddeScaleZ2 = "%s.scaleZ" % (each7) + "=" + "(" + shapeAttrib + ".squash" + "*(%s.outputX-%s" % (
        multiDivStretchInvers, valStretchInvers) + ")" + "/(1+abs($val+float(%s)))" % (
        shapeAttrib + ".slide") + ")" + "*(%s.outputX" % (multiDivStretchInvers) + ")+(1*%s)" % (
        decompMatrixCog + ".outputScaleZ") + ";\n\n"
        valSquash += "%s\n%s\n%s" % (expressionSliddeScaleX2, expressionSliddeScaleY2, expressionSliddeScaleZ2)
    mc.expression(s="%s" % (valSquash), n=nameExpSquashElem)

    valStretch = ""
    for k, each6 in enumerate(lsBufJts[1:]):
        valTrans = mc.getAttr(each6 + ".translateY")
        expressionEnvTransY = "((((%s.distance" % (recupDistanceDim[k]) + "/%s)" % (
        decompMatrixCog + ".outputScaleY") + "-(%s))" % (str(valDist[k])) + "*$valAttr)" + "+(%s)" % (
        valTrans) + ")*%s" % (decompMatrixCog + ".outputScaleY") + ";"
        expressionEnvScaleConditionY = ("%s.ty = %s" % (each6, expressionEnvTransY))
        valStretch += ("%s\n" % (expressionEnvScaleConditionY))
    mc.expression(s="$valAttr = " + shapeAttrib + ".stretch" + "/%s;\n%s" % (valAttrAdjust, valStretch),
                  n=nameExpStretchElem)


## Twist
def ExpressionTwist(lsBufJts, valNumbRoot, valNumbEnd, downIK, topIK, name, side, Key, *args):
    # names ###
    nameExpTwistElem = '{}_{}{}_{}'.format(naming.prefixName["exp"], "TwistElem" + name, side, Key)
    # expressions ###   
    mc.connectAttr((downIK + ".rotateY"), (lsBufJts[0] + ".rotateAxisY"))
    val = ""
    for each in lsBufJts[1:]:
        val += each + ".rotateAxisY" + "=(" + downIK + ".rotateY" + "-(float(%s" % (
        (downIK + ".rotateY")) + "*%s)))" % (valNumbRoot) + "+(float(%s" % ((topIK + ".rotateY")) + "/%s" % (
        valNumbEnd) + "))" + ";\n"
    mc.expression(s="%s" % (val), n=nameExpTwistElem)



"""
systeme slide sur arm et leg
# option SplineSyst ####################################################################################################################################
            optionSplineSyst = "on"
            if optionSplineSyst == "on":
                ############################ create System Spine Arm #####################################
                # add attribut
                mc.addAttr(shapeAttrib,ln="attr_%s"%(recupName),nn="Attr_%s"%(recupName), at="enum", en=".:"); mc.setAttr(shapeAttrib +".attr_%s"%(recupName), e=True, cb=True)
                mc.addAttr(shapeAttrib,ln="slidde_%s"%(recupName),nn="Slidde_%s"%(recupName), at="double", min=0, max=10, dv=0); mc.setAttr(shapeAttrib +".slidde_%s"%(recupName), e=True, k=True)
                #mc.addAttr(shapeAttrib,ln="stretchFull",nn="StretchFull", at="double", min=0, max=10, dv=0); mc.setAttr(shapeAttrib +".stretchFull", e=True, k=True)
                mc.addAttr(shapeAttrib,ln="retract_%s"%(recupName),nn="Retract_%s"%(recupName), at="double", min=0, max=10, dv=0); mc.setAttr(shapeAttrib +".retract_%s"%(recupName), e=True, k=True)
                nameSlidde = "slidde_%s"%(recupName)
                # adjust List ###
                lsFkControl[-1] = NameLastJt
                # create SplineSyst ###
                createSplineSystem = SplineSystemArmLeg.createSplineSyst(self,lsFkControl,numbFk=len(lsFkControl),numbFactorSk=6,name=recupName,side=self.side,sizeSk=0.2,inc=KeyPart[0],axis='Z',offset= 0.2,partTop=self.partTop,nameC_Ik=nameIk,shapeToC=shapeAttrib,
                setName=self.setNameType,setAttrib=self.setAttributName,retractSlidde=nameSlidde,size=0.5,subdLoft=1,smoothLoft=2,axisVal=[0,0,0.2])
                # tamponCns Foot/Hand ###
                ''' names '''
                nameTampCns = Nomenclature.nameFormat(self,Nomenclature.prefixName["cons"],recupName+"End",self.side,KeyPart[0],order=[0,1,2,3],option=None)
                lstTampCns.append(nameTampCns)
                # create ###
                matchElem = createSplineSystem["transf"][-1]
                createTampCns = CustomShapeJoint.objCreate(self, partial(mc.spaceLocator, **{'n':nameTampCns}), Match={"Pos":matchElem,"Rot":matchElem}, fatherEl=matchElem, childEl=None,typeFunction={"spaceLocator":{"visibility":0}})
                lsRootAimUpV.append(createSplineSystem["rootAimUpV"][0])
                # expression Part ###
                self.valAttrAdjust +=0.1
                valStretchFull = "*(1-(%s/%s))"%(shapeAttrib+".retract_%s"%(recupName),self.valAttrAdjust)
            else:
                nameTampCns = "no_cns"
                lstTampCns.append(nameTampCns)
                valStretchFull = "*1"

"""


def getInvRotOrder(node):
    invrOder = 0
    rOrder = mc.getAttr(node+'.rotateOrder')
    if rOrder == 0:
        invrOder = 5
    elif rOrder == 5:
        invrOder = 0

    elif rOrder == 1:
        invrOder = 3
    elif rOrder == 3:
        invrOder = 1

    elif rOrder == 2:
        invrOder = 4
    elif rOrder == 4:
        invrOder = 2
    return invrOder