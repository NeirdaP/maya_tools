from supa.tools import Tool, get_toolbox

import os
import os.path
#   vrayToolBox_V15

columnLayout_image_sampler = None

def vrayToolBox_V15():
    import maya.cmds as cmds
    import maya.mel as mel

    from .createRenderElements import (
        detectRLforRGB, setupREforRGB, setupREforRGB_V2, detectRLforXPASS, setupREforXPASS, detectRLforAO,
        setupREforAO, detectRLforIDs_COV, setupREforIDs_COV, detectRLforAOLnW, setupREforAOLnW,
    )
    from .IDsProc import setIDsOnAssets, setIDsOnMaterials
    from .assignShaders import detectRLfor_assign
    from .kh_procs import importKH, assignKH, SS_COLORS

    # Declare Globals Variables
    global attr_checkBoxGrp
    global saved_Threshold
    global saved_subdivs
    global saved_min
    global saved_max
    global saved_DMCSampler

    global selectOvMtl_button
    global vrayMatOverride_checkBox
    global hideRenderView_checkBox
    global primBounce_optionMenu

    global alertBakeIrrMap_text
    global columnLayout_image_sampler
    # --------------------------

    #   detect Render Engine

    if not cmds.objExists('vraySettings'):
        cmds.confirmDialog(title='Error',
                           message='Vray is not Loaded, please changed the current Renderer to Vray or load the vray plug in and change the current Renderer to Vray',
                           button='Close', defaultButton='Close', cancelButton='Close', dismissString='Close')
        cmds.error('Vray is not Loaded, please changed the current Renderer to Vray or load the vray plug in')

    version = 'vrayToolBox_V15'

    # kill the script windows if it exist
    if cmds.window(version, q=True, exists=True):
        cmds.deleteUI(version, window=True)

    # Create Windows
    # ---------------
    # ---------------
    win = cmds.window(version, titleBarMenu=True, menuBar=True, title=version, rtf=True)

    cmds.scrollLayout(cr=True)
    cmds.columnLayout(adj=True)

    tabs = cmds.tabLayout(innerMarginWidth=5, innerMarginHeight=5, cr=True)

    # TAB Global
    # ----------------------------------
    # ----------------------------------
    child0 = cmds.columnLayout(adj=True)

    #   Don't save image checkBox

    #   FrameLayout : Materials
    cmds.frameLayout(cll=1, label='Options', borderStyle='etchedIn', cl=True, bgc=[0.5, 0.3, 0.2])  # FrameLayout IN

    cmds.columnLayout(adj=True)

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    DontSaveImage_checkBox = cmds.checkBox(label='Don\'t Save Image')
    cmds.connectControl(DontSaveImage_checkBox, 'vraySettings.dontSaveImage')
    # cmds.setAttr('vraySettings.dontSaveImage',1)

    render_viewport_subdivision_checkBox = cmds.checkBox(label='render viewport subdivs')
    cmds.connectControl(render_viewport_subdivision_checkBox, 'vraySettings.globopt_render_viewport_subdivision')
    cmds.setAttr('vraySettings.globopt_render_viewport_subdivision', 1)

    cmds.text(label='Displace Max subdivs ')
    ddisplac_maxSubdivs_intField = cmds.intField()
    cmds.connectControl(ddisplac_maxSubdivs_intField, 'vraySettings.ddisplac_maxSubdivs')
    cmds.setAttr('vraySettings.ddisplac_maxSubdivs', 10)

    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    global optionMenu_test_resolution
    optionMenu_test_resolution = cmds.optionMenu(label='test resolution', cc=set_testResolution)
    cmds.menuItem(label='100%', da=1)
    cmds.menuItem(label='10%', da=2)
    cmds.menuItem(label='25%', da=3)
    cmds.menuItem(label='50%', da=4)
    cmds.menuItem(label='75%', da=5)
    cmds.menuItem(label='110%', da=6)
    cmds.menuItem(label='125%', da=7)
    cmds.menuItem(label='150%', da=8)

    cmds.iconTextButton(
        style='iconOnly',
        image1='T:/TOOLZ/SCRIPT/Maya/MAYA_2015/icons/reload_red_01.png',
        label='refresh', c=detect_testResolution, annotation='refresh')

    cmds.setParent('..')  # rowColumnLayout OUT

    detect_testResolution()

    cmds.setParent('..')  # FrameLayout OUT

    # cmds.separator()
    cmds.setParent('..')  # columnLayout OUT

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    UseVFB_checkBox = cmds.checkBox(label='Use V-Ray VFB')
    cmds.connectControl(UseVFB_checkBox, 'vraySettings.vfbOn')

    showVFB_button = cmds.button(h=20, w=100, label='Show V-Ray VFB', c='mel.eval(\'vray showVFB\')',
                                 bgc=[0.4, 0.7, 0.8])

    cmds.setParent('..')  # rowColumnLayout OUT

    #   FrameLayout : Materials
    cmds.frameLayout(cll=1, label='Materials', borderStyle='etchedIn', bgc=[0.3, 0.5, 0.2])  # FrameLayout IN

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    vrayMatOverride_checkBox = cmds.checkBox(label='Vray Grey Material Override',
                                             onCommand=enableMatOverride, offCommand=disableMatOverride)
    selectOvMtl_button = cmds.button(h=10, label='Select Mat', c=selectOverrideMaterial)
    emptySetOvMtl_button = cmds.button(h=20, label='Empty Set', c=emptySet_ExcludeVrayMatOv)
    emptySelOvMtl_button = cmds.button(h=20, label='Empty Selection', c=emptySel_ExcludeVrayMatOv)

    cmds.setParent('..')  # rowColumnLayout OUT

    if cmds.objExists('_matOverrideVray'):
        cmds.button(selectOvMtl_button, e=True, en=1)
    else:
        cmds.button(selectOvMtl_button, e=True, en=0)

    cmds.separator()

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    Map_checkBox = cmds.checkBox(label='Maps')
    cmds.connectControl(Map_checkBox, 'vraySettings.globopt_mtl_doMaps')

    ReflectRefrac_checkBox = cmds.checkBox(label='Reflection / Refraction')
    cmds.connectControl(ReflectRefrac_checkBox, 'vraySettings.globopt_mtl_reflectionRefraction')

    Glossyfx_checkBox = cmds.checkBox(label='Glossy Effects')
    cmds.connectControl(Glossyfx_checkBox, 'vraySettings.globopt_mtl_glossy')

    cmds.setParent('..')  # rowColumnLayout OUT
    cmds.setParent('..')  # FrameLayout OUT

    #   FrameLayout : Lighting / Geometry# FrameLayout IN
    cmds.frameLayout(cll=1, label='Lighting / Geometry / Env', borderStyle='etchedIn', cl=True, bgc=[0.1, 0.3, 0.7])

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN

    # GI_checkBox = cmds.checkBox(label='GI')
    # cmds.connectControl(GI_checkBox , 'vraySettings.giOn')

    DontRenderFI_checkBox = cmds.checkBox(label='Don\'t Render Final Image')
    cmds.connectControl(DontRenderFI_checkBox, 'vraySettings.globopt_gi_dontRenderImage')

    Displace_checkBox = cmds.checkBox(label='Displacement')
    cmds.connectControl(Displace_checkBox, 'vraySettings.globopt_geom_displacement')

    showGI_checkBox = cmds.checkBox(label='Show GI Only')
    cmds.connectControl(showGI_checkBox, 'vraySettings.globopt_light_onlyGI')

    cam_overrideEnvtex_checkBox = cmds.checkBox(label='Override Env')
    cmds.connectControl(cam_overrideEnvtex_checkBox, 'vraySettings.cam_overrideEnvtex')

    cam_overrideEnvtex_checkBox = cmds.checkBox(label='Use Env Volume')
    cmds.connectControl(cam_overrideEnvtex_checkBox, 'vraySettings.cam_environmentVolumeOn')

    cam_overrideEnvtex_checkBox = cmds.checkBox(label='Probabilistic Volume')
    cmds.connectControl(cam_overrideEnvtex_checkBox, 'vraySettings.globopt_probabilistic_vol_on')

    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.setParent('..')  # FrameLayout OUT

    #   FrameLayout : Camera ( Render Settings ) # FrameLayout IN
    cmds.frameLayout(cll=1, label='Camera', borderStyle='etchedIn', cl=True, bgc=[0.1, 0.4, 0.3])

    cmds.columnLayout()  # columnLayout IN
    dof_checkBox = cmds.checkBox(label='Deep of field')
    cmds.connectControl(dof_checkBox, 'vraySettings.cam_dofOn')

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    Mblur_checkBox = cmds.checkBox(label='Motion Blur')
    cmds.connectControl(Mblur_checkBox, 'vraySettings.cam_mbOn')

    CamMblur_checkBox = cmds.checkBox(label='Cam Motion Blur')
    cmds.connectControl(CamMblur_checkBox, 'vraySettings.cam_mbCameraMotionBlur')

    cmds.setParent('..')  # rowColumnLayout OUT
    cmds.setParent('..')  # columnLayout OUT
    cmds.setParent('..')  # FrameLayout OUT

    #   FrameLayout : Image sampler # FrameLayout IN
    global frameLayout_image_sampler
    frameLayout_image_sampler = cmds.frameLayout(cll=1, label='Image sampler', borderStyle='etchedIn',
                                                 bgc=[0.4, 0.4, 0.7])

    global optionMenu_image_sampler
    optionMenu_image_sampler = cmds.optionMenu(label='Sampler Type', changeCommand=set_sampler_type)
    cmds.menuItem(label='Bucket', da=4)
    cmds.menuItem(label='Progressive', da=3)

    cmds.connectControl(optionMenu_image_sampler, 'vraySettings.samplerType')

    bucket_min_shad_rate_intSliderGrp = cmds.intSliderGrp(cw3=[70, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                          l='min shad rate')
    cmds.connectControl(bucket_min_shad_rate_intSliderGrp, 'vraySettings.minShadeRate')

    global columnLayout_image_sampler
    columnLayout_image_sampler = cmds.columnLayout(p=frameLayout_image_sampler)  # rowColumnLayout  IN
    cmds.setParent('..')  # FrameLayout OUT

    cmds.separator(st='in')

    cmds.setParent('..')  # FrameLayout OUT

    #   FrameLayout : DMC Sampler # FrameLayout IN
    global frameLayout_DMC_sampler
    frameLayout_DMC_sampler = cmds.frameLayout(cll=1, label='DMC Sampler', borderStyle='etchedIn', cl=1,
                                               bgc=[0.4, 0.5, 0.7])

    global dmcs_useLocalSubdivs_checkBox
    dmcs_useLocalSubdivs_checkBox = cmds.checkBox(label='Use local subdivs', cc=cc_dmcs_useLocalSubdivs_checkBox)
    cmds.connectControl(dmcs_useLocalSubdivs_checkBox, 'vraySettings.dmcs_useLocalSubdivs')

    global dmcs_subdivsMult_floatSliderGrp
    dmcs_subdivsMult_floatSliderGrp = cmds.floatSliderGrp(cw3=[95, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                          l='subdivs Mult', field=True, minValue=0, maxValue=1)
    cmds.connectControl(dmcs_subdivsMult_floatSliderGrp, 'vraySettings.dmcs_subdivsMult')

    cc_dmcs_useLocalSubdivs_checkBox()

    #   FrameLayout : DMC Sampler advance# FrameLayout IN
    global frameLayout_DMC_sampler_advance
    frameLayout_DMC_sampler_advance = cmds.frameLayout(cll=1, label='DMC Sampler - advance', borderStyle='etchedIn',
                                                       fn='tinyBoldLabelFont', cl=True)

    dmcs_adaptiveAmount_floatSliderGrp = cmds.floatSliderGrp(cw3=[95, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                             l='adapt. Amount', pre=3)
    cmds.connectControl(dmcs_adaptiveAmount_floatSliderGrp, 'vraySettings.dmcs_adaptiveAmount')

    dmcs_adaptiveThreshold_floatSliderGrp = cmds.floatSliderGrp(cw3=[95, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                                l='adapt. Threshold', pre=3)
    cmds.connectControl(dmcs_adaptiveThreshold_floatSliderGrp, 'vraySettings.dmcs_adaptiveThreshold')

    dmcs_adaptiveMinSamples_intSliderGrp = cmds.intSliderGrp(cw3=[95, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                             l='adapt. Min Samples')
    cmds.connectControl(dmcs_adaptiveMinSamples_intSliderGrp, 'vraySettings.dmcs_adaptiveMinSamples')

    cmds.setParent('..')  # FrameLayout OUT
    cmds.setParent('..')  # FrameLayout OUT

    #   FrameLayout : GI # FrameLayout IN
    global frameLayout_GI
    frameLayout_GI = cmds.frameLayout(cll=1, label='GI', borderStyle='etchedIn', bgc=[0.1, 0.6, 0.6])

    cmds.columnLayout(adj=1, cal='left')  # columnLayout IN

    cmds.rowColumnLayout(numberOfColumns=2)

    global giOn_checkBox
    giOn_checkBox = cmds.checkBox(label='On')
    cmds.connectControl(giOn_checkBox, 'vraySettings.giOn')

    cmds.button(label='refresh', c=detect_GI_mode)

    cmds.setParent('..')  # rowColumnLayout OUT

    global optionMenu_GI_mode
    optionMenu_GI_mode = cmds.optionMenu(label='mode', cc=set_GI_engines)
    cmds.menuItem(label='Irradiance map / Light cache')
    cmds.menuItem(label='Brute force / Light cache')

    detect_GI_mode()

    cmds.rowColumnLayout(numberOfColumns=3)

    global GI_low_button
    global GI_medium_button
    global GI_high_button

    GI_low_button = cmds.button(label='low', c=lambda *args: set_GI_mode(0))
    GI_medium_button = cmds.button(label='medium', c=lambda *args: set_GI_mode(1))
    GI_high_button = cmds.button(label='high', c=lambda *args: set_GI_mode(2))

    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.setParent('..')  # columnLayout OUT

    cmds.setParent('..')  # FrameLayout OUT

    cmds.separator(h=20)

    activateBakeIrrMap_button = cmds.button(w=110, h=40,
                                            label='Set Color management to : Linear sRGB \n( render view )',
                                            c=setLinearWorkflow)

    cmds.separator()

    RLayerGlobal_button = cmds.button(h=18, label=('switch RenderLayer to \"Global\"'), c=switchCurrentRLayerGlobal,
                                      bgc=[0.4, 0.7, 0.8])

    # cmds.setParent('..')  # columnLayout OUT

    cmds.setParent('..')  # tabLayout OUT

    # TAB Global
    # ----------------------------------
    # ----------------------------------
    child1 = cmds.columnLayout(adj=True)

    #   FrameLayout : Setup Render Elements ( Render Settings ) # FrameLayout IN
    cmds.frameLayout(cll=1, label='Setup Render Elements', borderStyle='etchedIn')

    cmds.columnLayout()  # columnLayout IN

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    setupRGBPass_button = cmds.button(h=50, w=100, label='for RGB\nrender Layer\n(simple)',
                                      c=lambda *args: detectRLforRGB(setupREforRGB()), bgc=[0.4, 0.7, 0.8])
    setupRGBPass_button = cmds.button(h=30, w=100, label='for RGB\nrender Layer\n(total)',
                                      c=lambda *args: detectRLforRGB(setupREforRGB_V2()), bgc=[0.4, 0.7, 0.8])
    cmds.text(label='(diffuse,Gi,Lighting,\nReflection,Refraction,\nSSS,Self_Illum,Shadow,\nSpecular,BumpNormals)',
              fn='obliqueLabelFont')
    cmds.text(
        label='(diffuse,Gi,Lighting,\nReflection,Refraction,\nSSS,Self_Illum,Shadow,\nSpecular,BumpNormals\n + RAW)',
        fn='obliqueLabelFont')

    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    setupXPass_button = cmds.button(h=20, w=100, label='for XPASS\nrender Layer',
                                    c=lambda *args: detectRLforXPASS(setupREforXPASS()), bgc=[0.4, 0.7, 0.8])

    cmds.columnLayout()  # columnLayout IN
    setIDsOnAssets_button = cmds.button(h=30, w=120, label='set IDs attribut\n On Assets', c=setIDsOnAssets,
                                        bgc=[0.5, 0.8, 0.4])
    setIDsOnMaterials_button = cmds.button(h=30, w=120, label='set IDs attribut\n On Materials',
                                           c=setIDsOnMaterials, bgc=[0.5, 0.8, 0.4])
    cmds.setParent('..')  # columnLayout OUT

    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    setupAOPass_button = cmds.button(h=30, w=120, label='for Ambient Occlusion\nrender Layer',
                                     c=lambda *args: detectRLforAO(setupREforAO(20, 1, 1,64)), bgc=[0.4, 0.7, 0.8])
    setupAOLnWPass_button = cmds.button(h=30, w=120, label='for Ambient Occlusion \n ( Linear Workflow )\nrender Layer',
                                        c=lambda *args: detectRLforAOLnW(setupREforAOLnW(20, 1, 1,64)), bgc=[0.4, 0.7, 0.8])

    selectAO_button = cmds.button(h=30, w=120, label='select AO shader', c=selectAOMaterial)
    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.setParent('..')  # columnLayout OUT
    cmds.setParent('..')  # FrameLayout OUT

    #   FrameLayout : Assign KH Shaders # FrameLayout IN
    cmds.frameLayout(cll=1, label='Assign KH Shaders', borderStyle='etchedIn')

    cmds.columnLayout()  # columnLayout IN
    importKHPackShaders_button = cmds.button(h=20, label='Import KH pack Shaders', c=importKH, bgc=[0.4, 0.7, 0.8])

    cmds.setParent('..')  # columnLayout OUT

    cmds.separator()

    cmds.columnLayout()  # columnLayout IN
    importKHPackShaders_button = cmds.button(w=80, h=60, label='Assign Black\non All',
                                             c=lambda *args: detectRLfor_assign(assignKH(0 , SS_COLORS['BLACK'])),
                                                                                bgc=[0.13, 0.13, 0.13])
    cmds.setParent('..')  # columnLayout OUT

    cmds.rowColumnLayout(numberOfColumns=4)  # rowColumnLayout  IN
    importKHPackShaders_button = cmds.button(w=60, h=60, label='Assign On\nselected',
                                             c=lambda *args: detectRLfor_assign(assignKH(1, SS_COLORS['RED'])),
                                             bgc=[.5, 0, 0])
    importKHPackShaders_button = cmds.button(w=60, h=60, label='Assign On\nselected',
                                             c=lambda *args: detectRLfor_assign(assignKH(1, SS_COLORS['GREEN'])),
                                             bgc=[0, 0.5, 0.1])
    importKHPackShaders_button = cmds.button(w=60, h=60, label='Assign On\nselected',
                                             c=lambda *args: detectRLfor_assign(assignKH(1, SS_COLORS['BLUE'])),
                                             bgc=[0, 0.3, 0.5])
    importKHPackShaders_button = cmds.button(w=60, h=60, label='Assign On\nselected',
                                             c=lambda *args: detectRLfor_assign(assignKH(1, SS_COLORS['BLACK'])),
                                             bgc=[0.13, 0.13, 0.13])
    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.setParent('..')  # FrameLayout OUT

    #   FrameLayout : Others # FrameLayout IN
    cmds.frameLayout(cll=1, label='Others', borderStyle='etchedIn')

    cmds.columnLayout()  # columnLayout IN

    activateBakeIrrMap_button = cmds.button(w=100, h=30, label='activate For Bake\nIrradiance Map', c=lambda *args: bakeIrrMap(1),
                                            bgc=[0.3, 0.8, 0.5])

    cmds.setParent('..')  # columnLayout OUT

    cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN
    desactivateBakeIrrMap_button = cmds.button(w=100, h=30, label='desactivate Bake\nIrradiance Map', c=lambda *args: bakeIrrMap(2),
                                               bgc=[0.4, 0.7, 0.8])
    alertBakeIrrMap = ''
    alertBakeIrrMap_text = cmds.text(label=alertBakeIrrMap)

    cmds.setParent('..')  # rowColumnLayout OUT

    cmds.separator()

    cmds.columnLayout()  # columnLayout IN

    activateBakeIrrMap_button = cmds.button(w=110, h=25, label='set Linear Workflow', c=setLinearWorkflow)

    cmds.setParent('..')  # columnLayout OUT

    cmds.setParent('..')  # FrameLayout OUT

    # Rename TabLayout
    # ----------------
    cmds.tabLayout(tabs, edit=True, tabLabel=((child0, 'Global'), (child1, 'Tools')), sti=1)
    # ----------------

    # Show Windows
    cmds.showWindow(win)
    # Resize Windows
    cmds.window(win, edit=True, h=700)

    if cmds.dockControl(version + '_dock', ex=True):
        cmds.deleteUI(version + '_dock')
        cmds.dockControl(version + '_dock', w=310, area='left', content=version, l=version)
    else:
        cmds.dockControl(version + '_dock', w=310, area='left', content=version, l=version)

    # Proc
    # ----
    detectMatOverride()
    createSet_ExcludeVrayMatOv()
    detectHideRV_checkbox()
    bakeIrrMap(0)
    # applySavedValues()
    setLinearWorkflow()
    # saveValues()
    mel.eval('vray showVFB')
    # ----


def detectMatOverride(*args):
    import maya.cmds as cmds

    if cmds.objExists('_matOverrideVray'):
        cmds.button(selectOvMtl_button, e=True, en=1)
        cmds.checkBox(vrayMatOverride_checkBox, e=True, v=1)


def createSet_ExcludeVrayMatOv(*args):
    import maya.cmds as cmds

    #   create Set _ExcludeVrayMatOv
    cmds.select(d=True)
    if not cmds.objExists('_ExcludeVrayMatOv'):
        createSetResult = cmds.sets(name='_ExcludeVrayMatOv')


def emptySet_ExcludeVrayMatOv(*args):
    import maya.cmds as cmds

    if cmds.objExists('_ExcludeVrayMatOv'):
        lsConnections = cmds.listConnections('_ExcludeVrayMatOv', c=False, plugs=True)
        if lsConnections is not None:
            for connection in lsConnections:
                connectionTPS = cmds.listConnections(connection + '[0]', plugs=True, t='objectSet')
                cmds.disconnectAttr(connection + '[0]', connectionTPS[0])


def emptySel_ExcludeVrayMatOv(*args):
    import maya.cmds as cmds

    lsConnections = cmds.ls(sl=True)
    if lsConnections is not None:
        for connection in lsConnections:
            connectionTPS = cmds.listConnections(connection + '.instObjGroups[0]', plugs=True, t='objectSet')
            cmds.disconnectAttr(connection + '.instObjGroups[0]', connectionTPS[0])


def detectHideRV_checkbox(*args):
    import maya.cmds as cmds

    string = 'evalDeferred -lp \"if (`window -q -ex \\\"renderViewWindow\\\"`){windowPref -r \\\"renderViewWindow\\\"; deleteUI -wnd \\\"renderViewWindow\\\";};\";'
    if cmds.getAttr('defaultRenderGlobals.preMel') == string:
        cmds.checkBox(hideRenderView_checkBox, e=True, v=1)


def enableHideRV(*args):
    import maya.cmds as cmds

    string = 'evalDeferred -lp \"if (`window -q -ex \\\"renderViewWindow\\\"`){windowPref -r \\\"renderViewWindow\\\"; deleteUI -wnd \\\"renderViewWindow\\\";};\";'
    cmds.setAttr('defaultRenderGlobals.preMel', string, type='string')


def disableHideRV(*args):
    import maya.cmds as cmds

    string = ''
    cmds.setAttr('defaultRenderGlobals.preMel', string, type='string')


def enableMatOverride(*args):
    import maya.cmds as cmds
    import maya.mel as mel

    #   buffering Selected
    bufferSel = cmds.ls(sl=True)

    #   create Base Material , detect if its already exist

    if cmds.objExists('_matOverrideVray'):
        print('do nothing')
    else:
        # if not cmds.objExists('_matOverrideVray'):
        cmds.shadingNode('VRayMtl', asShader=True, n='_matOverrideVray')
        #   Create gamma correct for linear workflow
        shadingNode = '_matOverrideVray'
        gammaNode = cmds.shadingNode('gammaCorrect', asUtility=1, n=shadingNode + '_gamma')
        cmds.setAttr(gammaNode + '.gammaX', 0.45)
        cmds.setAttr(gammaNode + '.gammaY', 0.45)
        cmds.setAttr(gammaNode + '.gammaZ', 0.45)
        cmds.setAttr(gammaNode + '.value', 0.5, 0.5, 0.5)
        cmds.connectAttr(gammaNode + '.outValue', '_matOverrideVray.diffuseColor')

    #   create Set _ExcludeVrayMatOv
    if not cmds.objExists('_ExcludeVrayMatOv'):
        createSetResult = cmds.sets(name='_ExcludeVrayMatOv')

    #   list All SG engines
    allSG = cmds.ls(type='shadingEngine')
    #   SG = 'VRayMtl4SG'
    for SG in allSG:
        if not mel.eval('attributeExists vrayEnableSpecificSurfaceShader ' + SG):
            mel.eval('vray addAttributesFromGroup ' + SG + ' vray_specific_mtl 1;')
            mel.eval('vrayAddAttr ' + SG + ' vrayEnableAllOverrides;')
            mel.eval('vrayAddAttr ' + SG + ' vrayEnableSpecificSurfaceShader;')
            mel.eval('vrayAddAttr ' + SG + ' vraySpecificSurfaceShader;')
            mel.eval('vrayAddAttr ' + SG + ' vrayEnableGIMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayGIMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayEnableReflectMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayReflectMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayEnableRefractMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayRefractMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayEnableShadowMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayShadowMaterial;')
            mel.eval('vrayAddAttr ' + SG + ' vrayEnableEnvironmentOverride;')
            mel.eval('vrayAddAttr ' + SG + ' vrayMtlEnvironmentOverride;')
            mel.eval('vrayAddAttr ' + SG + ' vrayMtlEnvironmentPriority;')
            cmds.setAttr(SG + '.vrayEnableSpecificSurfaceShader', 1)
        cmds.setAttr(SG + '.vrayEnableSpecificSurfaceShader', 1)
        # testConn = cmds.connectionInfo(SG+".vraySpecificSurfaceShader" , sfd=True)
        if not cmds.connectionInfo(SG + ".vraySpecificSurfaceShader", sfd=True):
            cmds.connectAttr('_matOverrideVray.outColor', SG + '.vraySpecificSurfaceShader', force=True)

            #   Exclude All In _ExcludeVrayMatOv Set
        cmds.select('_ExcludeVrayMatOv', hi=True)
        ls_ExcludeGrey = cmds.ls(sl=True, type='shape')

        for node in ls_ExcludeGrey:
            lsSG = cmds.listConnections(node, type='shadingEngine')
            if lsSG is not None:
                if mel.eval('attributeExists vrayEnableSpecificSurfaceShader ' + lsSG[0]):
                    cmds.setAttr(lsSG[0] + '.vrayEnableSpecificSurfaceShader', 0)
        if mel.eval('attributeExists vrayEnableSpecificSurfaceShader initialParticleSE'):
            cmds.setAttr('initialParticleSE.vrayEnableSpecificSurfaceShader', 0)

    if len(bufferSel) > 0:
        cmds.select(bufferSel)

    cmds.button(selectOvMtl_button, e=True, en=1)


def disableMatOverride(*args):
    import maya.cmds as cmds

    listAllVrayCheckBoxEnable = cmds.ls('*.vrayEnableSpecificSurfaceShader', r=True)
    for CheckBox in listAllVrayCheckBoxEnable:
        cmds.setAttr(CheckBox, 0)
    '''
    if cmds.objExists('_matOverrideVray'):
        cmds.delete('_matOverrideVray')
        cmds.delete('_matOverrideVray_gamma')
    '''
    cmds.button(selectOvMtl_button, e=True, en=0)


def selectOverrideMaterial(*args):
    import maya.cmds as cmds

    if cmds.objExists('_matOverrideVray'):
        cmds.select('_matOverrideVray')


def selectAOMaterial(*args):
    import maya.cmds as cmds

    VRayAO_sel = cmds.ls('AO_VRayDirt', r=True)
    if not VRayAO_sel == []:
        cmds.select(VRayAO_sel[0])


def applySavedValues(*args):
    import maya.cmds as cmds

    nodeType = 'VRaySettingsNode'
    ppath = cmds.internalVar(userPrefDir=True)
    ppath = ppath.replace('prefs', 'presets/attrPresets')
    ppath = ppath + nodeType
    preset = '_tmpSettings'
    ppath_preset = (ppath + '/' + preset + '.mel')

    # create Folder
    if not os.path.exists(ppath):
        os.makedirs(ppath)

    file = ppath_preset
    f = open(file, 'r')
    for line in f:
        # print(line, end=' ')
        print(line)
        if ('imap_minRate' in line) == True:
            print("imap_minRate")
            print(line)
            # line = 'blendAttr "imap_minRate" -3;'
            result = line.replace(";", '')
            result = result.split(' ')
            print(result)
            if result is not None:
                cmds.setAttr('vraySettings.imap_minRate', int(result[len(result) - 2]))
        if ('imap_maxRate' in line) == True:
            print("imap_maxRate")
            result = line.replace(";", '')
            result = result.split(' ')
            if result is not None:
                cmds.setAttr('vraySettings.imap_maxRate', int(result[len(result) - 2]))
        if ('"subdivs"' in line) == True:
            print("subdivs")
            result = line.replace(";", '')
            result = result.split(' ')
            print(result)
            if result is not None:
                cmds.setAttr('vraySettings.subdivs', int(result[len(result) - 2]))
        if ('dmcThreshold' in line) == True:
            print("dmcThreshold")
            result = line.replace(";", '')
            result = result.split(' ')
            if result is not None:
                cmds.setAttr('vraySettings.dmcThreshold', float(result[len(result) - 2]))
        if ('dmcs_subdivsMult' in line) == True:
            print("dmcs_subdivsMult")
            result = line.replace(";", '')
            result = result.split(' ')
            if result is not None:
                cmds.setAttr('vraySettings.dmcs_subdivsMult', float(result[len(result) - 2]))

    f.close()


def saveValues(*args):
    import maya.cmds as cmds

    dmcThreshold = cmds.getAttr('vraySettings.dmcThreshold')
    sudivs = cmds.getAttr('vraySettings.subdivs')
    imap_minRate = cmds.getAttr('vraySettings.imap_minRate')
    imap_maxRate = cmds.getAttr('vraySettings.imap_maxRate')
    dmcs_subdivsMult = cmds.getAttr('vraySettings.dmcs_subdivsMult')

    nodeType = 'VRaySettingsNode'
    ppath = cmds.internalVar(userPrefDir=True)
    ppath = ppath.replace('prefs', 'presets/attrPresets')
    ppath = ppath + nodeType
    preset = '_tmpSettings'
    ppath_preset = (ppath + '/' + preset + '.mel')

    # create Folder
    if not os.path.exists(ppath):
        os.makedirs(ppath)

    # create String with values
    fill_text = '// requires maya \"2012\";\nstartAttrPreset( \"VRaySettingsNode\" ); \nblendAttr \"imap_minRate\" ' + str(
        imap_minRate) + '; \nblendAttr \"imap_maxRate\" ' + str(imap_maxRate) + '; \nblendAttr \"subdivs\" ' + str(
        sudivs) + '; \nblendAttr \"dmcThreshold\" ' + str(dmcThreshold) + '; \nblendAttr \"dmcs_subdivsMult\" ' + str(
        dmcs_subdivsMult) + '; \nendAttrPreset();'

    file = ppath_preset
    f = open(file, 'w')
    f.write(fill_text)
    f.close()

    cmds.floatFieldGrp(saved_Threshold, e=True, v1=dmcThreshold)
    cmds.intFieldGrp(saved_subdivs, e=True, v1=sudivs)
    cmds.intFieldGrp(saved_min, e=True, v1=imap_minRate)
    cmds.intFieldGrp(saved_max, e=True, v1=imap_maxRate)
    cmds.floatFieldGrp(saved_DMCSampler, e=True, v1=dmcs_subdivsMult)


def resetValues(*args):
    import maya.mel as mel

    mel.eval('applyPresetToNode \"vraySettings\" \"\" \"\" \"_tmpSettings\" 1;')


def draftMode(*args):
    import maya.cmds as cmds

    cmds.setAttr('vraySettings.imap_minRate', -5);
    cmds.setAttr('vraySettings.imap_maxRate', -3);
    cmds.setAttr('vraySettings.subdivs', 100);
    cmds.setAttr('vraySettings.dmcThreshold', 0.03);
    cmds.setAttr('vraySettings.dmcs_subdivsMult', 0.1);


def IntermediateMode(*args):
    import maya.cmds as cmds

    cmds.setAttr('vraySettings.imap_minRate', -5);
    cmds.setAttr('vraySettings.imap_maxRate', -3);
    cmds.setAttr('vraySettings.subdivs', 500);
    cmds.setAttr('vraySettings.dmcThreshold', 0.015);
    cmds.setAttr('vraySettings.dmcs_subdivsMult', 0.5);


def switchCurrentRLayerGlobal(*args):
    import maya.cmds as cmds

    getRlayerOption = cmds.getAttr(cmds.editRenderLayerGlobals(q=True, currentRenderLayer=True) + '.global')
    cmds.setAttr(cmds.editRenderLayerGlobals(q=True, currentRenderLayer=True) + '.global', not getRlayerOption)


def bakeIrrMap(mode):
    import maya.cmds as cmds

    #   mode = 0 -----> just do nothing
    #   mode = 1 -----> activate option in render Settings to bake Iradiance Map
    #   mode = 2 -----> desactivate option in render Settings to bake Iradiance Map

    if mode == 1:
        cmds.setAttr('vraySettings.globopt_gi_dontRenderImage', 1)
        cmds.setAttr('vraySettings.imap_useCameraPath', 1)

    if mode == 2:
        cmds.setAttr('vraySettings.globopt_gi_dontRenderImage', 0)
        cmds.setAttr('vraySettings.imap_useCameraPath', 0)

    if mode == 0:
        print("---->    bakeIrrMap : \"detection Mode\"")
    if cmds.getAttr('vraySettings.globopt_gi_dontRenderImage') == 1 or cmds.getAttr(
            'vraySettings.imap_useCameraPath') == 1:
        if cmds.getAttr('vraySettings.globopt_gi_dontRenderImage') == 1:
            value1 = 'ON'
        else:
            value1 = 'OFF'
        if cmds.getAttr('vraySettings.imap_useCameraPath') == 1:
            value2 = 'ON'
        else:
            value2 = 'OFF'
        cmds.text(alertBakeIrrMap_text, e=True,
                  label='don\'t Render Image is \'' + value1 + '\'\nuse Camera Path \'' + value2 + '\'', bgc=[1, 0, 0])
    else:
        cmds.text(alertBakeIrrMap_text, e=True, label='')


def setLinearWorkflow(*args):
    import maya.cmds as cmds

    cmds.setAttr('vraySettings.cmap_type', 6)
    cmds.setAttr('vraySettings.cmap_darkMult', 1)
    cmds.setAttr('vraySettings.cmap_brightMult', 1)
    cmds.setAttr('vraySettings.cmap_gamma', 2.2)
    cmds.setAttr('vraySettings.cmap_affectBackground', 0)
    cmds.setAttr('vraySettings.cmap_subpixelMapping', 1)
    cmds.setAttr('vraySettings.cmap_adaptationOnly', 1)
    cmds.setAttr('vraySettings.cmap_linearworkflow', 0)
    cmds.setAttr('defaultViewColorManager.imageColorProfile', 2)


def set_sampler_type(*args):
    import maya.cmds as cmds
    global columnLayout_image_sampler
    global progr_ray_bundle_size_intSliderGrp_saved
    global bucket_min_intSliderGrp_saved
    global bucket_max_intSliderGrp_saved
    global bucket_threshold_floatSliderGrp_saved
    global progr_min_intSliderGrp_saved
    global progr_max_intSliderGrp_saved
    global progr_noise_threshold_floatSliderGrp_saved
    global progr_max_RT_floatSliderGrp_saved

    if cmds.columnLayout(columnLayout_image_sampler, ex=True):
        cmds.deleteUI(columnLayout_image_sampler)
    samplerType = cmds.optionMenu(optionMenu_image_sampler, q=True, v=True)

    if samplerType == 'Bucket':

        columnLayout_image_sampler = cmds.columnLayout(p=frameLayout_image_sampler)  # rowColumnLayout  IN

        cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN

        bucket_min_intSliderGrp = cmds.intSliderGrp(cw3=[65, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                    l='Min subdivs')
        cmds.connectControl(bucket_min_intSliderGrp, 'vraySettings.dmcMinSubdivs')

        bucket_min_intSliderGrp_saved = cmds.intFieldGrp(cw2=[20, 30], cl2=['left', 'left'], en=0, l='-->',
                                                         bgc=[0.1, 0.2, 0.2])

        bucket_max_intSliderGrp = cmds.intSliderGrp(cw3=[65, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                    l='Max subdivs')
        cmds.connectControl(bucket_max_intSliderGrp, 'vraySettings.dmcMaxSubdivs')


        bucket_max_intSliderGrp_saved = cmds.intFieldGrp(cw2=[20, 50], cl2=['left', 'left'], en=0, l='-->',
                                                         bgc=[0.1, 0.2, 0.2])

        bucket_threshold_floatSliderGrp = cmds.floatSliderGrp(cw3=[65, 50, 50], cl3=['left', 'left', 'left'],
                                                              label='Threshold', pre=3, field=True, minValue=0,
                                                              maxValue=0.1)
        cmds.connectControl(bucket_threshold_floatSliderGrp, 'vraySettings.dmcThreshold')

        bucket_threshold_floatSliderGrp_saved = cmds.floatFieldGrp(cw2=[20, 50], cl2=['left', 'left'], en=0,
                                                                   label='-->', bgc=[0.1, 0.2, 0.2])

        cmds.setParent('..')  # rowColumnLayout OUT

        cmds.setParent('..')  # columnLayout OUT

    if samplerType == 'Progressive':
        # global columnLayout_image_sampler
        columnLayout_image_sampler = cmds.columnLayout(p=frameLayout_image_sampler)  # rowColumnLayout  IN

        cmds.rowColumnLayout(numberOfColumns=2)  # rowColumnLayout  IN

        progr_min_intSliderGrp = cmds.intSliderGrp(cw3=[70, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                   l='Min subdivs')
        cmds.connectControl(progr_min_intSliderGrp, 'vraySettings.progressiveMinSubdivs')

        progr_min_intFieldGrp_saved = cmds.intFieldGrp(cw2=[20, 30], cl2=['left', 'left'], en=0, l='-->',
                                                       bgc=[0.1, 0.2, 0.2])

        progr_max_intSliderGrp = cmds.intSliderGrp(cw3=[70, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                   l='Max subdivs')
        cmds.connectControl(progr_max_intSliderGrp, 'vraySettings.progressiveMaxSubdivs')

        progr_max_intSliderGrp_saved = cmds.intFieldGrp(cw2=[20, 50], cl2=['left', 'left'], en=0, l='-->',
                                                        bgc=[0.1, 0.2, 0.2])

        progr_noise_threshold_floatSliderGrp = cmds.floatSliderGrp(cw3=[70, 50, 50], cl3=['left', 'left', 'left'],
                                                                   label='Noise Thresh.', pre=3, field=True)
        cmds.connectControl(progr_noise_threshold_floatSliderGrp, 'vraySettings.progressiveThreshold')

        progr_noise_threshold_floatSliderGrp_saved = cmds.floatFieldGrp(cw2=[20, 50], cl2=['left', 'left'], en=0,
                                                                        label='-->', bgc=[0.1, 0.2, 0.2])

        progr_max_RT_floatSliderGrp = cmds.floatSliderGrp(cw3=[70, 50, 50], cl3=['left', 'left', 'left'],
                                                          label='max RT', fieldMaxValue=9999, field=True)
        cmds.connectControl(progr_max_RT_floatSliderGrp, 'vraySettings.progressiveMaxTime')

        progr_max_RT_floatSliderGrp_saved = cmds.floatFieldGrp(cw2=[20, 50], cl2=['left', 'left'], en=0, label='-->',
                                                               bgc=[0.1, 0.2, 0.2])

        progr_ray_bundle_size_intSliderGrp = cmds.intSliderGrp(cw3=[70, 50, 50], cl3=['left', 'left', 'left'], f=True,
                                                               l='ray bun. size')
        cmds.connectControl(progr_ray_bundle_size_intSliderGrp, 'vraySettings.progressiveBundleSize')

        progr_ray_bundle_size_intSliderGrp_saved = cmds.intFieldGrp(cw2=[20, 50], cl2=['left', 'left'], en=0, l='-->',
                                                                    bgc=[0.1, 0.2, 0.2])

        cmds.setParent('..')  # rowColumnLayout OUT

        cmds.setParent('..')  # columnLayout OUT

        cmds.setParent('..')  # columnLayout OUT


def cc_dmcs_useLocalSubdivs_checkBox(*args):
    import maya.cmds as cmds

    cmds.floatSliderGrp(dmcs_subdivsMult_floatSliderGrp, e=True,
                        en=cmds.checkBox(dmcs_useLocalSubdivs_checkBox, q=True, v=True))


def detect_GI_mode(*args):
    import maya.cmds as cmds

    if cmds.getAttr('vraySettings.primaryEngine') == 0 and cmds.getAttr('vraySettings.secondaryEngine') == 3:
        cmds.optionMenu(optionMenu_GI_mode, e=True, v='Irradiance map / Light cache')

    if cmds.getAttr('vraySettings.primaryEngine') == 2 and cmds.getAttr('vraySettings.secondaryEngine') == 3:
        cmds.optionMenu(optionMenu_GI_mode, e=True, v='Brute force / Light cache')


def set_GI_mode(mode):
    import maya.cmds as cmds

    # if cmds.optionMenu( optionMenu_GI_mode , q=True , v=True )=='Irradiance map / Light cache':
    if mode == 0:  # LOW MODE
        print("LOW")
        cmds.setAttr('vraySettings.imap_currentPreset', 2)
        cmds.setAttr('vraySettings.imap_subdivs', 25)
        cmds.setAttr('vraySettings.imap_interpSamples', 10)
        cmds.setAttr('vraySettings.subdivs', 500)

        cmds.button(GI_low_button, e=True, bgc=[1, 0.2, 0.2])
        cmds.button(GI_medium_button, e=True, bgc=[0.5, 0.5, 0.5])
        cmds.button(GI_high_button, e=True, bgc=[0.5, 0.5, 0.5])

    if mode == 1:  # MEDIUM MODE
        print("MEDIUM")
        cmds.setAttr('vraySettings.imap_currentPreset', 4)
        cmds.setAttr('vraySettings.imap_subdivs', 50)
        cmds.setAttr('vraySettings.imap_interpSamples', 20)
        cmds.setAttr('vraySettings.subdivs', 1000)

        cmds.button(GI_low_button, e=True, bgc=[0.5, 0.5, 0.5])
        cmds.button(GI_medium_button, e=True, bgc=[1, 0.2, 0.2])
        cmds.button(GI_high_button, e=True, bgc=[0.5, 0.5, 0.5])

    if mode == 2:  # HIGH MODE
        print("HIGH")
        cmds.setAttr('vraySettings.imap_currentPreset', 4)
        cmds.setAttr('vraySettings.imap_subdivs', 100)
        cmds.setAttr('vraySettings.imap_interpSamples', 40)
        cmds.setAttr('vraySettings.subdivs', 1500)

        cmds.button(GI_low_button, e=True, bgc=[0.5, 0.5, 0.5])
        cmds.button(GI_medium_button, e=True, bgc=[0.5, 0.5, 0.5])
        cmds.button(GI_high_button, e=True, bgc=[1, 0.2, 0.2])


def set_GI_engines(*args):
    import maya.cmds as cmds

    if cmds.optionMenu(optionMenu_GI_mode, q=True, v=True) == 'Irradiance map / Light cache':
        cmds.setAttr('vraySettings.primaryEngine', 0)
        cmds.setAttr('vraySettings.secondaryEngine', 3)

    if cmds.optionMenu(optionMenu_GI_mode, q=True, v=True) == 'Brute force / Light cache':
        cmds.setAttr('vraySettings.primaryEngine', 2)
        cmds.setAttr('vraySettings.secondaryEngine', 3)


def set_testResolution(*args):
    import maya.cmds as cmds

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '100%':
        cmds.optionVar(intValue=('renderViewTestResolution', 1))

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '10%':
        cmds.optionVar(intValue=('renderViewTestResolution', 2))

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '25%':
        cmds.optionVar(intValue=('renderViewTestResolution', 3))

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '50%':
        cmds.optionVar(intValue=('renderViewTestResolution', 4))

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '75%':
        cmds.optionVar(intValue=('renderViewTestResolution', 5))

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '110%':
        cmds.optionVar(intValue=('renderViewTestResolution', 6))

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '125%':
        cmds.optionVar(intValue=('renderViewTestResolution', 7))

    if cmds.optionMenu(optionMenu_test_resolution, q=True, v=True) == '150%':
        cmds.optionVar(intValue=('renderViewTestResolution', 8))


def detect_testResolution(*args):
    import maya.cmds as cmds
    import maya.mel as mel

    if mel.eval('optionVar -q renderViewTestResolution') == 1:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='100%')
    if mel.eval('optionVar -q renderViewTestResolution') == 2:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='10%')
    if mel.eval('optionVar -q renderViewTestResolution') == 3:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='25%')
    if mel.eval('optionVar -q renderViewTestResolution') == 4:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='50%')
    if mel.eval('optionVar -q renderViewTestResolution') == 5:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='75%')
    if mel.eval('optionVar -q renderViewTestResolution') == 6:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='110%')
    if mel.eval('optionVar -q renderViewTestResolution') == 7:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='125%')
    if mel.eval('optionVar -q renderViewTestResolution') == 8:
        cmds.optionMenu(optionMenu_test_resolution, e=True, v='150%')


class VrayTools(Tool):
    """
    <h3>Open Vrak</h3>
    """

    def __init__(self, toolbox):
        super(VrayTools, self).__init__(toolbox)

    def title(self):
        return "VRay Tools"

    def icon(self):
        return "vray"

    def color(self):
        return 64, 33, 20

    @classmethod
    def show_vray_tools(clsh):
        vrayToolBox_V15()
        set_sampler_type()

    def run(self, session, environment, context_oid):
        self.show_vray_tools()


VrayTools(get_toolbox("Lighting"))
