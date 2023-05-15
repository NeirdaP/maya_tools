## SECONDARY WINDOW LAYOUT
import getpass
import maya.cmds as cmds

from ...path import path
from ..command_lib.animUI_buttonCommands import buttonCommands
from ..command_lib.animUI_motionTrail    import mt
from ..utilities_lib.animUI_utilities    import aui_utilities
from ..utilities_lib.window_utilities    import procedural_commands
from ..window_lib.animUI_layoutAddOn     import layoutAddOn

class win_SL:
    def __init__(self):
        self.user       = getpass.getuser()

        self.baseLayout = 'animUI_baseLayout'
        self.mainLayout = 'animUI_mainLayout'

        self.topLayout  = 'animUI_topLayout'
        self.midLayout  = 'animUI_midLayout'
        self.shCSLayout = 'animUI_showCSLayout'
        self.viewLayout = 'animUI_viewLayout'
        self.botLayout  = 'animUI_botLayout'
        self.csLayout   = 'animUI_custScriptLayout'
        self.viewEditor = 'animUI_modelEditor'

        self.text_char  = 'animUI_text_char'

        self.folderPath = path

    def topLayout_creation(self):
        ##### Widgets Name
        text_char   = self.text_char
        dockDBPic, dockATPic, reloadPic, closePic   = 'animUI_dockDBPic', 'animUI_dockATPic', 'animUI_reloadPic', 'animUI_closePic'
        iconsPath   = self.folderPath + '/animUI_window/animUI_icons/mainUtilities_icons/animUI_mu_'
        itbWidget   = [dockDBPic, dockATPic, reloadPic, closePic]
        itbPicFile  = [(iconsPath + 'dockCB_pic.png'), (iconsPath + 'dockAT_pic.png'), (iconsPath + 'reload_pic.png'), (iconsPath + 'close_pic.png')]
        itbNotation = ['Dock under ChannelBox', 'Dock', 'Reload basic UI','Close' ]
        itbCommands = ['buttonCommands().dockUI_CB("animUI_Window", "animUI_baseLayout", "animUI_mainLayout")', 'buttonCommands().dockUI_AT("animUI_Window")', 'buttonCommands().reloadUI("animUI_Window")', 'buttonCommands().closeUI()']
        ##### Layouts + Widgets
        cmds.formLayout(self.topLayout, nd=100, p=self.mainLayout)
        cmds.text(text_char, l='Character Name', fn='boldLabelFont', p=self.topLayout)

        for i in range(len(itbWidget)):
            procedural_commands().iconTextButton_creation(itbWidget[i], itbPicFile[i], '', 'iconOnly', self.topLayout, itbNotation[i], 15, 15, itbCommands[i])
        ##### Adjustments
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'ac', 'af'], self.topLayout, text_char, ['top', 'left', 'right', 'bottom'],  [5, 10, 0, 5], ['', '', dockDBPic, ''])
        procedural_commands().formLayoutMultiEdit(['af', 'ac'],             self.topLayout, dockDBPic, ['top', 'right'],                    [7, 5],         ['', dockATPic])
        procedural_commands().formLayoutMultiEdit(['af', 'ac'],             self.topLayout, dockATPic, ['top', 'right'],                    [7, 5],         ['', reloadPic])
        procedural_commands().formLayoutMultiEdit(['af', 'ac'],             self.topLayout, reloadPic, ['top', 'right'],                    [7, 5],         ['', closePic])
        procedural_commands().formLayoutMultiEdit(['af', 'af'],             self.topLayout, closePic,  ['top', 'right'],                    [7, 10],        ['', ''])
        ##### Customs commands
        aui_utilities().character_search(text_char, self.text_char)

        return self.topLayout

    def midLayout_creation(self):
        ##### Widgets Name
        pic_charFile       = self.folderPath + '/animUI_window/animUI_icons/animUI_baseCharPic.png'
        charPic, charPicText, scriptLyt, charPicLayout = 'animUI_charPic', 'animUI_charPicText', 'animUI_scriptLayout', 'animUI_charPicLayout'
        nameButtonWidget   = ['animUI_selectAll', 'animUI_mirrorSel', 'animUI_reverseSel', 'animUI_switchIKFK', 'animUI_resetAttr', 'animUI_mirrorPose', 'animUI_reversePose']
        nameButtonLabel    = ['Select All', 'Mirror Sel', 'Reverse Sel', 'switchIKFK', 'Reset Attributs', 'Mirror Pose', 'Reverse Pose']
        buttonCommands     = ['from supa.tools.anim.animUI.animUI_window.command_lib.animUI_buttonCommands import buttonCommands; buttonCommands().selectAll()', 'from supa.tools.anim.animUI.animUI_window.command_lib.animUI_buttonCommands import buttonCommands; buttonCommands().call_custScript(2)', 'from supa.tools.anim.animUI.animUI_window.command_lib.animUI_buttonCommands import buttonCommands; buttonCommands().call_custScript(4)', 'from supa.tools.anim.animUI.animUI_window.command_lib.animUI_buttonCommands import buttonCommands; buttonCommands().call_custScript(5)', 'from supa.tools.anim.animUI.animUI_window.command_lib.animUI_buttonCommands import buttonCommands;  buttonCommands().resetAttributs()', 'from supa.tools.anim.animUI.animUI_window.command_lib.animUI_buttonCommands import buttonCommands; buttonCommands().call_custScript(1)', 'from supa.tools.anim.animUI.animUI_window.command_lib.animUI_buttonCommands import buttonCommands;  buttonCommands().call_custScript(3)']
        buttonColors       = [[0.4, 0.4, 0.4], [0.9, 0.8, 0.6], [0.9, 0.8, 0.5], [0.6, 0.8, 0.6], [0.4, 0.4, 0.4], [0.7, 0.7, 0.9], [0.6, 0.6, 0.9]]

        ##### Layouts + Widgets
        cmds.rowLayout(self.midLayout, nc=2, cw=(1,120), co2=(10,10), ct2=('both', 'both'), h=120, p=self.mainLayout)

        cmds.columnLayout(charPicLayout, nch=2, cat=('both',0), p=self.midLayout)
        self.pic_char = procedural_commands().iconTextButton_creation(charPic, pic_charFile, 'Character picture', 'iconOnly', charPicLayout, '', 100, 100, 'pass')
        cmds.text(charPicText, l='Change CHAR', fn='boldLabelFont', p=charPicLayout)

        cmds.rowColumnLayout(scriptLyt, nr=4, rh=[(1, 20), (2, 20), (3, 20), (4, 20)], rs=[(1, 3), (2, 3), (3, 3), (4, 3)], cat=[(1, 'right', 5), (2, 'left', 5)], p=self.midLayout)
        for i in range(len(nameButtonWidget)):
            procedural_commands().button_creation(nameButtonWidget[i], nameButtonLabel[i], scriptLyt, 100, 12, buttonCommands[i])
            if buttonColors[i]:
                cmds.button(nameButtonWidget[i], e=True, bgc=buttonColors[i])

        ##### Adjustments
        ##### Customs commands
        aui_utilities().character_search(charPic, self.text_char)
        aui_utilities().character_search(charPicText, self.text_char)
        layoutAddOn().changePicture(self.text_char)
        return self.midLayout

    def showCSLayout_creation(self):
        ##### Widgets Name
        animBarLyt  = 'animUI_animBar_Layout'
        graphEdButton, mtButton, button_cs   = 'animUI_graphEdMenu_itb', 'animUI_motionTrail_itb', 'animUI_custScriptButton'
        iconsPath   = self.folderPath + '/animUI_window/animUI_icons/animBar_icons/'
        itbWidget   = ['animUI_graphEdMenu_itb',
                       'animUI_motionTrail_itb',
                       'animUI_spl_itb',
                       #'animUI_fui_itb',
                       #'animUI_rightClick_itb',
                       'animUI_autoTanPic', 'animUI_splineTanPic', 'animUI_clampedTanPic', 'animUI_linearTanPic', 'animUI_flatTanPic', 'animUI_stepTanPic', 'animUI_plateauTanPic']
        itbPicFile  = [(iconsPath + "animUI_ab_graphEdMenu_pic"),
                       (iconsPath + "animUI_ab_motionTrail_pic"),
                       (iconsPath + "animUI_ab_spl_pic"),
                       #(iconsPath + "animUI_ab_fui_pic"),
                       #(iconsPath + "animUI_ab_rightClick_pic"),
                       (iconsPath + 'animUI_ab_autoTangeant_pic.png'), (iconsPath + 'animUI_ab_splineTangeant_pic.png'), (iconsPath + 'animUI_ab_clampedTangeant_pic.png'), (iconsPath + 'animUI_ab_linearTangeant_pic.png'), (iconsPath + 'animUI_ab_flatTangeant_pic.png'), (iconsPath + 'animUI_ab_stepTangeant_pic.png'), (iconsPath + 'animUI_ab_plateauTangeant_pic.png')]
        itbNotation = ['radial menu for Graph Editor',
                       'Motion Trail',
                       'Supa Pose Lib',
                       #'Facial UI',
                       #'Right Click Menu',
                       'Auto', 'Spline', 'Clamped', 'Linear', 'Flat', 'Step', 'Plateau']
        itbCommands = ['buttonCommands().graphEdMenu()',
                       'buttonCommands().motionTrail()',
                       'buttonCommands().splDialog()',
                       #'buttonCommands().fuiDialog()',
                       #'buttonCommands().RC_Menu()',
                       'buttonCommands().tangeantMode(0)', 'buttonCommands().tangeantMode(1)', 'buttonCommands().tangeantMode(2)', 'buttonCommands().tangeantMode(3)', 'buttonCommands().tangeantMode(4)', 'buttonCommands().tangeantMode(5)', 'buttonCommands().tangeantMode(6)']
        realSize     = 100 / float(len(itbWidget))
        ##### Layouts + Widgets
        cmds.rowLayout(self.shCSLayout, nc=2, adj=1, cat=(1,'both',0), p=self.mainLayout)
        cmds.formLayout(animBarLyt, nd=100, w=50, h=25, p=self.shCSLayout)

        for i in range(len(itbWidget)):
            procedural_commands().iconTextButton_creation(itbWidget[i], itbPicFile[i], '', 'iconOnly', animBarLyt, itbNotation[i], 25, 25, itbCommands[i] )
            indexVal = int(realSize * (i))
            left     = indexVal + 2
            right    = indexVal + 0
            procedural_commands().formLayoutMultiEdit(['ap', 'ap'], animBarLyt, itbWidget[i], ['left', 'right'], [0, 0], [left, right])
        ##### Adjustments
        ##### Customs commands
        mt().motionTrailOptions('animUI_motionTrail_itb', iconsPath)
        layoutAddOn().customScriptLayout_enable(self.shCSLayout, animBarLyt)
        return self.shCSLayout

    def viewLayout_creation(self):
        ##### Widgets Name
        camera  = 'animUI_cam1'
        camGrp  = 'animUI_cam_grp'
        animUI  = aui_utilities().getAnimsUI()

        if not cmds.objExists(camera):
            createCam = cmds.camera(n='animUI_cam', p=(0, 0, 100), o=True, pze=True)
        if not cmds.objExists(camGrp):
            cmds.group(n=camGrp, em=True)
            cmds.setAttr((camGrp + '.v'), 0, l=True)
            cmds.parentConstraint(animUI[0], camGrp, mo=False, w=1)
            cmds.parent(camera, camGrp)
            cmds.setAttr((animUI[0] + '.s'), .01, .01, .01)
        ##### Layouts + Widgets
        cmds.formLayout(self.viewLayout, nd=100, h=200, p=self.mainLayout)
        viewEd = cmds.modelEditor(self.viewEditor, camera=camera)
        ##### Adjustments
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'af', 'af'], self.viewLayout, self.viewEditor, ['top', 'right', 'left', 'bottom'], [0, 0, 0, 0], ['', '', '', ''])
        ##### Customs commands
        cmds.modelEditor(self.viewEditor, e=True, alo=False)
        cmds.modelEditor(self.viewEditor, e=True, nc=True)
        cmds.modelEditor(self.viewEditor, e=True, m=False)
        cmds.modelEditor(self.viewEditor, e=True, gr=False)
        cmds.modelEditor(self.viewEditor, e=True, hud=False)

        buttonCommands().reloadCam()
        buttonCommands().isolateCameraView(camera, animUI, self.viewEditor)
        layoutAddOn().createView2MM('animUI_view2MM', self.viewEditor)
        #layoutAddOn().createViewShift2MM('animUI_viewShift3MM', self.viewEditor)
        return self.viewLayout

    def botLayout_creation(self):
        ##### Widgets Name
        nameButtonWidget = ['animUI_savePref', 'animUI_buttonReloadCam', 'animUI_buttonCloseUI']
        nameButtonLabel  = ['Save Pref', 'Reload Camera', 'Close']
        buttonCommands   = ['buttonCommands().savePrefs()', 'buttonCommands().reloadCam()', 'buttonCommands().closeUI()']

        ##### Layouts + Widgets
        cmds.formLayout(self.botLayout, nd=100, w=50, p=self.mainLayout)
        for i in range(len(nameButtonWidget)):
            procedural_commands().button_creation(nameButtonWidget[i], nameButtonLabel[i], self.botLayout, 100, 25, buttonCommands[i])

        ###### !!! EXCEPTION !!! ####
        twwenLayout = ''
        if self.user in ['cgirard', 'vdonaz']:
            tweenLayout = self.tween_layout(self.botLayout)
        else:
            tweenLayout = cmds.formLayout('animUI_tweenLayout', nd=100, p=self.botLayout)
        ###### !!! EXCEPTION !!! ####
        
        annLayout   = self.annonceLayout()
        ##### Adjustments 
        procedural_commands().formLayoutMultiEdit(['af', 'af', 'af'], self.botLayout, tweenLayout,         ['top', 'right', 'left'],    [0, 0, 0],  ['', '', ''])           
        procedural_commands().formLayoutMultiEdit(['ac', 'af', 'af'], self.botLayout, annLayout,           ['top', 'right', 'left'],    [2, 5, 5],  [tweenLayout, '', ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'ac', 'af'], self.botLayout, nameButtonWidget[0], ['top', 'right', 'bottom'],  [7, 10, 0], [annLayout, nameButtonWidget[1], ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'ac', 'af'], self.botLayout, nameButtonWidget[1], ['top', 'right', 'bottom'],  [5, 5, 0],  [annLayout, nameButtonWidget[2], ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'af', 'af'], self.botLayout, nameButtonWidget[2], ['top', 'right', 'bottom'],  [5, 5, 0],  [annLayout, '', ''])

        return self.botLayout

    def tween_layout(self, parent):
        tweenLayout, twSlLayout, twBtLayout = 'animUI_tweenLayout', 'animUI_tweenSlLayout', 'animUI_tweenBtLayout'
        tweenLabel, tweenField, tweenSlider, tweenCBLabel, tweenCB = 'animUI_tweenLabel', 'animUI_tweenField', 'animUI_tweenSlider', 'animUI_tweenCBLabel', 'animUI_tweenCB'
        values   = ['-75', '-60', '-33', '0', '33', '60', '75']
        valSize  = len(values)
        realSize = 100 / float(valSize + 2)
        commandF = lambda field=tweenField, slider=tweenSlider: buttonCommands().doTweenUpdateFromField(field, slider)
        commandS = lambda slider=tweenSlider, field=tweenField: buttonCommands().doTweenUpdateFromSlider(slider, field)
        commandC = lambda field=tweenField, slider=tweenSlider, cb=tweenCB: buttonCommands().tweenFSRangeUpdate(field, slider, cb)
        # Widgets
        cmds.formLayout(tweenLayout, nd=100, h=45, p=parent)
        cmds.text(tweenLabel, l='Selected', p=tweenLayout)
        cmds.floatField(tweenField, w=40, minValue=-100.0, maxValue=100.0, value=0.0, pre=1, cc=commandF, p=tweenLayout)
        cmds.text(tweenCBLabel, l='OverShoot', p=tweenLayout)
        cmds.checkBox(tweenCB, l='', v=0, cc=commandC, p=tweenLayout)

        cmds.formLayout(twBtLayout, nd=100, p=tweenLayout)
        cmds.floatSlider(tweenSlider,  min=-100.0, max=100.0, value=0.0, cc=commandS, p=twBtLayout)

        for i in range(valSize):
            command  = lambda value=int(values[i]), field=tweenField, slider=tweenSlider: buttonCommands().doTweenUpdateFromBt(value, field,  slider)
            procedural_commands().iconTextButton_creation(('animUI_twBt_' + str(i)), '', values[i], 'iconOnly', twBtLayout, values[i], 10, 8, command)
            cmds.iconTextButton(('animUI_twBt_' + str(i)), e=True, bgc=(0.5, 0.5, 0.5))

            indexVal = int(realSize * (i + 1))
            left     = indexVal + 1
            right    = indexVal + 9

            procedural_commands().formLayoutMultiEdit(['ac', 'ap', 'ap'], twBtLayout, ('animUI_twBt_' + str(i)), ['top', 'left', 'right'], [5, 0, 0], [tweenSlider, left, right])
        # Adjustments
        procedural_commands().formLayoutMultiEdit(['af', 'af'], twBtLayout, tweenSlider,   ['right', 'left'], [10, 5], ['', ''])
        procedural_commands().formLayoutMultiEdit(['af', 'af'], tweenLayout, tweenLabel,   ['top', 'left'],   [3, 10], ['', ''])
        procedural_commands().formLayoutMultiEdit(['ac'],       tweenLayout, tweenField,   ['left'],          [10],    [tweenLabel])
        procedural_commands().formLayoutMultiEdit(['ac', 'af'], tweenLayout, twBtLayout,   ['left', 'right'], [10, 0], [tweenField, ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'af'], tweenLayout, tweenCBLabel, ['top', 'left'],   [3, 10], [tweenField, ''])
        procedural_commands().formLayoutMultiEdit(['ac', 'ac'], tweenLayout, tweenCB,      ['top', 'left'],   [3, 15], [tweenField, tweenCBLabel])
        # Commands

        return tweenLayout

    def annonceLayout(self):
        allow = 0
        tx    = 'Facial UI,  Right Click Menu'
        annLayout = 'animUI_annonceLayout'
        cmds.rowLayout(annLayout, nc=1, adj=1, p=self.botLayout)
        if allow:
            cmds.rowLayout(annLayout, e=True, h=30)
            annonce = 'NEW :  ' + tx
            cmds.textField('animUI_annonceText', tx=annonce, ed=False, p='animUI_annonceLayout')
        return annLayout
