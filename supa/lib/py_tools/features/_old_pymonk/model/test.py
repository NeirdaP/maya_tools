import pprint
from .char import Char
from .limbs import *


def test(
        build=0, save_limbs=0, load_limbs=0, create_guides=0,
        save_template=0, load_template=0):

    supermoine = Char('Supermoine')

    if build == 1:
        spine = Spine(supermoine.root)
        shoulders = Shoulders(spine)
        clavicle = Clavicle(shoulders)
        arm = Arm(clavicle)
        hand = Hand(arm)

        thumb_metacarpal = ThumbMetacarpal(hand)
        index_metacarpal = IndexMetacarpal(hand)
        middle_metacarpal = MiddleMetacarpal(hand)
        ring_metacarpal = RingMetacarpal(hand)
        little_metacarpal = LittleMetacarpal(hand)
        thumb_finger = ThumbFinger(thumb_metacarpal)
        index_finger = IndexFinger(index_metacarpal)
        middle_finger = MiddleFinger(middle_metacarpal)
        ring_finger = RingFinger(ring_metacarpal)
        little_finger = LittleFinger(little_metacarpal)

        neck = Neck(shoulders)
        head = Head(neck)
        eyes = Eyes(head)
        eye = Eye(eyes)
        jaw = Jaw(head)
        teeth_high = TeethHigh(head)
        teeth_low = TeethLow(jaw)

        leg = Leg(supermoine.root)
        foot = Foot(leg)
        toe = Toe(foot)
        # arm.create_other_side()

        print(('index_finger.path: {}'.format(index_finger.path())))
        print(('toe.path: {}'.format(toe.path())))

    pprint.pprint(supermoine.root.to_dict())

    if save_limbs == 1:
        supermoine.save_limbs()

    if load_limbs == 1:
        supermoine.load_limbs()

    if create_guides == 1:
        supermoine.create_guides()

    # if save_template == 1:
    #     supermoine.save_template()

    # if load_template == 1:
    #     supermoine.load_template()

    new_dict = supermoine.root.to_dict()
    # char_name = bob.name

    pprint.pprint(new_dict)
    return supermoine


def test_delete(char_instance):
    char_instance.delete_guides()


def ideal_test():
    """
    Ideal instruction sequence to interact with the autorig
    """
    new_char = Char()

    # (is it usefull?)
    Root(character=new_char)

    spine = Spine(new_char.root)
    # Spine will automatically parent itself to new_char.root by default

    Arm(spine)

    new_char.create_guides()

    new_char.create_joints()

    new_char.build_rig()

    new_char.rebuild_rig()
