from . import toolPrint

def lock_object_from_pattern(name_pattern):
    '''
    lock every transform named '*_null' in the current scene
    '''
    import maya.cmds as cmds

    balise = toolPrint.toolPrint('LOCK_OBJECT_FROM_PATTERN')
    debug = 0

    print("%s Getting '%s' from current scene..." % (balise, name_pattern))

    objects_to_lock = cmds.ls(name_pattern, sn=True)

    if not len(objects_to_lock):
        print("%s Error: No item called name_pattern could be found to be locked in the scene." % balise)
        return

    if debug:
        print('%s objects_to_lock:' % balise)
    for null in objects_to_lock:
        if debug:
            print('%s %s' % (balise, null))
        
        attributes = ['tx', 'ty', 'tz','rx', 'ry', 'rz','sx', 'sy', 'sz']
        
        for attribute in attributes:
            null_attribute = null+'.'+attribute
            if debug:
                print('%s locking %s...' % (balise, null_attribute))
            cmds.setAttr(null_attribute, lock=True)
    print("%s Locked every %s in the scene." % (balise, name_pattern))
