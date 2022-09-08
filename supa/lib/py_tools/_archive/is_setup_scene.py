'''


'''

def is_setup_scene():
	from . import get_scene_name

	scene_name = get_scene_name.get_scene_name('name')
	print('scene_name '+scene_name)
	return scene_name.endswith('_setup.ma')
