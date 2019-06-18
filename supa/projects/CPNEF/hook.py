import os
import sys
import logging
import traceback
import maya.cmds

# file_path = os.path.join(
#     'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
#     '__init__.py')

# execfile(file_path)

print 'sys.path:'
for path in sys.path:
    print path

try:
    print 'Doing things...'
    # logger = logging.getLogger('HOOK')

    # from supa_python.pipe import tools
    # from supa_python.maya import animation, create_items, references
    # from supa_python.rigging import rig_tools
    # from supa_python.projects.veggi import teeth_visibility_patch

    # reload(tools)
    # reload(animation)
    # reload(create_items)
    # reload(references)
    # reload(rig_tools)
    # reload(teeth_visibility_patch)

    # logger.info('file: {}'.format(__file__))

    # # Update Vray User Attribute ----------------------------------------------
    # tools.update_vray_attr_from_asset()
    # # -------------------------------------------------------------------------

    # # Create BKSN -------------------------------------------------------------
    # mesh_groups = maya.cmds.ls('msh_grp', sn=True)
    # bksn_content = []
    # if mesh_groups:
    #     bksn_content = mesh_groups
    #     amount = len(mesh_groups)
    #     if amount == 1:
    #         logger.info(
    #             "A mesh_group '{}' has been found. Adding it to bksn..."
    #             .format(mesh_groups[0]))
    #     else:
    #         logger.info(
    #             "{} mesh_groups have been found. Adding them to bksn..."
    #             .format(amount))
    # else:
    #     bksn_content = maya.cmds.spaceLocator(n='default_bksn_content')

    # tools.add_to_BKSN(bksn_content)
    # # -------------------------------------------------------------------------

    # # Selection sets ----------------------------------------------------------
    # full_body_anim_set_name = 'full_body_anim_set'
    # anim_set_name = 'anim_set'
    # all_anim_set_name = 'all_anim_set'

    # if maya.cmds.objExists(full_body_anim_set_name):
    #     maya.cmds.rename(full_body_anim_set_name, all_anim_set_name)

    # anim_set = ''
    # if not maya.cmds.objExists(anim_set_name):
    #     # Update anim_set with facial controllers
    #     anim_set = create_items.create_pattern_set(
    #         '*_anim', set_name=anim_set_name,
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    # else:
    #     anim_set = str(anim_set_name)
    # logger.info('Created anim_set: {}'.format(anim_set))

    # all_anim_set = create_items.create_pattern_set(
    #     anim_set, set_name=all_anim_set_name,
    #     remove_name_pattern=None, fill_existing=True, delete_old=False)

    # if maya.cmds.objExists("facial:*"):
    #     # Update anim_set with facial controllers
    #     facial_anim_set = create_items.create_pattern_set(
    #         'facial:*_anim', set_name='facial:anim_set',
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    #     maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    # # -------------------------------------------------------------------------

    # # Animation Curves
    # animation.remove_anim_curves(anim_set_name=all_anim_set_name)
    # # -------------------------------------------------------------------------

    # # Import from Ref ---------------------------------------------------------
    # references.import_references()

    # print ('[HOOK] Applying teeth_visiblity_patch...')
    # teeth_visibility_patch.run()

    # rig_tools.lock_rig()

except Exception:
    traceback.print_exc()

finally:
    print 'hook.py Done.'
