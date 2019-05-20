import os
import sys
import logging
import traceback
import maya.cmds

file_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
    '__init__.py')
execfile(file_path)

print 'sys.path:'
for path in sys.path:
    print path

try:
    logger = logging.getLogger('HOOK')

    from supa.tools.lib.py_tools.pipe import tools
    from supa.tools.lib.py_tools.maya import cameras
    from supa.tools.lib.py_tools.maya import animation
    from supa.tools.lib.py_tools.maya import scene
    from supa.tools.lib.py_tools.projects.entomon import restore_sprite_atlas_path
    from supa.tools.lib.py_tools.projects.entomon import disable_dynamics

    # from update_face_atlas_infos import update_face_atlas_infos

    reload(tools)
    reload(restore_sprite_atlas_path)
    reload(disable_dynamics)
    reload(cameras)
    reload(animation)
    reload(scene)

    logger.info('file: {}'.format(__file__))

    # Clean Image Planes
    image_planes = cameras.get_scene_image_planes()
    logger.info("Deleting '{}' image plane.".format(len(image_planes)))
    maya.cmds.delete(image_planes)
    # -------------------------------------------------------------------------

    # Clean Cameras
    cameras = cameras.get_scene_cameras()
    for camera in cameras:
        logger.info("setting '{}' camera's visiblity to 0".format(camera))
        maya.cmds.setAttr('{}.v'.format(camera), 0)
    # -------------------------------------------------------------------------

    # Remove Dynamics
    disable_dynamics.disable_dynamics()
    # -------------------------------------------------------------------------

    # Animation Curves
    animation.remove_anim_curves(anim_set_name='control_set')
    # -------------------------------------------------------------------------

    # Create BKSN -------------------------------------------------------------
    mesh_groups = maya.cmds.ls('msh_grp', 'Geometry', sn=True)
    bksn_content = []
    if mesh_groups:
        bksn_content = mesh_groups
        amount = len(mesh_groups)
        if amount == 1:
            logger.info(
                "A mesh_group '{}' has been found. Adding it to bksn..."
                .format(mesh_groups[0]))
        else:
            logger.info(
                "{} mesh_groups have been found. Adding them to bksn..."
                .format(amount))

    else:
        bksn_content = maya.cmds.spaceLocator(n='default_bksn_content')

    tools.add_to_BKSN(bksn_content)
    # -------------------------------------------------------------------------

    # Lock Joints -------------------------------------------------------------
    from supa.tools.lib.py_tools.maya import attributes
    reload(attributes)

    joints = maya.cmds.ls('FK*_?', type='joint', sn=True)
    set_members = maya.cmds.sets('control_set', q=True)
    logger.info('joints: {}'.format(joints))
    logger.info('set_members: {}'.format(set_members))

    SPACE = ' ' * 4
    for jnt in joints:
        print '{}- {}'.format(SPACE, jnt)
        if jnt not in set_members:
            for attr in ('t', 'r', 's'):
                for axis in ('x', 'y', 'z'):
                    attr_name = '{}.{}{}'.format(jnt, attr, axis)
                    logger.info('{}- {}'.format(SPACE * 2, attr_name))
                    attributes.lock_attributes((attr_name,))
    # -------------------------------------------------------------------------

    # Restore sprite atlas path -----------------------------------------------
    restore_sprite_atlas_path.run()
    # -------------------------------------------------------------------------

    # # Test ------------------------------------------------------------------
    # test = 0
    # if test:
    #     maya.cmds.group(em=True, n='Hook Applyied')
    # # -----------------------------------------------------------------------

    # update_face_atlas_infos()
    print('\n{0}Hook Finished{0}'.format('-' * 79))

except Exception:
    traceback.print_exc()
