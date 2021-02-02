import pymel.core as pm


def get_pymel_node(obj):

	pymel_node = pm.ls(obj)

	if not len(pymel_node) == 1:
		pm.error("# object '%s' is not unique")

	else if pymel_node is None:
		pm.error("# object '%s' does not exists")

	else:
		return pymel_node[0]


import pymel.core as pm

sel = pm.ls(sl=1)

cls = pm.cluster(sel)
name = remove_namespace(sel[0].name())
ctrl = pm.circle(name = name, normal = (0,1,0), radius = 75)[0]
jnt = pm.joint(n = name + '_jnt', radius = 20)
pm.matchTransform(ctrl, cls)
off = offset(ctrl)
pm.delete(cls)
for obj in sel:
    
    pm.skinCluster(jnt, obj)




def offset(obj):
    
    off = pm.group(n = str(obj) + '_null', em=1, w=1)
    pm.matchTransform(off, obj)
    pm.parent(obj, off)
    obj.t.set(0,0,0)
    obj.r.set(0,0,0)
    return off
    
def remove_namespace(obj):
    
    return obj.split(':')[-1]






