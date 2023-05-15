## UTILITIES FOR ANIM_UI WINDOW
import maya.cmds as cmds
import maya.mel as mel

from ..window_lib.animUI_layoutAddOn     import layoutAddOn
from ..command_lib.animUI_buttonCommands import buttonCommands
from ..utilities_lib.window_utilities    import procedural_commands

class aui_utilities:
    def __init__(self):
        ## Lists of characters and their animUI
        self.list_animUI = self.getAnimsUI()
        self.list_chars  = self.getListChars(self.list_animUI)

    def getAnimsUI(self):
        listAnimUI = []
        listAUIns = cmds.ls('*:*_animUI_grp')
        if listAUIns:
            listAnimUI = listAUIns
        elif not listAUIns:
            listAnimUI = cmds.ls('*_animUI_grp')
        return listAnimUI

    def getListChars(self, list_animUI):
        list_chars = []
        for animUI in list_animUI:
            char = ''
            charParts = (animUI.split(':'))
            if len(charParts) == 1 :
                char = charParts[0].replace('_animUI_grp', '')
            elif len(charParts) > 1:
                char = charParts[0]
            list_chars.append(char)
        return list_chars

    def character_search(self, *args):
        import functools
        parentForMenu, text_char = args[0], args[1]
        # Set Name of first listed character
        # Create constraint on animUI_cam_grp
        # Hide all animUI_grp

        cmds.text(text_char, e=True, l=self.list_chars[0])
        mel.eval('global string $pickrPrefix = "' + self.list_chars[0] + ':"')
        if not cmds.objExists('animUI_cam_grp_parentConstraint1') and cmds.objExists('animUI_cam_grp'):
            cmds.parentConstraint(self.list_animUI[0], 'animUI_cam_grp', mo=False, w=1)
        for grp in self.list_animUI:
            cmds.setAttr((grp + '.v'), 0)

        # Create PopUp menu on right click and call Switch command
        procedural_commands().popUpMenu_creation('charsChoice', parentForMenu)
        for i in range(len(self.list_chars)):
            procedural_commands().menuItem_creation(self.list_chars[i],
                                                    functools.partial(aui_utilities().switchCharacter, text_char,
                                                                      self.list_animUI[i], self.list_chars[i]))

    def switchCharacter(self, *args):
        textC, animUI, char = args[0], args[1], args[2]
        camGrp    = 'animUI_cam_grp'
        offsetGrp = animUI.replace('grp', 'offset_grp')
        mel.eval('$pickrPrefix = "' + char + ':"')

        # Only show character animUI selected
        for grp in self.list_animUI:
            if not grp == animUI:
                cmds.setAttr((grp + '.v'), 0)
        cmds.setAttr((animUI + '.s'), 1,1,1)
        cmds.setAttr((animUI + '.v'), 1)
        cmds.setAttr(offsetGrp + '.v', 1)

        #scaleVal = cmds.getAttr(offsetGrp + '.sx')
        #if not scaleVal == 0.01:
        cmds.setAttr((offsetGrp + '.s'), 0.01, 0.01, 0.01)
        # Change name in texfield
        #cmds.textField(textF, e=True, tx=char)
        cmds.text(textC, e=True, l=char)
        cmds.delete(camGrp + '_parentConstraint1')
        cmds.parentConstraint(animUI, camGrp, mo=False, w=1)
        buttonCommands().reloadView()
        layoutAddOn().changePicture(textC)
        buttonCommands().shapesLevelVis(0)

