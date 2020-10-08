#
# Hair From Curve
#
# Author: Tyler Hurd, www.tylerhurd.com
#
# Given a nurbs curve, this creates the follicle and hairSystem nodes. If
# an existing hairsystem is passed, it will be added to that
# hair system otherwise a new one will be created with the specified name. If
# no name given, a generic name will be assigned.
#
# WARNING:  This assumes the given curve's transform has frozen transformations
#
# Returns an array containing InputCurve, HairCurve, Follicle, and HairSystem

import pymel.core as pm


def hair_from_curve(input_curve='', hair_system=''):
    input_curve = pm.PyNode(input_curve)

    # warn about freezing transformations
    attrs = []
    for channel in 'trs':
        for axis in 'xyz':
            attrs.append('{}{}'.format(channel, axis))
    for attr in attrs:
        if 's' in attr and pm.getAttr('%s.%s' % (input_curve, attr)) != 1.0:
            pm.warning(
                'Transform values found! "%s.%s" is set to %s! '
                'Freeze transformations for expected results.' % (
                    input_curve, attr, pm.getAttr(
                        '%s.%s' % (input_curve, attr))))
        elif 's' not in attr and pm.getAttr(
                '%s.%s' % (input_curve, attr)) != 0:
            pm.warning(
                'Transform values found! "%s.%s" is set to %s! '
                'Freeze transformations for expected results.' % (
                    input_curve, attr, pm.getAttr(
                        '%s.%s' % (input_curve, attr))))

    # duplicate driver curve for hair and follicle
    hair_curve = pm.rename(
        pm.duplicate(input_curve, rr=1), '%s_HairCurve' % input_curve)
    follicle = pm.rename(
        pm.createNode(
            'follicle', ss=1, n='%s_FollicleShape' % input_curve).getParent(),
        '%s_Follicle' % input_curve)
    follicle.restPose.set(1)

    # if no hair system given create new hair system, if name given and it
    # doesn't exist, give it that name
    if hair_system == '':
        hair_system = pm.rename(pm.createNode(
            'hairSystem',
            ss=1,
            n='%s_HairSystemShape' % input_curve).getParent(),
            '%s_HairSystem' % input_curve)
        pm.PyNode('time1').outTime >> hair_system.getShape().currentTime
    elif hair_system and not pm.objExists(hair_system):
        hair_system = pm.rename(
            pm.createNode(
                'hairSystem', ss=1, n='%sShape' % hair_system).getParent(),
            hair_system)
        pm.PyNode('time1').outTime >> hair_system.getShape().currentTime

    hair_system = pm.PyNode(hair_system)
    hair_ind = len(hair_system.getShape().inputHair.listConnections())

    # connections
    pm.parent(input_curve, follicle)
    input_curve.getShape().worldSpace[0] >> follicle.getShape().startPosition
    follicle.getShape().outCurve >> hair_curve.getShape().create
    follicle.getShape().outHair >> hair_system.getShape().inputHair[hair_ind]
    hair_system.getShape().outputHair[hair_ind] >> \
        follicle.getShape().currentPosition

    return [input_curve, hair_curve, follicle, hair_system]
