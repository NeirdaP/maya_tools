

import pymel.core as pm
from . import node


def get_joint_hierarchy(root_jnt):

	'''
	list all joints under given joint
	'''

	root_jnt = node.get_pymel_node(root_jnt)

	print root_jnt
	print type(root_jnt)
	#all_joints = root_jnt.getChildren()
	#print all_joints

