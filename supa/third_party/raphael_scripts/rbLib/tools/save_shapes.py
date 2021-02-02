'''
save_shapes in rbLib.rig

functions to save and load shapes
'''
import xml.etree.ElementTree as ET
import pymel.core as pm
import ast

def save(file_path, obj_list = []):


	data = ET.Element('SHAPES_DATA')

	for obj in obj_list:

		obj = pm.PyNode(obj)
		obj_ove = obj.ove.get()
		obj_ovc = obj.ovc.get()
		transform_elem = ET.SubElement(data, 'TRANSFORM')

		transform_elem.set('name', obj.name())
		transform_elem.set('ove', str(obj_ove))
		transform_elem.set('ovc', str(obj_ovc))

		shapes = obj.getShapes()
		
		for shape in shapes:

			shape_elem = ET.SubElement(transform_elem, 'SHAPE')
			ove = shape.ove.get()
			ovc = shape.ovc.get()

			shape_elem.set('name', shape.name())
			shape_elem.set('ove', str(ove))
			shape_elem.set('ovc', str(ovc))

			
			cvs_pos_list = []
			cvs_num = shape.numCVs()

			for i in range(cvs_num):

				cv_pos = shape.getCV(i, space='world')
				cvs_pos_list.append((cv_pos.x, cv_pos.y, cv_pos.z))

			shape_elem.set('cvs_pos', str(cvs_pos_list))

	mydata = ET.tostring(data)

	myfile = open(file_path, 'w')
	myfile.write(mydata)



def load(file_path, obj_list = []):

	data = ET.parse(file_path)
	root = data.getroot()

	shapes = []

	for obj in obj_list:
		obj = pm.PyNode(obj)
		for shape in obj.getShapes():
			shapes.append(shape.name())

	for transform_elem in root:
		transform_name = transform_elem.attrib['name']
		if not transform_name in obj_list:

			pm.warning('# transform "%s" not found, skipped'%transform_name)

			continue

		transform_ove = ast.literal_eval(transform_elem.attrib['ove'])
		transform_ovc = ast.literal_eval(transform_elem.attrib['ovc'])
		py_transform = pm.PyNode(transform_name)
		py_transform.ove.set(transform_ove)
		py_transform.ovc.set(transform_ovc)

		for shape_elem in transform_elem:

			shape_name = shape_elem.attrib['name']

			if not shape_name in shapes:

				pm.warning('# shape "%s" under transform "%s" not found, skipped'%(shape_name, transform_name))

				continue

			shape_ove = ast.literal_eval(shape_elem.attrib['ove'])
			shape_ovc = ast.literal_eval(shape_elem.attrib['ovc'])

			py_shape = pm.PyNode(shape_name)
			py_shape.ove.set(shape_ove)
			py_shape.ovc.set(shape_ovc)


			cv_pos_list = ast.literal_eval(shape_elem.attrib['cvs_pos'])


			for i, cv_pos in enumerate(cv_pos_list):
				py_shape.setCV(i, cv_pos, space='world')
				py_shape.updateCurve()
			


