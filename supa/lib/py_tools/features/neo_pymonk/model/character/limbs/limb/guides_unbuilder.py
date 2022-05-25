### NOT A WORKING SCRIPT, JUST PUTING DOWN IDEAS FOR THE FUTURE
from supa.lib.py_tools.features.neo_pymonk.model.character.limbs.limb import limb_loc as lloc

def unbuild (limb_loc) :

    # unbuild
    # move children to group
    guide = limb_loc + SUFFIX_GUIDE
    ctr = limb_loc + SUFFIX_CTR
    children = mc.listRelatives(guide, children=True)
    children_grp = mc.group(n=limb_loc + '_children_grp', em=1)
    mc.parent(children[0], children_grp)

    # remember pos
    old_guide = mc.duplicate(guide, n=guide + '_tmp')

    # delete old guide
    all_linked = mc.listRelatives(limb_loc, children=True)
    mc.delete(all_linked)
    # reset attributes
    limb_loc.reset_multiattr('guides')
    limb_loc.reset_multiattr('guide_system_nodes')


def rebuild (limb_loc) :

    # rebuild_limb
    old_guide = limb_loc + '_guide_tmp'
    new_guide = limb_loc + SUFFIX_GUIDE
    guides_builder.create_guides(limb_loc)
    mc.xform (old_guide, new_guide)
    children = mc.listRelatives(limb + '_children_grp', children=True)
    mc.parent(children, guide)

    #delete tmp objects
    mc.delete('*children_grp', '*_tmp')