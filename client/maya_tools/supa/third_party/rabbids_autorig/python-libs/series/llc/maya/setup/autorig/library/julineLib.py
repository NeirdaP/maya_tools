# coding: utf-8
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import custom, namespace
from itertools import takewhile
from uas.common import exception_utils
from series.llc.maya.setup.autorig.library import ctrlShapesLib

reload(custom)

### NAMING
def rename_prefix(objRef, prefix):
    ''' in setup_locator
    :param objRef: string
    :param prefix: string
    :return: string
    '''
    #name = objRef.replace(objRef.split('_')[0], prefix)
    ind = objRef.find('_')
    name = prefix + objRef[ind : len(objRef)]
    return name

def get_increment(strNum):
    r = strNum[-1::-1]
    d = [c.isdigit() for c in r]
    ## retourne le nombre de fin de la string
    num = ''.join((i[0] for i in takewhile(lambda (x, y): y, zip(r, d))))[-1::-1] or None
    if num:
        strCutNum = strNum.split(num)[0]
        if strCutNum.endswith('_'):
            strCutNum = strCutNum[:-1]
        return strCutNum, num
    else:
        print '##   no incrementation exist on ', strNum
        return strNum, None

def set_increment(name):
    strCutNum, num = get_increment(name)
    if num:
        lNamed = []
        lAllTrsf = mc.ls(sl=False, type='transform')
        ## checker ds tous les trsfm s'il n'existe pas d'autre obj incremente
        for transform in lAllTrsf:
            if strCutNum in transform:
                ## checker que les caracteres suivant le nom coupe soit bien un digit
                if transform[len(strCutNum)].isdigit():
                    lNamed.append(transform)
        lNum = []
        for named in lNamed:
            strCutNum2, num2 = get_increment(named)
            if num2:
                lNum.append(num2)
        numMax = max(lNum)
        newName = strCutNum + str(int(numMax) + 1)
    else:
        newName = name + '1'
    return newName

def rename_shp(obj, nameShp=None):
    if nameShp is None:
        nameShp = obj + 'Shape'
    shp = mc.listRelatives(obj, shapes=True)
    mc.rename(shp, nameShp)

def rename_dup_hi(lObj, prefix='', suffix=''):
    lDupReturn = []
    if len(lObj) > 1:
        for obj in lObj:
            if not '.' in obj:
                lDup = duplicate_rename(obj, prefix=prefix, suffix=suffix)
                lDupReturn += lDup
            else:
                lDup = []
                lDupReturn += lDup
    else:
        lDupReturn = duplicate_rename(lObj[0], prefix=prefix, suffix=suffix)
    return lDupReturn

def duplicate_rename(obj, prefix='', suffix=''):
    lDup = []
    objDup = mc.duplicate(obj, name=prefix + obj + suffix)
    lDup.append(objDup[0])
    ## rename shape
    lObjDupShp = mc.listRelatives(objDup[0], shapes=True, fullPath=True) or []
    for objDupShp in lObjDupShp:
        mc.rename(objDupShp, prefix + objDupShp.split('|')[-1] + suffix)
    lChild = mc.listRelatives(objDup[0], allDescendents=True, shapes=False, type='transform',
                              fullPath=True) or []
    lToRename = []
    for child in lChild:
        lToRename.append(child)
        mc.delete(child, constructionHistory=True)
    for child in lToRename:
        childRenamed = mc.rename(child, prefix + child.split('|')[-1] + suffix)
        lDup.append(childRenamed)
    return lDup

### CREATE NODE
def crt_root(target):
    '''
    :param target:
    :return: root :type: string
    '''
    if not "_" in target:
        print 'target :', target
        root = mc.createNode("transform", name="root_" + target)
    else :
        root =  mc.createNode("transform", name=rename_prefix(target, "root"))
    crt_parent_constraint(root, target, offset=False, delete=True)
    parentTarget = mc.listRelatives(target, parent=True)
    if parentTarget:
        mc.parent(root, parentTarget)
    mc.parent(target, root)
    return root

def crt_ctrl(name, form, bBox, color, prefix='c_'):
    '''
    :param name: 'name'
    :param form: 'empty' /
    'El_Locator' / 'El_Joint' / 'El_Group' / 'El_Group2' / 'El_Set' /
                 'El_Cluster' / 'El_Square' / 'El_Circle' = axeZ / 'El_Circle2' = axeY / 'El_Pin' /
                 'El_PinDb' / 'El_Cross' / 'El_ArrowCircle' / 'El_Cross2' / 'El_Fly' /
                 'El_Sphere' / 'El_CircleArrow'
    :param bBox: 'sizeShape' :type: string
    :param color: 'Green' / 'Green2' / 'Green3' / 'Orange' / 'RedMedium' /
                  'Red' / 'RedDark' / 'Yellow' / 'Caca' / 'Smab' / 'Blue' /
                  'BlueDark' / 'BlueMedium'
    :param prefix: :type: string , for no prefix enter : ''
    :return: ctrl :type: transform
    '''
    if not form:
        form = 'circle'
    #ctrl = Elements.ShapeType(form, prefix + name)
    ctrl = ctrlShapesLib.shp_form(form, colorType='RGB', color=color, name=prefix+name)
    #lCtrlShp = mc.listRelatives(ctrl, shapes=True)
    #for ctrlShp in lCtrlShp:
    #    custom.El_Color(ctrlShp, color)
    #    if color == 'Orange':
    #        set_color_rgb(ctrlShp, 'orange')
    dicBBox = get_b_box_size(mesh=bBox)
    mc.setAttr(ctrl + ".scale", dicBBox['sizeX']*0.6, dicBBox['sizeY']*0.6, dicBBox['sizeZ']*0.6)
    mc.makeIdentity(ctrl, apply=True)
    mc.delete(ctrl, constructionHistory=True)
    mc.setAttr(ctrl + '.rotateOrder', channelBox=True)
    rename_shp(ctrl)
    return ctrl

def crt_joint(nam):
    '''
    Create joint drawStyle : None
    :param nam:
    :return:
    '''
    sk = mc.createNode('joint', name=nam)
    mc.setAttr(sk + '.drawStyle', 2)
    return sk

        ##############
        ### CURVES ###
        ##############

def crt_rig(obj):
    ctrl = crt_ctrl(name=rename_prefix(obj, 'ctrl'), form='circle', bBox=obj, color="red")
    root = crt_root(ctrl)
    cndNode = crt_ubi_vis(lCtrl=ctrl)
    return root, ctrl, cndNode

def crt_transform_snap(target, nam):
    obj = mc.createNode('transform', name=nam)
    crt_parent_constraint(obj, target, False, True)
    return obj

def crt_hook(parent):
    nameParent = namespace.getNodeName(parent)
    hook = mc.createNode('transform', n=nameParent.replace(nameParent.split('_')[0], 'hook'))
    dMat = mc.createNode('decomposeMatrix', n=nameParent.replace(nameParent.split('_')[0], 'dM'))
    mMat = mc.createNode('multMatrix', n=nameParent.replace(nameParent.split('_')[0], 'mltM'))
    mc.connectAttr(parent + '.worldMatrix[0]', mMat + '.matrixIn[0]')
    mc.connectAttr(hook + '.parentInverseMatrix[0]', mMat + '.matrixIn[1]')
    mc.connectAttr(mMat + '.matrixSum', dMat + '.inputMatrix')
    lAttr = ['translate', 'rotate', 'scale', 'shear']
    for i, attr in enumerate(['outputTranslate', 'outputRotate', 'outputScale', 'outputShear']):
        mc.connectAttr(dMat + '.' + attr, hook + '.' + lAttr[i])
    return hook

def crt_hook_geo():
    ## creation hookGEO et connection
    if not mc.objExists('hook_GEO'):
        hookGeo = crt_transform_snap('GEO', 'hook_GEO')
        mc.parent(hookGeo, 'FLY')
        dm = mc.createNode('decomposeMatrix', name='dM_hookGEO')
        mc.connectAttr(hookGeo + '.worldMatrix', dm + '.inputMatrix')
        lConst = mc.listRelatives('GEO', type='constraint') or []
        for const in lConst:
            mc.delete(const)
        mc.connectAttr(dm + '.outputTranslate', 'GEO' + '.translate', force=True)
        mc.connectAttr(dm + '.outputRotate', 'GEO' + '.rotate', force=True)
        mc.connectAttr(dm + '.outputScale', 'GEO' + '.scale', force=True)
        mc.connectAttr(dm + '.outputShear', 'GEO' + '.shear', force=True)
    else:
        hookGeo = None
    return hookGeo

def crt_wwf_hierarchy():
    walk = crt_ctrl(name='WALK', form='circle', bBox='GEO', color='brown24', prefix='')
    fly = crt_ctrl(name='FLY', form='fly', bBox='GEO', color='brown24', prefix='')
    mc.parent(fly, walk)
    rootWalk = crt_root(walk)
    rootFly = crt_root(fly)
    mc.setAttr(fly + '.scale', 0.5, 0.5, 0.5)
    mc.makeIdentity(fly, apply=True)
    mc.delete(fly, constructionHistory=True)
    if mc.objExists('WORLD'):
        mc.parent(rootWalk, 'WORLD')
    else:
        print "##   WORLD don't exist"

def crt_parent_constraint(target, driver, offset=False, delete=False):
    ## check attr lock
    lBaseAttr = all_base_attr(v=False)
    for attr in lBaseAttr:
        if mc.getAttr(target + attr, lock=True):
            mc.setAttr(target + attr, lock=False)
    constraint = mc.parentConstraint(driver, target, maintainOffset=offset)
    if delete is True :
        mc.delete(constraint)
        return []
    return constraint

def crt_enum(obj, name, enum, hide=True, key=False):
    mc.addAttr(obj, attributeType='enum', shortName=name, hidden=hide, keyable=key, enumName=enum)

def crt_cnd_vis(obj):
    cndNode = mc.createNode('condition', name=rename_prefix(obj, 'cnd') + 'Vis')
    mc.setAttr(cndNode + '.secondTerm', 1)
    mc.setAttr(cndNode + '.operation', 0)
    mc.setAttr(cndNode + '.colorIfTrue', 1, 1, 1)
    mc.setAttr(cndNode + '.colorIfFalse', 0, 0, 0)
    return cndNode

def crt_ubi_vis(lCtrl, attr='ubi_vis', joint=False):
    '''     Si on veut creer un ubi_vis sur la selection pas besoin de setter lCtrl
    :param lCtrl: [ctrl]
    :param attr: 'nameAttr'
    :param joint: if True : trouver les obj a cacher via le skinCluster
    :return conditionNode
    '''
    if not lCtrl:
        lCtrl = mc.ls(sl=True)
    ## pour chaque ctrl dans ma liste : lister les attributs
    for ctrl in lCtrl:
        allAttr = mc.attributeInfo(ctrl, allAttributes=True)
        ## si l'attribut ubi_vis existe deja je ne fais rien
        if attr in allAttr:
            print 'attr ubi_vis already exist on', ctrl
        ## sinon le creer et le setter
        else:
            mc.addAttr(ctrl, longName=attr, attributeType='enum', enumName='Hidden:Visible:Primary Off:', keyable=True)
            mc.setAttr(ctrl + '.' + attr, 1)
            mc.setAttr(ctrl + '.visibility', channelBox=False, keyable=False, lock=True)

        ## trouver le(s) skinCluster(s) et le(s) obj qu'il(s) deforme(nt)
        if joint:
            sk = rename_prefix(ctrl, 'sk')
            lkin = mc.listConnections(sk + '.lockInfluenceWeights', destination=True, type='skinCluster')
            for skin in lkin:
                cndNode = mc.listConnections(ctrl + '.' + attr, destination=True, type='condition')
                mesh = mc.listConnections(skin + '.outputGeometry', destination=True, type='mesh')
                if mesh:
                    ## si aucun node de condition n'est connecte a ce ctrl le cree
                    if not cndNode:
                        cndNode = crt_cnd_vis(ctrl)
                        mc.connectAttr(ctrl + '.' + attr, cndNode + '.fisrtTerm')
                mc.connectAttr(cndNode + '.outColorR', mesh[0] + '.v', force=True)
                ### cacher root fils : a factoriser ###
                child = mc.listRelatives(sk, children=True)
                ## si le ctrl a des enfants : linker leur root au cnd node
                if child:
                    for root in child:
                        mc.connectAttr(cndNode[0] + '.outColorR', root + '.v', force=True)
        ## si joint = False : creer cnd s'il n'existe pas et le connecter au enfants du ctrl
        else:
            cndNode = mc.listConnections(ctrl + '.' + attr, destination=True, type='condition')
            if not cndNode:
                cndNode = crt_cnd_vis(ctrl)
            mc.connectAttr(ctrl + '.' + attr, cndNode + '.firstTerm')
            objChild, rootObj, objFather = get_hi_obj(ctrl)
            for obj in objChild:
                mc.connectAttr(cndNode + '.outColorR', obj + '.v')
    return cndNode

def crt_loc(nam):
    '''
    :param nam: :type: string
    :return: :type: string
    '''
    sel = mc.ls(sl=True)
    if mc.objExists(nam):
        nam = set_increment(nam)
    loc = mc.createNode('locator')
    tLoc = mc.listRelatives(loc, parent=True)
    locNamed = mc.rename(tLoc, nam)
    lLocShp = mc.listRelatives(locNamed, children=True, shapes=True)
    mc.rename(lLocShp[0], nam + 'Shape')
    mc.select(sel) ## on retablie la selection courante
    return locNamed

def crt_center_clst(lObj, delete):
    lDup = rename_dup_hi(lObj, suffix='DUP')
    lClst = mc.cluster(lDup)
    for c in lClst:
        if mc.nodeType(c) == 'transform':
            clst = c
            mc.delete(lDup)
            if delete:
                mc.delete(clst)
                return None
            else:
                return clst


## SET
def set_color(obj, typ, val):
    '''
    :param obj: 'transform' or 'shape'
    :param typ: 'Color'    /   'ColorRGB
    :param val:   int       /    float, float, float
    '''
    mc.setAttr(obj + ".overrideEnabled", True)
    if typ == 'ColorRGB':
        mc.setAttr(obj + ".overrideRGBColors", True)
    mc.setAttr(obj + ".override" + typ, val)

def set_color_rgb(obj, color):
    mc.setAttr(obj + '.overrideEnabled', True)
    mc.setAttr(obj + '.overrideRGBColors', True)
    ## RED
    if color == 'red':
        mc.setAttr(obj + '.overrideColorRGB', 1.0, 0.0, 0.0)
    if color == 'black':
        mc.setAttr(obj + '.overrideColorRGB', 0.0, 0.0, 0.0)
    if color == 'orange':
        mc.setAttr(obj + '.overrideColorRGB', 0.9, 0.2, 0.0)
    if color == 'purple':
        mc.setAttr(obj + '.overrideColorRGB', 0.15, 0.0, 1.0)
    if color == 'blue':
        mc.setAttr(obj + '.overrideColorRGB', 0.0, 0.0, 1.0)
    if color == 'greenApple':
        mc.setAttr(obj + '.overrideColorRGB', 0.5, 1.0, 0.0)
    if color == 'magenta':
        mc.setAttr(obj + '.overrideColorRGB', 0.839, 0.0, 0.262)

def set_average_piv(target, trs, rot):
    '''
    :param target: string
    :param trs: dict
    :param rot: dict
    '''
    mc.setAttr(target + '.translateX', trs[0])
    mc.setAttr(target + '.translateY', trs[1])
    mc.setAttr(target + '.translateZ', trs[2])
    mc.setAttr(target + '.rotateX', rot[0])
    mc.setAttr(target + '.rotateY', rot[1])
    mc.setAttr(target + '.rotateZ', rot[2])

def set_name_space(lObj, namSpace):
    ## add nameSpace on loc
    if not mc.namespace(exists=namSpace):
        mc.namespace(addNamespace=namSpace)
    for obj in lObj:
        if not namSpace + ':' in obj:
            mc.rename(obj, namSpace + ':' + obj)


### ATTRIBUTE
def all_base_attr(t=True, r=True, s=True, v=True):
    lBaseAttr = []
    if t:
        lBaseAttr.append('.tx')
        lBaseAttr.append('.ty')
        lBaseAttr.append('.tz')
    if r:
        lBaseAttr.append('.rx')
        lBaseAttr.append('.ry')
        lBaseAttr.append('.rz')
    if s:
        lBaseAttr.append('.sx')
        lBaseAttr.append('.sy')
        lBaseAttr.append('.sz')
    if v:
        lBaseAttr.append('.v')
    return lBaseAttr

def filter_attr(attrTarget='attrName', searchList=None, longName=False):
    if not searchList:
        searchList = mc.ls(sl=False, type='transform', long=longName)
    lAttrWanted = []
    for node in searchList:
        lAllAttr = mc.listAttr(node)
        if attrTarget in lAllAttr:
            lAttrWanted.append(node)
    return lAttrWanted

def filter_state(attrTarget, stateTarget, longName=False, searchList=None):
    lAttrWanted = filter_attr(attrTarget, longName=longName, searchList=searchList)
    lStateWanted = []
    for obj in lAttrWanted:
        state = mc.getAttr(obj + '.' + attrTarget)
        if state == stateTarget:
            lStateWanted.append(obj)
    return lStateWanted


### GET
def get_b_box_size(mesh):
    try:
        if mesh :
            bBoxSize = mc.getAttr(mesh + ".boundingBoxSize")
            lKeys = ['sizeX', 'sizeY', 'sizeZ']
            dicBboxSize = {}
            for i in range(3):
                dicBboxSize[lKeys[i]] = bBoxSize[0][i]
            return dicBboxSize
        else:
            dicBboxSize = { 'sizeX' : 1.0, 'sizeY' : 1.0, 'sizeZ' : 1.0 }
            return dicBboxSize
    except:
        print exception_utils.FormatException()

def get_hi_obj(obj, root=True):
    '''
    :param obj:
    :param root: if True : objFather sera le parent du root
    :return: :type: list, list, list
    '''
    objChild = mc.listRelatives(obj, children=True, shapes=False, type='transform')
    if root:
        rootObj = mc.listRelatives(obj, parent=True, type='transform')
        objFather = mc.listRelatives(rootObj, parent=True, type='transform')
    else:
        rootObj = []
        objFather = mc.listRelatives(obj, parent=True, type='transform')
    return objChild, rootObj, objFather

def get_anim_curve_info(loc, obj, attr):
    dicAnimCrvLoc = get_anim_loc(loc) ## dico contenant les attributs keye
    timeFrame = list()
    nbKeys = int()
    for key in dicAnimCrvLoc.keys():
        nbKeys = mc.keyframe(key, query=True, keyframeCount=True) #nbKeys
        timeFrame = mc.keyframe(key, index=(0,nbKeys), query=True) #timeFrameNb
    dicAnimCrvInfo = {}
    keyValue = []
    if timeFrame:
        ## tableau 2 : double
        ##   key    | TIME[i] | VALUE[i]
        ## value [i]|  frame  |  value
        for frame in timeFrame:
            value = mc.keyframe(obj, attribute=attr, time=(frame, frame), query=True, eval=True)
            keyValue.append(value[0])
            lKeys = []
    if len(set(keyValue)) > 1:
        for i in range(nbKeys):
            key = (attr + "time" + str(i))
            lKeys.append(key)
            dicAnimCrvInfo[key] = timeFrame[i]
            lKeys.append("value" + str(i))
            dicAnimCrvInfo["value" + str(i)] = keyValue[i]
    else:
        print "All keys have same value"

    return dicAnimCrvInfo, nbKeys

def get_anim_loc(locator):
    '''
    trouver les curves infos
    :return: list
    '''
    lAnimCrvTranslate = mc.listConnections(locator, exactType=True, type='animCurveTL') or []
    lAnimCrvRotate = mc.listConnections(locator, exactType=True, type='animCurveTA') or []
    lAnimCrvScale = mc.listConnections(locator, exactType=True, type='animCurveTU') or []
    lAttrAnim = lAnimCrvTranslate + lAnimCrvRotate + lAnimCrvScale
    return lAttrAnim

def dic_anim_loc(locator):
    lAnimCrvTranslate = mc.listConnections(locator, exactType=True, type='animCurveTL') or []
    lAnimCrvRotate = mc.listConnections(locator, exactType=True, type='animCurveTA') or []
    lAnimCrvScale = mc.listConnections(locator, exactType=True, type='animCurveTU') or []
    lAttrAnim = lAnimCrvTranslate + lAnimCrvRotate + lAnimCrvScale
    lKeys = ['animTX', 'animTY', 'animTZ', 'animRX', 'animRY', 'animRZ', 'animSX', 'animSY', 'animSZ']
    dicAnimCrvLoc = {}
    for i in range(len(lKeys)):
        dicAnimCrvLoc[lKeys[i]] = lAttrAnim[i]
    return dicAnimCrvLoc

def get_const_from_obj(obj):
    lAllConst = mc.listConnections(obj, type='constraint') or []
    if lAllConst:
        lConstraint = set(lAllConst)
    else:
        lConstraint = []
    return lConstraint

def get_average_rotation(lObj, axe):
    result = None
    for obj in lObj:
        rot = mc.xform(obj + '.r' + axe)
        if not result:
            result = math_add(0, rot)
        else:
            result = math_add(result, rot)
    average = result / len(lObj)
    return average

def get_average_rot_all(lObj):
    lResult = None
    for obj in lObj:
        if '.' in obj:
            if 'Shape.' in obj:
                obj = obj.split('Shape.')[0]
            else:
                obj = obj.split('.')[0]
        lRot = mc.xform(obj, query=True, rotation=True, worldSpace=True)
        if not lResult:
            resultX = math_add(0, lRot[0])
            resultY = math_add(0, lRot[1])
            resultZ = math_add(0, lRot[2])
            lResult = [resultX, resultY, resultZ]
        else:
            resultX = math_add(lResult[0], lRot[0])
            resultY = math_add(lResult[1], lRot[1])
            resultZ = math_add(lResult[2], lRot[2])
            lResult = [resultX, resultY, resultZ]
    lAverage = [lResult[0] / len(lObj), lResult[1] / len(lObj), lResult[2] / len(lObj)]
    return lAverage

def get_parent(obj):
    parentObj = mc.listRelatives(obj, parent=True)
    return parentObj


### CHECK
def check_type(lObj, typ):
    lTyp = []
    for obj in lObj:
        lObjShp = mc.listRelatives(obj, shapes=True) or []
        for objShp in lObjShp:
            if mc.nodeType(objShp) == typ:
                lTyp.append(obj)
    return lTyp

def l_child_type(obj, typ, path):
    lAllChild = mc.listRelatives(obj, children=True, type=typ, fullPath=path) or []
    lChildTyp = []
    for child in lAllChild:
        if mc.nodeType(child) == typ:
            lChildTyp.append(child)
    return lChildTyp


### MATHS
def math_add(val, valAdd):
    result = val + valAdd
    return result




## MAYA FONCTION
def list_relatives(objects, allDescendents=False, allParents=False, children=False, fullPath=False,
                   noIntermediate=False, parent=False, path=False, shapes=False, type=None):
    '''
    Lister utilisation ou je veux retourner une string et non une liste
    :return:
    '''
    return mc.listRelatives(objects , allDescendents=allDescendents, allParents=allParents, children=children,
                            fullPath=fullPath, noIntermediate=noIntermediate, parent=parent, path=path, shapes=shapes,
                            type=type) or []

def list_connections(args):
    '''
    Lister utilisation ou je veux retourner une string et non une liste
    :return:
    '''
    return mc.listConnections(args) or []

def replace_attr(lObj, attr, typ):
    '''
    :param lObj: list
    :param attr: string
    :param typ: string
    :return:
    '''
    for obj in lObj:
        del_existing(obj + '.' + attr)
        if typ == 'enum':
            print 'enum'
        if typ == 'float':
            print 'float'

## NAMING


def del_existing(obj):
    if mc.objExists(obj):
        mc.deleteAttr(obj)

        ###################
        ### CREATE NODE ###
        ###################

def match_cvs(shpRef=None, shpTarget=None):
    if not shpRef:
        sel = mc.ls(sl=True)
        shpRef = sel[0]
        shpTarget = sel[1]
    indicesRef = mc.getAttr(shpRef + ".controlPoints", multiIndices=True)
    for index in indicesRef:
        obj = shpRef + ".cv[" + str(index) + "]"
        position = mc.pointPosition(obj, world=True)
        objTarget = shpTarget + ".cv[" + str(index) + "]"
        mc.xform(objTarget, translation=position, worldSpace=True)

def snap_cvs(shapeRef, shapeTarget):
    '''
    :param shapeRef: string
    :param shapeTarget: string
    '''
    try:
        mc.delete(shapeRef, constructionHistory=True)
        lIndicesRef = mc.getAttr(shapeRef + ".controlPoints", multiIndices=True)
        print 'lIndicesRef', lIndicesRef
        for index in lIndicesRef:
            cv = shapeRef + ".cv[" + str(index) + "]"
            position = mc.pointPosition(cv, world=True)
            cvTarget = shapeTarget + ".cv[" + str(index) + "]"
            mc.xform(cvTarget, translation=position, worldSpace=True)
    except:
        print exception_utils.FormatException()

def parent_shapes(ref, tTarget, replace=True, delRef=False, inplace=True, instance=False):
    '''
    :param ref: transform ou shape de reference :type: string
    :param tTarget: transform target :type: string
    :param replace: :type: bool : if False == add shape
    :param delRef: :type: bool
    :param inplace: :type: bool : if False == center
    :return: :type: string
    '''
    if mc.nodeType(ref) == 'transform':
        tRef = ref
        lRefShp = mc.listRelatives(tRef, shapes=True) or []
    #elif mc.nodeType(ref) == 'nurbsCurve':
    else:
        lRefShp = ref
        tRef = mc.listRelatives(ref, parent=True)[0]

    if replace:
        lTargetShp = mc.listRelatives(tTarget, shapes=True) or []
        for tTargetShp in lTargetShp:
            mc.delete(tTargetShp)

    if instance:
        for i in range(len(lRefShp)):
            lNewShp = mc.parent(lRefShp[i], tTarget, shape=True, add=True)
            if inplace:
                snap_cvs(lRefShp[i], lNewShp[0])
    else:
        lTDup = rename_dup_hi([tRef], prefix='TMP')
        lShpDup = mc.listRelatives(lTDup[0], shapes=True) or []

        for i in range(len(lShpDup)):
            lNewShp = mc.parent(lShpDup[i], tTarget, shape=True, relative=True)
            if inplace:
                snap_cvs(lRefShp[i], lNewShp[0])
        mc.delete(lTDup)

        if delRef:
            mc.delete(tRef)
    ## RENAME SHAPES
    lTargetShp = mc.listRelatives(tTarget, shapes=True)
    if len(lTargetShp) > 1:
        for i in range(len(lTargetShp)):
            mc.rename(lTargetShp[i], tTarget + 'Shape' + str(i + 1))
    else:
        mc.rename(lTargetShp[0], tTarget + 'Shape')
    return tTarget

def shape_to_transforms(tShp, lTrsf, replace=True, delState=True, location=False, instance=False):
    try:
        if len(lTrsf) == 1:
            parent_shapes(tShp, lTrsf[0], replace=replace, delRef=delState, inplace=location, instance=instance)
        if len(lTrsf) > 1:
            for trsf in lTrsf:
                parent_shapes(tShp, trsf, replace=replace, delRef=False, inplace=location, instance=instance)
            if delState:
                mc.delete(tShp)
    except:
        print exception_utils.FormatException()