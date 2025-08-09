from . import toolPrint
import maya.cmds
import pprint


def lock_connected_anim_attr():

    pp = pprint.PrettyPrinter(indent=10)
    balise = toolPrint.toolPrint('LOCK_CONNECTED_ANIM_ATTR')

    # Check if asset is FTK or Supa
    set_anim = ''
    if maya.cmds.objExists('controls_set'):
        set_anim = 'controls_set'
    elif maya.cmds.objExists('anim_set'):
        set_anim = 'anim_set'
    else:
        print('%s NO ANIM SET FOUND ! \nEnding work...' % (balise,))
        return

    all_anim = maya.cmds.listConnections(
        '%s.dagSetMembers' % (set_anim,), type='transform')
    if all_anim:
        print('%s Controllers found' % (balise,))
        print('%s Searching for connected attributes...' % (balise,))
        for anim in all_anim:
            all_attributes = maya.cmds.listAttr(anim, k=True, u=True)
            for attr in all_attributes:
                connections = maya.cmds.listConnections(
                    '%s.%s' % (anim, attr), s=True, d=False)
                if connections:
                    print('%s    Locking :  %s.%s' % (balise, anim, attr))
                    maya.cmds.setAttr(
                        '%s.%s' % (anim, attr), e=True, lock=True)

        print('%s LOCKED all connected attributes of controllers')
    else:
        print('%s Found no controllers' % (balise, ))
        '%s PASS...' % (balise,)
