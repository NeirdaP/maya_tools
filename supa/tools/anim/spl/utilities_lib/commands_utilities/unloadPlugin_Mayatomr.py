import maya.cmds as cmds


def unload_Mayatomr():
    mayaToMr_pi = 'Mayatomr'
    pi = cmds.pluginInfo(query=True, listPlugins=True)
    if mayaToMr_pi in pi:
        print('#####  Mayatomr is loaded  #####')
        print('>> Deleting related nodes')
        
        node_types = cmds.pluginInfo(mayaToMr_pi, query=True, dn=True)
        for typeN in node_types:
            nodes = cmds.ls(type=typeN)
            if nodes:
                print('\nFound nodes of type MentalRay')
                for n in nodes:
                    cmds.lockNode(n, l=False)
                    cmds.delete(n)
                    print(('     Deleting node :', n))
                    
        cmds.flushUndo()
        print('>> Mayatomr nodes deleted')
        # print('\nUnloading plugin...')
        # cmds.unloadPlugin(mayaToMr_pi, f=True)
        # print('>>>> Unloading Mayatomr nodes')
        
    print('Final check...')
    if mayaToMr_pi in cmds.pluginInfo(q=True, pluginsInUse=True):
        print('Mayatomr plugin is still loaded')
    else:
        print('Mayatomr plugin has been successfully unloaded')
