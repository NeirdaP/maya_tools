## BUTTON COMMANDS
import maya.cmds as cmds
import maya.mel as mel

from ...path import path
from ..command_lib.animUI_callCustomScripts import callCustScript
from ..command_lib.animUI_motionTrail       import mt
from ..command_lib.animUI_prefs             import pref
from ..command_lib.animUI_tween             import tween
from ..command_lib.animUI_scriptJobs        import win_SJ
from ..utilities_lib.window_utilities       import procedural_commands


class buttonCommands:
    # DOCK WINDOW
    def dockUI_AT_side(self):
        side = 'right'
        fileName = pref().prefsFile()
        if not fileName:
            side = 'right'
        else:
            side = pref().readJSTParameter(fileName, 'dockAT_side')
        return side

    def dockUI_AT(self, *args):
        myWindow = 'animUI_Window'
        side = self.dockUI_AT_side()

        if cmds.dockControl((myWindow + '_dock'), ex=True):
            cmds.deleteUI(myWindow + '_dock')
            mel.eval('python("execfile(\'' + path + '/animUI_window/window_lib/animUI_secondaryLayout.py\')");  python("createWindow().openWin()");')
            print('>> Setting window to "window" mode')
        else:
            self.dock(myWindow, side)
            print('>> Setting window to "dock AT" mode')

    def dock(self, myWindow, side):
        allowedAreas = ['right', 'left']
        if cmds.window(myWindow, ex=True):
            cmds.dockControl((myWindow + '_dock'), area=side, w=500, l='ANIM UI', content='animUI_mainLayout', allowedArea=allowedAreas)
            cmds.deleteUI('animUI_Window')
        if cmds.layout('animUI_tab', q=True, ex=True):
            cmds.dockControl((myWindow + '_dock'), area=side, w=500, l='ANIM UI', content='animUI_mainLayout', allowedArea=allowedAreas)
            cmds.deleteUI('animUI_tab')

    def dockUI_CB(self, *args):
        myWindow, baseLyt, mainLyt = args[0], args[1], args[2]
        tabLayout = 'animUI_tab'

        if (cmds.layout(mainLyt, ex=True)):
            parentOfLyt = cmds.layout(mainLyt, q=True, p=True)

            if parentOfLyt == (myWindow + '|' + baseLyt):
                doTabLayout  = cmds.formLayout(tabLayout, p='DisplayLayerUITabLayout')
                prntToTabLyt = cmds.layout(mainLyt, e=True, p=tabLayout)

                procedural_commands().formLayoutMultiEdit(['af','af','af','af'], tabLayout, mainLyt, ['top','right','left','bottom'], [0,0,0,0], ['','','',''])
                cmds.tabLayout('DisplayLayerUITabLayout', e=True, st=tabLayout)

                cmds.deleteUI(myWindow)
                print('>> Setting window to "dock AT" mode')

            elif parentOfLyt == ('MayaWindow|' + baseLyt) or parentOfLyt == ('MayaWindow'):
                doTabLayout  = cmds.formLayout(tabLayout, p='DisplayLayerUITabLayout')
                prntToTabLyt = cmds.layout(mainLyt, e=True, p=tabLayout)

                procedural_commands().formLayoutMultiEdit(['af', 'af', 'af', 'af'], tabLayout, mainLyt,['top', 'right', 'left', 'bottom'], [0, 0, 0, 0], ['','','',''])
                cmds.tabLayout('DisplayLayerUITabLayout', e=True, st=tabLayout)

                cmds.deleteUI(myWindow + '_dock')
                print('>> Setting window to "dock AT" mode')

            elif parentOfLyt == 'MayaWindow|MainChannelsLayersLayout|ChannelsLayersPaneLayout|LayerEditorForm|DisplayLayerUITabLayout|animUI_tab':
                if cmds.layout(mainLyt, q=True, ex=True):
                    cmds.window(myWindow, t='ANIM_UI', tlb=True)
                    cmds.formLayout(baseLyt)
                cmds.layout(mainLyt, e=True, p=baseLyt)

                procedural_commands().formLayoutMultiEdit(['af', 'af', 'af', 'af'], baseLyt, mainLyt, ['top', 'right', 'left', 'bottom'], [0, 0, 0, 0], ['','','',''])

                cmds.deleteUI(tabLayout)
                cmds.showWindow(myWindow)
                print('>> Setting window to "window" mode')

    # CUSTOM SCRIPTS
    def call_custScript(self, *args):
        choice = args[0]
        callscript = callCustScript(choice)

    def selectAll(self):
        charNS = win_SJ().getSelectNS()
        cmds.select((charNS + ':all_anim_set'), r=True)

    def selectAllAnimCurves(self):
        #mel.eval('source "T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/SETUP/am/librairies/amSelect_lib.mel"; selectAnimCrvs();')
        mel.eval('source "T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/ANIM/selectAllAnimButton.mel"; selectAllAnimButton();')

    def resetAttributs(self):
        exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/reset_attribut/resetAttr.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/reset_attribut/resetAttr.py', 'exec'))

    # GRAPH EDITOR, RADIAL MENU
    def graphEdMenu(self):
        mel.eval('source "T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/SETUP/am/ui/amGraph_UI.mel";')

    # MOTION TRAIL
    def motionTrail(self):
        mt().motionTrail()

    # Supa Pose Lib
    def splDialog(self):
        exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/SPL/spl_window/supaPoseLib_call.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/SPL/spl_window/supaPoseLib_call.py', 'exec'))

    # FACIAL UI
    def fuiDialog(self):
        exec(compile(open('T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/ANIM/fui_call.py').read(), 'T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/ANIM/fui_call.py', 'exec'))

    # RIGHT CLICK
    def RC_Menu(self):
        exec(compile(open('T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/ANIM/rightClic.py').read(), 'T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/ANIM/rightClic.py', 'exec'))

    # TANGEANT MODE
    def tangeantMode(self, *args):
        mode = args[0]
        if mode == 0:
            cmds.keyTangent(itt='auto', ott='auto', an='keysOrObjects')
        elif mode == 1:
            cmds.keyTangent(itt='spline', ott='spline', an='keysOrObjects')
        elif mode == 2:
            cmds.keyTangent(itt='clamped', ott='clamped', an='keysOrObjects')
        elif mode == 3:
            cmds.keyTangent(itt='linear', ott='linear', an='keysOrObjects')
        elif mode == 4:
            cmds.keyTangent(itt='flat', ott='flat', an='keysOrObjects')
        elif mode == 5:
            cmds.keyTangent(ott='step', an='keysOrObjects')
        elif mode == 6:
            cmds.keyTangent(itt='plateau', ott='plateau', an='keysOrObjects')

    ## TWEEN MACHINE
    def getCBState(self, chkBox):
        return cmds.checkBox(chkBox, q=True, v=True)

    def tweenFSRangeUpdate(self, field, slider, tweenCB):
        state = self.getCBState(tweenCB)
        if state == 0:
            value = cmds.floatSlider(slider, q=True, v=True)
            if value > 100:
                cmds.floatField('animUI_tweenField', e=True, value=100)
                cmds.floatSlider(slider, e=True, value=100)
            elif value < -100:
                cmds.floatField('animUI_tweenField', e=True, value=-100)
                cmds.floatSlider(slider, e=True, value=-100)
            cmds.floatField('animUI_tweenField', e=True, minValue=-100.0, maxValue=100.0)
            cmds.floatSlider(slider, e=True, min=-100.0, max=100.0)
        elif state == 1:
            cmds.floatField('animUI_tweenField', e=True, minValue=-150.0, maxValue=150.0)
            cmds.floatSlider(slider, e=True, min=-150.0, max=150.0)

    def tweenFieldUpdate(self, field, value):
        cmds.floatField(field, e=True, value=value)

    def doTweenUpdateFromField(self, field, slider):
        value = field
        self.tweenSliderUpdate(slider, value)
        self.tween(value)

    def tweenSliderUpdate(self, slider, value):
        cmds.floatSlider(slider, e=True, value=value)

    def doTweenUpdateFromSlider(self, slider, field):
        value = (round(slider, 1))
        self.tweenFieldUpdate(field, value)
        self.tween(value)

    def doTweenUpdateFromBt(self, value, field, slider):
        self.tweenFieldUpdate(field, value)
        self.tweenSliderUpdate(slider, value)
        self.tween(value)

    def tween(self, value):
        val = (value + 100) * 0.5 * 0.01
        tween().checkSel(val)

    # SHAPES LEVEL VIS
    def doVisOnList(self, listVis, val):
        for obj in listVis:
            ####
            doVal = cmds.getAttr(obj + '.v', l=True)
            ####
            if not doVal:
                cmds.setAttr(obj + '.v', val)

    def shapesLevelVis(self, animUI_level):
        listAUns = cmds.ls('*:*_animUI_grp')
        ns       = ''
        if listAUns:
            ns = cmds.text('animUI_text_char', q=True, l=True) + ':'

        if cmds.objExists(ns + 'animUI_level1'):
            level1 = cmds.listConnections(ns + 'animUI_level1' + '.dagSetMembers')
            level2 = cmds.listConnections(ns + 'animUI_level2' + '.dagSetMembers')
            levelAll = level1 + level2

            if animUI_level == 0:
                self.doVisOnList(levelAll, 0)
            elif animUI_level == 1:
                self.doVisOnList(level1, 1)
                self.doVisOnList(level2, 0)
            elif animUI_level == 2:
                self.doVisOnList(levelAll, 1)


    # CLOSE UI
    def cleanBeforeOpen(self):
        for obj in ["animUI_Window", "animUI_Window_dock", "animUI_tab", "animUI_modelEditor", "animUI_cam_grp", "animUI_modelEditorViewSelectedSet"]:
            if cmds.window(obj, ex=True):
                cmds.deleteUI(obj)
            if cmds.dockControl(obj, ex=True):
                cmds.deleteUI(obj)
            if cmds.layout(obj, ex=True):
                cmds.deleteUI(obj)
            if cmds.modelEditor(obj, q=True, ex=True):
                cmds.deleteUI(obj)
            if cmds.objExists(obj):
                cmds.delete(obj)
        self.cleanViewEditors()

    def closeUI(self):
        self.savePrefs()
        self.cleanBeforeOpen()

    def reloadUI(self, window):
        self.closeUI()
        mel.eval('python("execfile(\'' + path + '/animUI_window/window_lib/animUI_secondaryLayout.py\')");  python("createWindow().openWin()");')

    def cleanViewEditors(self):
        allVE = cmds.ls('animUI_modelEditorViewSelectedSet*')
        if allVE:
            cmds.delete(allVE)

    # RELOAD CAMERA
    def isolateCameraView(self, *args):
        camera, animUI, viewEditor = args[0], args[1], args[2]
        camSet = camera + '_set'

        # Create camera_set and fill with animUI_grp
        if cmds.objExists(camSet):
            cmds.delete(camSet)
        cmds.select(animUI, r=True)
        cmds.modelEditor(viewEditor, e=True, vs=True)
        cmds.select(cl=True)

        # Reset pose of camera
        self.reloadView()

        # Show only the first character animUI listed
        for i in range(len(animUI)):
            if i == 0:
                cmds.setAttr(animUI[i] + '.v', 1)
            else:
                cmds.setAttr(animUI[i] + '.v', 0)

    def reloadView(self):
        cmds.setAttr('animUI_cam1.r', 0, 0, 0)

    def reloadCam(self):
        camera   = 'animUI_cam1'
        camShape = (cmds.listRelatives(camera, c=True, s=True))[0]
        cmds.setAttr((camera + '.t'), 0, 0, 100)
        cmds.setAttr((camera + '.cameraScale'), 0.01)
        self.reloadView()
        cmds.setAttr((camShape + '.orthographicWidth'), 300)
    # SAVE PREFERENCES
    def savePrefs(self):
        pref().writePrefs()

    # SET WINDOW STATE
    def setWindowState(self, winState):
        if winState == 'window':
            print('>> Setting window to "window" mode')
        elif winState == 'dockAT':
            self.dockUI_AT("animUI_Window")
        elif winState == 'dockCB':
            self.dockUI_CB("animUI_Window", "animUI_baseLayout", "animUI_mainLayout")

    # SET TWEEN CHECKBOX STATE
    def setTweenCBState(self, tweenCBState):
        cmds.checkBox('animUI_tweenCB', e=True, v=tweenCBState)
