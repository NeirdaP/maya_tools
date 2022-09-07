from .assignShaders import assign

SS_COLORS = dict()


def importKH():
    global SS_COLORS

    import maya.cmds as cmds

    if cmds.ls( 'KH_ALL_BLACK' , r=True ):
        cmds.file('T:\\TOOLZ\\SCRIPT\\Maya\\MAYA_2012\\BDD\\SHADERS\\KH\\KH-CQ.ma', r=True,
                  type='mayaAscii', gl=True, loadReferenceDepth='all', namespace='KH' )

    SS_COLORS['BLACK'] = cmds.ls('KH_BLACK0', r=True)
    SS_COLORS['BLACKHOLE'] = cmds.ls('KH_ALL_BLACK', r=True)
    SS_COLORS['RED_NO_A'] = cmds.ls('KH_RED_NO_A', r=True)
    SS_COLORS['GREEN_NO_A'] = cmds.ls('KH_GREEN_NO_A', r=True)
    SS_COLORS['BLUE_NO_A'] = cmds.ls('KH_BLUE_NO_A', r=True)

    SS_COLORS['RED'] = cmds.ls('KH_RED', r=True)
    SS_COLORS['GREEN'] = cmds.ls('KH_GREEN', r=True)
    SS_COLORS['BLUE'] = cmds.ls('KH_BLUE', r=True)


def assignKH(mode , color):

    import maya.cmds as cmds

    importKH()

    shader = cmds.ls('KH_'+color, r=True)

    if shader is not None:
        assign(mode, shader[0])
