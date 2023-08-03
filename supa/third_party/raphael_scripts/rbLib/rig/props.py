

import pymel.core as pm
from .. utils import transform


def actorize(obj):

	# get PyNode of obj
	obj = pm.PyNode(obj)

	cls = pm.cluster(sel)
	name = remove_namespace(sel[0].name())
	ctrl = pm.circle(name=name, normal=(0, 1, 0), radius=75)[0]
	jnt = pm.joint(n=name + '_jnt', radius=20)
	pm.matchTransform(ctrl, cls)
	off = offset(ctrl)
	pm.delete(cls)
	
	for obj in sel:

		pm.skinCluster(jnt, obj)
