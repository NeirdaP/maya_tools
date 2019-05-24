from supa.tools.lib.py_tools.maya import scene


def clean_scene():
    scene.delete_unused_nodes()
    scene.wipe_plugins()
