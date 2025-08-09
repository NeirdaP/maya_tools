'''
control_shapes in rbLib.rig

bank of different shapes for controls
'''

import pymel.core as pm


def _print_shape_function(obj, function_name = 'shape'):

	obj = pm.PyNode(obj)
	shapes = obj.getShapes()

	shape_number = len(shapes)

	# get cvs positions from object

	cvs_pos_list = []
	for shape in shapes:
		cvs_pos_list.append(shape.getCVs())

	# print function

	print 'def %s():\n\n'%function_name
	print '	# Data created with _print_shape_function in rbLib.rig.control_shapes\n'
	print '	# get shape(s) data\n'
	print '	shapes_cvs_pos = []\n'

	for i, cvs_pos in enumerate(cvs_pos_list):

		if shape_number <= 1:
			for cv_pos in cvs_pos:

				print '	shapes_cvs_pos.append(%s)'%cv_pos
		else :
			print '	# SHAPE %d\n'%(i+1)
			print '	shape%d_cvs_pos = []\n'%(i+1)
			for cv_pos in cvs_pos:

				print '	shape%d_cvs_pos.append(%s)'%(i+1, cv_pos)

			print '\n	shapes_cvs_pos.append(shape%d_cvs_pos)\n'%(i+1)

	print '	# create control\n'
	print '	ctrl = pm.group(em = 1, w = 1)\n'
	print '	for shape_cvs_pos in shapes_cvs_pos:\n'
	print '		temp_ctrl = pm.curve(p=shape_cvs_pos)'
	print '		pm.parent(temp_ctrl.getShape(), ctrl, s = 1, r = 1)'
	print '		pm.delete(temp_ctrl)\n'
	print '	pm.select(cl=1)\n\n'
	print '	return ctrl'



def circle(self, name='new', normal=(1, 0, 0), radius=1.0):

        ctrl = pm.circle(name=name, nr=normal, r=radius, ch = 0)

def cogwheel(normal = 'z', scale = [1, 1, 1]):

    normalDict = {'x' : [0,0,90], 'y' : [0,0,0], 'z' : [90,0,0]}

    pos = []
    pos.append((0.000000, 0.000000, -0.994522))
    pos.append((-0.104528, 0.000000, -0.994522))
    pos.append((-0.169796, 0.000000, -0.798829))
    pos.append((-0.332172, 0.000000, -0.746070))
    pos.append((-0.500000, 0.000000, -0.866025))
    pos.append((-0.669131, 0.000000, -0.743145))
    pos.append((-0.606908, 0.000000, -0.546463))
    pos.append((-0.707262, 0.000000, -0.408338))
    pos.append((-0.913545, 0.000000, -0.406737))
    pos.append((-0.978148, 0.000000, -0.207912))
    pos.append((-0.812202, 0.000000, -0.085366))
    pos.append((-0.812202, -0.000000, 0.085366))
    pos.append((-0.978148, -0.000000, 0.207912))
    pos.append((-0.913545, -0.000000, 0.406737))
    pos.append((-0.707262, -0.000000, 0.408338))
    pos.append((-0.606908, -0.000000, 0.546463))
    pos.append((-0.669131, -0.000000, 0.743145))
    pos.append((-0.500000, -0.000000, 0.866025))
    pos.append((-0.332172, -0.000000, 0.746070))
    pos.append((-0.169796, -0.000000, 0.798829))
    pos.append((-0.104528, -0.000000, 0.994522))
    pos.append((0.104528, -0.000000, 0.994522))
    pos.append((0.169796, -0.000000, 0.798829))
    pos.append((0.332172, -0.000000, 0.746070))
    pos.append((0.500000, -0.000000, 0.866025))
    pos.append((0.669131, -0.000000, 0.743145))
    pos.append((0.606908, -0.000000, 0.546463))
    pos.append((0.707262, -0.000000, 0.408338))
    pos.append((0.913545, -0.000000, 0.406737))
    pos.append((0.978148, -0.000000, 0.207912))
    pos.append((0.812202, -0.000000, 0.085366))
    pos.append((0.812202, 0.000000, -0.085366))
    pos.append((0.978148, 0.000000, -0.207912))
    pos.append((0.913545, 0.000000, -0.406737))
    pos.append((0.707262, 0.000000, -0.408338))
    pos.append((0.606908, 0.000000, -0.546463))
    pos.append((0.669131, 0.000000, -0.743145))
    pos.append((0.500000, 0.000000, -0.866025))
    pos.append((0.332172, 0.000000, -0.746070))
    pos.append((0.169796, 0.000000, -0.798829))
    pos.append((0.104528, 0.000000, -0.994522))
    pos.append((0.000000, 0.000000, -0.994522))

    circ = circle(normal = normal, scale = [0.4, 0.4, 0.4])
    ctrl = mc.curve(d = 1, p = pos)

    mc.xform(ctrl, ro = normalDict[normal])
    mc.makeIdentity(ctrl, a = 1)
    mc.parent(mc.listRelatives(circ, s = 1), ctrl, add = 1, s = 1)
    mc.delete(circ)

    shape.scale(ctrl, scale)
    shape.fixNames(ctrl)

    return ctrl
		

