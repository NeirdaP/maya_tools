import pprint
from supa.tools.lib.py_tools.automonk import char
from supa.tools.lib.py_tools.automonk import limbs

reload(char)
reload(limbs)


def test(
        build=0, save_limbs=0, load_limbs=0, create_guides=0,
        save_template=0, load_template=0):

    supermoine = char.Char('Supermoine')

    if build == 1:
        spine = limbs.Spine(supermoine.root)
        shoulders = limbs.Shoulders(spine)
        clavicle = limbs.Clavicle(shoulders)
        arm = limbs.Arm(clavicle)
        hand = limbs.Hand(arm)

        thumb_metacarpal = limbs.ThumbMetacarpal(hand)
        index_metacarpal = limbs.IndexMetacarpal(hand)
        middle_metacarpal = limbs.MiddleMetacarpal(hand)
        ring_metacarpal = limbs.RingMetacarpal(hand)
        little_metacarpal = limbs.LittleMetacarpal(hand)
        thumb_finger = limbs.ThumbFinger(thumb_metacarpal)
        index_finger = limbs.IndexFinger(index_metacarpal)
        middle_finger = limbs.MiddleFinger(middle_metacarpal)
        ring_finger = limbs.RingFinger(ring_metacarpal)
        little_finger = limbs.LittleFinger(little_metacarpal)

        neck = limbs.Neck(shoulders)
        head = limbs.Head(neck)
        eyes = limbs.Eyes(head)
        eye = limbs.Eye(eyes)
        jaw = limbs.Jaw(head)
        teeth_high = limbs.TeethHigh(head)
        teeth_low = limbs.TeethLow(jaw)

        leg = limbs.Leg(supermoine.root)
        foot = limbs.Foot(leg)
        toe = limbs.Toe(foot)
        # arm.create_other_side()

        print 'index_finger.path: {}'.format(index_finger.path())
        print 'toe.path: {}'.format(toe.path())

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
