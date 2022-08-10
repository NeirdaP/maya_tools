from smks_core.logging import LOGGER


def get_joint_type_index(type_name):
    """
    Return the most appropriate index for given type_name based on maya
    joint type label built in enum attribute
    :param type_name: Pymonk limb type (in lower snake case)
    :type type_name: str
    :return: index within the range(0:29)
    :rtype: int
    """
    limb_types = (
        None,
        'Root',
        'Hip',
        'Knee',
        'Foot',
        'Toe',
        'Spine',
        'Neck',
        'Head',
        'Collar',
        'Shoulder',
        'Elbow',
        'Hand',
        'Finger',
        'Thumb',
        'PropA',
        'PropB',
        'PropC',
        'Other',
        'Index Finger',
        'Middle Finger',
        'Ring Finger',
        'Pinky Finger',
        'Extra Finger',
        'Big Toe',
        'Index Toe',
        'Middle Toe',
        'Ring Toe',
        'Pinky Toe',
        'Foot Thumb',
        # 'Extra Toe',
        # 'Other Type'
    )
    if type_name is None:
        return 0
    elif type_name == 'clavicle':
        return limb_types.index('Collar')

    for index, limb_type in enumerate(limb_types):
        if type_name == limb_type:
            return index
        elif type_name.capitalize() == limb_type:
            return index
    LOGGER.warning('Unable to find type_name {} in limb_types'.format(
        type_name))
    return limb_types.index('Other')