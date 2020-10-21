__author__ = 'Remy Dereux'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"

from series.llc.maya.setup.rig_S3 import ReM_core
import dag, shading, attributes, sets, controls
import sys, os
import maya.cmds as mc

directory = '//ubisoft.org/MTRStudio/World/LLC_Production_Data002/LLC_PRODUCTION_BASE/LLCProductionScriptsS2/MayaScripts2014/common'
if directory not in sys.path:
    sys.path.append(directory)

from series.llc.maya.setup.rig_S3.rigFacial.core import control
from series.llc.maya.setup.rig_S3.rigFacial.foundations import nameLib
from series.llc.maya.setup.rig_S3.rigFacial.core import dynChain
from series.llc.maya.setup.rig_S3.rigFacial.tools import proxyTool


def showHideGeoShapes():
    geo_shapes = mc.ls('*GEOShape*', r=True) + mc.ls('*geoShape*', r=True) or []
    if geo_shapes:
        if not mc.getAttr(geo_shapes[0] + '.visibility'):
            mc.showHidden(geo_shapes)
        else:
            mc.hide(geo_shapes)


@ReM_core.undoable
def removeCtrlSetFromTrash():
    trash = mc.ls('*TRASH*', r=True, typ='objectSet') or []
    for t in trash:
        members = mc.sets(t, q=True)
        for m in members:
            if 'ctrl' in m:
                mc.sets(m, rm=t)


def uvToStp(*nodes):
    # init
    nodes = ReM_core.convertToList(nodes)
    if nodes:
        for node in nodes:
            print '-----------------------------------------------------------'
            print node
            # init
            ref = mc.referenceQuery(node, referenceNode=True)
            scene = mc.referenceQuery(node, f=True, wcn=True)
            print scene
            asset = ref[:-2]
            # save geo attributes
            geo = asset + ':geo'
            geo_attributes = mc.listAttr(geo, ud=True) or []
            print geo, geo_attributes
            removeList = ['nodeType', 'nodesId', 'nodes', 'bindPoseAttrs', 'bindPoseValues', 'mirrorSide', 'mirrorType', 'upAxis', 'frontAxis', 'rightAxis']
            geo_values = []
            for attr in geo_attributes:
                if attr in removeList:
                    mc.deleteAttr(geo, at=attr)
                else:
                    if mc.attributeQuery(attr, node=geo, ex=True):
                        geo_values.append(mc.getAttr(geo + '.' + attr))
            geo_attributes = mc.listAttr(geo, ud=True) or []
            # save shaders
            ref_nodes = mc.referenceQuery(node, nodes=True)
            ref_meshes = mc.listRelatives(mc.ls(ref_nodes, typ='mesh'), parent=True)
            shaders = shading.getShaders(ref_meshes)
            # new file
            new_file = scene.replace('175_uv', '230_setup').replace('UV', 'STP')
            print 'new_file:', new_file
            # replace or reload ref
            if os.path.isfile(new_file):
                mc.file(new_file, loadReference=ref, type='mayaBinary', options='v=0')
            else:
                mc.warning('file STP_EXP not found for ' + asset)
                continue
            # set shaders
            for mesh, shader in zip(ref_meshes, shaders):
                if mc.objExists(shader):
                    shading.setShader(shader, mesh, debug=False)
                else:
                    mc.warning('shaders are not the same for ' + mesh + ' between uv and stp')
                    continue
            # set attributes
            rigAdd = asset + ':c_rigAdd'
            if mc.objExists(rigAdd):
                rigAdd_attributes = mc.listAttr(rigAdd, ud=True) or []
                for i, attr in enumerate(geo_attributes):
                    if not attr in removeList:
                        if attr in rigAdd_attributes:
                            mc.setAttr(rigAdd + '.' + attr, geo_values[i])
            # set visibility
            # geo_visibility = mc.listConnections(geo + '.visibility', d=False, s=True, t='multiplyDivide') or []
            # if geo_visibility:
            #     mult = geo_visibility[0]
            #     anim = mc.listConnections(geo + '.vis_GEO', d=True, s=False, t='animCurveUU')[0]
            #     ch = mc.listConnections(mult + '.input1X', d=False, s=True, t='choice')[0]
            #     cnd = mc.listConnections(anim + '.output', d=True, s=False, t='condition')[0]
            #     if not mc.isConnected(anim + '.output', mult + '.input2X'):
            #         mc.connectAttr(anim + '.output', mult + '.input2X', f=True)
            #     mc.connectAttr(mult + '.outputX', cnd + '.colorIfTrueR', f=True)
            #     mc.connectAttr(cnd + '.outColorR', geo + '.visibility', f=True)
            #     mc.connectAttr(ch + '.output', buf + '.visibility', f=True)


@ReM_core.undoable
def prepareUvStp():
    namespace = mc.namespaceInfo(ls=True, sn=True)
    if 'MOD' in namespace:
        namespace = 'MOD:'
    else:
        namespace = ''
    # ctrl all
    if namespace:
        if mc.objExists('ctrl_all'):
            mc.delete('ctrl_all')
    # trs
    trs = mc.ls('*:trs') or []
    for t in trs:
        parent = mc.listRelatives(t, p=True)
        if parent:
            mc.parent(t, w=True)
            if parent[0] == 'buf_' + t.replace(':', '_'):
                mc.delete(parent[0])
    # replace ref
    uvToStp(trs)
    # trs ref edits connection with cg
    for t in trs:
        conn = mc.listConnections(t + '.message', s=False, d=True, p=True) or []
        if conn:
            for c in conn:
                if mc.nodeType(c) == 'network' and 'cg' in c:
                    mc.disconnectAttr(t + '.message', c)
    # rig
    rig = mc.ls('*:rig') or []
    for r in rig:
        parent = mc.listRelatives(r, p=True) or []
        if parent:
            mc.parent(r, w=True)
    # sets
    removeCtrlSetFromTrash()
    # cg
    childs = mc.listConnections(namespace + 'cg_all.children', d=True, s=False) or []
    for c in childs:
        cg = control.ControlGroup(c)
        cg.parentCgTo(cgParent=None)
    # import ref
    refs = mc.ls(type='reference') or []
    for ref in refs:
        if ref != 'sharedReferenceNode':
            fil = mc.referenceQuery(ref, f=True)
            mc.file(fil, importReference=True)
    # namespace
    if namespace:
        mc.namespace(set=':')
        mc.namespace(mv=('MOD', ':'), f=True)
        mc.namespace(rm='MOD')
    # save scene
    name = mc.file(q=True, sn=True)
    name = name.replace('_UV', '_UV_STP')
    mc.file(rename=name)
    mc.file(save=True, type='mayaBinary')
    # clean sets
    trash = mc.ls('*TRASH*', r=True, typ='objectSet') or []
    sets.removeSets(trash)
    # end
    print '--- END PREPARE SCENE !!!'


@ReM_core.undoable
def sendCtrlValueOnRoot():
    controls = mc.ls('c_*', tr=True, r=True) or []
    for c in controls:
        pos = mc.getAttr(c + '.translate')[0]
        rot = mc.getAttr(c + '.rotate')[0]
        scl = mc.getAttr(c + '.scale')[0]
        if pos != (0,0,0) or rot != (0,0,0) or scl != (1,1,1):
            root = c.replace('c_', 'root_')
            rootParent = mc.listRelatives(root, p=True) or []
            if rootParent:
                rootParent = rootParent[0]
            else:
                rootParent = 'world'
            tmp = dag.createTransform(c, a='pivot', p=rootParent, n='tmpTransform1')[0]
            newPos = mc.getAttr(tmp + '.translate')[0]
            newRot = mc.getAttr(tmp + '.rotate')[0]
            newScl = mc.getAttr(tmp + '.scale')[0]
            mc.setAttr(root + '.translate', newPos[0], newPos[1], newPos[2])
            mc.setAttr(root + '.rotate', newRot[0], newRot[1], newRot[2])
            mc.setAttr(root + '.scale', newScl[0], newScl[1], newScl[2])
            mc.delete(tmp)
            if not mc.getAttr(c + '.tx', l=True):
                mc.setAttr(c + '.tx', 0)
            if not mc.getAttr(c + '.ty', l=True):
                mc.setAttr(c + '.ty', 0)
            if not mc.getAttr(c + '.tz', l=True):
                mc.setAttr(c + '.tz', 0)
            if not mc.getAttr(c + '.rx', l=True):
                mc.setAttr(c + '.rx', 0)
            if not mc.getAttr(c + '.ry', l=True):
                mc.setAttr(c + '.ry', 0)
            if not mc.getAttr(c + '.rz', l=True):
                mc.setAttr(c + '.rz', 0)
            if not mc.getAttr(c + '.sx', l=True):
                mc.setAttr(c + '.sx', 1)
            if not mc.getAttr(c + '.sy', l=True):
                mc.setAttr(c + '.sy', 1)
            if not mc.getAttr(c + '.sz', l=True):
                mc.setAttr(c + '.sz', 1)


def updateFromUV():
    # namespace RIG
    namespaceRig = ''
    namespaces = mc.namespaceInfo(listOnlyNamespaces=True)
    if 'RIG' in namespaces:
        namespaceRig = 'RIG'
    # namespace MOD
    namespaceMod = 'MOD'
    # MOD:GEO
    geoMod = namespaceMod + ':GEO'
    if not mc.objExists(geoMod):
        mc.warning('[transferUV] --- '+ geoMod + ' doesn\'t exist')
        return
    # RIG:GEO
    geoRig = namespaceRig + ':GEO'
    if not mc.objExists(geoRig):
        mc.warning('[transferUV] --- '+ geoRig + ' doesn\'t exist')
        return
    # update UV and Shader on RIG
    mshMod = mc.ls(namespaceMod + ':msh_*', et='transform') or []
    for msh in mshMod:
        mshRig = msh.replace(namespaceMod, namespaceRig)
        if not mc.objExists(mshRig):
            mc.warning('[transferUV] --- '+ mshRig + ' doesn\'t exist, uv and shader can\'t be transferred')
        else:
            shading.transferUV(msh, mshRig)
            shading.transferShader(msh, mshRig)
    # transfer attributes from geoMod to geoRig
    attributes.transferAttributes(geoMod, geoRig, deleteOld=False, allConnections=True)
    # update maps
    layerTexture = mc.ls(type='layeredTexture') or []
    for tex in layerTexture:
        if not mc.listConnections(tex, type='lambert'):
            maps = mc.listConnections(tex + '.inputs', s=True, type='file') or []
            for m in maps:
                if not mc.isConnected(geoRig + '.dye', m + '.defaultColor'):
                    mc.connectAttr(geoRig + '.dye', m + '.defaultColor', f=True)
                if not mc.isConnected(geoRig + '.dye', m + '.colorGain'):
                    mc.connectAttr(geoRig + '.dye', m + '.colorGain', f=True)
    # update rigAdd
    rigAdd = namespaceRig + ':c_rigAdd'
    if mc.objExists(rigAdd):
        name = ''
        scenePath = mc.file(q=True, sceneName=True)
        refs = mc.file(scenePath, q=True, reference=True)
        for ref in refs:
            if ref.endswith('_UV.mb'):
                name = ref.split('/')[4]
                break
        attributes.addEnum(rigAdd, n=name + '_SWITCHS', mode='displayable', enums=['.'])


@ReM_core.undoable
def rangeSTPRig(*nodes):
    # init
    nodes = ReM_core.convertToList(nodes)
    if nodes:
        for node in nodes:
            if mc.listRelatives(node, p=True) is None:
                buf = mc.group(em=True, n = ('buf_' + node).replace(':', '_'))
                mc.parent(buf, 'MOD:RIG')
                mc.setAttr(buf + '.translate', 0, 0, 0)
                mc.setAttr(buf + '.rotate', 0, 0, 0)
                mc.parent(node, buf)


@ReM_core.undoable
def rangeRefTopNodeWithBuf(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', None)
    world = ReM_core.getKwargs(kwargs, 'world', 'w', False)
    hide = ReM_core.getKwargs(kwargs, 'hide', 'h', False)
    # range ref topnode with buf
    if nodes:
        for node in nodes:
            if mc.listRelatives(node, p=True) is None:
                buf = mc.group(em=True, n = ('buf_' + node).replace(':', '_'))
                if not world and mc.objExists(parent):
                    mc.parent(buf, parent)
                    mc.setAttr(buf + '.translate', 0, 0, 0)
                    mc.setAttr(buf + '.rotate', 0, 0, 0)
                mc.parent(node, buf)
                if hide:
                    mc.hide(buf)


@ReM_core.undoable
def patchAutoRig():
    print '---> PATCH AUTORIG'
    def getControlGroupMembers(cg):
        members = mc.listConnections(cg + '.members', sh=1) or []
        childs = mc.listConnections(cg + '.children') or []
        for c in childs:
            members.extend(getControlGroupMembers(c))
        return members
    def hideControlShapes():
        controls = getControlGroupMembers('cg_all')
        for c in controls:
            shapes = mc.listRelatives(c, s=True, ni=True) or []
            for s in shapes:
                user_attributes = mc.listAttr(s, ud=True) or []
                if not user_attributes:
                    if not mc.getAttr(s + '.isHistoricallyInteresting', l=True):
                        mc.setAttr(s + '.isHistoricallyInteresting', 0)
    def removeFromCg(*ctrls, **kwargs):
        # init
        ctrls = ReM_core.convertToList(ctrls)
        bad_cgs = ReM_core.getKwargs(kwargs, 'badcgs', 'bcg', [])
        # remove
        for ctrl in ctrls:
            if mc.objExists(ctrl):
                conn = mc.listConnections(ctrl + '.message', s=False, d=True, p=True)
                cgs = [c for c in conn if 'cg_' in c]
                if cgs:
                    for cg in cgs:
                        if 'badcgs' in kwargs or 'bcg' in kwargs:
                            if cg.split('.')[0] not in bad_cgs:
                                mc.disconnectAttr(ctrl + '.message', cg)
                        else:
                            mc.disconnectAttr(ctrl + '.message', cg)
    def setSkinSet(name):
        childs = mc.sets(name, q=True) or []
        for s in childs:
            same_set = s + '_set'
            if mc.objExists(same_set) and mc.objectType(same_set, isType='objectSet'):
                members = [m for m in mc.sets(same_set, q=True) if mc.objectType(m, isType='joint')]
                mc.sets(members, add=s)
            setSkinSet(s)
    def addControlsToCg():
        if mc.objExists('c_legBkSwitch_L') and mc.objExists('c_legBkSwitch_R'):
            cg = control.ControlGroup('cg_legBk_L')
            cg.addControl(control.Control('c_legBkSwitch_L'))
            cg = control.ControlGroup('cg_legBk_R')
            cg.addControl(control.Control('c_legBkSwitch_R'))
            attributes.addMulti('c_legBkSwitch_L', 'c_legBkSwitch_R', n='nodesId', t='string', i=['mirror'])
            attributes.addMulti('c_legBkSwitch_L', n='nodes', t='message', i=['c_legBkSwitch_R.message'])
            attributes.addMulti('c_legBkSwitch_R', n='nodes', t='message', i=['c_legBkSwitch_L.message'])
            attributes.addEnum('c_legBkSwitch_L', 'c_legBkSwitch_R', n='mirrorSide', m='hidden', e=['None', 'Left', 'Right', 'Center'], v=1)
            attributes.addEnum('c_legBkSwitch_L', 'c_legBkSwitch_R', n='mirrorType', m='hidden', e=['Transform', 'Joint', 'Perfect', 'Bend'], v=2)
        if mc.objExists('c_legFtSwitch_L') and mc.objExists('c_legFtSwitch_R'):
            cg = control.ControlGroup('cg_legFt_L')
            cg.addControl(control.Control('c_legFtSwitch_L'))
            cg = control.ControlGroup('cg_legFt_R')
            cg.addControl(control.Control('c_legFtSwitch_R'))
            attributes.addMulti('c_legFtSwitch_L', 'c_legFtSwitch_R', n='nodesId', t='string', i=['mirror'])
            attributes.addMulti('c_legFtSwitch_L', n='nodes', t='message', i=['c_legFtSwitch_R.message'])
            attributes.addMulti('c_legFtSwitch_R', n='nodes', t='message', i=['c_legFtSwitch_L.message'])
            attributes.addEnum('c_legFtSwitch_L', 'c_legFtSwitch_R', n='mirrorSide', m='hidden', e=['None', 'Left', 'Right', 'Center'], v=1)
            attributes.addEnum('c_legFtSwitch_L', 'c_legFtSwitch_R', n='mirrorType', m='hidden', e=['Transform', 'Joint', 'Perfect', 'Bend'], v=2)
    def transferConnections(_from, _to):
        conn = mc.listConnections(_from, s=True, d=False, p=True) or []
        for c in conn:
            mc.disconnectAttr(c, _from)
            mc.connectAttr(c, _to, f=True)
    def fixSpineScale():
        # init
        ik_spine = mc.ls('ik_spine*', typ='joint')
        sk_spine = mc.ls('sk_spine*', typ='joint')
        name = mc.file(q=True, sn=True).split('/')[-1].split('.')[0].split('_')[1].lower()
        quadruped = ['phacomouth', 'dodoraptor']
        # disconnect and reconnect scale
        for ik, sk in zip(ik_spine, sk_spine):
            mc.connectAttr(ik + '.scale', sk + '.inverseScale')
            transferConnections(ik + '.scaleX', sk + '.scaleX')
            transferConnections(ik + '.scaleY', sk + '.scaleY')
            transferConnections(ik + '.scaleZ', sk + '.scaleZ')
        # set scale on first and last joint
        md = mc.createNode('multiplyDivide', n='md_spine0Scale')
        mc.connectAttr('c_pelvisIK.scale', md + '.input1', f=True)
        mc.connectAttr('c_pelvisDn.scale', md + '.input2', f=True)
        if name in quadruped:
            mc.connectAttr(md + '.outputX', sk_spine[0] + '.scaleZ', f=True)
            mc.connectAttr(md + '.outputY', sk_spine[0] + '.scaleY', f=True)
            mc.connectAttr(md + '.outputZ', sk_spine[0] + '.scaleX', f=True)
            mc.connectAttr('c_spineIK.scaleX', sk_spine[-1] + '.scaleZ', f=True)
            mc.connectAttr('c_spineIK.scaleY', sk_spine[-1] + '.scaleY', f=True)
            mc.connectAttr('c_spineIK.scaleZ', sk_spine[-1] + '.scaleX', f=True)
        else:
            mc.connectAttr(md + '.outputX', sk_spine[0] + '.scaleZ', f=True)
            mc.connectAttr(md + '.outputY', sk_spine[0] + '.scaleX', f=True)
            mc.connectAttr(md + '.outputZ', sk_spine[0] + '.scaleY', f=True)
            mc.connectAttr('c_spineIK.scaleX', sk_spine[-1] + '.scaleZ', f=True)
            mc.connectAttr('c_spineIK.scaleY', sk_spine[-1] + '.scaleX', f=True)
            mc.connectAttr('c_spineIK.scaleZ', sk_spine[-1] + '.scaleY', f=True)
    def fixSpineTwist(**kwargs):
        # init
        particular = ReM_core.getKwargs(kwargs, 'particular', 'p', [])
        name = mc.file(q=True, sn=True).split('/')[-1].split('.')[0].split('_')[1].lower()
        # patch
        mc.setAttr('ik_mainspine.dWorldUpAxis', 3)
        mc.setAttr('ik_mainspine.dWorldUpVectorX', -1)
        mc.setAttr('ik_mainspine.dWorldUpVectorZ', 0)
        mc.setAttr('ik_mainspine.dWorldUpVectorEndX', -1)
        mc.setAttr('ik_mainspine.dWorldUpVectorEndZ', 0)
        if name in particular:
            if particular[name] == 'Z':
                conn = mc.listConnections('dte_twistneck.outputRotateY', s=False, d=True, p=True)
                mc.connectAttr('dte_twistneck.outputRotateZ', conn[0], f=True)
                mc.setAttr('c_head.rotateOrder', 2)
    def fixNeck():
        # auto weight curve
        dynChain.weightCurveCvs('neck_ikCrv')
        # c_head
        mc.parent('c_head', 'root_head')
        mc.delete('inf_head')
        mc.reorder('c_head', r=-1)
        mc.delete('ik_endSkin')
        # base aim
        mc.rename('skd_ikCrv1neck', 'skd_ikCrvNeck')
        mc.rename('skd_ikCrv2neck', 'skd_ikCrvNeckEnd')
        mc.parent('skd_ikCrvNeckEnd', w=True)
        mc.aimConstraint('c_head', 'skd_ikCrvNeck', aim=[0,1,0], u=[1,0,0], wut=2, wuo='c_neck', wu=[1,0,0])
        mc.parent('skd_ikCrvNeckEnd', 'skd_ikCrvNeck')
        mc.setAttr('skd_ikCrvNeckEnd.jointOrient', 0, 0, 0, typ='double3')
        mc.reorder('skd_ikCrvNeckEnd', r=-1)
        pbld = mc.pairBlend(nd='skd_ikCrvNeck', at=['rx','ry', 'rz'])
        pbld = mc.rename(pbld, 'pbld_neckSwitchBaseFollow')
        mc.setAttr(pbld + '.translateXMode', 2)
        mc.setAttr(pbld + '.translateYMode', 2)
        mc.setAttr(pbld + '.translateZMode', 2)
        mc.setAttr(pbld + '.rotInterpolation', 1)
        attributes.addFloat('c_neckSwitch', n='baseFollow', dv=5, min=0, max=10)
        controls.setBindPose('c_neckSwitch')
        mdlFollow = mc.createNode('multDoubleLinear', n='mdl_neckSwitchBaseFollow')
        mc.setAttr(mdlFollow + '.input2', 0.1)
        mc.connectAttr('c_neckSwitch.baseFollow', mdlFollow + '.input1', f = True)
        mc.connectAttr(mdlFollow + '.output', pbld + '.weight', f = True)
        dag.createTransform('c_neck', a='pivot', p='hook_neck', n='neckPos')
        mc.pointConstraint('c_neck', 'neckPos', mo=False)
        dag.createTransform('c_head', a='pivot', p='hook_neck', n='headPos')
        mc.pointConstraint('c_head', 'headPos', mo=False)
        db = mc.createNode('distanceBetween', n='db_neckMid')
        mc.connectAttr('neckPos.translate', db + '.point1', f=True)
        mc.connectAttr('headPos.translate', db + '.point2', f=True)
        md = mc.createNode('multiplyDivide', n='md_neckMid')
        mc.connectAttr(db + '.distance', md + '.input1X', f=True)
        mc.setAttr(md + '.operation', 2)
        mc.setAttr(md + '.input2X', mc.getAttr(md + '.input1X'))
        mc.setAttr(md + '.input2X', l=True)
        mdl = mc.createNode('multDoubleLinear', n='mdl_neckMid')
        mc.setAttr(mdl + '.input1', mc.getAttr('skd_ikCrvNeckEnd.translateY'))
        mc.setAttr(mdl + '.input1', l=True)
        mc.connectAttr(md + '.outputX', mdl + '.input2', f=True)
        bld = mc.createNode('blendTwoAttr', n = 'bld_neckMid')
        mc.setAttr(bld + '.input[0]', mc.getAttr('skd_ikCrvNeckEnd.translateY'))
        mc.connectAttr(mdl + '.output', bld + '.input[1]')
        mdlStretch = mc.listConnections('neck_ikCrv.stretch', s=False, d=True, type='multDoubleLinear')[0]
        mc.connectAttr(mdlStretch + '.output', bld + '.attributesBlender', f=True)
        mc.connectAttr(bld + '.output', 'skd_ikCrvNeckEnd.translateY', f=True)
        # head aim
        mc.rename('skd_ikCrv3neck', 'skd_ikCrvHead')
        mc.delete('skd_ikCrv3neck_parentConstraint1')
        mc.pointConstraint('c_head', 'skd_ikCrvHead', mo=False)
        aim = mc.aimConstraint('c_neck', 'skd_ikCrvNeckEnd', 'skd_ikCrvHead', aim=[0,1,0], u=[1,0,0], wut=2, wuo='c_head', wu=[1,0,0])[0]
        rvs = mc.createNode('reverse', n='rvs_neckSwitchBaseFollow')
        mc.connectAttr(mdlFollow + '.output', rvs + '.inputX', f=True)
        mc.connectAttr(rvs + '.outputX', aim + '.c_neckW0', f=True)
        mc.connectAttr(mdlFollow + '.output', aim + '.skd_ikCrvNeckEndW1', f=True)
        mc.duplicate('skd_ikCrvNeckEnd', n='skd_ikCrvHeadEnd')
        mc.parent('skd_ikCrvHeadEnd', 'skd_ikCrvHead')
        mc.setAttr('skd_ikCrvHeadEnd.jointOrient', 0, 0, 0, typ='double3')
        mc.reorder('skd_ikCrvHeadEnd', r=-2)
        # twist
        dag.createJoint('c_neck', a='pivot', p='hook_neck', n='j_neckTwist')
        mc.setAttr('j_neckTwist.rotateOrder', 1)
        mc.setAttr('j_neckTwist.drawStyle', 2)
        aim = mc.aimConstraint('c_head', 'j_neckTwist', aim=[0,1,0], u=[1,0,0], wut=2, wuo='c_neck', wu=[1,0,0])
        mc.delete(aim)
        dag.createJoint('c_head', a='pivot', p='j_neckTwist', n='j_neckTwistEnd')
        mc.setAttr('j_neckTwistEnd.drawStyle', 2)
        mc.setAttr('j_neckTwistEnd.jointOrient', 0, 0, 0, typ='double3')
        mc.ikHandle(sj='j_neckTwist', ee='j_neckTwistEnd', n='ikh_neckTwist', sol='ikSCsolver')
        mc.hide('ikh_neckTwist')
        mc.parent('ikh_neckTwist', 'skd_ikCrvHead')
        mc.connectAttr('j_neckTwist.rotateY', 'mult_twistneck.input1', f=True)
        mc.delete('mm_twistneck', 'dm_twistneck', 'dte_twistneck')
        # reorient bpm
        mc.rename('bpm_ikCrv1neck', 'bpm_ikCrvNeck')
        orient = mc.orientConstraint('skd_ikCrvNeck', 'bpm_ikCrvNeck', mo=False)
        mc.delete(orient)
        mc.rename('bpm_ikCrv2neck', 'bpm_ikCrvNeckEnd')
        orient = mc.orientConstraint('skd_ikCrvNeckEnd', 'bpm_ikCrvNeckEnd', mo=False)
        mc.delete(orient)
        mc.rename('bpm_ikCrv3neck', 'bpm_ikCrvHead')
        orient = mc.orientConstraint('skd_ikCrvHead', 'bpm_ikCrvHead', mo=False)
        mc.delete(orient)
        # head scale
        mc.rename('sk_head', 'j_head')
        mc.setAttr('j_head.drawStyle', 2)
        mc.sets('j_head', rm='skin_neck')
        mc.orientConstraint('c_head', 'j_head', mo=False)
        mc.duplicate('j_head', n='sk_head', po=True)
        mc.sets('sk_head', n='skin_head')
        mc.sets('skin_head', add='skin_body')
        mc.parent('root_headScale', 'j_head')
        mc.parent('sk_head', 'd_neck')
        mc.setAttr('sk_head.drawStyle', 0)
        mc.connectAttr('c_head.scale', 'sk_head.scale', f=True)
        # squash
        ik_neck = ['ik_neck'] + mc.ls('ik_cervical*', typ='joint')
        sk_neck = [o for o in mc.listRelatives(ik_neck, c=True, ni=True, typ='joint') if 'sk_' in o]
        for ik, sk in zip(ik_neck, sk_neck):
            transferConnections(ik + '.scaleX', sk + '.scaleX')
            transferConnections(ik + '.scaleY', sk + '.scaleY')
            transferConnections(ik + '.scaleZ', sk + '.scaleZ')
        mc.delete('root_headScale_pointConstraint1')
        mc.delete('root_headScale_orientConstraint1')
        mc.delete('root_headScale_scaleConstraint1')
    def fixStretchExpression(exprName, ikChainRoot):
        """
        Patch autoRig's the neck stretch expression
        :param: the expression name
        :param: the root of the ik chain
        """
        inConn = mc.listConnections(exprName + '.input[0]', s=True, d=False, p=True)[0]
        node_attr = inConn.split('.')[0]
        stretch_attr = mc.listConnections(inConn, s=True, d=False, p=True)[0]
        mc.setAttr(stretch_attr, 10)
        joints = mc.listRelatives(ikChainRoot, ad=True, pa=True, type='joint') or []
        if joints:
            ikJoints = [j for j in joints if j.startswith('ik_')][::-1]
            distanceBetweens = mc.ls(mc.listHistory(exprName), type='distanceBetween') or []
            addDoubleLinears = mc.ls(mc.listHistory(exprName), type='addDoubleLinear') or []
            mc.parent('anch_lookAt', w=True)
            anch = [o for o in mc.listRelatives(ikJoints[-1], c=True, type='joint') if o.startswith('anch_')]
            for a in anch:
                mc.parent(a, w=True)
            if len(ikJoints) == len(distanceBetweens) and addDoubleLinears:
                ikJoints.insert(0, ikChainRoot)
                adl = addDoubleLinears[0]
                fixedExpression = '//stretch splineIK expression\n\
                \n$stretch = {0}.stretch / 10;\
                \n$squash = {0}.squash / 10;\
                \nfloat $sAim = 1;\
                \nfloat $sUp = 1;\
                \nfloat $adlOutput = {1}.output;\
                \n\nif($stretch > 0) {{\
                \n\n'.format(node_attr, adl)
                stretchPart = ''
                for i in xrange(0, len(ikJoints) - 1):
                    l = mc.getAttr(ikJoints[i+1] + '.translateX')
                    stretchPart += '\t$sAim = {0}.distance / {1};\
                    \n\t{2}.stretch = $sAim;\
                    \n\t$sUp = pow($sAim, $adlOutput);\
                    \n\t$sUp = 1 - $squash + $squash * $sUp;\
                    \n\t{2}.squash = $sUp;\
                    \n\t{3}.translateX = {1} * (1 - $stretch + $sAim * $stretch);\
                    \n\n'.format(distanceBetweens[i], l, ikJoints[i], ikJoints[i+1])
                fixedExpression += stretchPart
                fixedExpression += '} else {\n\n'
                noStretchPart = ''
                for i in xrange(0, len(ikJoints) - 1):
                    l = mc.getAttr(ikJoints[i+1] + '.translateX')
                    noStretchPart +='\t{0}.stretch = 1;\
                    \n\t{0}.squash = 1;\
                    \n\t{1}.translateX = {2};\
                    \n\n'.format(ikJoints[i], ikJoints[i+1], l)
                fixedExpression += noStretchPart
                fixedExpression += '}\n'
                mc.expression(exprName, edit=True, string=fixedExpression)
                mc.parent('anch_lookAt', 'd_neck')
                for a in anch:
                    mc.parent(a, ikJoints[-1])
        mc.setAttr(stretch_attr, 0)
    def fixRotateOrder():
        # dictionary
        rotateOrderList = [
            ('WORLD', 'zxy'),
            ('c_WALK', 'zxy'),
            ('c_FLY', 'zxy'),
            ('c_cog', 'zxy'),
            ('c_pelvis', 'zxy'),
            ('c_spine', 'zxy'),
            ('c_neck', 'zyx'),
            ('c_head', 'zxy'),
            ('c_clav', 'yzx'),
            ('c_shoulder', 'yzx'),
            ('c_elbow', 'zxy'),
            ('c_handIK', 'yzx'),
            ('c_armIK', 'yzx'),
            ('c_hand', 'xzy'),
            ('c_wrist', 'xzy'),
            ('c_thumb', 'yxz'),
            ('c_index', 'yxz'),
            ('c_middle', 'yxz'),
            ('c_ring', 'yxz'),
            ('c_pinky', 'yxz'),
            ('c_hip', 'yxz'),
            ('c_knee', 'xyz'),
            ('c_calf', 'xyz'),
            ('c_ankle', 'xyz'),
            ('c_foot', 'zxy'),
            ('c_heel', 'xyz')
        ]
        rotateOrderIndex = {
            'xyz': 0,
            'yzx': 1,
            'zxy': 2,
            'xzy': 3,
            'yxz': 4,
            'zyx': 5
        }
        # loop in controls
        controls = [o for o in mc.ls(dag=True) if mc.attributeQuery('control', n=o, ex=True)]
        for c in controls:
            rotateOrder = [k[1] for k in rotateOrderList if c.startswith(k[0])]
            if rotateOrder:
                index = rotateOrderIndex[rotateOrder[0]]
                if mc.attributeQuery('rotateOrder', n=c, ex=True):
                    mc.setAttr(c + '.rotateOrder', index)
    def fixHandTwist():
        nodes = {'root_handArc0_L': 'c_hand_L', 'root_handArc0_R': 'c_hand_R'}
        for node in nodes:
            if mc.objExists(node):
                mc.connectAttr(nodes[node] + '.rotateY', node + '.rotateY', f=True)
        nodes = ['sk_elbowArc3_L', 'sk_elbowArc3_R']
        for node in nodes:
            if mc.objExists(node) and mc.attributeQuery('weight', n=node, ex=True):
                mc.setAttr(node + '.weight', 1)
    def fixTwists(*nodes):
        nodes = ReM_core.convertToList(nodes)
        for node in nodes:
            if mc.objExists(node):
                orientConstraint = mc.listRelatives(node, p=False, c=True, type='orientConstraint') or []
                for o in orientConstraint:
                    mc.setAttr(o + '.interpType', 2)
    def fixOrientOffset(*nodes):
        nodes = ReM_core.convertToList(nodes)
        for node in nodes:
            if mc.objExists(node[0]):
                mc.setAttr(node[0] + '.orientOffset', *node[1])
    def fixTwistFix(*nodes):
        nodes = ReM_core.convertToList(nodes)
        for node in nodes:
            if mc.objExists(node):
                mdls = mc.listConnections(node + '.twistFix', s=False, d=True) or []
                for mdl in mdls:
                    anim = mc.listConnections(mdl + '.input1', s=True, d=False) or []
                    if anim:
                        mc.keyframe(anim[0], edit=True, index=(0, 0), vc=-1)
    def fixMirrorType(index, *nodes):
        nodes = ReM_core.convertToList(nodes)
        for node in nodes:
            mc.setAttr(node + '.mirrorType', index)
    # hide shapes in channelBox
    print '\t- hide shapes from channel box'
    hideControlShapes()
    # node are not controls
    print '\t- remove from cg'
    removeFromCg('c_legBk_L', 'c_legBk_R', 'c_legFt_L', 'c_legFt_R', 'r_ankleBk_L', 'r_ankleBk_R', 'r_ankleFt_L', 'r_ankleFt_R')
    removeFromCg('c_armSwitch_L', 'c_armSwitch_R', badcgs=['cg_clavicle_L', 'cg_clavicle_R', 'cg_hand_L', 'cg_hand_R'])
    # convert control groups
    print '\t- convert control groups'
    control.convertControlGroup('cg_all', deleteOldCg=True)
    # clean sets
    print '\t- clean skin set'
    setSkinSet('skin_all')
    sets.removeSets('deformSet')
    # labellized all sk
    print '\t- labellized all sk'
    nameLib.setLabelsToJoints((mc.ls('sk_*', type='joint') or []), verbose=False)
    # add controls to cg
    print '\t- add node as controls'
    addControlsToCg()
    # fix scale
    print '\t- fix scale'
    fixSpineScale()
    # patch ik
    print '\t- patch ik twist'
    fixSpineTwist(particular={'phacomouth': 'Z'})
    # fix neck
    print '\t- fix neck'
    fixNeck()
    # fix stretch expression
    print '\t- fix stretch expression'
    fixStretchExpression('expr_spine', 'ik_spine1')
    fixStretchExpression('expr_neck', 'ik_neck')
    # fix rotate order
    print '\t- fix rotate order'
    fixRotateOrder()
    # fix hand twist
    print '\t- fix hand twist'
    fixHandTwist()
    # fix other twists
    print '\t- fix other twists'
    fixTwists('sk_armArcRoll_L', 'sk_armArcRoll_R', 'sk_legArcRoll_L', 'sk_legArcRoll_R', 'root_handArc0_L', 'root_handArc0_R', 'root_ankleArc0_L', 'root_ankleArc0_R')
    # fix orient offset
    print '\t- fix orient offset'
    fixOrientOffset(('c_handIK_L', [90,90,0]), ('c_handIK_R', [-90,-90,0]), ('c_armIK_L', [90,90,0]), ('c_armIK_R', [-90,-90,0]))
    # fix twistFix
    print '\t- fix twistFix'
    fixTwistFix('c_armSwitch_R', 'c_legSwitch_R')
    # fix mirrorType
    print '\t- fix mirrorType'
    bendManips = mc.ls('c_*Point*') or []
    fixMirrorType(3, bendManips)
    print '---> PATCH AUTORIG DONE !!!'


@ReM_core.undoable
def finalizePuppet():
    if not mc.objExists('|PUPPET'):
        mc.error('[ReM_liTools][finalizePuppet] - No object match name: PUPPET')
    puppetGroups = mc.listRelatives('|PUPPET', c=True) or []
    for puppetGroup in puppetGroups:
        if puppetGroup.startswith('puppet'):
            switchPlug = 'RIG:ALL.' + puppetGroup
            proxiesGroup = mc.listRelatives(puppetGroup, c=True) or []
            for proxyGroup in proxiesGroup:
                proxyTool.finalizeProxies(proxyGroup, switchPlug=switchPlug)
    mc.delete('|PUPPET')