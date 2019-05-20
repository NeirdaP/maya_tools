

def get_shapes(item):
	'''
	get item's shapes
	'''
	import maya.cmds as cmds

	shapes = cmds.listRelatives(item, c=True, s=True)
	return shapes