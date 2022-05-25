### NOT A WORKING SCRIPT, JUST PUTING DOWN IDEAS FOR THE FUTURE
from supa.lib.py_tools.features.neo_pymonk.model.character.limbs.limb import limb_loc as lloc

def unbuild (limb_oc) :

    # unbuild
    # move children to group
    guide = limb + SUFFIX_GUIDE
    ctr = limb + SUFFIX_CTR
    children = mc.listRelatives(guide, children=True)
    children_grp = mc.group(n=limb + '_children_grp', em=1)
    mc.parent(children[0], children_grp)

    # remember pos
    old_guide = mc.duplicate(guide, n=guide + '_tmp')
    old_ctr = mc.duplicate(ctr, n=ctr + '_tmp')

    # delete old guide
    guides = lloc.get_limb_loc_attribute(loc, limb_loc_name, 'guides')
    nodes = lloc.get_limb_loc_attribute(loc, limb_loc_name, 'guides_additional_nodes')
    mc.delete(guide, ctr)
    # reset attributes
    lloc.set_limb_loc_attribute(loc, limb_loc_name, 'guides', [])
    lloc.set_limb_loc_attribute(loc, limb_loc_name, 'guides_additional_nodes', [])

def rebuild (limb_loc) :

    # rebuild_limb
    new_guide = guides.builder.create_guides(limb_loc)
    mc.xform (old_guide, new_guide)
    children = mc.listRelatives(limb + '_children_grp', children=True)
    mc.parent(children, guide)

    #delete tmp objects
    mc.delete('*children_grp', '*_tmp')