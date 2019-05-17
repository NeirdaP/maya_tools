import maya.cmds


def get_scene_path(startingDirectory):
    return maya.cmds.fileDialog2(
        startingDirectory=startingDirectory, fileMode=1)[0]


def import_mixamo_file(file_path):
    '''
    Import a mixamo file with specific import options
    '''
    maya.cmds.file(
        file_path,
        i=True,
        type='FBX',
        ignoreVersion=True,
        options='fbx',
        renameAll=False,
        renamingPrefix='import_mixamo',
        mergeNamespacesOnClash=False,
        preserveReferences=False)


def import_automonk_file(file_path):
    '''
    Import an automonk rig file with specific import options
    '''
    maya.cmds.file(
        file_path,
        i=True,
        type='mayaAscii',
        ignoreVersion=True,
        options='v=0',
        renameAll=False,
        renamingPrefix='import_mixamo',
        mergeNamespacesOnClash=False,
        preserveReferences=True)


def import_file(file_path, namespace='default_import_namespace'):

    maya.cmds.file(
        file_path, i=True, type='mayaAscii', ignoreVersion=True, options='v=0',
        renameAll=True, mergeNamespacesOnClash=False, preserveReferences=True,
        namespace=namespace)


def reference_file(file_path, namespace='default_reference_namespace'):
    maya.cmds.file(
        file_path, reference=True, type='mayaAscii', ignoreVersion=True,
        options='v=0', mergeNamespacesOnClash=False,
        preserveReferences=True, namespace=namespace)
