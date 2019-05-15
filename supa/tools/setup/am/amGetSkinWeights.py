import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import maya.cmds as cmds
import maya.mel as mel

# poly mesh and skinCluster name
shapeName = 'pSphere1'
clusterName = 'skinCluster1'

# get the MFnSkinCluster for clusterName
selList = OpenMaya.MSelectionList()
selList.add(clusterName)
clusterNode = OpenMaya.MObject()
selList.getDependNode(0, clusterNode)
skinFn = OpenMayaAnim.MFnSkinCluster(clusterNode)

# get the MDagPath for all influence
infDags = OpenMaya.MDagPathArray()
skinFn.influenceObjects(infDags)

# create a dictionary whose key is the MPlug indice id and 
# whose value is the influence list id
infIds = {}
infs = []
for x in xrange(infDags.length()):
	infPath = infDags[x].fullPathName()
	infId = int(skinFn.indexForInfluenceObject(infDags[x]))
	infIds[infId] = x
	infs.append(infPath)

# get the MPlug for the weightList and weights attributes
wlPlug = skinFn.findPlug('weightList')
wPlug = skinFn.findPlug('weights')
wlAttr = wlPlug.attribute()
wAttr = wPlug.attribute()
wInfIds = OpenMaya.MIntArray()

# the weights are stored in dictionary, the key is the vertId, 
# the value is another dictionary whose key is the influence id and 
# value is the weight for that influence
weights = {}
for vId in xrange(wlPlug.numElements()):
	vWeights = {}
	# tell the weights attribute which vertex id it represents
	wPlug.selectAncestorLogicalIndex(vId, wlAttr)
	
	# get the indice of all non-zero weights for this vert
	wPlug.getExistingArrayAttributeIndices(wInfIds)

	# create a copy of the current wPlug
	infPlug = OpenMaya.MPlug(wPlug)
	for infId in wInfIds:
		# tell the infPlug it represents the current influence id
		infPlug.selectAncestorLogicalIndex(infId, wAttr)
		
		# add this influence and its weight to this verts weights
		try:
			vWeights[infIds[infId]] = infPlug.asDouble()
		except KeyError:
			# assumes a removed influence
			pass
	weights[vId] = vWeights



# unlock influences used by skincluster
for inf in infs:
	cmds.setAttr('%s.liw' % inf)

# normalize needs turned off for the prune to work
skinNorm = cmds.getAttr('%s.normalizeWeights' % clusterName)
if skinNorm != 0:
	cmds.setAttr('%s.normalizeWeights' % clusterName, 0)
cmds.skinPercent(clusterName, shapeName, nrm=False, prw=100)

# restore normalize setting
if skinNorm != 0:
	cmds.setAttr('%s.normalizeWeights' % clusterName, skinNorm)




for vertId, weightData in weights.items():
	wlAttr = '%s.weightList[%s]' % (clusterName, vertId)
	for infId, infValue in weightData.items():
		wAttr = '.weights[%s]' % infId
		cmds.setAttr(wlAttr + wAttr, infValue)