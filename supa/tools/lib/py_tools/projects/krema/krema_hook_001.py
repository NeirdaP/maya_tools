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
    from supa.tools.lib.py_tools.maya import animation, create_items, references
    from supa.tools.lib.py_tools.rigging import clean_scene
    from supa.tools.lib.py_tools.projects.krema import maps, vray_tools

    reload(tools)
    reload(animation)
    reload(create_items)
    reload(references)
    reload(maps)

    logger.info('file: {}'.format(__file__))

    # Update Vray User Attribute
    tools.update_vray_attr_from_asset()

    anim_set_name = 'all_anim_set'
    anim_set = create_items.create_pattern_set(
        '*_anim', set_name=anim_set_name,
        remove_name_pattern=None, fill_existing=True, delete_old=False)

    # Animation Curves
    animation.remove_anim_curves(anim_set_name=anim_set)
    # -------------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    references.import_references()

    # Create BKSN -------------------------------------------------------------
    mesh_groups = maya.cmds.ls('msh_grp', sn=True)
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

    maps.assign_proper_map()

    clean_scene.clean_scene()

    # Hide cube_msh
    maya.cmds.setAttr('cube_msh.v', 0)

    maya.cmds.setAttr('c_mouth_anim_ADL.input2', 60)

    # Vray Tools
    vray_tools.initialize()
    vray_tools.setup_shd()

except Exception:
    traceback.print_exc()
