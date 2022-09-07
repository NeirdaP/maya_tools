## MOTION TRAIL
import maya.cmds as cmds

from ..utilities_lib.window_utilities import procedural_commands


class mt:
    def motionTrail(self):
        sel = cmds.ls(sl=True)
        start = cmds.playbackOptions(q=True, min=True)
        end = cmds.playbackOptions(q=True, max=True)
        mt_crt = []
        mt_del = []

        for obj in sel:
            mtName = obj + '_motionTrail'
            if cmds.objExists(mtName + 'Handle'):
                cmds.delete(mtName + 'Handle')
                mt_del.append(obj)
            else:
                cmds.snapshot(obj, n=mtName, mt=1, i=1, st=start, et=end)
                mt_crt.append(obj)

        if len(mt_crt) > 0:
            print('Created Motion Trail on: ')
            for obj in mt_crt:
                print(('     ' + obj))
        if len(mt_del) > 0:
            print('Motion deleted on: ')
            for obj in mt_del:
                print(('     ' + obj))

    def motionTrailOptions(self, *args):
        ## Args 0:parentMenu
        procedural_commands().popUpMenu_creation(
            'animUI_motionTrailOption', args[0])
        procedural_commands().menuItem_creation(
            'Options', 'cmds.CreateMotionTrailOptions()')
