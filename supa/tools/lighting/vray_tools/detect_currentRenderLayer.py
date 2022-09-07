def detect_currentRenderLayer(mode , runDef ):
    import maya.cmds as cmds

    #   mode = 0 -----> the current render layer have to be the 'defaultRenderLayer'
    #   mode = 1 -----> the current render Layer have to an other Render Layer than the 'defaultRenderLayer'

    if mode == 0:
        if not cmds.editRenderLayerGlobals(q=True , currentRenderLayer=True) == 'defaultRenderLayer':
            cmds.confirmDialog(title='Confirm' , message='You have to be on the \"defaultRenderLayer\"' , button='Close' , defaultButton='Close' , cancelButton='Close' , dismissString='Close')
            cmds.error('You have to be on the \"defaultRenderLayer\"')
        else:
            print(("\n----->   Running Definition : \""+runDef+"\"   <-----\n"))
            exec(runDef)

    if mode == 1:
        if cmds.editRenderLayerGlobals(q=True , currentRenderLayer=True) == 'defaultRenderLayer':
            cmds.confirmDialog(title='Confirm' , message='You have to be on an Other Render Layer than \"master Layer\"' , button='Close' , defaultButton='Close' , cancelButton='Close' , dismissString='Close')
            cmds.error('You have to be on an Other Render Layer than \"master Layer\"')
        else:
            if runDef is not None:
                print(("\n----->   Running Definition : \""+runDef+"\"   <-----\n"))
                exec(runDef)
