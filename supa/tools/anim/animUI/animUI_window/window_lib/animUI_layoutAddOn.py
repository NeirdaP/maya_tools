## CUSTOM LAYOUT
from ...path import path

from ..command_lib.animUI_buttonCommands import buttonCommands
from ..utilities_lib.window_utilities    import procedural_commands

import maya.cmds as cmds
import maya.mel as mel


class layoutAddOn:
    # CHARACTER PICTURE
    def changePicture(self, text):
        char   = cmds.text(text, q=True, l=True)
        charRN = char + 'RN'
        listNS = cmds.namespaceInfo(listNamespace=True)

        if charRN in listNS:
            scenePath = cmds.referenceQuery(charRN, filename=True)
            fileSplit = scenePath.split('/')
            folderShd = fileSplit[-2]
            sceneShad = fileSplit[-1]

            folderPic = 'thumbnails'
            char      = (sceneShad.split('_')[0]).replace('VALID=', '')
            picName   = char + '_thumbnail.png'

            newFolder = scenePath.replace(folderShd, folderPic)
            newPic    = newFolder.replace(sceneShad, picName)

            cmds.iconTextButton('animUI_charPic', e=True, i=newPic)

    # CS_layout : SPECIFICATION BUTTON
    def customScriptLayout_enable(self, shCSLayout, animBarLayout):
        project = self.getProjectScriptsEX()
        if project :
            print(('PROJECT : ' + str(project)))
            button_cs = 'animUI_custScriptButton'
            procedural_commands().iconTextButton_creation(button_cs, '', 'SPEC', 'textOnly', shCSLayout, '', 80, 25, 'layoutAddOn().customScriptLayout_creation("animUI_viewLayout", "animUI_modelEditor", "animUI_custScriptButton")')

    def customScriptLayout_creation(self, *args):
        viewLayout, modelEd, button_sh = args[0], args[1], args[2]
        state    = cmds.iconTextButton(button_sh, q=True, l=True)
        csLayout = 'custScript_Layout'

        if state == 'SPEC':
            cmds.iconTextButton(button_sh, e=True, l='Hide')
            self.create_layout(viewLayout, modelEd, csLayout)
        elif state == 'Hide':
            cmds.iconTextButton(button_sh, e=True, l='SPEC')
            self.delete_layout(viewLayout, modelEd, csLayout)

    def create_layout(self, viewLayout, modelEd, csLayout):
        nameButtonWidget = self.getProjectScripts('widget')
        nameButtonLabel  = self.getProjectScripts('label')
        buttonCommands   = self.getProjectScripts('command')
        buttonColors     = self.getProjectScripts('color')

        cmds.columnLayout(csLayout, w=82, cw=80, rs=5, cal='center', p=viewLayout)
        if nameButtonWidget:
            for i in range(len(nameButtonWidget)):
                procedural_commands().button_creation(nameButtonWidget[i], nameButtonLabel[i], csLayout, 80, 20, buttonCommands[i])
                if buttonColors[i]:
                    cmds.button(nameButtonWidget[i], e=True, bgc=buttonColors[i])

        procedural_commands().formLayoutMultiEdit(['af', 'ac', 'af', 'af'], viewLayout, modelEd, ['top', 'right', 'left', 'bottom'], [0, 2, 0, 0], ['', csLayout, '', ''])
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'af'], viewLayout, csLayout, ['top', 'right', 'bottom'], [5, 0, 0], ['', '', ''])

    def delete_layout(self, viewLayout, modelEd, csLayout):
        cmds.deleteUI(csLayout)
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'af', 'af'], viewLayout, modelEd, ['top', 'right', 'left', 'bottom'], [0, 0, 0, 0], ['', '', '', ''])

    # GET PROJECT CUSTOM SCRIPTS
    def getProjectScriptsEX(self):
        listFiles = procedural_commands().getAllProjects()
        project   = procedural_commands().getProject()
        if not project in listFiles:
            project = ''
        return project

    def getProjectScripts(self, parameter):
        project   = self.getProjectScriptsEX()
        allParameters = []
        if project:
            allParameters = self.readProjectFile(project)
            if   parameter == 'widget':
                return allParameters[0]
            elif parameter == 'label':
                return allParameters[1]
            elif parameter == 'command':
                return allParameters[2]
            elif parameter == 'color':
                return allParameters[3]

    def readProjectFile(self, project):
        fileName  = path + '/animUI_window/projectScripts_lib/' + project + '/' + project + '.py'
        exec(compile(open(fileName).read(), fileName, 'exec'))
        parameters = eval('projectScripts().listParameters()')
        return parameters

    # MARKING MENUS
    def createView2MM(self, menuMM, parentLayout):
        itemLabel  = ['Select ALL anim curves']
        itemCmds   = ['buttonCommands().selectAllAnimCurves()']
        itemPos    = ['N']
        parameters = [2, itemLabel, itemCmds, itemPos]
        procedural_commands().createMM(menuMM, parentLayout, parameters)

        levelMenu = cmds.menuItem(l=' LEVEL VIEW ', rp='E', sm=True, p=(menuMM+ '_pop'))
        levelPos  = ['NE', 'E', 'SE']
        for i in range(3):
            command = lambda i, val=i: buttonCommands().shapesLevelVis(val)
            #cmds.menuItem(l='Level ' + str(i), c=command, p=levelMenu)
            cmds.menuItem(l='Level ' + str(i), c=command, rp=levelPos[i], p=levelMenu)

    def createViewShift2MM(self, menuMM, parentLayout):
        itemLabel  = ['Select ALL anim curves']
        itemCmds   = ['buttonCommands().selectAllAnimCurves()']
        itemPos    = ['N']
        parameters = [2, itemLabel, itemCmds, itemPos]
        procedural_commands().createMM(menuMM, parentLayout, parameters)
        cmds.popupMenu((menuMM + '_pop'), e=True, sh=True)
