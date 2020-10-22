# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, controlGroups
from series.llc.maya.setup.autorig.modules import modulesFonctions


def buildRIG(project):
    dicRigClav = {}
    dicRigEyes = {}
    dicRigFoot = {}
    dicRigHand = {}
    dicRigHead = {}
    dicRigLeg = {}
    dicRigNeck = {}
    dicRigSpine = {}
    dicRigThumb = {}
    dicRigToe = {}
    dicWorld = {}
    dicMirrorLink = {}

    if mc.objExists(naming.wor):
        if not mc.namespace(ex=':TMP'):
            mc.namespace(add='TMP', parent=':')
        mc.namespace(set=':TMP')
        mc.rename(naming.wor, ':TMP:'+naming.wor)


    namespace.rebuildnSpaceHI()
    if mc.objExists(':TMP:'+naming.wor):
        mc.rename(':TMP:'+naming.wor, ':'+naming.nsBase+':'+naming.wor)
        mc.namespace(rm=':TMP:')

    lNspace = namespace.lsAllNspaceOf(':')
    lNspaceRIG = []
    lBuf = []
    for nspace in lNspace:
        if 'WORLD' in nspace:
            if not 'TPL' in nspace and not 'MOD' in nspace:
                if namespace.getModuleFromeNspace(nspace) == naming.nsToe or namespace.getModuleFromeNspace(nspace) == naming.nsFinger :
                    if nspace in lBuf:
                        pass
                    else:
                        lTwins = namespace.getTwins(nspace)
                        baseInc = 1
                        for twin in lTwins:
                            lBuf.append(twin)
                            chkInc = namespace.getInc(twin)
                            if chkInc > baseInc:
                                nspace = twin
                        lNspaceRIG.append(nspace)

                elif namespace.getModuleFromeNspace(nspace) == naming.nsEye:
                    if nspace in lBuf:
                        pass
                    else:
                        lTwins = namespace.lsSameModuleType(nspace)
                        for twin in lTwins:
                            lBuf.append(twin)
                        lNspaceRIG.append(nspace)
                else:
                    lNspaceRIG.append(nspace)

    for nspaceRIG in lNspaceRIG:

        module = namespace.getModuleFromeNspace(nspaceRIG)
        print 'working on', module, '->', nspaceRIG
        nspace = nspaceRIG.split(':')[-1]
        side = namespace.getSide(nspace)

        #ARM
        if module == naming.nsArm:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='arm'), globals(), locals(), [''])
            reload(module)
            build = module.crtArmRig(side, nspaceRIG)
            dicRigLeg[nspaceRIG] = build.armRig(side)
            lCtrl = dicRigLeg[nspaceRIG][-2]
            controlGroups.addCtrlToCg(lCtrl, None)
            if dicRigLeg[nspaceRIG][-1] == 1:
                nspaceRigFather = namespace.getNspaceFather(nspaceRIG)
                moduleFather = namespace.getModuleFromeNspace(nspaceRigFather)
                if moduleFather == naming.nsClavicle:
                    autoClav = 1
                    if autoClav == 1:
                        build.crtAutoClav(dicRigLeg[nspaceRIG], dicRigClav[nspaceRigFather], nspaceRIG)

        #WORLD
        if module == naming.nsBase:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='base'), globals(), locals(), [''])
            reload(module)
            build = module.CreateBaseRig(nspaceRIG)
            dicWorld[nspaceRIG] = build.baseRig()
            lCtrl = dicWorld[nspaceRIG]
            controlGroups.addCtrlToCg(lCtrl, 'all')


        #CLAV
        if module == naming.nsClavicle:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='clavicle'),globals(), locals(), [''])
            reload(module)
            build = module.crtClavicleRig(side, nspaceRIG)
            dicRigClav[nspaceRIG] = build.ClavicleRig(side)
            lCtrl = dicRigClav[nspaceRIG]['Ctr']
            controlGroups.addCtrlToCg(lCtrl, None)

        #EYES
        if module == naming.nsEye:
            tupleModules = []
            concatEyesRoot = []
            concatEyesBuf = []
            concatEyesBufBase = []
            concatEyesCons = {}
            nspaceFather = namespace.getNspaceFather(nspaceRIG)
            lNspaceEyes = namespace.lsSameModuleType(nspaceRIG)
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='eyes'),globals(), locals(), [''])
            reload(module)
            for nspaceRIG in lNspaceEyes:
                inc = int(namespace.getInc(nspaceRIG))
                side = namespace.getModuleSide(nspaceRIG)
                build = module.crtEyesRig(side, nspaceRIG)
                dicRigEyes[nspaceRIG] = build.EyesRig(side, inc)
                tupleModules.append(dicRigEyes[nspaceRIG])
            side = ''
            lookAt = build.LookAtRig(tupleModules, side, nspaceFather)


            """
                concatToesRoot.append(dicRigEyes[nspaceRIG][0])
                concatToesBuf.append(dicRigEyes[nspaceRIG][1])
                concatToesBufBase.append(dicRigEyes[nspaceRIG][2])
                concatToesCons[inc] = (dicRigEyes[nspaceRIG][4])
                inc += 1
            build.toto(side, concatToesRoot, concatToesBuf, concatToesBufBase, concatToesCons)
            """


        #FINGERS
        if module == naming.nsFinger:
            tupleModules = ()
            concatToesRoot = []
            concatToesBuf = []
            concatToesBufBase = []
            concatToesCons = {}
            nspaceFather = namespace.getNspaceFather(nspaceRIG)
            nbrToes = int(namespace.getInc(nspaceRIG))
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='finger'),globals(), locals(), [''])
            reload(module)
            for inc in range(1, nbrToes + 1):
                nspaceRIG = nspaceRIG[:-len(nspaceRIG.split('_')[-1])] + str(inc)
                if mc.namespace(ex=nspaceRIG):
                    build = module.crtFingerRig(side, nspaceRIG, nbrToes)
                    dicRigToe[nspaceRIG] = build.fingerRig(side, inc)
                    lCtrl = dicRigToe[nspaceRIG][-1]
                    controlGroups.addCtrlToCg(lCtrl, None)
                    tupleModules = tupleModules + (dicRigToe[nspaceRIG])
                    concatToesRoot.append(dicRigToe[nspaceRIG][0])
                    concatToesBuf.append(dicRigToe[nspaceRIG][1])
                    concatToesBufBase.append(dicRigToe[nspaceRIG][2])
                    concatToesCons[inc] = (dicRigToe[nspaceRIG][4])
                    chkMirror = mc.ls('TPL:' + nspaceRIG + ':*.' + naming.tplMirorLink) or []
                    if chkMirror:
                        moduleMirror = mc.getAttr(chkMirror[0])
                        if not moduleMirror in dicMirrorLink.keys() and not moduleMirror in dicMirrorLink.values():
                            dicMirrorLink[nspaceRIG] = moduleMirror
                    inc += 1
            build.toto(side, concatToesRoot, concatToesBuf, concatToesBufBase, concatToesCons)
            #crtLinksToes(dic[nsParent])

        #FOOT
        if module == naming.nsFoot:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='foot'),globals(), locals(), [''])
            reload(module)
            build = module.crtFootRig(side, nspaceRIG)
            dicRigFoot[nspaceRIG] = build.footRig(side)

            if dicRigFoot[nspaceRIG][-1] == 1:
                nspaceRigFather = namespace.getNspaceFather(nspaceRIG)
                build.FootRigConnection(side, nspaceRigFather, dicRigFoot[nspaceRIG], dicRigLeg[nspaceRigFather])
            lCtrl = []
            for ctrl in dicRigFoot[nspaceRIG][6][0]:
                lCtrl.append(ctrl[0])
            controlGroups.addCtrlToCg(lCtrl, None)


        #HAND
        if module == naming.nsHand:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='hand'),globals(), locals(), [''])
            reload(module)
            build = module.crtHandRig(side, nspaceRIG)
            dicRigHand[nspaceRIG] = build.handRig(side)
            if dicRigHand[nspaceRIG][-1] == 1:
                nspaceRigFather = namespace.getNspaceFather(nspaceRIG)
                build.HandRigConnection(side, nspaceRigFather, dicRigHand[nspaceRIG], dicRigLeg[nspaceRigFather])
            lCtrl = []
            for ctrl in dicRigHand[nspaceRIG][6][0]:
                lCtrl.append(ctrl[0])
            controlGroups.addCtrlToCg(lCtrl, None)

        #HEAD
        if module == naming.nsHead:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='head'),globals(), locals(), [''])
            reload(module)
            build = module.crtHeadRig(side, nspaceRIG)
            dicRigHead[nspaceRIG] = build.HeadRig(side)
            lCtrl = dicRigHead[nspaceRIG]
            controlGroups.addCtrlToCg(lCtrl, None)
            nspaceRigFather = namespace.getNspaceFather(nspaceRIG)
            if namespace.getModuleFromeNspace(nspaceRigFather) == naming.nsNeck:
                build.connectNeckToHead(lCtrl[0], dicRigNeck[nspaceRigFather][2][0], dicRigNeck[nspaceRigFather][2][1], dicRigNeck[nspaceRigFather][2][3])

        #LEG
        if module == naming.nsLeg:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='leg'), globals(), locals(), [''])
            reload(module)
            build = module.crtLegRig(side, nspaceRIG)
            dicRigLeg[nspaceRIG] = build.legRig(side)
            lCtrl = dicRigLeg[nspaceRIG][-2]
            controlGroups.addCtrlToCg(lCtrl, None)
            if dicRigLeg[nspaceRIG][-1] == 1:
                nspaceRigFather = namespace.getNspaceFather(nspaceRIG)
                build.crtAutoClav(dicRigLeg[nspaceRIG], dicRigClav[nspaceRigFather])

        #NECK
        if module == naming.nsNeck:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='neck'),globals(), locals(), [''])
            reload(module)
            dataNode = modulesFonctions.getModuleDataNode(nspaceRIG)
            numbSk = mc.getAttr(dataNode + '.numbSk')
            build = module.crtNeckRig(side, nspaceRIG, numbSk)
            dicRigNeck[nspaceRIG] = build.NeckRig(side)
            lCtrl = dicRigNeck[nspaceRIG][-1]
            controlGroups.addCtrlToCg(lCtrl, None)

        #SPINE
        if module == naming.nsSpine:
            module = __import__('series.{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='spine'), globals(), locals(), [''])
            reload(module)
            dataNode = modulesFonctions.getModuleDataNode(nspaceRIG)
            numbSk = mc.getAttr(dataNode+'.numbSk')
            build = module.crtSpineRig(side, nspaceRIG, numbSk)
            dicRigSpine[nspaceRIG] = build.spineRig(side)
            lCtrl = dicRigSpine[nspaceRIG][-1]
            controlGroups.addCtrlToCg(lCtrl, None)

        if module == naming.nsTail:
            print 'TAIL module'

        #THUMB
        if module == naming.nsThumb:
            nspaceFather = namespace.getNspaceFather(nspaceRIG)
            nbrToes = int(namespace.getInc(nspaceRIG))
            module = __import__('{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='thumb'),globals(), locals(), [''])
            reload(module)
            build = module.crtThumbRig(side, nspaceRIG, 1)
            dicRigThumb[nspaceRIG] = build.ThumbRig(side, 1)
            lCtrl = dicRigThumb[nspaceRIG][-1]
            controlGroups.addCtrlToCg(lCtrl, None)


        #TOES
        if module == naming.nsToe:
            tupleModules = ()
            concatToesRoot = []
            concatToesBuf = []
            concatToesBufBase = []
            concatToesCons = {}
            nspaceFather = namespace.getNspaceFather(nspaceRIG)
            nbrToes = int(namespace.getInc(nspaceRIG))
            module = __import__('{project}.maya.setup.autorig.modules.characters.{module}.{module}_rig'.format(project=project, module='toe'), globals(), locals(), [''])
            reload(module)
            for inc in range(1, nbrToes+1):
                nspaceRIG = nspaceRIG[:-len(nspaceRIG.split('_')[-1])]+str(inc)
                if mc.namespace(ex=nspaceRIG):
                    build = module.crtToeRig(side, nspaceRIG, nbrToes)
                    dicRigToe[nspaceRIG] = build.toeRig(side, inc)
                    lCtrl = dicRigToe[nspaceRIG][-1]
                    controlGroups.addCtrlToCg(lCtrl, None)
                    tupleModules = tupleModules+(dicRigToe[nspaceRIG])
                    concatToesRoot.append(dicRigToe[nspaceRIG][0])
                    concatToesBuf.append(dicRigToe[nspaceRIG][1])
                    concatToesBufBase.append(dicRigToe[nspaceRIG][2])
                    concatToesCons[inc] = (dicRigToe[nspaceRIG][4])
                    chkMirror = mc.ls('TPL:' + nspaceRIG + ':*.' + naming.tplMirorLink) or []
                    if chkMirror:
                        moduleMirror = mc.getAttr(chkMirror[0])
                        if not moduleMirror in dicMirrorLink.keys() and not moduleMirror in dicMirrorLink.values():
                            dicMirrorLink[nspaceRIG] = moduleMirror
                inc += 1
            build.toto(side, concatToesRoot, concatToesBuf, concatToesBufBase, concatToesCons)
            #controlGroups.addCtrlToCg(lCtrl, 'fingers')

            #crtLinksToes(dic[nsParent])



        chkMirror = mc.ls('TPL:'+nspaceRIG+':*.'+naming.tplMirorLink) or []
        if chkMirror:
            moduleMirror = mc.getAttr(chkMirror[0])
            if not moduleMirror in dicMirrorLink.keys() and not moduleMirror in dicMirrorLink.values():
                dicMirrorLink[nspaceRIG] = moduleMirror
        else:
            dicMirrorLink[nspaceRIG] = nspaceRIG






    #MIRROR LINKs
    for key in dicMirrorLink.keys():
        if key == dicMirrorLink[key]:
            moduleCg = mc.ls(dicMirrorLink[key] + ':*cg_*')or []
            if (moduleCg):
                lCtrl = mc.listConnections(moduleCg[0] + '.members', s=True, d=False, plugs=False, sh=True)
                for ctrl in lCtrl:
                    if mc.attributeQuery('mirrorType', n=ctrl, ex=True):
                        mc.setAttr(ctrl + '.mirrorType', lock=False)
                        mc.setAttr(ctrl + '.mirrorType', 0)


        else:
            chkModuleCg = mc.ls(dicMirrorLink[key]+':*cg_*') or []
            if chkModuleCg:
                moduleCg = chkModuleCg[0]
                lCtrl = mc.listConnections(moduleCg+'.members', s=True, d=False, plugs=False, sh=True)
                for ctrl in lCtrl:
                    ctrlMirror = key + ':' + namespace.getNodeName(ctrl)
                    if ctrlMirror[-1] in naming.chkSideLeft:
                        ctrlMirror = ctrlMirror[: -1]+naming.dicSide['R']
                    elif ctrlMirror[-1] in naming.chkSideRight:
                        ctrlMirror = ctrlMirror[: -1]+naming.dicSide['L']
                    id = mc.getAttr(ctrl + '.nodesId', s=True)
                    if mc.objExists(ctrl):
                        if not mc.attributeQuery('control', node=ctrl, ex=True):
                            mc.addAttr(ctrl, ln='control', at='message')
                        mc.setAttr(ctrlMirror + '.nodesId[' + str(id) + ']', 'mirror', type='string')
                        mc.connectAttr(ctrl + '.control', ctrlMirror + '.nodes[' + str(id) + ']')
                        if mc.attributeQuery('mirrorType', n=ctrl, ex=True):
                            mc.setAttr(ctrl+'.mirrorType', lock=False)
                            if mc.attributeQuery(naming.dicMirrorType['trans'], node=ctrl, ex=True):
                                mc.setAttr(ctrl+'.mirrorType', 0)
                            else :
                                mc.setAttr(ctrl + '.mirrorType', 1)
                    if mc.objExists(ctrlMirror):
                        if not mc.attributeQuery('control', node=ctrlMirror, ex=True):
                            mc.addAttr(ctrlMirror, ln='control', at='message')
                        mc.setAttr(ctrl+'.nodesId['+str(id)+']', 'mirror', type='string')
                        mc.connectAttr(ctrlMirror+'.control', ctrl+'.nodes['+str(id)+']')
                        if mc.attributeQuery('mirrorType', n=ctrlMirror, ex=True):
                            mc.setAttr(ctrlMirror + '.mirrorType', lock=False)
                            if mc.attributeQuery(naming.dicMirrorType['trans'], node=ctrlMirror, ex=True):
                                mc.setAttr(ctrlMirror + '.mirrorType', 0)
                            else:
                                mc.setAttr(ctrlMirror + '.mirrorType', 1)

    #REMOVE TPL if nameSpace exist
    if mc.namespace(exists=':' + naming.nsTpl):
        mc.namespace(removeNamespace=':' + naming.nsTpl, dnc=True)

    #CLEAN RIG
    # remove ref
    scenePath = mc.file(q=True, sceneName=True)
    lRef = mc.file(scenePath, q=True, reference=True)
    for ref in lRef:
        refNode = mc.referenceQuery(ref, rfn=True)
        lEdits = mc.reference(referenceNode=refNode, query=True, editCommand=True) or []
        mc.file(ur=refNode)
        if lEdits:
            for edit in lEdits:
                action = edit.split('|')[0]
                mc.file(cr=refNode, editCommand=action)
        mc.file(ref, rr=True)
    #hide IK
    lIk = mc.ls(type='ikHandle')
    for ik in lIk:
        mc.setAttr(ik+'.v', 0)
    #set nonskin joint jointDraw to None
    lJnt = mc.ls(type='joint')
    for jnt in lJnt:
        if not ':sk_' in jnt:
            mc.setAttr(jnt+'.drawStyle', 2)
    #delete loc shape
    lLoc = mc.ls(type='locator')
    for loc in lLoc:
        mc.delete(loc)

    #unlock visibility
    for node in mc.ls('*.visibility', r=True):
        mc.setAttr(node, lock=False)

    #SAVE RIG SCENE
    scenePath = mc.file(q=True, sceneName=True)
    if scenePath.endswith('_TPL.mb'):
        newPathRig = scenePath.replace('_TPL', '_RIG')
        mc.file(scenePath, rn=newPathRig)
        mc.file(save=True)








        #buildRIG(':')
