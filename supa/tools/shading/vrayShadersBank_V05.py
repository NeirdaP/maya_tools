import os
import os.path

'''
V05 : Add Tag List
'''


class PATH(object):
    LIB = 'L:/SHADERSBANK/VRAY/supaVrayBankShaders/'
    NONE_IMG = LIB+'thumb-None.jpg'


def vrayShadersBank_V05():
    import maya.cmds as cmds

    version = 'vrayShadersBank_V05'

    # kill the script windows if it exist
    if cmds.window(version , q=True , exists=True):
        cmds.deleteUI(version, window=True)

    # Create Windows
    # --------------

    win = cmds.window(version,titleBarMenu=True , menuBar=True , title=version , rtf=True)

    cmds.paneLayout( configuration='vertical3' )
    
    cmds.columnLayout(adj=True)
    
    cmds.text(label='Categories :')
    global totalShaders_text
    totalShaders_text = cmds.text(label='')
    
    global listCategories_textScrollList
    listCategories_textScrollList = cmds.textScrollList(w=100,h=400 , sc='listShadersThumbnails()')
    
    cmds.rowColumnLayout(numberOfColumns=3)
    
    cmds.button(label ='import\nselected shader\nto scene',c='importShader()')
    cmds.button(label ='close\nWindow',c='if cmds.window(\'vrayShadersBank_V05\' , q=True , exists=True): cmds.deleteUI(\'vrayShadersBank_V05\', window=True)')
    cmds.button(label ='reload\nWindow',c='vrayShadersBank_V05()')
    
    cmds.setParent('..')
    
    cmds.columnLayout(adj=True)
    cmds.separator(h=100)
    cmds.text(label='Add a Shader To the Bank :')
    cmds.setParent('..')
    
    cmds.columnLayout(adj=True)
    

    cmds.button(label ='create Shader',c='selectCategoriesUI()')
    cmds.button(label ='open base scene',c='openBaseScene()')
    cmds.button(label ='export Shader',c='exportShader()')
    
    
    cmds.setParent('..')
    cmds.setParent('..')

    cmds.columnLayout(adj=True)
    cmds.text(label='Shaders :')
   
    
    global shaders_scrollLayout
    shaders_scrollLayout = cmds.scrollLayout(cr=True,w=800,h=800)
    cmds.columnLayout(adj=True)
    
    global shaders_rowColumnLayout
    shaders_rowColumnLayout = cmds.rowColumnLayout(numberOfColumns=3)
    
    cmds.setParent('..')
    cmds.setParent('..')
    cmds.setParent('..')
    cmds.setParent('..')
    
    global info_columnLayout
    info_columnLayout = cmds.columnLayout(adj=True)
    
    cmds.text(label='Info :')
    global info_textScrollList
    info_textScrollList = cmds.textScrollList(w=100,h=200)

    global tag_columnLayout
    tag_columnLayout = cmds.columnLayout(adj=True)
    
    cmds.text(label='Tag :')
    global tag_textScrollList
    tag_textScrollList = cmds.textScrollList(w=100,h=150)
    

    cmds.text(label='Colors Variations :')
    global variations_textScrollList
    variations_textScrollList = cmds.textScrollList(w=20,h=100 ,sc='display_thumbnails_variation()',dcc='viewImage()')
    #variations_textScrollList = cmds.textScrollList(w=20,h=100 ,sc='display_thumbnails_variation()',dcc='viewImage()')
    #cmds.popupMenu()
    #cmds.menuItem(l='view Image', c='viewImage()')
    
    global variations_iconTextButton
    variations_iconTextButton=cmds.iconTextButton( style='iconOnly', image1=PATH.NONE_IMG,dcc='viewImage()')
    cmds.popupMenu()
    cmds.menuItem(l='view Image', c='viewImage()')
    
    cmds.setParent('..')
    cmds.showWindow()
    
    # Show Windows
    cmds.showWindow(win)
    # Resize Windows
    cmds.window(win , edit=True  , h=400)
    
    listCategories()
    
    #cmds.iconTextButton( style='iconOnly', image1='spotlight.png', label='spotlight' )


def listCategories():
    import maya.cmds as cmds

    totalShaders=0
    cmds.textScrollList(listCategories_textScrollList,e=True,ra=True)
    listFolders = next(os.walk(PATH.LIB))[1]
    #listFolders.sort()
    
    listFolders = sorted(listFolders, key=lambda v: v.upper())
    #   folder='fabric'
    for folder in listFolders:
        if not folder.startswith( '_' ):    # filter : If name Script begin by "_" , dont load it
            if len(os.listdir(PATH.LIB+folder)) > 0:
                list = next(os.walk(PATH.LIB+folder))[1]
                cmds.textScrollList(listCategories_textScrollList,e=True,a=folder+' - ('+str(len(list))+')')
                totalShaders=totalShaders+len(list)
    if len(listFolders)>0:
        cmds.textScrollList(listCategories_textScrollList,e=True,sii=1)
    
    print totalShaders
    cmds.text(totalShaders_text , e=True , label='total Shaders : ( '+str(totalShaders)+' )')
    listShadersThumbnails()


def listShadersThumbnails():
    import maya.cmds as cmds

    cmds.textScrollList(info_textScrollList,e=True,ra=True)
    cmds.textScrollList(variations_textScrollList,e=True,ra=True)
    cmds.iconTextButton(variations_iconTextButton, e=True, image1=PATH.NONE_IMG)
    
    removeShadersThumbnailsList()
    sep = ' - '
    selCategory = cmds.textScrollList(listCategories_textScrollList,q=True,si=True)
    selCategory[0] = selCategory[0].split(sep, 1)[0]
    
    listShaders= os.listdir(PATH.LIB+selCategory[0])
    listShaders.sort()
    list=[]
    # shader = 'Fabric_09'
    for shader in listShaders:
        if not shader.startswith( '_' ):    # filter : If name Script begin by "_" , dont load it
            # get thumbnail
            thumbnails=[]
            listThumbnails = os.listdir(PATH.LIB+selCategory[0]+'/'+shader)
            
            # file = 'Fabric_01_beige-RGB-1K.jpg'
            for thumbnail in listThumbnails:
                if thumbnail.startswith( 'thumb-' ):    # filter : If name Script begin by "_" , dont load it
                    thumbnails.append(thumbnail)
            thumbnails.sort()
            #print thumbnails
            
            if len(thumbnails) >0:
            #    c='clickImg("kuyuyui")'
                cmd='selectThumb(\''+PATH.LIB+selCategory[0]+'/'+shader+'/'+'\')'
                imageThumb = PATH.LIB+selCategory[0]+'/'+shader+'/'+thumbnails[0]
                #print "cmd:"
                #print cmd
                
            else:
                cmd='selectThumb(\''+PATH.LIB+selCategory[0]+'/'+shader+'/'+'\')'
                imageThumb = PATH.NONE_IMG
                #print "cmd:"
                #print cmd
            
            cmds.iconTextButton(fla = False , iol=shader , olc = [1,1,1] ,olb=[0, 0.1, 0.3, .75], style='iconOnly', image=imageThumb, label=shader ,p = shaders_rowColumnLayout,c=cmd)
            cmds.popupMenu()
            # cmds.menuItem(l='Import Shader',c='importShader()')
            cmds.menuItem(l='Go To Folder',c='goToFolder()')
            cmds.menuItem(l='Edit \"info\" file',c='editInfoFile()')
            cmds.menuItem(l='Add Thumbnails From Render View',c='addThumbnails(0)')
            cmds.menuItem(l='Add Thumbnails From File',c='addThumbnails(1)')


def removeShadersThumbnailsList():
    import maya.cmds as cmds

    listThumbs = cmds.rowColumnLayout(shaders_rowColumnLayout, q=True , ca=True)
    if listThumbs is not None:
        for thumb in listThumbs:
            cmds.deleteUI(thumb)

def selectThumb(path):
    import maya.cmds as cmds

    #detect if there is more thumbnails on the Shaders Folder
    cmds.textScrollList(info_textScrollList,e=True,ra=True)
    cmds.textScrollList(variations_textScrollList,e=True,ra=True)
    cmds.iconTextButton(variations_iconTextButton, e=True, image1=PATH.NONE_IMG)
    
    global path_shader
    path_shader=path

    listFiles= os.listdir(path_shader)
    listFiles.sort()
    #print listFiles
    
    thumbnails=[]
    
    for file in listFiles:
        if file.startswith( 'thumb-' ):    # filter : If name Script begin by "_" , dont load it
            thumbnails.append(file)
            cmds.textScrollList(variations_textScrollList,e=True,a=file)
            
        if file=='info.txt':    # filter : If name Script begin by "_" , dont load it
            #detect info Text
            
            fname = path+file
            with open(fname) as f:
                content = f.readlines()
                cmds.textScrollList(info_textScrollList,e=True,a=content)
    #print thumbnails

    numbersOfItems = cmds.textScrollList(variations_textScrollList,q=True,ni=True)
    if numbersOfItems>0:
        cmds.textScrollList(variations_textScrollList,e=True,sii=1)
        display_thumbnails_variation()


def display_thumbnails_variation():
    import maya.cmds as cmds

    selVariation= cmds.textScrollList(variations_textScrollList,q=True,si=True)
    cmds.iconTextButton(variations_iconTextButton, e=True, image1=path_shader+selVariation[0])


def addThumbnails(mode):
    import maya.cmds as cmds
    import re

    increment = '0001'
    ext=".png"
    if mode == 0:
    
        result = cmds.promptDialog(
            title='variation\'s Name',
            message='Enter Name:',
            button=['OK', 'Cancel'],
            defaultButton='OK',
            cancelButton='Cancel',
            dismissString='Cancel')

        if result == 'OK':
            variationName = cmds.promptDialog(query=True, text=True)
            if len(variationName)>0:
                nameImages = path_shader+'thumb-'+path_shader.split('/')[-2]+'-'+variationName+ext
                #print nameImages
                if os.path.exists(nameImages):
                    resultCD = cmds.confirmDialog( title='Confirm', message='image already exist. Type an other name please', button=['Ok'])
                    addThumbnails(0)
            else:
                nameImages = 'thumb-'+path_shader.split('/')[-2]
                while os.path.exists(path_shader+nameImages+'-'+increment+ext) != 0:
                    increment = re.sub('\d(?!\d)', lambda x: str(int(x.group(0)) + 1), increment)
                    # print increment
                #print path_shader+nameImages+'-'+increment+ext
                nameImages=path_shader+nameImages+'-'+increment+ext
                
            cmds.renderWindowEditor('renderView' , edit=True , com=True , writeImage=nameImages)
            cmds.renderWindowEditor('renderView' , edit=True , com=True , writeImage=nameImages.replace('thumb-',''))
    #listShadersThumbnails()
            resizeImage(600,nameImages.replace('thumb-',''))
            resizeImage(300,nameImages)


def importShader():
    import maya.cmds as cmds

    mayaFiles=[]
    listFiles= os.listdir(path_shader)
    for file in listFiles:
        if file.endswith( '.ma' ):    # filter : If name Script begin by "_" , dont load it
                mayaFiles.append(file)
                
    mayaFiles.sort()
    #print mayaFiles
    
    # cmds.file( import -type "mayaAscii"  -ignoreVersion -ra true -mergeNamespacesOnClash false -rpr "shaders" -options "v=0;p=17;f=0"  -pr "L:/SHADERSBANK/VRAY/SUPAMONKS_TPS/fabric/Fabric_01/Fabric_01-0002.ma";
    
    importMesh = cmds.file(path_shader+mayaFiles[-1],i=True, ignoreVersion=True , type = 'mayaAscii' , ra=True ,mergeNamespacesOnClash=False , rpr='shaders' , options='v=0;p=17;f=0' , loadReferenceDepth='all')
    #print "import"+mayaFiles[-1]
    

def editInfoFile():
    import maya.cmds as cmds

    # search for info File. If it not exist, create It.
    
    if not os.path.exists(path_shader+'info.txt'):
        file = path_shader+'info.txt'
        f = open(file, 'w')
        #f.write(file)
        f.close()
    
    #open File with editor
    os.system("start "+path_shader+'info.txt')

def goToFolder():    
    os.system("start "+path_shader)
 
def selectCategoriesUI():
    import maya.cmds as cmds

    # kill the script windows if it exist
    if cmds.window('selectCategoriesUI' , q=True , exists=True):
        cmds.deleteUI('selectCategoriesUI', window=True)

    # Create Windows
    #---------------
    #---------------
    
    
    win02 = cmds.window('selectCategoriesUI' ,titleBarMenu=True , menuBar=True , title='selectCategoriesUI' , rtf=True)
    cmds.columnLayout(adj=True)
    
    cmds.text(label='select a Categories :')
    global listCategoriesUI_textScrollList
    listCategoriesUI_textScrollList = cmds.textScrollList(w=100,h=150)
    
    cmds.button(l='next',c='shaderName()')
    cmds.button(l='close',c= 'if cmds.window(\'selectCategoriesUI\' , q=True , exists=True): cmds.deleteUI(\'selectCategoriesUI\', window=True)')
    
    # Show Windows
    cmds.showWindow(win02)
    # Resize Windows
    cmds.window(win02 , edit=True  , h=150)
    listCategoriesUI()


def listCategoriesUI():
    import maya.cmds as cmds

    cmds.textScrollList(listCategoriesUI_textScrollList,e=True,ra=True)
    listFolders = next(os.walk(PATH.LIB))[1]
    listFolders.sort()
    for folder in listFolders:
        if not folder.startswith( '_' ):    # filter : If name Script begin by "_" , dont load it
            cmds.textScrollList(listCategoriesUI_textScrollList,e=True,a=folder)
                
def shaderName():
    import maya.cmds as cmds

    itemSel = cmds.textScrollList(listCategoriesUI_textScrollList,q=True,si=True)
    if len(itemSel)>0:
        
        result = cmds.promptDialog(
            title='shader Name',
            message='Enter Name:',
            button=['OK', 'Cancel'],
            defaultButton='OK',
            cancelButton='Cancel',
            dismissString='Cancel')

        if result == 'OK':
            nameShader = cmds.promptDialog(query=True, text=True)
            
            #print nameShader
            
            # itemSel='rock'
            # nameShader="test"
            #openBaseScene()
            
            pathDir=PATH.LIB+itemSel[0]+'/'+nameShader+'/'
            
            # create Folder
            #--
            # detect if it not already exist
            if not os.path.exists(pathDir):
                os.makedirs(pathDir)
                openBaseScene()
                saveBaseScene(pathDir,nameShader)
                
            else:
                cmds.confirmDialog( title='Confirm', message='folder already exist. Type an other name please', button=['Ok'])
                shaderName()
                
                
            
    # kill the script windows if it exist
    if cmds.window('selectCategoriesUI' , q=True , exists=True):
        cmds.deleteUI('selectCategoriesUI', window=True)


def openBaseScene():
    import maya.cmds as cmds

    mayaFiles=[]
    listBaseScenes=os.listdir(PATH.LIB+'_WIP/')
    for file in listBaseScenes:
        if file.endswith( '.ma' ):    # filter : If name Script begin by "_" , dont load it
                mayaFiles.append(file)
                
    mayaFiles.sort()
    #print mayaFiles
    
    dialogResult = cmds.confirmDialog( title='Confirm', message='You are about to open a the \"'+mayaFiles[-1]+'\" maya scene, Are you sure ?\n ( Save your scene before )', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No' )

    if dialogResult=='Yes':
        cmds.file( PATH.LIB+'_WIP/'+mayaFiles[-1] ,f=True, options='v=0;',ignoreVersion=True, type = 'mayaAscii',o=True)


def saveBaseScene(pathDir,nameShader):
    import maya.cmds as cmds

    #create "_WIP" folder
    os.makedirs(pathDir+'_WIP')
    cmds.file( rename=pathDir+'_WIP/'+nameShader+'-0001.ma' )
    cmds.file( save=True, defaultExtensions=False, type='mayaAscii' )


def viewImage():
    import maya.cmds as cmds

    selectVariation=cmds.textScrollList(variations_textScrollList,q=True,si=True)
    if os.path.exists(path_shader+selectVariation[0].replace('thumb-','')):
        
        if cmds.window('imageViewer' , q=True , exists=True):
            cmds.deleteUI('imageViewer', window=True)
            
        win = cmds.window('imageViewer' ,titleBarMenu=True , menuBar=True , title='imageViewer' , rtf=True)
        cmds.columnLayout(adj=True)
        
        
        #a=path_shader+selectVariation[0].replace('thumb-','')
        cmds.image( image= path_shader+selectVariation[0].replace('thumb-',''))
        
        cmds.showWindow('imageViewer')

#   resizeImage(300,'L:\\SHADERSBANK\\VRAY\\supaVrayBankShaders\\fabric\\Fabric_02\\thumb-Fabric_02-tartan_01.png')
def resizeImage(size,name):
    #   name='L:\SHADERSBANK\VRAY\supaVrayBankShaders\fabric\Fabric_02\thumb-Fabric_02-tartan_01.png'
    #   size=300
    fileCommand = ' imconvert.exe -resize '+str(size)+' \"' +name+ '\" \"' + name + '\"\n'
    #fileCommand = ' imconvert.exe -sample '+str(size)+' \"' +name+ '\" \"' + name + '\"\n'
    print fileCommand
    os.system(fileCommand)


def exportShader():
    import maya.cmds as cmds

    sceneDirName = cmds.file(sceneName=True , q=True)
    dirName = os.path.dirname(sceneDirName).replace("_WIP", "")
    sceneNameExt = os.path.basename(sceneDirName)

    nameScene = os.path.splitext(sceneNameExt)[0].split('-')[0]
    increment = os.path.splitext(sceneNameExt)[0].split('-')[1]
    
    toExportDuplicate=[]
    toExportSG=[]
    lsConnections=[]
    listMeshes=['SupaSphere_msh','fabric_thick','fabric_thin']
    
    for mesh in listMeshes:
        if cmds.objExists(mesh):
            tps=cmds.listConnections(mesh)
            if tps is not None:
                for item in tps:
                    lsConnections.append(item)
    #lsConnections = cmds.listConnections('SupaSphere_msh','fabric_thick','fabric_thin')
    
    lsConnections = list(set(lsConnections))
    
    # connection= 'vrayDisplacement'
    if lsConnections is not None:
        for connection in lsConnections:
            duplicate=cmds.duplicate(connection)
            toExportDuplicate.append(duplicate)


    listSG=[]
    listShapes=['SupaSphere_mshShape','fabric_thickShape','fabric_thinShape']
    
    for shape in listShapes:
        if cmds.objExists(shape):
            tps=cmds.listConnections(shape)
            if tps is not None:
                for item in tps:
                    listSG.append(item)
                    
                            
    #listSG = cmds.listConnections('SupaSphere_mshShape','fabric_thickShape','fabric_thinShape')
    listSG = list(set(listSG))
    if 'cyclo_SG' in listSG:
        listSG.remove('cyclo_SG')
    if len(listSG)>0:
        toExportSG.append(listSG)
        #create Set for shader
        listShader= cmds.listConnections(listSG[0]+'.surfaceShader')
        if len(listShader)>0:
            if cmds.objExists(nameScene+'_set'):
                cmds.delete(nameScene+'_set')
            createSet = cmds.sets(listShader[0],name=nameScene+'_set')
        
    toSelect=toExportDuplicate+toExportSG
    if cmds.objExists(nameScene+'_set'):
        toSelect.append(nameScene+'_set')
        
    cmds.select(cl=True)
    
    for node in toSelect:
        cmds.select(node,add=True,ne=True)

    '''
    while os.path.exists(dirName+nameScene+'-'+increment+'.ma') != 0:
        increment = re.sub('\d(?!\d)', lambda x: str(int(x.group(0)) + 1), increment)
        print increment
    '''
    
    exportedMesh = cmds.file(dirName+nameScene+'.ma' , iv=True , force=True , typ = 'mayaAscii' , pr=True ,es=True, options='groups=0;ptgroups=0;materials=0;smoothing=0;normals=0')

    
    
    #   clean Scene
    for node in toExportDuplicate:
        cmds.delete(node)
    if cmds.objExists(nameScene+'_set'):
        cmds.delete(nameScene+'_set')

    print ""
    result = cmds.confirmDialog(
        title='export Complet',
        message='Export Complet',
        button=['OK'])


def getImageSize(file):
    import maya.cmds as cmds

    createFile_tps= cmds.shadingNode('file' , asTexture=True)
    cmds.setAttr(createFile_tps+'.fileTextureName' ,file, type='string')
    outSize = cmds.getAttr(createFile_tps+'.outSize')
    cmds.delete(createFile_tps)
    return outSize


print PATH.LIB
vrayShadersBank_V05()
