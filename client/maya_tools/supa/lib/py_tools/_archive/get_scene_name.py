from smks_core.src.maya.files.file_paths import get_scene_full_path


def get_scene_name(queried_part):
    import os

    debug = 0

    scene_full_path = get_scene_full_path()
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
