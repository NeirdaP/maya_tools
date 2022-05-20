#bin in case i need to get something back

def add_limb_attr (limb) :

    mc.addAttr (sn = 'Limb_Type', attributeType = 'enum', enumName =
        'arm:clavicle:eye:eyes:foot:hand:head:jaw:leg:root:shoulders:spine:teethHigh:teethLow:toe:other',
        dv = limbType, hidden = True )

def delete_guide(limb):
    if limb is 'arm':
        limbType = 0

    if limb is 'leg':
        limbType = 1

    guides = []

    for i in mc.ls('*.Limb_Type', o=True):
        if mc.getAttr('%s.Limb_Type' % i) == limbType:
            guide = i
            guides.append(guide)

    print
    guides
    mc.delete(guides)

def limb_lib(limb):

        if limb is 'arm':
            limbType = 0
            aim_grp = mc.ls('shoulder_aim_null')
            locs = mc.ls('shoulder_loc', 'elbow_loc', 'wrist_loc')
            crv = mc.ls('arm_crv')

        if limb is 'clavicle':
            limbType = 1

        if limb is 'eye':
            limbType = 2

        if limb is 'eyes':
            limbType = 3

        if limb is 'foot':
            limbType = 4

        if limb is 'hand':
            limbType = 5

        if limb is 'head':
            limbType = 6

        if limb is 'jaw':
            limbType = 7

        if limb is 'leg':
            limbType = 8
            aim_grp = mc.ls('hip_aim_null')
            locs = mc.ls('knee_loc', 'ankle_loc', 'hip_loc')
            crv = mc.ls('leg_crv')

        if limb is 'root':
            limbType = 9

        if limb is 'shoulders':
            limbType = 10

        if limb is 'spine':
            limbType = 11

        if limb is 'teethHigh':
            limbType = 12

        if limb is 'teethLow':
            limbType = 13

        if limb is 'toe':
            limbType = 14

        if limb is 'other':
            limbType = 15
