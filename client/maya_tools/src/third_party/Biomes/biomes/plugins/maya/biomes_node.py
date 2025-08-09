import maya.api.OpenMaya as om
import maya.api.OpenMayaUI as omui


def maya_useNewAPI():
    """
    The presence of this function tells Maya that the plugin produces, and
    expects to be passed, objects created using the Maya Python API 2.0.
    """


class BiomesNode(omui.MPxLocatorNode):
    TYPE_NAME = "biomesNode"
    TYPE_ID = om.MTypeId(0x123456)

    def __init__(self):
        super(BiomesNode, self).__init__()

    @classmethod
    def creator(cls):
        return cls()

    @classmethod
    def initialize(cls):
        pass


def initializePlugin(plugin):
    vendor = "Supamonks Studio"
    version = "1.0"
    api_version = "Any"
    plugin_fn = om.MFnPlugin(plugin, vendor, version, api_version)

    try:
        plugin_fn.registerNode(
            BiomesNode.TYPE_NAME,  # name of the node
            BiomesNode.TYPE_ID,  # unique id that identifies node
            BiomesNode.creator,  # function/method that returns new instance of class
            BiomesNode.initialize,  # function/method that will initialize all attributes of node
            om.MPxNode.kLocatorNode,  # type of node to be registered
        )
    except:
        om.MGlobal.displayError("Failed to register node: {}".format(BiomesNode.TYPE_NAME))


def uninitializePlugin(plugin):
    plugin_fn = om.MFnPlugin(plugin)

    try:
        plugin_fn.deregisterNode(BiomesNode.TYPE_ID)
    except:
        om.MGlobal.displayError("Failed to deregister node: {}".format(BiomesNode.TYPE_NAME))
