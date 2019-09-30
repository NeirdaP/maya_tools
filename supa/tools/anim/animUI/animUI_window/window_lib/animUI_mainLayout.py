## MAIN WINDOW LAYOUT
import maya.cmds as cmds
import maya.mel  as mel

from .animUI_secondaryLayout import win_SL
from ..utilities_lib.window_utilities    import procedural_commands
from ..utilities_lib.animUI_utilities    import aui_utilities
from ..command_lib.animUI_buttonCommands import buttonCommands
from ..command_lib.animUI_scriptJobs        import win_SJ

class createWindow:
    def __init__(self):
        self.winName = 'animUI_Window'

    def openWin(self):
        baseLayout = 'animUI_baseLayout'
        mainLayout = 'animUI_mainLayout'

        # Delete window if exists
        buttonCommands().cleanBeforeOpen()

        # Window creation
        Win   = cmds.window(self.winName, t='ANIM_UI', wh=(400, 600), s=True, menuBar=True)
        bsLyt = cmds.formLayout(baseLayout, nd=100, p=self.winName)
        MnLyt = cmds.formLayout(mainLayout, nd=100, p=baseLayout)

        if not aui_utilities().list_chars:
            cmds.confirmDialog(title='Fail', message="Cannot find any characters", button=['Ok'],
                               defaultButton='Ok', dismissString='Ok')
            return
        # Calling principal layouts
        topLayout  = win_SL().topLayout_creation()
        midLayout  = win_SL().midLayout_creation()
        shCSLayout = win_SL().showCSLayout_creation()
        viewLayout = win_SL().viewLayout_creation()
        botLayout  = win_SL().botLayout_creation()

        # Adjust principal layouts
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'af'],       mainLayout, topLayout,  ['top', 'right', 'left'],           [0, 0, 0],    ['', '', ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'af', 'af'],       mainLayout, midLayout,  ['top', 'right', 'left'],           [0, 0, 0],    [topLayout, '', ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'af', 'af'],       mainLayout, shCSLayout, ['top', 'right', 'left'],           [0, 5, 5],    [midLayout, '', ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'af', 'af', 'ac'], mainLayout, viewLayout, ['top', 'right', 'left', 'bottom'], [2, 5, 5, 5], [shCSLayout, '', '', botLayout])
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'af'],       mainLayout, botLayout,  ['right', 'left', 'bottom'],        [5, 5, 10],   ['', '', ''])
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'af', 'af'], baseLayout, mainLayout, ['top', 'right', 'left', 'bottom'], [0, 0, 0, 0], ['', '', '', ''])

        # ScriptJobs
        cmds.scriptJob(p=mainLayout, e=["SelectionChanged", win_SJ().selectChange])

        # Open window
        self.selectOnOpenning()
        #mel.eval('global string $animUI_level = 0;')
        buttonCommands().shapesLevelVis(0)

    def selectOnOpenning(self):
        sel = cmds.ls(sl=True)
        cmds.showWindow(self.winName)
        cmds.select(sel, r=True)
