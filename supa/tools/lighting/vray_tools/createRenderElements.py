#   Create Render Element for :
#------------------------------


#   RGB
#------
def detectRLforRGB(launchProc):
    from .detect_currentRenderLayer import detect_currentRenderLayer
    # detect if the user is the "defaultRenderLayer"
    
    #   detect_currentRenderLayer(mode , runDef ):
    #   mode = 0 -----> the current render layer have to be the 'defaultRenderLayer'
    #   mode = 1 -----> the current render Layer have to an other Render Layer than the 'defaultRenderLayer'
    detect_currentRenderLayer( 1, launchProc)


def setupREforRGB():
    import maya.cmds as cmds
    import maya.mel as mel

    #create render element
    
    if not cmds.objExists('vrayRE_Diffuse') : mel.eval('vrayAddRenderElement diffuseChannel')
    if not cmds.objExists('vrayRE_Reflection') : mel.eval('vrayAddRenderElement reflectChannel')
    if not cmds.objExists('vrayRE_Refraction') : mel.eval('vrayAddRenderElement refractChannel')
    if not cmds.objExists('vrayRE_Self_Illumination') : mel.eval('vrayAddRenderElement selfIllumChannel')
    if not cmds.objExists('vrayRE_Shadow') : mel.eval('vrayAddRenderElement shadowChannel')
    if not cmds.objExists('vrayRE_Specular') : mel.eval('vrayAddRenderElement specularChannel')
    if not cmds.objExists('vrayRE_Lighting') : mel.eval('vrayAddRenderElement lightingChannel')
    if not cmds.objExists('vrayRE_GI') : mel.eval('vrayAddRenderElement giChannel')
    if not cmds.objExists('vrayRE_BumpNormals') : mel.eval('vrayAddRenderElement bumpNormalsChannel')
    if not cmds.objExists('vrayRE_SSS') : mel.eval('vrayAddRenderElement FastSSS2Channel')
    
def setupREforRGB_V2():
    import maya.cmds as cmds
    import maya.mel as mel

    #create render element
    
    if not cmds.objExists('vrayRE_Diffuse') : mel.eval('vrayAddRenderElement diffuseChannel')
    
    if not cmds.objExists('vrayRE_Reflection') : mel.eval('vrayAddRenderElement reflectChannel')
    if not cmds.objExists('vrayRE_Raw_Reflection') : mel.eval('vrayAddRenderElement rawReflectionChannel')
    if not cmds.objExists('vrayRE_Reflection_Filter') : mel.eval('vrayAddRenderElement reflectionFilterChannel')
    if not cmds.objExists('vrayRE_Reflection_glossiness') : mel.eval('vrayAddRenderElement reflectGlossinessChannel')
    if not cmds.objExists('vrayRE_Reflection_hilight_glossiness') : mel.eval('vrayAddRenderElement reflectHilightGlossinessChannel')
    
    if not cmds.objExists('vrayRE_Refraction') : mel.eval('vrayAddRenderElement refractChannel')
    if not cmds.objExists('vrayRE_Raw_Refraction') : mel.eval('vrayAddRenderElement rawRefractionChannel')
    if not cmds.objExists('vrayRE_Refraction_Filter') : mel.eval('vrayAddRenderElement refractionFilterChannel')
    if not cmds.objExists('vrayRE_Refraction_glossiness') : mel.eval('vrayAddRenderElement refractGlossinessChannel')
    
    if not cmds.objExists('vrayRE_Self_Illumination') : mel.eval('vrayAddRenderElement selfIllumChannel')
    
    if not cmds.objExists('vrayRE_Shadow') : mel.eval('vrayAddRenderElement shadowChannel')
    if not cmds.objExists('vrayRE_Raw_Shadow') : mel.eval('vrayAddRenderElement rawShadowChannel')
    
    if not cmds.objExists('vrayRE_Specular') : mel.eval('vrayAddRenderElement specularChannel')
    
    if not cmds.objExists('vrayRE_Lighting') : mel.eval('vrayAddRenderElement lightingChannel')
    if not cmds.objExists('vrayRE_Raw_Light') : mel.eval('vrayAddRenderElement rawLightChannel')
    
    if not cmds.objExists('vrayRE_GI') : mel.eval('vrayAddRenderElement giChannel')
    if not cmds.objExists('vrayRE_Raw_GI') : mel.eval('vrayAddRenderElement rawGiChannel')
    
    if not cmds.objExists('vrayRE_BumpNormals') : mel.eval('vrayAddRenderElement bumpNormalsChannel')
    if not cmds.objExists('vrayRE_SSS') : mel.eval('vrayAddRenderElement FastSSS2Channel')
    
    if not cmds.objExists('vrayRE_Total_Light') : mel.eval('vrayAddRenderElement totalLightChannel')
    if not cmds.objExists('vrayRE_Raw_Total_Light') : mel.eval('vrayAddRenderElement rawTotalLightChannel')
    




#   XPASS
#--------
def detectRLforXPASS(launchProc):
    from .detect_currentRenderLayer import detect_currentRenderLayer
    # detect if the user is the "defaultRenderLayer"
    
    #   detect_currentRenderLayer(mode , runDef ):
    #   mode = 0 -----> the current render layer have to be the 'defaultRenderLayer'
    #   mode = 1 -----> the current render Layer have to an other Render Layer than the 'defaultRenderLayer'
    detect_currentRenderLayer( 1, launchProc)


def setupREforXPASS():
    import maya.cmds as cmds
    import maya.mel as mel

    #   Import Xpass pack Shaders
    if cmds.ls( 'PWORLD_ss' , r=True ) ==[]:
        cmds.file('T:/TOOLZ/SCRIPT/Maya/MAYA_2012/BDD/SHADERS/XTRAPASS-VRAY/XTRAPASS-VRAY-02-2012-CQ.ma' , r=True , type='mayaAscii' , gl=True , loadReferenceDepth='all' , namespace='XTRAPASS' )

    #create render element
    passType = ["PWORLD",
                "PCAM",
                "UV",
                "UVREFRACT",
                "FACINGRATIO"]
    
    #if not cmds.objExists('vrayRE_Diffuse') : mel.eval('vrayAddRenderElement diffuseChannel')
    
    #   passType_TPS = passType[0]
    for passType_TPS in passType:
        #creation de Node Render Element et du renommage en fonction de la passe
        #-----------------------------------------------------------------------
        
        if not cmds.objExists(passType_TPS+'_vrayRE') :
            mel.eval('vrayAddRenderElement ExtraTexElement')
            RE = cmds.ls(sl=True)
            RE[0] = cmds.rename(RE[0] , passType_TPS+"_vrayRE")
            cmds.setAttr(RE[0]+'.vray_explicit_name_extratex' , passType_TPS , type='string')
            
            listPassType_ss = cmds.ls(passType_TPS+'_ss*' , r=True )
             
            if not listPassType_ss==[]:
                cmds.connectAttr(listPassType_ss[0]+'.outColor' ,  RE[0]+'.vray_texture_extratex')
                
            cmds.editRenderLayerAdjustment(RE[0]+'.enabled')

            if passType_TPS == "NWORLD" or passType_TPS == "PCAM" or passType_TPS == "PWORLD" or  passType_TPS == "UV" or  passType_TPS == "UVREFRACT":
                cmds.setAttr(RE[0]+'.vray_filtering_extratex' , 0)
                

    #   creation de la pass de Normal
    vrayRE = 'NWORLD'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement normalsChannel')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_name_normals' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')
        cmds.setAttr(vrayRE+'_vrayRE.vray_filtering_normals' , 0)  

    #   creation de la pass de Velocity
    vrayRE = 'VELOCITY'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement velocityChannel')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_filename_velocity' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')
        cmds.setAttr(vrayRE+'_vrayRE.vray_filtering_velocity' , 0)    
        cmds.setAttr(vrayRE+'_vrayRE.vray_clamp_velocity' , 0) 

    detectRLforIDs_COV('setupREforIDs_COV()')

#   IDs and COV
#--------------
def detectRLforIDs_COV(launchProc):
    from .detect_currentRenderLayer import detect_currentRenderLayer
    # detect if the user is the "defaultRenderLayer"
    
    #   detect_currentRenderLayer(mode , runDef ):
    #   mode = 0 -----> the current render layer have to be the 'defaultRenderLayer'
    #   mode = 1 -----> the current render Layer have to an other Render Layer than the 'defaultRenderLayer'
    detect_currentRenderLayer( 1, launchProc)


def setupREforIDs_COV():
    import maya.cmds as cmds
    import maya.mel as mel

    from .IDsProc import setIDsOnMaterials, setIDsOnAssets

    #   creation de la pass de render ID ( un mask par object ) -----> ID_OBJECT
    vrayRE = 'ID_OBJECT'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement renderIDChannel')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_name_renderid' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')

    #   creation de la pass de object ID ( un mask par Asset ) -----> ID_ASSET
    vrayRE = 'ID_ASSET'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement nodeIDChannel')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_name_nodeid' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')

    #   creation de la pass de material ID ( un mask par Materiaux ) 
    vrayRE = 'ID_MAT'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement materialIDChannel')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_filename_mtlid' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')

    #   creation de la pass de Coverage
    vrayRE = 'ID_COV'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement CoverageChannel')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_name_coverage' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')

    setIDsOnAssets()
    setIDsOnMaterials()

def detectRLforAO(launchProc):
    from .detect_currentRenderLayer import detect_currentRenderLayer
    
    # detect if the user is the "defaultRenderLayer"
    #   detect_currentRenderLayer(mode , runDef ):
    #   mode = 0 -----> the current render layer have to be the 'defaultRenderLayer'
    #   mode = 1 -----> the current render Layer have to an other Render Layer than the 'defaultRenderLayer'
    detect_currentRenderLayer( 1, launchProc)

def detectRLforAOLnW(launchProc):
    from .detect_currentRenderLayer import detect_currentRenderLayer
    # detect if the user is the "defaultRenderLayer"
    #   detect_currentRenderLayer(mode , runDef ):
    #   mode = 0 -----> the current render layer have to be the 'defaultRenderLayer'
    #   mode = 1 -----> the current render Layer have to an other Render Layer than the 'defaultRenderLayer'
    detect_currentRenderLayer( 1, launchProc)
    
def setupREforAO(radius ,  distribution, falloff, subdivs):
    import maya.cmds as cmds
    import maya.mel as mel
    #   Import AO Shader
    if cmds.ls( 'AO_ss' , r=True ) ==[]:
        cmds.file('T:/TOOLZ/SCRIPT/Maya/MAYA_2012/BDD/SHADERS/AO-VRAY/AO-VRAY-2012-CQ.ma' , r=True , type='mayaAscii' , gl=True , loadReferenceDepth='all' , namespace='AO')

    #   creation du render layer de AO
    vrayRE = 'AO'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement ExtraTexElement')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_explicit_name_extratex' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')
        #Connection de la AO dans l'extraTextElement
        detectAO_ss = cmds.ls('AO_ss' , r=True )
        cmds.connectAttr(detectAO_ss[0]+".outColor" , vrayRE+'_vrayRE.vray_texture_extratex' , f=True)
    
    #Set the Value of the AO shader
    VRayAO_sel = cmds.ls('AO_VRayDirt' , r=True )
    cmds.setAttr(VRayAO_sel[0]+'.radius' , radius)
    cmds.setAttr(VRayAO_sel[0]+'.distribution' , distribution)
    cmds.setAttr(VRayAO_sel[0]+'.falloff' , falloff)
    cmds.setAttr(VRayAO_sel[0]+'.subdivs' , subdivs)

def setupREforAOLnW(radius ,  distribution, falloff, subdivs):
    import maya.cmds as cmds
    import maya.mel as mel
    #   Import AO Shader
    if cmds.ls( 'AO_ss' , r=True ) ==[]:
        cmds.file('T:/TOOLZ/SCRIPT/Maya/MAYA_2012/BDD/SHADERS/AO-VRAY/AO_LnW-VRAY-2015-CQ.ma' , r=True , type='mayaAscii' , gl=True , loadReferenceDepth='all' , namespace='AO')

    #   creation du render layer de AO
    vrayRE = 'AO'
    if not cmds.objExists(vrayRE+'_vrayRE'):
        mel.eval('vrayAddRenderElement ExtraTexElement')
        RE = cmds.ls(sl=True)
        RE[0] = cmds.rename(RE[0] , vrayRE+'_vrayRE')
        cmds.setAttr(RE[0]+'.vray_explicit_name_extratex' , vrayRE , type='string')
        cmds.editRenderLayerAdjustment(vrayRE+'_vrayRE.enabled')
        #Connection de la AO dans l'extraTextElement
        detectAO_ss = cmds.ls('AO_ss' , r=True )
        cmds.connectAttr(detectAO_ss[0]+".outColor" , vrayRE+'_vrayRE.vray_texture_extratex' , f=True)
    
    #Set the Value of the AO shader
    VRayAO_sel = cmds.ls('AO_VRayDirt' , r=True )
    cmds.setAttr(VRayAO_sel[0]+'.radius' , radius)
    cmds.setAttr(VRayAO_sel[0]+'.distribution' , distribution)
    cmds.setAttr(VRayAO_sel[0]+'.falloff' , falloff)
    cmds.setAttr(VRayAO_sel[0]+'.subdivs' , subdivs)
