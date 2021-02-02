'''
functions to operate on files
'''

import os
import pymel.core as pm


def get_scene_name(path = '', keep_extension = False):

	scene_path = pm.system.sceneName()
	scene_name = os.path.basename(scene_path)

	if not keep_extension:
		scene_name = os.path.splitext(scene_name)[0]

	return scene_name

