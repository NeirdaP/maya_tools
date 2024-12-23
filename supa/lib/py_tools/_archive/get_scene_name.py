import smks_core.maya.files.file_paths


def get_scene_name(queried_part):
    import os
    import get_scene_full_path

    debug = 0

    scene_full_path = smks_core.maya.files.file_paths.get_scene_full_path()
    print('scene_full_path: ' + scene_full_path)

    scene_path, scene_name = os.path.split(scene_full_path)
    if queried_part == 'name':
        return scene_name
    elif queried_part == 'path':
        return scene_path
    else:
        if debug:
            print('Unrecognized scene name part queried')
        return None
