'''
functions to operate on transforms
transform in rbLib.utils
'''

import pymel.core as pm

def add_offset_group(obj, suffix = 'off'):

	'''
	add offset to given transform

	obj : str or nt.Transform, object to add the transform to
	return : nt.Transform
	'''
    
	obj = pm.PyNode(obj)
	off = pm.group(n = '%s_%s'%(obj.name(), suffix), em=1, w=1)
	obj_parent = obj.getParent()
	pm.matchTransform(off, obj)
	pm.parent(obj, off)
	obj.resetFromRestPosition()
	pm.parent(off, obj_parent)

	return off