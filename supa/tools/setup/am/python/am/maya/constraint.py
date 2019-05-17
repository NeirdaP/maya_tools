import maya.cmds


def mass_constraint(
        parentConstraint=True,
        pointConstraint=False,
        orientConstraint=False,
        scaleConstraint=False,
        maintainOffset=True):

    '''
    Add constraints on every selected object, one by one, using last selected
    item as the master.
    '''

    selected_items = maya.cmds.ls(sl=True)

    if selected_items:
        maya.cmds.undoInfo(openChunk=True)
        slaves = selected_items[:-1]
        master = selected_items[-1]

        for slave in slaves:
            print "constraining slave {}".format(slave)
            if parentConstraint:
                maya.cmds.parentConstraint(master, slave, mo=maintainOffset)

            if pointConstraint:
                maya.cmds.pointConstraint(master, slave, mo=maintainOffset)

            if orientConstraint:
                maya.cmds.orientConstraint(master, slave, mo=maintainOffset)

            if scaleConstraint:
                maya.cmds.scaleConstraint(master, slave, mo=maintainOffset)
        maya.cmds.undoInfo(closeChunk=True)


def get_all_constraints():
    constraints = []
    for c_type in ('parent', 'orient', 'point', 'aim'):
        constraint_type = '{}Constraint'.format(c_type)
        constraints.extend(maya.cmds.ls(type=constraint_type))
    return constraints


def select_all_constraints():
    maya.cmds.select(get_all_constraints())
