import maya.cmds


def get_scene_image_planes(shape_only=False):
    image_plane_shapes = maya.cmds.ls(type='imagePlane')
    if shape_only:
        return image_plane_shapes
    else:
        image_plane_transforms = []
        for shape in image_plane_shapes:
            transform = maya.cmds.listRelatives(shape, parent=True)[0]
            image_plane_transforms.append(transform)
        return image_plane_transforms


def get_scene_cameras(shape_only=False):
    camera_shapes = maya.cmds.ls(type='camera')
    if shape_only:
        return camera_shapes
    else:
        camera_transforms = []
        for shape in camera_shapes:
            transform = maya.cmds.listRelatives(shape, parent=True)[0]
            camera_transforms.append(transform)
        return camera_transforms
