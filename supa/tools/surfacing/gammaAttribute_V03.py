import maya.cmds as cmds
import os
import maya.mel as mel
import fnmatch


def gammaAttribute_V03():

    stockShaders=[]
    
    ###
    #selection ( meshes ou shaders )
    nodes=cmds.ls(sl=True)
    
    #   node=nodes[0]
    for node in nodes:
        if cmds.nodeType(node) == 'transform':            
            lsShapes = cmds.listRelatives(node , shapes=True)
            #   lsShape=lsShapes[1]
            for lsShape in lsShapes:
                lsSGs = cmds.listConnections(lsShape , type='shadingEngine')
                if lsSGs is not None:                   
                    shader = cmds.listConnections(lsSGs[0]+'.surfaceShader')
                    if shader is not None: 
                        listAllHistory = cmds.listHistory(shader , af=True)
                        for element in listAllHistory:        
                            stockShaders.append(element)
    print stockShaders
    ###
    # selection des Nodes a convertir en linear
    shadingNodes=cmds.ls(sl=True)

    #   shadingNode = 'Arms_Skin_vrBl_Mtl'
    
    for shadingNode in shadingNodes:
        print shadingNode+"\n"
        stockShaders.append(shadingNode)
        listAllHistory = cmds.listHistory(shadingNode , af=True)
        for element in listAllHistory:        
            stockShaders.append(element)

    s = []
    for i in stockShaders:
           if i not in s:
              s.append(i)
    shadingNodes = s
    
    print "shadingNodes -------->   "
    print shadingNodes

    #   print shadingNodes
    #   len(shadingNodes)

    #   shadingNode = shadingNodes[0]
    for shadingNode in shadingNodes:

        nodeType = cmds.nodeType(shadingNode)
        
        #--------------------------------
        #   if the node is a VrayMaterial
        #--------------------------------
        if nodeType=='VRayMtl':
            print "------>  node is :"+nodeType
            #   input : 'color' , 'reflectionColor' , 'refractionColor'
            #------------------
            
            inputs=['color' , 'reflectionColor' , 'refractionColor']
            
            #   input='color'
            for input in inputs:
                colorConnection=cmds.listConnections( shadingNode+'.'+input, s=True , p=True )
                if colorConnection is None:
                    print '------>  no File Connected to Node Color Input'
                    #   Detect the Color and put a Gamma Node
                    AddGammaNode(shadingNode , input)

        #--------------------------------
        #   if the node is a VRayFast Skin material
        #--------------------------------
        
        #   shadingNode = 'VRayFastSSS21'
        #   nodeType = cmds.nodeType(shadingNode)
        
        if nodeType=='VRayFastSSS2':
            print "------>  node is :"+nodeType
            #   input : ['overallTex' , 'diffuseTex' , 'subsurfaceColor' , 'scatterRadiusColor' , 'reflection']
            #------------------
            
            inputs=['overallTex' , 'diffuseTex' , 'subsurfaceColor' , 'scatterRadiusColor' , 'reflection']
            
            #   input='color'
            for input in inputs:
                colorConnection=cmds.listConnections( shadingNode+'.'+input, s=True , p=True )
                if colorConnection is None:
                    AddGammaNode(shadingNode , input)

        #--------------------------------
        #   if the node is a File
        #--------------------------------
        
        #   shadingNode = 'SKIN_file3'
        #   nodeType = cmds.nodeType(shadingNode)
        if nodeType=='file':

            #   there is a file connected : Add Input Gamma to it
            filePath = cmds.getAttr(shadingNode + '.fileTextureName') # get the filename
            fileName, fileExtension = os.path.splitext(filePath)
            #   detect if it a EXR or HDR , if it is, no need to convert it in Linear
            
            if 'exr' in fileExtension or 'hdr' in fileExtension: # test for hdr and exr
                print '------>  File is :'+fileExtension+'  No need to convert It'
            else:
                mel.eval('vray addAttributesFromGroup ' + shadingNode + ' vray_file_gamma 1') # add the proper vray stuff to the attribs
                cmds.setAttr (shadingNode + '.vrayFileGammaEnable', 1) # make sure the gamma correction is enabled
                cmds.setAttr (shadingNode + '.vrayFileColorSpace', 2) # set it to sRGB

        #--------------------------------
        #   if the node is a Ramp
        #--------------------------------
        
        #   shadingNode = 'Lila__ramp4'
        #   nodeType = cmds.nodeType(shadingNode)
        if nodeType=='ramp':
            print "------>  node is :"+nodeType   
            # 
            #   cmds.nodeType('Lila__ramp4')
            #   nodeType = 'Lila__ramp4'
            inputType = 'colorEntryList'
            listInputs = cmds.listAttr( shadingNode+"."+inputType , multi=True) 
            
            # detect if Entry list is connected to something , if not, create a gamma
            filteredInputs = fnmatch.filter(listInputs, inputType+'*.color')
            if len(filteredInputs) != 0:
                #   input = 'colorEntryList[0].color'
                for input in filteredInputs:
                    print input+"\n"
                    colorConnection=cmds.listConnections( shadingNode+'.'+input, s=True , p=True )
                    if colorConnection is None:
                        print '------>  no File Connected to Node Color Input'
                        # detect color, if Black or White, don't do anything
                        #cmds.getAttr(shadingNode+'.'+input)
                        AddGammaNode(shadingNode , input)
                   
        #--------------------------------
        #   if the node is a layeredTexture
        #--------------------------------
        
        #   shadingNode = 'Q27_S001_P006_Anim_Cooked:Manon_For_Cooked_id0:Lila__layeredTexture2'
        #   nodeType = cmds.nodeType(shadingNode)
        if nodeType=='layeredTexture':
            print "------>  node is :"+nodeType   
            # 
            #   cmds.nodeType('Q27_S001_P006_Anim_Cooked:Manon_For_Cooked_id0:Lila__layeredTexture2')
            #   nodeType = 'layeredTexture'
            inputType = 'inputs'
            listInputs = cmds.listAttr( shadingNode+"."+inputType , multi=True) 
            
            # detect if Entry list is connected to something , if not, create a gamma
            filteredInputs = fnmatch.filter(listInputs, inputType+'*.color')
            if len(filteredInputs) != 0:
                #   input = 'inputs[0].color'
                for input in filteredInputs:
                    print input+"\n"
                    colorConnection=cmds.listConnections( shadingNode+'.'+input, s=True , p=True )
                    if colorConnection is None:
                        print '------>  no File Connected to Node Color Input'
                        #   Detect the Color and put a Gamma Node
                        AddGammaNode(shadingNode , input)            

        #--------------------------------
        #   if the node is a surfaceShader
        #--------------------------------
        
        #   shadingNode = 'Q27_S001_P006_Anim_Cooked:Manon_For_Cooked_id0:Lila__layeredTexture2'
        #   nodeType = cmds.nodeType(shadingNode)
        if nodeType=='surfaceShader':
            print "------>  node is :"+nodeType   
            # 
            #   cmds.nodeType('Q27_S001_P006_Anim_Cooked:Manon_For_Cooked_id0:Lila__layeredTexture2')
            #   nodeType = 'layeredTexture'
            inputs = ['outColor']

            #   input='color'
            for input in inputs:
                print shadingNode+'.'+input
                colorConnection=cmds.listConnections( shadingNode+'.'+input, c=True , p=True )
                if len(colorConnection) > 1:
                    print '------>  no File Connected to Node Color Input'
                    #   Detect the Color and put a Gamma Node
                    AddGammaNode(shadingNode , input)
                else:
                    print 'something is connected...'
                    print colorConnection


def AddGammaNode(shadingNode , input):
                
    print '------>  no File Connected to Node Color Input'
    #   Detect the Color and put a Gamma Node
    colorValue = cmds.getAttr(shadingNode+'.'+input)

    colorR ,colorG ,colorB = colorValue[0]

    if (colorR+colorG+colorB)==0:
        # the input is Black, no Need to put a gamma Node
        print "the "+input+" is Black, no Need to put a gamma Node"
    elif colorR==1 and colorG==1 and colorB==1:
        # the input is white, no Need to put a gamma Node
        print "the "+input+" is White, no Need to put a gamma Node"
    else:
        #   connect Gamma Node
        gammaNode = cmds.shadingNode ('gammaCorrect' , asUtility=1 , n= shadingNode+'_'+input+'_gamma')
        cmds.setAttr(gammaNode+'.gammaX' , 0.454)
        cmds.setAttr(gammaNode+'.gammaY' , 0.454)
        cmds.setAttr(gammaNode+'.gammaZ' , 0.454)
        cmds.setAttr(gammaNode+'.value' , colorR , colorG , colorB)
        
        cmds.connectAttr (gammaNode+'.outValue' , shadingNode+'.'+input)
        

gammaAttribute_V03()
