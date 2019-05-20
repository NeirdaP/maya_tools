import pprint
import logging
from supa.tools.lib.py_tools.automonk import limbs


def _init_logger(function_name):
        # Logger setup
        logger = logging.getLogger('{}.{}'.format(__name__, function_name))
        logger.setLevel(logging.INFO)
        logger.debug(
            'logger level set to: {}'.format(logger.level))

        return logger


def set_limbs_structure(character_instance, structure_type):
    logger = _init_logger('set_limbs_structure')
    logger.debug(
        "Applying limb structure '{}' to current_character '{}'"
        .format(structure_type, character_instance)
    )
    if not character_instance:
        logger.error('Cannot apply biped structure without character_instance')

    if structure_type == "biped":
        apply_biped_structure(character_instance)
    elif structure_type == 'quadruped':
        apply_quadruped_structure(character_instance)
    elif structure_type == 'insect':
        apply_insect_structure(character_instance)
    elif structure_type == 'arachnid':
        apply_arachnid_structure(character_instance)
    else:
        raise NameError(
            "Unrecognized structure_type '{}'".format(structure_type))

    pprint.pprint(character_instance.root.to_dict())


def apply_biped_structure(character_instance):
    logger = _init_logger('apply_biped_structure')
    if not character_instance:
        logger.error('Cannot apply biped structure without character_instance')
    spine = limbs.Spine(character_instance.root)
    shoulders = limbs.Shoulders(spine)
    clavicle = limbs.Clavicle(shoulders)
    arm = limbs.Arm(clavicle)
    hand = limbs.Hand(arm)

    thumb_metacarpal = limbs.ThumbMetacarpal(hand)
    index_metacarpal = limbs.IndexMetacarpal(hand)
    middle_metacarpal = limbs.MiddleMetacarpal(hand)
    ring_metacarpal = limbs.RingMetacarpal(hand)
    little_metacarpal = limbs.LittleMetacarpal(hand)
    limbs.ThumbFinger(thumb_metacarpal)
    limbs.IndexFinger(index_metacarpal)
    limbs.MiddleFinger(middle_metacarpal)
    limbs.RingFinger(ring_metacarpal)
    limbs.LittleFinger(little_metacarpal)

    neck = limbs.Neck(shoulders)
    head = limbs.Head(neck)
    eyes = limbs.Eyes(head)
    limbs.Eye(eyes)
    jaw = limbs.Jaw(head)
    limbs.TeethHigh(head)
    limbs.TeethLow(jaw)

    leg = limbs.Leg(character_instance.root)
    foot = limbs.Foot(leg)
    limbs.Toe(foot)


def apply_quadruped_structure(character_instance):
    spine = limbs.Spine(character_instance.root)
    spine.set_default_orient([0, 0, 1])
    spine.set_default_offset([0, 0, 2])

    neck = limbs.Neck(spine)
    head = limbs.Head(neck)
    eyes = limbs.Eyes(head)
    limbs.Eye(eyes)
    jaw = limbs.Jaw(head)
    limbs.TeethHigh(head)
    limbs.TeethLow(jaw)

    leg1 = limbs.Leg(spine)
    foot1 = limbs.Foot(leg1)
    limbs.Toe(foot1)

    leg2 = limbs.Leg(character_instance.root)
    foot2 = limbs.Foot(leg2)
    limbs.Toe(foot2)


def add_mult_legs(leg_parents):
    '''
    leg_parents example:
    leg_parents = [
        (spine, 1),
        (character_instance.root, 2)
    ]
    '''

    for parent, num_legs in leg_parents:
        for i in range(num_legs):
            leg = limbs.Leg(parent)
            leg_default_offset = leg.get_default_offset
            foot = limbs.Foot(leg)
            limbs.Toe(foot)

            # offset leg transform
            if num_legs > 1:
                leg.set_default_offset(
                    [a + b for a, b in zip(leg_default_offset, [0, 0, -2 * i])]
                )


def apply_insect_structure(character_instance):
    spine = limbs.Spine(character_instance.root)
    spine.set_default_orient([0, 0, 1])
    spine.set_default_offset([0, 0, 2])

    neck = limbs.Neck(spine)
    head = limbs.Head(neck)
    eyes = limbs.Eyes(head)
    limbs.Eye(eyes)
    jaw = limbs.Jaw(head)
    limbs.TeethHigh(head)
    limbs.TeethLow(jaw)

    leg_parents = [
        (spine, 1),
        (character_instance.root, 2)
    ]

    # i = 0
    # for item in [spine, character_instance.root, character_instance.root]:
    #     leg = limbs.Leg(item)
    #     foot = limbs.Foot(leg)
    #     limbs.Toe(foot)

    #     if item == character_instance.root:
    #         leg.set_default_offset(
    #             [a + b for a, b in zip(leg_default_offset, [0, 0, -2*i])]
    #         )
    #     i += 1

    # # leg1 = limbs.Leg(spine)
    # foot1 = limbs.Foot(leg1)
    # limbs.Toe(foot1)

    # # leg2 = limbs.Leg(character_instance.root)
    # leg2.set_default_offset(
    #     [a + b for a, b in zip(leg_default_offset, [0, 0, -2])]
    # )
    # foot2 = limbs.Foot(leg2)
    # limbs.Toe(foot2)

    # # leg3 = limbs.Leg(character_instance.root)
    # leg3.set_default_offset(
    #     [a + b for a, b in zip(leg_default_offset, [0, 0, -4])]
    # )
    # foot3 = limbs.Foot(leg3)
    # limbs.Toe(foot3)


def apply_arachnid_structure(character_instance):
    spine = limbs.Spine(character_instance.root)
    spine.set_default_orient([0, 0, 1])
    spine.set_default_offset([0, 0, 2])

    neck = limbs.Neck(spine)
    head = limbs.Head(neck)
    eyes = limbs.Eyes(head)
    limbs.Eye(eyes)
    jaw = limbs.Jaw(head)
    limbs.TeethHigh(head)
    limbs.TeethLow(jaw)

    leg1 = limbs.Leg(spine)
    foot1 = limbs.Foot(leg1)
    limbs.Toe(foot1)

    leg2 = limbs.Leg(character_instance.root)
    leg2.set_default_orient([1, 0, 0])
    leg2.set_default_offset([0, 0, -2])
    foot2 = limbs.Foot(leg2)
    limbs.Toe(foot2)

    leg3 = limbs.Leg(character_instance.root)
    leg3.set_default_orient([1, 0, 0])
    leg3.set_default_offset([0, 0, 4])
    foot3 = limbs.Foot(leg3)
    limbs.Toe(foot3)

    leg4 = limbs.Leg(character_instance.root)
    leg4.set_default_orient([1, 0, 0])
    leg4.set_default_offset([0, 0, 6])
    foot4 = limbs.Foot(leg4)
    limbs.Toe(foot4)
