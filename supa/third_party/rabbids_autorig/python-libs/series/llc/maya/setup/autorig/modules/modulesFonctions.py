# coding: utf-8

__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, links
from series.llc.maya.setup.autorig.library import linksLib


def crtModuleDataNode(module, moduleData):
    dataNode = mc.createNode('network', n='data_'+module)
    mc.addAttr(dataNode, ln=naming.isDataNode, at='bool', dv=1)
    mc.addAttr(dataNode, ln='moduleType', dt='string')
    mc.setAttr(dataNode + '.moduleType', module, type='string')
    for key in moduleData:
        if isinstance(moduleData[key], int):
            mc.addAttr(dataNode, ln=key, at='long', dv=moduleData[key])
        if isinstance(moduleData[key], (str, unicode)):
            mc.addAttr(dataNode, ln=key, dt='string')
            mc.setAttr(dataNode + '.' + key , moduleData[key], type='string')
        if isinstance(moduleData[key], list):
            if isinstance(moduleData[key], int):
                mc.addAttr(dataNode, ln=key, at='long', multi=True)
                for i in range(0, len(moduleData[key])):
                    mc.setAttr(dataNode+'.'+key+'['+str(i)+']', moduleData[key][i])
            if isinstance(moduleData[key], (str, unicode)):
                mc.addAttr(dataNode, ln=key, dt='string', multi=True)
                for i in range(0, len(moduleData[key])):
                    mc.setAttr(dataNode+'.'+key+'['+str(i)+']', moduleData[key][i], type='string')


def getModuleDataNode(nspaceTPL):
    if not nspaceTPL.startswith('TPL'):
        nspaceTPL = 'TPL:'+nspaceTPL
    module = namespace.getModuleFromeNspace(nspaceTPL[: -1])
    getNode = mc.ls(nspaceTPL+':data_'+module.lower()+'.isModuleDataNode')[0]
    node = getNode.split('.')[0]
    return node


def getModuleOptions(nspaceTpl):
    attrDump = ['isModuleDataNode', 'moduleType']
    dicAttrs = {}
    dataNode = getModuleDataNode(nspaceTpl)
    lAttrs = mc.listAttr(dataNode, ud=True)
    for attr in lAttrs:
        if not attr in attrDump:
            dicAttrs[attr] = mc.getAttr(dataNode+'.'+attr)
    if 'sidePart' in dicAttrs.keys():
        if dicAttrs['sidePart'] == 'Left':
            dicAttrs['sidePart'] = 'Right'
        elif dicAttrs['sidePart'] == 'Right':
            dicAttrs['sidePart'] = 'Left'
    return dicAttrs
#getModuleOptions('TPL:WORLD:ARM_L_2')


def removeModule(node):
    nspace = namespace.getNspaceFromObj(node)
    if mc.namespace(ex=':'+nspace):
        for node in mc.ls(':'+nspace+':*', dag=True):
            if mc.objExists(node):
                mc.delete(node)
        mc.namespace(removeNamespace=':'+nspace, dnc=True)
    print 'remove :', nspace, 'module'

def reparentModule(lNodes):
    #lNodes = mc.ls(sl=True)
    father = lNodes[-1]
    lNodes.remove(father)
    nspaceDest = namespace.getNspaceFromObj(father)
    for child in lNodes:
        newNspace = namespace.reparentNspace(child, nspaceDest)
        chkCnst = mc.ls(newNspace + ':*.driven')
        for cnst in chkCnst:
            if not mc.objectType(cnst, isa='parentConstraint'):
                chkCnst.remove(cnst)
        driven = mc.listConnections(chkCnst[0])[0] or []
        if driven :
            lCnst = links.getCnstGraph(driven)
            for key in lCnst.keys():
                mc.delete(key)
            namespace.setNspace(newNspace)
            linksLib.relinkModule(father, driven, True)
            namespace.setNspace(':')
            print 'SUCCES:', driven, 'reparented to', father
        else:
            print 'their is no fucking constraint'

#################################SYMETRISATION###########################################################
def buildSymModule(nspaceTpl):
    module = namespace.getModuleFromeNspace(nspaceTpl[: -1]).lower()
    dicOptions = getModuleOptions(nspaceTpl)
    moduleClass = __import__('series.llc.maya.setup.autorig.modules.characters.{}.{}_guide'.format(module, module), globals(), locals(), [''])
    reload(moduleClass)
    moduleAttrs = getattr(moduleClass, '{}Guide'.format(module.capitalize()))
    moduleBuild = moduleAttrs()
    moduleBuild.generate({}, dicOptions, **dicOptions)


#buildSymModule('TPL:WORLD:ARM_L_2')

def buildTplSym(lObj):
    if lObj:
        for obj in lObj :
            nspace = namespace.getNspaceFromObj(obj)
            chkSym = namespace.chkSymNspace(nspace)
            if not chkSym:
                father = getSymTplFather(nspace)
                mc.select(father)
                buildSymModule(nspace)
#buildTplSym(mc.ls(sl=True))

def getTplCtrl(nspace):
    lTpl = []
    lCrv = mc.ls(nspace+':*', type='nurbsCurve')
    for crv in lCrv :
        tpl = mc.listRelatives(crv, p=True)[0]
        if not tpl in lTpl:
            lTpl.append(tpl)
    root = mc.listConnections(nspace+ ':*.driven', s=True, d=False, plugs=False)[0]
    lTpl.append(root)
    return lTpl
#getTplCtrl('TPL:WORLD:SPINE_1:CLAVICLE_L_1:ARM_L_1')


def getSymTplFather(nspace):
    dicParents = {}
    moduleFather = mc.listConnections(nspace+ ':*.driver', s=True, d=True, plugs=False)[0]
    father = namespace.getNodeName(moduleFather)
    symSide = ''
    if len(father.split('_')) == 3:
        if father.endswith('_L'):
            symSide = 'R'
        elif father.endswith('_R'):
            symSide = 'L'
        if father.endswith('_L') or father.endswith('_R'):
            father = father[: -1]
    dicParents['father'] = moduleFather
    nspaceSym = namespace.getNspaceSym(nspace)[: -1]
    nspaceFatherSym = namespace.getNspaceFather(nspaceSym)
    fatherSym = nspaceFatherSym + ':' + father + symSide
    dicParents['fatherSym'] = fatherSym
    return dicParents


# getSymTplFather('TPL:WORLD:SPINE_1:CLAV_L_1:ARM_L_1:SPINE_1:')



def symModuleTpl(lTpl, lTplSym):
    lNodes = [lTpl[0], lTplSym[0]]
    for i in range(0, len(lTpl)):
        tx = mc.getAttr(lTpl[i] + '.tx')
        ty = mc.getAttr(lTpl[i] + '.ty')
        tz = mc.getAttr(lTpl[i] + '.tz')
        if not mc.getAttr(lTplSym[i] + '.tx', lock=True) and not mc.connectionInfo( lTplSym[i] + '.tx', isDestination=True):
            mc.setAttr(lTplSym[i] + '.tx', tx * -1)
        if not mc.getAttr(lTplSym[i] + '.ty', lock=True) and not mc.connectionInfo( lTplSym[i] + '.ty', isDestination=True):
            mc.setAttr(lTplSym[i] + '.ty', ty)
        if not mc.getAttr(lTplSym[i] + '.tz', lock=True) and not mc.connectionInfo( lTplSym[i] + '.tz', isDestination=True):
            mc.setAttr(lTplSym[i] + '.tz', tz)
        rx = mc.getAttr(lTpl[i] + '.rx')
        ry = mc.getAttr(lTpl[i] + '.ry')
        rz = mc.getAttr(lTpl[i] + '.rz')
        if not mc.getAttr(lTplSym[i] + '.rx', lock=True) and not mc.connectionInfo( lTplSym[i] + '.rx', isDestination=True):
            mc.setAttr(lTplSym[i] + '.rx', rx)
        if not mc.getAttr(lTplSym[i] + '.ry', lock=True) and not mc.connectionInfo( lTplSym[i] + '.ry', isDestination=True):
            mc.setAttr(lTplSym[i] + '.ry', ry * -1)
        if not mc.getAttr(lTplSym[i] + '.rz', lock=True) and not mc.connectionInfo( lTplSym[i] + '.rz', isDestination=True):
            mc.setAttr(lTplSym[i] + '.rz', rz * -1)
        sx = mc.getAttr(lTpl[i] + '.sx')
        sy = mc.getAttr(lTpl[i] + '.sy')
        sz = mc.getAttr(lTpl[i] + '.sz')
        if not mc.getAttr(lTplSym[i] + '.sx', lock=True) and not mc.connectionInfo( lTplSym[i] + '.sx', isDestination=True):
            mc.setAttr(lTplSym[i] + '.sx', sx)
        if not mc.getAttr(lTplSym[i] + '.sy', lock=True) and not mc.connectionInfo( lTplSym[i] + '.sy', isDestination=True):
            mc.setAttr(lTplSym[i] + '.sy', sy)
        if not mc.getAttr(lTplSym[i] + '.sz', lock=True) and not mc.connectionInfo( lTplSym[i] + '.sz', isDestination=True):
            mc.setAttr(lTplSym[i] + '.sz', sz)
    return lNodes

def symetrize(lTpl):
    if lTpl:
        for tpl in lTpl:
            nspace = namespace.getNspaceFromObj(tpl)
            trunk = namespace.getNspaceTrunk(nspace)
            branchs = nspace.replace(trunk, '')
            lBranchs = branchs.split(':')
            nspaceSym = trunk
            module = trunk
            for leaf in lBranchs:
                moduleSym = leaf
                module = module + leaf +':'
                if not namespace.getSide(leaf) == '':
                    moduleSym = namespace.getSymModuleHi(leaf)
                nspaceSym = nspaceSym + moduleSym +':'
                nspaceBranch = namespace.getNspaceSym(nspaceSym)
                if not mc.namespace(ex=':'+nspaceSym):
                    nspaceFather = namespace.getNspaceFather(nspaceBranch)
                    dicParents = getSymTplFather(nspaceBranch[: -1])
                    mc.select(':'+dicParents['fatherSym'])
                    buildSymModule(module)
                lTpl = getTplCtrl(nspaceBranch[: -1])
                lTplSym = getTplCtrl(nspaceSym[: -1])
                lNodes = symModuleTpl(lTpl, lTplSym)
                mirorLinkModule(lNodes)
    else:
        print 'travel trought tree'
#symetrize(mc.ls(sl=True))
##########################################################################################end simetrize#########################################
def mirorLinkModule(lNodes):
    if len(lNodes) == 2:
        for node in lNodes:
            if not mc.attributeQuery(naming.tplMirorLink, n=node, ex=True):
                mc.addAttr(node, ln=naming.tplMirorLink, dt='string')
        nspaceTpl = namespace.getNspaceFromObj(lNodes[1])
        nModule = namespace.getNsapceRIG(nspaceTpl)
        mc.setAttr(lNodes[0]+'.'+naming.tplMirorLink, nModule, type='string')
        nspaceTpl = namespace.getNspaceFromObj(lNodes[0])
        nModule = namespace.getNsapceRIG(nspaceTpl)
        mc.setAttr(lNodes[1]+'.'+naming.tplMirorLink, nModule, type='string')
    else:
        print 'select 2 modules plz'




#WIP SIM

def chkSym():
    lModules = mc.ls(sl=True)
    if len(lModules) == 0:
        print 'select a module to symetrise'
    if len(lModules) == 2:
        for module in lModules:
            hiNspace = namespace.getNspaceFromObj(module)
            moduleNspace = hiNspace.split(':')
            chkSymHi = ''
            for nspace in moduleNspace:
                side = namespace.getSide(nspace)
                if side in naming.chkSideLeft:
                    nspace = nspace.split('_')[0] + '_' + naming.dicSide['R'] + '_' + nspace.split('_')[-1]
                elif side in naming.chkSideRight:
                    print ''
                chkSymHi = chkSymHi + nspace + ':'
                print chkSymHi


#chkSym()



