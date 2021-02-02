'''
functions to operate on meshes
'''

import pymel.core as pm

def get_deformed_shape(mesh):
	
	'''
	get the shape deformed by a skincluster or deformer, returns None if not deformed

	mesh : str or PyMesh, mesh to get the shape from
	'''
	
	mesh = pm.PyNode(mesh)
	shapes = mesh.getShapes()
	deformed_shape = None
	for shape in shapes:

		attr_list = pm.listHistory(shape, allConnections=True)

		if len(attr_list)>1 : deformed_shape = shape

	return deformed_shape
			