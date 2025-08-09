import maya.cmds as cmds
                    # // CREATE EYELIDS RIG //

out_jnt = []
skin_jnt = []
in_jnt = []
aim_jnt = []
aimName = '_aim_jnt'
skinName = '_skin_jnt'
jntGrp = '_jnt_grp'
locGrp = '_loc_grp'

#Marco Giordano
from maya import cmds , OpenMaya

def getUParam( pnt = [], crv = None):
    point = OpenMaya.MPoint(pnt[0],pnt[1],pnt[2])
    curveFn = OpenMaya.MFnNurbsCurve(getDagPath(crv))
    paramUtill=OpenMaya.MScriptUtil()
    paramPtr=paramUtill.asDoublePtr()
    isOnCurve = curveFn.isPointOnCurve(point)
    if isOnCurve == True:
        curveFn.getParamAtPoint(point , paramPtr,0.001,OpenMaya.MSpace.kObject )
    else :
        point = curveFn.closestPoint(point,paramPtr,0.001,OpenMaya.MSpace.kObject)
        curveFn.getParamAtPoint(point , paramPtr,0.001,OpenMaya.MSpace.kObject )
    param = paramUtill.getDouble(paramPtr)
    return param

def getDagPath( objectName):
    if isinstance(objectName, list)==True:
        oNodeList=[]
        for o in objectName:
            selectionList = OpenMaya.MSelectionList()
            selectionList.add(o)
            oNode = OpenMaya.MDagPath()
            selectionList.getDagPath(0, oNode)
            oNodeList.append(oNode)
        return oNodeList
    else:
        selectionList = OpenMaya.MSelectionList()
        selectionList.add(objectName)
        oNode = OpenMaya.MDagPath()
        selectionList.getDagPath(0, oNode)
        return oNode

# Set up the UI
def eyelidsRigUI(*arg):
    if cmds.window('eyelidsRigSteps', exists = True):
        cmds.deleteUI('eyelidsRigSteps')
    UIwindow = cmds.window('eyelidsRigSteps', title = 'Follow these steps to create the eyelids rig', mnb = False, mxb = False, sizeable = True, resizeToFitChildren=True)
    mainLayout = cmds.columnLayout()
    cmds.rowColumnLayout()

    cmds.text(label = "For each eye you need two locators: one at the center of the eye ( l_eye_center / r_eye_center ) and one above this first locator ( l_eye_upAim / r_eye_upAim )")
    cmds.separator(style='none', h=10)
    cmds.text(label = "Before anything define which side of the face you're working on : either write  l_  or   r_ ", fn='boldLabelFont')
    cmds.separator(style='none', h=5)
    faceside = cmds.textField(fi='l_')
    cmds.separator(style='none', h=20)

    cmds.text(label = "Step 1 : Auto-create the skin joints and their aiming target", fn='boldLabelFont')
    cmds.separator(style='none', h=10)
    cmds.text(label = "Select the upper lid's vertices, Set a proper name (example: for the upper lid: upLid ) then click on the button:", al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "(Repeat for the lower lid vertices then each eye corner individually)" ,al='left')
    cmds.separator(style='none', h=5)
    eyelid = cmds.textField(fi='lid')

    def createSkinJnts(*arg):
        side = cmds.textField(faceside, query=True, text=True)
        eye = side+'eye_center'
        aim = side+'eye_upAim'
        vtx = cmds.ls(sl=1, fl=1)
        vtx_number = len(vtx)
        part = cmds.textField(eyelid, query=True, text=True)
        joint_group = cmds.group(em=1, n=side+part+jntGrp)
        loc_group = cmds.group(em=1, n=side+part+locGrp)
        cmds.select(cl=1)
        for v in vtx:
            cmds.select(cl=1)
            jnt = cmds.joint(rad=0.1)
            out_jnt.append(jnt)
            pos = cmds.xform(v, q=1, ws=1, t=1)
            cmds.xform(jnt, ws=1, t=pos)
            eye_pos = cmds.xform(eye, q=1, ws=1, t=1)
            cmds.select(cl=1)
            eye_jnt = cmds.joint(rad=0.1)
            in_jnt.append(eye_jnt)
            cmds.xform(eye_jnt, ws=1, t=eye_pos)
            cmds.parent(jnt, eye_jnt)
            cmds.joint(eye_jnt, e=1, oj='xyz', secondaryAxisOrient='yup', ch=1, zso=1)
        for number in range(vtx_number):
            aimJnt = cmds.rename(in_jnt[number], side+part+str(number)+aimName)
            aim_jnt.append(aimJnt)
            cmds.parent(aimJnt,joint_group)
        for number in range(vtx_number):
            skinJnt = cmds.rename(out_jnt[number], side+part+str(number)+skinName)
            skin_jnt.append(skinJnt)
        cmds.select(cl=1)

        # Create locators to aim at
        for bone in skin_jnt:
            name = bone.replace('_jnt', '_loc')
            loc = cmds.spaceLocator(n=name)[0]
            cmds.setAttr(loc+'Shape.localScaleX', 0.1)
            cmds.setAttr(loc+'Shape.localScaleY', 0.1)
            cmds.setAttr(loc+'Shape.localScaleZ', 0.1)
            pos = cmds.xform(bone, q=1, ws=1, t=1)
            cmds.xform(loc, ws=1, t= pos)
            par = cmds.listRelatives(bone, p=1) [0]
            cmds.aimConstraint(loc, par, mo=1, weight=1, aimVector=(1,0,0), upVector=(0,1,0), worldUpType='object', worldUpObject=aim)
            cmds.parent(loc,loc_group)
        del skin_jnt[:]
        cmds.select(cl=1)


    cmds.button(label = "Create Skin Joints", command=createSkinJnts)
    cmds.separator(style='none', h=20)

    cmds.text(label = "Step 2 : Manually create the High Defintion and Low Definition curves", fn='boldLabelFont')
    cmds.separator(style='none', h=10)
    cmds.text(label = "HD curves:", al='left', fn='boldLabelFont')
    cmds.separator(style='none', h=5)
    cmds.text(label = "Create linear EP curves snapping each point to one of the locator (including eye corners)", al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "Create one for the upper lid and one for the lower lid and enter the corresponding name just as you did for step 1 (example: l_upLid_HD_crv )", al='left')
    cmds.separator(style='none', h=10)
    cmds.text(label = "LD curves:", al='left', fn='boldLabelFont')
    cmds.separator(style='none', h=5)
    cmds.text(label = "Create cubic CV curves that have 5 points : inside eye corner, intermediary, middle of the eyelid, intermediary, outside eye corner", al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "ALWAYS START WITH THE INSIDE EYE CORNER", al='center')
    cmds.separator(style='none', h=5)
    cmds.text(label = "Move the LD curve's control vertices so that the HD and LD curves match as much as possible", al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "Create one for the upper lid and one for the lower lid and enter the corresponding name just as you did for step 1 (example: l_upLid_LD_crv )", al='left')
    cmds.separator(style='none', h=20)

    cmds.text(label = "Step 3 : Auto-parent Locators to the HD curve", fn='boldLabelFont')
    cmds.separator(style='none', h=10)
    cmds.text(label = "Select all the upper lid locators + the two corners locators", al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "Enter the name of the HD curve (example: l_upLid_HD_crv ) then click on the button:", al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "(Repeat for the lower lid locators but this time don't select the eye corners)" ,al='left')
    cmds.separator(style='none', h=5)
    HDcurve = cmds.textField(fi='Enter the HD curve name here', fn='obliqueLabelFont')

    def parentLocToHD(*arg):
        part = cmds.textField(HDcurve, query=True, text=True)
        # Parent locators to HD curve points
        sel = cmds.ls(sl=1)
        crv = part
        for s in sel:
            pos = cmds.xform(s, q=1, ws=1, t=1)
            u = getUParam(pos, crv)
            name = s.replace('_loc', '_pci')
            pci = cmds.createNode('pointOnCurveInfo', n=name)
            cmds.connectAttr(crv+'.worldSpace', pci+'.inputCurve')
            cmds.setAttr(pci+'.parameter', u)
            cmds.connectAttr(pci+'.position', s+'.t')

    cmds.button(label = "Parent Locators to HD curve", command=parentLocToHD)
    cmds.separator(style='none', h=20)

    cmds.text(label = "Step 4 : Auto-wire HD curve to LD curve", fn='boldLabelFont')
    cmds.separator(style='none', h=10)
    cmds.text(label = "Select first the upper lid HD curve then the LD curve then click on the button", al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "(Repeat for the lower lid HD and LD curves)" ,al='left')
    cmds.separator(style='none', h=5)
    cmds.text(label = "IT WILL AUTOMATICALLY CREATE CONTROLERS FOR THE LD CURVE", al='center')
    cmds.text(label = "(Indicate which lid's curves you're working on to name the controlers (example: upLid ) then click on the button)" ,al='left')
    cmds.separator(style='none', h=5)
    lid = cmds.textField(fi='lid')
    cmds.separator(style='none', h=5)

    def wireCurves(*arg):
        # Wire HD curve to LD curve
        side = cmds.textField(faceside, query=True, text=True)
        part = cmds.textField(lid, query=True, text=True)
        wire_select = cmds.ls(sl=1)
        cmds.wire(wire_select[0], w=wire_select[1],gw=0, n=part+'_wire')
        if cmds.objExists('lids_crv_grp'):
            curve_group = 'lids_crv_grp'
        else:
            curve_group = cmds.group(em=1, n='lids_crv_grp')

        if cmds.objExists('LDskin_jnt_grp'):
            LDskin_group = 'LDskin_jnt_grp'
        else:
            LDskin_group = cmds.group(em=1, n='LDskin_jnt_grp')
        cmds.select(cl=1)
        cmds.parent(wire_select[0],wire_select[1],wire_select[1]+'BaseWire', curve_group)

        # Create bones and controls : place them then hide bones and set controls size
        controls_names = ['_cornerIn', '_interIn', '_mid', '_interOut', '_cornerOut']
        LDskin = []
        for x in range(5):
            cv_pos = cmds.xform(wire_select[1]+'.cv['+str(x)+']', q=1, ws=1, t=1)
            cmds.select(cl=1)
            jnt = cmds.joint(n=side+part+controls_names[x]+'_jnt')
            cmds.setAttr(jnt+'.visibility', 0)
            cmds.xform(jnt, ws=1, t=cv_pos)
            LDskin.append(jnt)
            cmds.select(cl=1)
            ctrl = cmds.circle(ch=0, nr=(0,0,1), n=side+part+controls_names[x]+'_anim')
            cmds.xform(ctrl, ws=1, t=cv_pos)
            cmds.select(ctrl[0]+'.cv[0:7]')
            cmds.xform(s=(float(0.2), float(0.2), float(0.2)))
            cmds.select(cl=1)
            null = cmds.group(em=1, w=0, n=side+part+controls_names[x]+'_null')
            pc = cmds.parentConstraint(ctrl, null, mo=0)
            sc = cmds.scaleConstraint(ctrl, null, mo=0)
            cmds.delete(pc, sc)
            cmds.parent(ctrl, null)
            cmds.select(cl=1)
            cmds.parentConstraint(ctrl, jnt)
        # Skin LD curve on joints and set constraints for secundary controls
        cmds.skinCluster(LDskin, wire_select[1], n=wire_select[1]+'_skinCluster')
        cmds.parent(LDskin, LDskin_group)

        cIn = side+part+'_cornerIn_anim'
        cOut = side+part+'_cornerOut_anim'
        mid = side+part+'_mid_anim'
        iIn = side+part+'_interIn_null'
        iOut = side+part+'_interOut_null'
        cmds.parentConstraint(mid, iIn, mo=1)
        cmds.parentConstraint(cIn, iIn, mo=1)
        cmds.parentConstraint(mid, iOut, mo=1)
        cmds.parentConstraint(cOut, iOut, mo=1)

    cmds.button(label = "Wire HD curve to LD curve", command=wireCurves)
    cmds.separator(style='none', h=20)

    cmds.text(label = "Step 5 : Manually change the controlers shapes (using their control vertices) to match your needs", fn='boldLabelFont')
    cmds.separator(style='none', h=10)
    cmds.text(label = "The script will place them facing the lid but you need to adapt their size and placement to your mesh for the animator's convenience", al='left')

    cmds.separator(style='none', h=50)
    cmds.text(label = "You are done. Thanks Marco Giordano for your tutorial on this matter", al='center')

    cmds.showWindow(UIwindow)
eyelidsRigUI()