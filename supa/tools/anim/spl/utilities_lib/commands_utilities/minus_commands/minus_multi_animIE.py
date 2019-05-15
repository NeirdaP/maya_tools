import sys

sys.path.insert(0, r'M:\KABARET_PROJECTS\MINUS\SYSTEM\TOOLS\SETUP\SCRIPTS\python\utilities_lib\commands_utilities\anim_importExport')

import anim_export
reload(anim_export)

import getpass
import maya.cmds

def export_coxes_pose(filepath=''):
    balise = '[SPL - Custom]'

    sn = maya.cmds.file(q=True, sn=True)
    all_anim_set = maya.cmds.ls('*:*:*:*:anim_set')
    all_constrols_set = maya.cmds.ls('*:*:*:*:controls_set')
    all_set = all_anim_set + all_constrols_set

    print '\n'
    print '%s SCENE  :  %s' % (balise, sn)
    print '%s Found  %s  characters' % (balise, len(all_anim_set))

    parts_1 = sn.split('/')
    parts_2 = parts_1[-1].split('=')
    parts_3 = []
    if len(parts_2) == 1:
        parts_3 = parts_2[0].split('-')
    elif len(parts_2) > 1:
        parts_3 = parts_2[1].split('-')

    if not filepath:
        filepath = 'E:/System/profiles/%s/Desktop/%s_COXES.json' % (getpass.getuser(), parts_3[0])

    print '%s Save to file  :  %s' % (balise, filepath)

    maya.cmds.select(all_set, r=True)

    export = anim_export.anim_export(filepath)
    export.write_anim(isStatic=True)

    print 'DONE'


# --------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------------
import sys

sys.path.insert(0, r'M:\KABARET_PROJECTS\MINUS\SYSTEM\TOOLS\SETUP\SCRIPTS\python\utilities_lib\commands_utilities\anim_importExport')

import anim_import
reload(anim_import)

import maya.cmds

def import_coxes_pose(filepath_imp):
    reload(anim_import)

    balise = '[SPL - Custom]'

    all_anim_set = maya.cmds.ls('*:*:*:*:anim_set')
    all_constrols_set = maya.cmds.ls('*:*:*:*:controls_set')
    all_set = all_anim_set + all_constrols_set

    imp = anim_import.anim_import(filepath_imp)

    maya.cmds.currentTime(1001)

    maya.cmds.select(all_set, r=True)
    imp.read_static(hierarchie=True)

    maya.cmds.setKeyframe()

    print 'DONE'