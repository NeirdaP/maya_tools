import maya.cmds
from supa.tools.lib.py_tools.maya import blendshapes

reload(blendshapes)


def copy_blendshape_node_ui():
    selected_items = maya.cmds.ls(sl=True)
    if not selected_items:
        maya.cmds.headsUpMessage(
            "Error: No item Selected. You must select first the destination "
            "geometry and then the source geometry")
        return

    related_blendShape_nodes = blendshapes.copy_blendshape_node(
        source_item=selected_items[1], destination_item=selected_items[0])
    for related_blendShape_node in related_blendShape_nodes:
        print related_blendShape_node


copy_blendshape_node_ui()
