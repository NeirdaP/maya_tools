# import os
# import sys
from maya_tools.supa.lib.py_tools.spl import buttonOnly_dialog
from maya_tools.supa.lib.py_tools.cgirard_utilities import mirrorReverse_pose

# def import_commands():
#     this_path = os.path.dirname(__file__)
#     path = this_path.replace(
#         'utilities_lib\\commands_utilities\\mirrorReverse', '')
#     if not path in sys.path:
#         sys.path.append(path)
# import_commands()

# import utilities_lib.window_utilities.UI_premade.buttonOnly_dialog as \
# buttonOnly_dialog
# import mirrorReverse_pose

# reload(buttonOnly_dialog)
# reload(mirrorReverse_pose)


def mirrorPose_conf_dial(command_spec=None):

    dial = buttonOnly_dialog.buttonOnly_dialog(
        'Mirror Pose  - Confirm', 'mirrorPose_conf_dial')

    dial.resize(300, 60)
    dial.setModal(True)
    dial.add_title('Choose which side to mirror')
    list_label = ['RIGHT > LEFT', 'RIGHT < LEFT']
    list_cmd = [
        lambda: do_mirror_from_dial(dial, 'r', command_spec=command_spec),
        lambda: do_mirror_from_dial(dial, 'l', command_spec=command_spec)
    ]
    dial.add_multiButtons_ordered(
        layout='H', list_label=list_label, list_cmd=list_cmd)

    dial.show()


def do_mirror_from_dial(dial, side, command_spec=None):
    mirror = mirrorReverse_pose.mirrorReverse_pose()
    if command_spec:
        command_spec()
    if side == 'l':
        mirror.mirrorReverse(mirrorLtoR=True)
    elif side == 'r':
        mirror.mirrorReverse(mirrorRtoL=True)
    dial.close()
