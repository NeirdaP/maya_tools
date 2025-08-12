import os

from maya_tools.src.tools import Tool, get_toolbox_for


class AnimSchoolPicker(Tool):
    """
    NOT WORKING FOR MAYA 2022
    <p><h3>AnimSchool Picker</h3></p>

    AnimSchool Picker can be used with most 3D characters.<br>
    Authoring a picker is very easy.<br>
    Make single or multiple object buttons--even vertices.<br>
    Make script/command buttons.<br>
    Move buttons or groups of buttons with the control key.<br>
    Nudge buttons precisely with the arrow keys.<br>
    Arrange and distribute buttons horizontally or vertically.<br>
    Reuse pickers in an instant by switching it to another character's
    namespace.<br>
    AnimSchool Picker automatically changes all buttons and scripts to update
    to the new character.<br>
    """

    def __init__(self, toolbox):
        super().__init__(toolbox)
        import maya_tools.src.third_party as lib
        self.path = os.path.join(
            os.path.dirname(lib.__file__), "AnimSchoolPickerPC")

    def title(self):
        return "A S Picker"

    def color(self):
        return self.get_color('orange')
        # return 240, 160, 90

    def icon(self):
        return "AnimSchoolLogoIcon"

    def run(self, session, environment, context_oid):
        import sys
        import maya.mel
        from smks_core.src.maya.version import get_maya_version
        maya_version = get_maya_version()
        # print('Current Maya version is: {}'.format(maya_version))

        picker_version_path = os.path.join(self.path, maya_version)
        # print('Using picker_version_path: {}'.format(picker_version_path))
        if picker_version_path not in sys.path:
            sys.path.append(picker_version_path)

        MAYA_PLUG_IN_PATH = os.environ.get("MAYA_PLUG_IN_PATH", "")
        MAYA_PLUG_IN_PATH = MAYA_PLUG_IN_PATH.split(';')

        if picker_version_path not in MAYA_PLUG_IN_PATH:
            MAYA_PLUG_IN_PATH.append(picker_version_path.replace('\\', '/'))
            os.environ["MAYA_PLUG_IN_PATH"] = ';'.join(MAYA_PLUG_IN_PATH)
        # print('Updated MAYA_PLUG_IN_PATH:')
        for path in MAYA_PLUG_IN_PATH:
            print('{}- {}'.format(' ' * 4, path))

        mll_path = os.path.join(picker_version_path, 'AnimSchoolPicker.mll')
        mll_maya_path = mll_path.replace('\\', '/')
        # print('Using mll_maya_path: {}'.format(mll_maya_path))
        maya.mel.eval(
            'loadPlugin -qt "{}"; AnimSchoolPicker();'.format(mll_maya_path))


AnimSchoolPicker(get_toolbox_for(__file__))
