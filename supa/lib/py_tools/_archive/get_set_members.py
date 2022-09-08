from . import toolPrint


def get_set_members(selection_set):
    '''
    script that returns a list containing the set members
    '''
    import maya.cmds as cmds

    debug = 0

    balise = toolPrint.toolPrint('GET_SET_MEMBERS')

    if cmds.objExists(selection_set) == 0:                                                          # Check if selection_set is of type objectSet
        print("%s Error: Given selection_set (%s) doesn't exist" % (balise, selection_set))
        return []

    if cmds.objectType(selection_set, i="objectSet") == 0:                                          # Check if selection_set is of type objectSet
        print("%s Error: Given selection_set (%s) is not an object set." % (balise, selection_set))
        return []

    set_members = cmds.sets(selection_set, q=True)                                                  # Get selection_set members list
    if not len(set_members):
        print("%s Error: Given selection_set (%s) seems to be empty!" % (balise, selection_set))
        return []

    if debug:
        for set_member in set_members:
            print('%s    %s' % (balise, set_member))

    return set_members