__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import dag, attributes
import os, json
import maya.cmds as mc
import maya.mel as mel
import maya.OpenMaya as om
import maya.OpenMayaAnim as oma


class SkinCluster(object):
    """ skincluster class """

    def __init__(self, name):
        if mc.objExists(name) and mc.nodeType(name) == 'skinCluster':
            self.name = name
            self.geometry = self.get_geometry()
            self.skinFn = self.get_MFnSkincluster()
            self.influences = self.get_influences()
            self.influencesId = self.get_influencesId()
            self.weights = self.get_weights()
        else:
            raise ValueError('[ReM_liTools][SkinCluster] - object given isn\'t a skincluster')

    def rename_skin(self, **kwargs):
        """ rename skincluster """
        # init
        name = ReM_core.getKwargs(kwargs, 'name', 'n', '')
        if name:
            self.name = mc.rename(self.name, name)
        else:
            self.name = mc.rename(self.name, 'sknclst_' + ReM_core.remove_prefixe(self.geometry))
        return self.name

    def get_MFnSkincluster(self):
        """ get skin as MFn """
        mList = om.MSelectionList()
        mList.add(self.name)
        skinNode = om.MObject()
        mList.getDependNode(0, skinNode)
        return oma.MFnSkinCluster(skinNode)

    def get_geometry(self):
        """ get geometry """
        shape = mc.skinCluster(self.name, q=True, g=True)[0]
        return mc.listRelatives(shape, p=True)[0]

    def get_influences(self):
        """ get skincluster influences """
        mDag = om.MDagPathArray()
        self.skinFn.influenceObjects(mDag)
        influences = []
        for x in xrange(mDag.length()):
            influences.append(mDag[x].partialPathName())
        return influences

    def get_influenceId(self, influence):
        """ get influence index """
        return self.influencesId[self.influences.index(influence)]

    def get_influencesId(self):
        """ get skincluster influences index """
        mDag = om.MDagPathArray()
        self.skinFn.influenceObjects(mDag)
        influencesId = {}
        for x in xrange(mDag.length()):
            infId = int(self.skinFn.indexForInfluenceObject(mDag[x]))
            influencesId[infId] = x
        return influencesId

    def add_influences(self, *influences):
        """ add influence to skincluster """
        influences = ReM_core.convertToList(influences)
        for inf in influences:
            if inf not in self.influences:
                mc.skinCluster(self.name, e=True, ai=inf, dr=4, lw=True, wt=0)
                mc.skinCluster(self.name, e=True, inf=inf, lw=False)
        self.influences = self.get_influences()
        self.influencesId = self.get_influencesId()

    def remove_influences(self, *influences):
        """ remove influence from skincluster """
        influences = ReM_core.convertToList(influences)
        for inf in influences:
            if inf in self.influences:
                mc.skinCluster(self.name, e=True, ri=inf)
        self.normalize_weights()
        self.influences = self.get_influences()
        self.influencesId = self.get_influencesId()

    def get_weight(self, influence, vertex):
        """ get the weight for a given influence and a given vertex """
        return mc.skinPercent(self.name, vertex, q=True, t=influence)

    def get_weights(self):
        """ Returns a dict of skincluster's weights.
        {vtx index:{influenceIndex: influenceWeight, influenceIndex: influenceWeight}}
        """
        weightListPlug = self.skinFn.findPlug('weightList')
        weightPlug = self.skinFn.findPlug('weights')
        weightListAttr = weightListPlug.attribute()
        weightAttr = weightPlug.attribute()
        weightInfluenceId = om.MIntArray()
        weights = {}
        for plug in xrange(weightListPlug.numElements()):
            tmpWeights = {}
            weightPlug.selectAncestorLogicalIndex(plug, weightListAttr)
            weightPlug.getExistingArrayAttributeIndices(weightInfluenceId)
            influencePlug = om.MPlug(weightPlug)
            for index in weightInfluenceId:
                influencePlug.selectAncestorLogicalIndex(index, weightAttr)
                try:
                    tmpWeights[self.influencesId[index]] = influencePlug.asDouble()
                except:
                    pass
            weights[plug] = tmpWeights
        return weights

    def set_weights(self, weights):
        """ set weights """
        # unlock influences
        lock_state = []
        for inf in self.influences:
            lock_state.append(mc.getAttr(inf + '.liw'))
            mc.setAttr(inf + '.liw', 0)
        # normalize needs turned off for the prune to work
        skinNorm = mc.getAttr(self.name + '.normalizeWeights')
        if skinNorm != 0:
            mc.setAttr(self.name + '.normalizeWeights', 0)
        mc.skinPercent(self.name, self.geometry, nrm=False, prw=100)
        # restore normalize setting
        if skinNorm != 0:
            mc.setAttr(self.name + '.normalizeWeights', skinNorm)
        # set weights
        for vertex, weightsData in weights.items():
            weightListAttr = '{0}.weightList[{1}]'.format(self.name, vertex)
            for index, value in weightsData.items():
                inf_index = [key for key, val in self.influencesId.iteritems() if val == index][0]
                weightAttr = '.weights[{0}]'.format(inf_index)
                mc.setAttr(weightListAttr + weightAttr, value)
        # lock influences
        for x, inf in enumerate(self.influences):
            mc.setAttr(inf + '.liw', lock_state[x])
        # update weights
        self.weights = weights

    def transfer_weights(self, *influences):
        """
        transfer weights by another
        :type influences: two influence or tuple, (from influence, to influence)
        """
        # if only two influences
        if not ReM_core.isIterable(influences[0]) and len(influences) == 2:
            influences = [influences]
        # check if new influence are in skin and get ids
        inf_ids = []
        for inf in influences:
            if not len(inf) == 2:
                mc.warning('[Skincluster][replace_influence] ---> bad arguments')
                return
            if not inf[1] in self.influences:
                self.add_influences(inf[1])
            inf_ids.append((self.influences.index(inf[0]), self.influences.index(inf[1])))
        # replace ids in weights
        new_weights = {}
        for vertex, weightData in self.weights.items():
            new_weights[vertex] = {}
            for inf, weight in weightData.items():
                for infId in inf_ids:
                    if inf == infId[0]:
                        if infId[1] in weightData:
                            weight += weightData[infId[1]]
                        inf = infId[1]
                if inf not in new_weights[vertex]:
                    new_weights[vertex][inf] = weight
        self.set_weights(new_weights)

    def normalize_weights(self):
        """ normalize weights """
        mc.skinPercent(self.name, nrm=True)

    def reset_skin(self):
        """ reset skincluster """
        for inf in self.influences:
            all_inputs = mc.listConnections(inf + '.worldMatrix[0]', type='skinCluster', p=True)
            inConn = [i for i in all_inputs if i.split('.')[0] == self.name][0]
            index = inConn[inConn.index('[') + 1:-1]
            worldInverseMatrix = mc.getAttr(inf + '.worldInverseMatrix')
            mc.setAttr('{0}.bindPreMatrix[{1}]'.format(self.name, index), type='matrix', *worldInverseMatrix)

    def copy_skin(self, *geometries):
        """ copy skin from geometry to another """
        # init
        geometries = ReM_core.convertToList(geometries)
        # copy skin
        max_inf = mc.getAttr('{0}.mi'.format(self.name))
        max_inf_bool = mc.getAttr('{0}.mmi'.format(self.name))
        for geo in geometries:
            name = 'sknclst_' + ReM_core.remove_prefixe(geo)
            skin = mc.skinCluster(geo, self.influences, mi=max_inf, omi=max_inf_bool, tsb=True, n=name)[0]
            mc.copySkinWeights(geo, ds=skin, ss=self.name, nm=True, nr=True, sa='closestPoint', ia='oneToOne')
        mc.select(geometries)

    def lock_influences(self, *influences, **kwargs):
        """ toggle lock influences """
        # init
        influences = ReM_core.convertToList(influences)
        toggle = ReM_core.getKwargs(kwargs, 'toggle', 't', False)
        lock_all = ReM_core.getKwargs(kwargs, 'lock_all', 'l', False)
        unlock_all = ReM_core.getKwargs(kwargs, 'unlock_all', 'u', False)
        # lock or unlock influences
        if lock_all and unlock_all:
            mc.warning('[Skincluster][lock_influences] ---> lock and unlock can\'t be True together')
        if lock_all or unlock_all and toggle:
            mc.warning('[Skincluster][lock_influences] ---> lock or unlock and toggle can\'t be True together')
        if lock_all:
            for inf in self.influences:
                mc.setAttr(inf + '.liw', 1)
            mel.eval('artAttrSkinSetPaintMode 1;')
            return
        if unlock_all:
            for inf in self.influences:
                mc.setAttr(inf + '.liw', 0)
            mel.eval('artAttrSkinSetPaintMode 1;')
            return
        if toggle:
            if mc.getAttr(self.influences[0] + '.liw') == 0:
                state = 1
            else:
                state = 0
            for inf in self.influences:
                mc.setAttr(inf + '.liw', state)
            mel.eval('artAttrSkinSetPaintMode 1;')
            return
        if influences:
            if mc.getAttr(influences[0] + '.liw') == 0:
                value = 1
            else:
                value = 0
            for inf in influences:
                mc.setAttr(inf + '.liw', value)
            mel.eval('artAttrSkinSetPaintMode 1;')

    def save_skin(self, path, name):
        """ save skin """
        # init
        f = os.path.join(path + '/', name + '.weights')
        skin_data = {
            'mesh': self.geometry,
            'skincluster':
                {'name': self.name, 'geometry': self.geometry, 'influences': self.influences,
                 'influencesId': self.influencesId, 'weights': self.weights}}
        # check if file exist
        if os.path.isfile(f):
            message = name + '.weights already exist, overwrite ???'
            result = mc.confirmDialog(t='Overwrite', m=message, b=['Yes', 'No'], db='Yes', cb='No', ds='No')
            if result == 'No':
                return
        # read json
        f = open(f, 'r+')
        with open(f) as json_file:
            data = json.load(json_file)
        # update data
        data['mesh'] = skin_data['mesh']
        data['skincluster'] = skin_data['skincluster']
        # write file
        if isinstance(data, dict):
            res = []
            for key1 in sorted(data, key=lambda x: str(x)):
                if isinstance(data[key1], dict):
                    temp = ' ' * 4 + json.dumps(key1, ensure_ascii=False) + ': \n'
                    for num, key2 in enumerate(data[key1]):
                        temp += ' ' * 8 + json.dumps(key2, ensure_ascii=False) + ': '
                        if num == len(data[key1])-1:
                            temp += json.dumps(data[key1][key2], ensure_ascii=False) + '\n'
                        else:
                            temp += json.dumps(data[key1][key2], ensure_ascii=False) + ',\n'
                else:
                    temp = ' ' * 4 + json.dumps(key1, ensure_ascii=False) + ': '
                    temp += json.dumps(data[key1], ensure_ascii=False)
                res.append(temp)
            data = '{\n' + ',\n'.join(res) + '}'
        else:
            data = json.dumps(data, ensure_ascii=False)
        f.write(data)
        f.close()

    def makeLocal(self, **kwargs):
        """ make skincluster local with bindPreMatrix
        :return:
        """
        # init
        create_bpm = ReM_core.getKwargs(kwargs, 'createBpm', 'bpm', True)
        # make local skinCluster
        if create_bpm:
            # create bpm_group
            parent = mc.listRelatives(self.geometry, p=True)[0]
            bpm_group = ReM_core.setName(self.geometry, p='bpms', it=False)
            if not mc.objExists(bpm_group):
                bpm_group = dag.createTransform(parent, a='pivot', p='node', n=bpm_group)
            dag.lockChannels(bpm_group)
            # create bpm_joints
            bpm_joints = []
            for j in self.influences:
                bpm_joint = ReM_core.setName(j, p='bpm', it=False)
                if not mc.objExists(bpm_joint):
                    bpm_joint = mc.duplicate(j, n=bpm_joint, po=True)
                if not mc.listRelatives(bpm_joint, p=True)[0] == bpm_group:
                    print bpm_joint, bpm_group
                    bpm_joint = mc.parent(bpm_joint, bpm_group)[0]
                dag.lockChannels(bpm_joint)
                bpm_joints.append(bpm_joint)
            # connect bpm_joints to skinCluster
            for i, n in enumerate(bpm_joints):
                index = self.influencesId[i]
                if not mc.isConnected(n + '.worldInverseMatrix', '{0}.bindPreMatrix[{1}]'.format(self.name, index)):
                    mc.connectAttr(n + '.worldInverseMatrix', '{0}.bindPreMatrix[{1}]'.format(self.name, index), f = True)
            # connect geoMatrix
            if not mc.isConnected(self.geometry + '.worldMatrix[0]', self.name + '.geomMatrix'):
                mc.connectAttr(self.geometry + '.worldMatrix[0]', self.name + '.geomMatrix', f = True)
        else:
            for i, n in enumerate(self.influences):
                index = self.influencesId[i]
                if not mc.isConnected(n + '.parentInverseMatrix', '{0}.bindPreMatrix[{1}]'.format(self.name, index)):
                    mc.connectAttr(n + '.parentInverseMatrix', '{0}.bindPreMatrix[{1}]'.format(self.name, index), f = True)




def label_joints(*nodes):
    """ label joints for a good mirror """
    # args and kwargs
    joints = ReM_core.convertToList(nodes)
    # label joints
    for jnt in joints:
        name = ReM_core.getBaseName(jnt)
        side = ReM_core.getSide(jnt)
        if side == '_L':
            mc.setAttr(jnt + '.side', 1)
        elif side == '_R':
            mc.setAttr(jnt + '.side', 2)
        else:
            mc.setAttr(jnt + '.side', 0)
        # set labels
        if mc.getAttr(jnt + '.type') == 0 or mc.getAttr(jnt + '.type') == 18:
            mc.setAttr(jnt + '.type', 18)
            mc.setAttr(jnt + '.otherType', name, type='string')


def lockJoints(selection):
    """ lock skin joints for selected mesh """
    for node in selection:
        # get skin and joints
        skin = attributes.getConnection(node, 'skinCluster')
        joints = mc.skinCluster(skin, q=True, inf=True)
        if (mc.getAttr('{}.liw'.format(joints[0]))) == 0:
            val = 1
        else:
            val = 0
        for joint in joints:
            mc.setAttr('{}.liw'.format(joint), val)
        mel.eval('artAttrSkinSetPaintMode 1;')


def findMirroredVertex(vertex, axis=0):
    """ find mirrored vertex """
    # init
    tol = 0.01
    mirroredVertex = []
    # check mesh
    if len(mc.ls(hl=True)) > 1:
        print 'Selected vertices must lie on the same mesh!'
        return
    mesh = mc.ls(hl=True)[0]
    allVertex = mc.ls('{0}.vtx[*]'.format(mesh), fl=True)
    # get all vertex positions
    pos = [mc.xform(v, q=True, ws=True, t=True) for v in allVertex]
    vertexPos = zip(allVertex, pos)
    # get axis
    intAxis1 = axis
    intAxis2 = (intAxis1 + 1) % 3
    intAxis3 = (intAxis1 + 2) % 3
    # get mirroredVertex
    for v in vertex:
        pos = mc.xform(v, q=True, ws=True, t=True)
        if abs(pos[intAxis1]) < tol:
            mirroredVertex.append(v)
        for v in vertexPos:
            if v[0] != v[0]:
                if abs(-pos[intAxis1] - v[1][intAxis1]) < tol:
                    if abs(pos[intAxis2] - v[1][intAxis2]) < tol:
                        if abs(pos[intAxis3] - v[1][intAxis3]) < tol:
                            mirroredVertex.append(v[0])
    # return mirror vertex
    return mirroredVertex
