import sys
import os

def import_commands():
    global is_cgirard
    is_cgirard = True
    this_path  = os.path.dirname(__file__)
    toReplace  = 'animUI_minus\\animUI_window\\animUI_command_lib'
    if not 'cgirard' in this_path:
        is_cgirard = False
        toReplace = 'animUI\\animUI_window\\animUI_command_lib'
    path = this_path.replace(toReplace, '')
    path_spl = 'L:\SCRIPTBANK\Maya\SetupLIB\_Scripts'
    if not path in sys.path:
        sys.path.append(path)
    if not path_spl in sys.path:
        sys.path.append(path_spl)
import_commands()

import utilities_lib.commands_utilities.switchIKFK     as switchIKFK
import utilities_lib.commands_utilities.snap_to        as snap_to
import utilities_lib.commands_utilities.reset_attribut as reset_attribut
import utilities_lib.commands_utilities.mirrorReverse.mirrorReverse_pose   as mirrorReverse_pose
import utilities_lib.commands_utilities.mirrorReverse.mirrorPose_conf_dial as mirrorPose_conf_dial
reload(switchIKFK)
reload(snap_to)
reload(reset_attribut)
reload(mirrorReverse_pose)
reload(mirrorPose_conf_dial)

import anim_spl_call
# if is_cgirard:
#     import poselib_minus.spl_window.supaPoseLib_call       as supaPoseLib_call
# else:
#     import SPL.spl_window.supaPoseLib_call       as supaPoseLib_call

from animUI_window.animUI_command_lib.animUI_btnMayaCmds       import animUI_btnMayaCmds     as bmCmds
from animUI_window.animUI_utilities_lib.animUI_mayaUtilities   import animUI_mayaUtilities   as mut
from animUI_window.animUI_utilities_lib.animUI_windowUtilities import animUI_windowUtilities as wut

class animUI_btnCmds:
    ### PHOTO BAR COMMANDS
    def photoBar_cmds(self, *args):
        if args[0] == 'Select All':
            print 'CHAR SELECT ALL : ', args[1].text()
            bmCmds().select_allCharControls(char=args[1].text())
        elif args[0] == 'Reset Attributs':
            self.reset_attributs()
        elif args[0] == 'Mirror Sel':
            bmCmds().selection_mirrorReverse('mirror')
        elif args[0] == 'Reverse Sel':
            bmCmds().selection_mirrorReverse('reverse')
        elif args[0] == 'Mirror Pose':
            self.mirror_reverse_pose()
        elif args[0] == 'Reverse Pose':
            self.mirror_reverse_pose(doReverse=True)
        elif args[0] == 'Switch IKFK':
            self.switch_IKFK()

    def check_charVisibility(self, name_char, lbl):
        if not name_char == 'Character Name':
            grp_root = mut().get_charRoot(name_char)

            vis_grp = mut().check_attrState(grp_root, 'v')
            if not vis_grp:
                wut().set_widBKGColor(lbl, [180,30,30])
            else:
                wut().set_widBKGColor(lbl, [68,68,68])

    ### MIRROR REVERSE POSE
    def mirror_reverse_pose(self, doReverse=False):
        ns = mut().get_selectedNS()

        if not mut().check_exists('%sanim_set' % (ns,)):
            print 'Mirror Reverse pose script not available on character : %s' % (ns,)
            return

        if doReverse:
            mirrorReverse_pose.mirrorReverse_pose().mirrorReverse(doReverse=True)
        else:
            mirrorPose_conf_dial.mirrorPose_conf_dial()
    ### SNAP OBJECT
    def fill_menu_snap(self, btn, menu):
        menu.clear()
        wut().define_font(btn, 12)
        wut().set_buttonBKGColor(btn, [235, 220, 160], 'black')
        cmd = snap_to.snap_to()
        menu.addAction('Last selected', cmd.last_selection)
        menu.addSeparator()
        menu.addAction('To Next Key', lambda: cmd.frame_fromLastSelected(toNext=True))
        menu.addAction('To Previous Key', lambda: cmd.frame_fromLastSelected(toPrevious=True))
        menu.addSeparator()
        menu.addAction('Copy transform', cmd.copy_transformFromLastSelected)
        menu.addAction('Paste transform    ', cmd.paste_transform)
        menu.addSeparator()
        menu.addAction('Copy all values', cmd.copy_customFromLastSelected)
        menu.addAction('Paste all values', cmd.paste_custom)

        ref = btn.mapToGlobal(btn.pos())
        menu.move(ref.x() + 120, ref.y() - 25)

    ### SWITCH IKFK
    def switch_IKFK(self):
        print 'Not Available now'
        try:
            switchIKFK.switchIKFK().switch()
        except Exception, err:
            print '\n', str(err), '\n'

    ### ANIM BAR COMMANDS
    def animBar_cmds(self, *args):
        if args[0] == 0:
            bmCmds().graphEdMenu()
        elif args[0] == 1:
            bmCmds().motionTrail()
        elif args[0] == 2:
            self.spl_dialog()
        elif args[0] >= 3:
            bmCmds().tangeantMode(args[1])

    # Reset Attributs
    def reset_attributs(self):
        reset_attribut.reset_attribut_run()

    # Supa Pose Lib
    def spl_dialog(self):
        # supaPoseLib_call.spl_run()
        # execfile('T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/ANIM/anim_spl_call.py')
        anim_spl_call.anim_spl_call()