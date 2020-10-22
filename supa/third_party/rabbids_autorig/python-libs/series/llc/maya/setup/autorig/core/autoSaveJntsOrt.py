import sys
import maya.api.OpenMaya as om
import maya.cmds as mc


#__________________________________________________________________________________________________
###############################################################################
# DESCRIPTION:
#
# This plugin address the problem below:
#
# Problem:
#   If you set a pose to the character in the scene, save it, and reload it,
#   the pose is lost, and some nodes in the graph look like they have not been evaluated.
#   This problem occurs when the character is a reference and use the IK system, in that
#   case, all joints that needed the IK solver that has the IK Blend zero will show this
#   problem.
#
# Solution:
#   To fix the problem described above we need to save the right position("rotation") of the joint
#   when the IK blend is zero.
#
# How the plugin works:
#   This plugin adds a callback to the event "pre_save" for saving all joints with the problem
#   when you push the save button or command, and enable two commands "pyJoints" and "pySaveJoints"
#   that you can use for manually interaction.
#
# Joints affected:
#   Every node of type "joint" affected by one IKHandle solver. This
#   joint must be in IKHandle and between "startJoint" and "endEffector" joints, and
#   his IKBlend attribute must be equal zero. The rotation attribute of this node should
#   not have input connection on it.
#
# This plugin produces the commands "pyJoints" and "pySaveJoints". Below
# you can see the steps to load the plugin and how to use every command.
#
# ----------------------------------------------------------------
# ----------------Load plugin-------------------------------------
# ----------------------------------------------------------------
# Load the plugin (Using the command "loadPlugin"):
#    [Option 1 using full path]
#    * Step 1) loadPlugin "[full_path]/PyAutoSaveJoints.py"
#
#    [Option 2 using MAYA_PLUG_IN_PATH]
#    * Step 1) Copy the plugin "PyAutoSaveJoints.py" to the folder MAYA_PLUG_IN_PATH
#    * Step 2) loadPlugin "PyAutoSaveJoints.py"
#
# Load the plugin (Using the UI Menu):
#   * Step 1) Windows -> Settings/Preferences -> Plugin-in Manager
#   * Step 2) Click on the button "Browser", select the plugin file, and click "Open"
#   * After these steps the plugin was loaded
# ----------------------------------------------------------------
# --------------Unload plugin-------------------------------------
# ----------------------------------------------------------------
# Unloading the plugin (Using the command "unloadPlugin"):
#   * Step 1) unloadPlugin "PyAutoSaveJoints"
#
# Unloading the plugin (Using the UI Menu):
#   * Step 1) Windows -> Settings/Preferences -> Plugin-in Manager
#   * Step 2) Search the plugin name "PyAutoSaveJoints"
#   * Step 3) Toggle the checkbox from "[X]Loaded" to "[ ]Loaded"
#
# ----------------------------------------------------------------
# --------------Command pyJoints------------------------------
# ----------------------------------------------------------------
#   This command provide you a list of all joints that will
#   be modified on saving file or calling the command "pySaveJoints".
#
#   WARNING: See the description "Joints affected" above.
#
#   How to use the command:
#       import maya
#       maya.mc.pyJoints()
#
# ----------------------------------------------------------------
# --------------Command pySaveJoints--------------------------
# ----------------------------------------------------------------
#   This command start an callback responsible to automatic save
#   the rotation of all joints when you save the file, and
#   if you call the command "pySaveJoints" all informations will
#   be saved (manually option).
#
#   WARNING: See the description "Joints affected" above.
#
#   How to use the command:
#       import maya
#       maya.mc.pySaveJoints()
#
###############################################################################

def maya_useNewAPI():
    """
    The presence of this function tells Maya that the plugin produces, and
    expects to be passed, objects created using the Maya Python API 2.0.
    """
    pass


def ik_handles_blend_zero():
    """
    Search in the scene, looking for nodes of the type "ikHandle"
    and return all with the attribute ikBlend equal 0(zero).
    """
    return [handle for handle in mc.ls(type="ikHandle") if
            mc.attributeQuery('ikBlend', node=handle, ex=True) and not mc.getAttr(handle + ".ikBlend") > 0]


def joints():
    """
    Return one list of all joints that will be affected by one IKHandle solver, but
    the joint need to be between the "startJoint" and "endEffector", and empty input connections
    on the "rotate" attribute.
    """
    joints_ = set()
    for handle in ik_handles_blend_zero():
        jointList = mc.ikHandle(handle, q=True, jointList=True)
        for joint in jointList:
            r = mc.connectionInfo(joint + ".rotate", isDestination=True)
            rx = mc.connectionInfo(joint + ".rotateX", isDestination=True)
            ry = mc.connectionInfo(joint + ".rotateY", isDestination=True)
            rz = mc.connectionInfo(joint + ".rotateZ", isDestination=True)
            if not any([r, rx, ry, rz]):
                joints_.add(joint)
    return list(joints_)


def save_rotation(nodes):
    """
    Given nodes, will be applied the rotation values based on the actual values.
    """
    for node in nodes:
        if mc.attributeQuery('rotate', node=node, ex=True):
            values = mc.getAttr(node + '.rotate')
            rx = values[0][0]
            ry = values[0][1]
            rz = values[0][2]
            mc.setAttr(node + '.rotate', rx, ry, rz, type="double3")


def save(*args):
    """
    Apply the rotation using the command "setAttr" to all joints.
    """
    save_rotation(joints())


# command
class PySaveJointsCmd(om.MPxCommand):
    """
    Class responsible to handle the command "pySaveJoints", and
    holder the id of the "pre_save" callback (pre_save_callback_id).

    This command save all rotation attributes of joints (with problem).
    """
    kPluginCmdName = "pySaveJoints"
    pre_save_callback_id = None

    def __init__(self):
        om.MPxCommand.__init__(self)

    @staticmethod
    def cmdCreator():
        return PySaveJointsCmd()

    def doIt(self, args):
        save(args)


# command
class PyJointsCmd(om.MPxCommand):
    """
    Class responsible to handle the command "pyJoints".

    This command list all joints (with problem).
    """
    kPluginCmdName = "pyJoints"

    def __init__(self):
        om.MPxCommand.__init__(self)

    @staticmethod
    def cmdCreator():
        return PyJointsCmd()

    def doIt(self, args):
        print joints()


# Initialize the plug-in
def initializePlugin(plugin):
    """
    Register the commands "pyJoints", "pySaveJoints", and
    add one callback for the event "kBeforeSave".
    """
    pluginFn = om.MFnPlugin(plugin)
    try:
        pluginFn.registerCommand(PyJointsCmd.kPluginCmdName, PyJointsCmd.cmdCreator)
        pluginFn.registerCommand(PySaveJointsCmd.kPluginCmdName, PySaveJointsCmd.cmdCreator)
        PySaveJointsCmd.pre_save_callback_id = om.MSceneMessage.addCallback(om.MSceneMessage.kBeforeSave, save)
    except:
        sys.stderr.write(
            "Failed to register commands: [{}, {}]\n".format(PyJointsCmd.kPluginCmdName, PySaveJointsCmd.kPluginCmdName)
        )
        raise


# Uninitialize the plug-in
def uninitializePlugin(plugin):
    """
    Deregister the commands "pyJoints", "pySaveJoints", and
    remove the callback for the event "kBeforeSave".
    """
    pluginFn = om.MFnPlugin(plugin)
    try:
        pluginFn.deregisterCommand(PyJointsCmd.kPluginCmdName)
        pluginFn.deregisterCommand(PySaveJointsCmd.kPluginCmdName)
        om.MSceneMessage.removeCallback(PySaveJointsCmd.pre_save_callback_id)
    except:
        sys.stderr.write(
            "Failed to unregister commands: [{}, {}]\n".format(PyJointsCmd.kPluginCmdName,
                                                               PySaveJointsCmd.kPluginCmdName)
        )
        raise