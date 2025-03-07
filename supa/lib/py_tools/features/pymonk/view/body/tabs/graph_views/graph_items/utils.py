from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.anim_graph_nodes import (
    FkAnim, IkAnim, BendExtremeAnim, BendAnim, MicroAnim)
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    badge_graph_nodes import (FkBadge, IkBadge, BendBadge, BendExtremeBadge,
                              MicroBadge, RibbonBadge, IkSplineBadge)


def get_badge_type_from_sub_type(sub_type: LimbAttribute):
    return {
        LimbAttribute.FK: FkBadge,
        LimbAttribute.IK: IkBadge,
        LimbAttribute.BEND: BendBadge,
        LimbAttribute.BEND_EXTREME: BendExtremeBadge,
        LimbAttribute.MICRO: MicroBadge,
        LimbAttribute.RIBBON: RibbonBadge,
        LimbAttribute.IK_SPLINE: IkSplineBadge
    }[sub_type]


def get_pycoeur_badge_from_sub_type(sub_type: LimbAttribute):
    return {
        LimbAttribute.FK: FkAnim,
        LimbAttribute.IK: IkAnim,
        LimbAttribute.BEND_EXTREME: BendExtremeAnim,
        LimbAttribute.BEND: BendAnim,
        LimbAttribute.MICRO: MicroAnim
    }[sub_type]
