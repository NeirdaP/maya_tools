import os
import logging
import maya.cmds


SPACE = ' ' * 4


def getSGfromShader(shader=None):
    '''
    Gets the corresponding shadingGroup from a shader's name
    '''

    if shader:
        if maya.cmds.objExists(shader):
            connected_shading_engines = maya.cmds.listConnections(
                shader, d=True, et=True, t='shadingEngine')
            if len(connected_shading_engines) is 1:
                return connected_shading_engines[0]
    return None


def assignObjectListToShader(objList=None, shader=None):
    '''
    Assign the shader to the object list
    arguments:
        objList: list of objects or faces
        shader: Name of the shader to assigne on every object
    '''

    logger = logging.getLogger('|')

    # assign selection to the shader
    shaderSG = getSGfromShader(shader)
    if objList:
        if shaderSG:
            maya.cmds.sets(objList, e=True, forceElement=shaderSG)
        else:
            logger.debug(
                '{}The provided shader didn\'t return any shaderSG'
                .format(SPACE * 3))
    else:
        logger.debug('{}No objects to assign shader to'.format(SPACE * 2))


def create_new_lambert(base_name):
    '''
    creates a new lambert shader named: base_name+'_lambert'
    '''
    logger = logging.getLogger('|')

    # define the new shader's name
    shader_name = base_name + "_lambert"

    # check if it already exists
    if maya.cmds.objExists(shader_name):
        logger.debug(
            "{}An object called '{}' already exists. Aborting Shader "
            "Creation.".format(SPACE * 2, shader_name))
        return []

    else:
        shading_engine = shader_name + 'SG'

        # check if it already exists
        if maya.cmds.objExists(shader_name):
            logger.debug(
                "{}An object called: '{}' already exists. Aborting "
                "Shader Creation.".format(SPACE * 3, shading_engine))
            return []

        else:
            logger.debug(
                "{}Creating shader named: '{}'..."
                .format(SPACE * 3, shader_name))

            shading_node = maya.cmds.shadingNode(
                'lambert', asShader=True, name=shader_name)

            shading_engine = maya.cmds.sets(
                renderable=True, noSurfaceShader=True, empty=True,
                name=shading_engine)
            set_name = shader_name + "SG"
            maya.cmds.connectAttr(
                shading_node + ".outColor",
                set_name + ".surfaceShader", f=True)

            logger.debug(
                "{}Created shading_node: '%s'."
                .format(SPACE * 3, shading_node))
            logger.debug(
                "{}Created shading_engine: '{}'."
                .format(SPACE * 3, shading_engine))

            return [shading_node, shading_engine]


def assign_lambert(meshes, shader_base_name, debug=False):
    '''
    Assigns a lamber shader to given meshes
    '''
    logger = logging.getLogger('|')

    # creating a new lambert shader for eyes
    shading_node, shading_engine = create_new_lambert(shader_base_name)

    if not shading_node:
        logger.debug("{}'{}' doesn't exist...".format(SPACE * 2, shading_node))
        return

    if not shading_engine:
        logger.debug(
            "{}'{}' doesn't exist...'".format(SPACE * 2, shader_base_name))
        return

    assignObjectListToShader(meshes, shading_node)
    maya.cmds.sets(meshes, e=True, forceElement=shading_engine)

    return shading_node


def connect_file_to_shader(asset_name, shader, texture_file_path, maps_amount):
    '''
    Connects a file to a shader's color attribute
    '''
    if not shader:
        return

    logger = logging.getLogger('|')

    # check if shader exists
    logger.debug(
        "{}Checking if shader '{}' exists...".format(SPACE, shader))
    if not maya.cmds.objExists(shader):
        logger.debug(
            "{}Given shader '{}' doesn't exist. Aborting file "
            "connection.".format(SPACE * 2, shader))
        return
    logger.debug("{}Given shader '{}' exists.".format(SPACE, shader))

    # check if texture file exists
    logger.debug(
        "{}Checking if texture_file '{}' exists..."
        .format(SPACE, texture_file_path))

    if not os.path.isfile(texture_file_path):
        logger.debug(
            "{}Given texture_file could not be found at: '{}'. "
            "Aborting file connection.".format(SPACE * 2, texture_file_path))
        return
    logger.debug("{}Given texture_file exists.".format(SPACE))

    file_name = asset_name + "_file"
    file = maya.cmds.shadingNode('file', asTexture=True, name=file_name)

    place2dTexture_name = asset_name + "_place2dTexture"
    place2dTexture = maya.cmds.shadingNode(
        'place2dTexture', asUtility=True, name=place2dTexture_name)

    attributeToConnect = [
        'coverage', 'translateFrame', 'rotateFrame', 'mirrorU', 'mirrorV',
        'stagger', 'wrapU', 'wrapV', 'repeatUV', 'offset', 'rotateUV',
        'noiseUV', 'vertexUvOne', 'vertexUvTwo', 'vertexUvThree',
        'vertexCameraOne', 'uv', 'uvFilterSize']

    for attr in attributeToConnect:
        logger.debug(
            "{}Connecting '%s.%s' --> '%s'."
            .format(SPACE * 2, place2dTexture, attr, file))

        # Connect a lot of attributes between file and placed2dTexture
        maya.cmds.connectAttr(
            '.'.join((place2dTexture, '.', attr)),
            '.'.join((file, '.', attr)), f=True)

    # Connect outAlpha (?!) to Diffuse
    # maya.cmds.connectAttr(file+'.outAlpha', shader+'.diffuse', force=True)

    # Connect outColor (?!) to Color
    maya.cmds.connectAttr(file + '.outColor', shader + '.color', force=True)

    # enter texture_file_path into fileTextureName
    maya.cmds.setAttr(
        file + '.fileTextureName', texture_file_path, type="string")

    logger.debug('{}maps_amount: {}'.format(SPACE, maps_amount))
    if maps_amount > 1:
        # sets the UV tiling mode to 3 UDIM (Mari)
        maya.cmds.setAttr(file + '.uvTilingMode', 3)


def remove_all_shaders():
    logger = logging.getLogger('|')

    # Remove Anim Curves
    logger.debug('{}Removing Shaders...'.format(SPACE))

    maya.cmds.select(clear=True)
    logger.debug(
        '{}Looking for every shading_item in the scene...'.format(SPACE))

    # list anim_curves (only time typed curves to avoid drivenKey removal)
    shading_items = maya.cmds.ls(
        typ=(
            "anisotropic", "lambert", "blinn", "phong", "phongE",
            "surfaceShader", "layeredShader", "envFog", "rampShader",
            "lightFog", "shadingEngine", "place2dTexture", "file"))

    if len(shading_items):
        logger.debug('{}shading_items:'.format(SPACE * 2))
        shading_clean = []

        for item in shading_items:
            if item.endswith('_eye_geo_cgfxShaderSG'):
                logger.debug('{}Remove {} from list'.format(SPACE * 4, item))
            else:
                logger.debug('{}'.format(SPACE * 4, item))
                shading_clean.append(item)

        for item in shading_clean:
            shading_item = str(item)
            logger.debug("{}Deleting: '{}'...".format(SPACE * 3, shading_item))

            if maya.cmds.objExists(shading_item):
                try:
                    # delete curve
                    maya.cmds.delete(shading_item)
                    if not maya.cmds.objExists(shading_item):
                        logger.debug('{}Done.'.format(SPACE * 6))
                    else:
                        logger.debug(
                            '{}Cannot delete: {}.'
                            .format(SPACE * 6, shading_item))
                except Exception:
                    logger.debug('{}Error occured.'.format(SPACE * 5))
            else:
                logger.debug("{}Doesn't exist.".format(SPACE * 4))

    logger.debug('{}Shaders Removed.'.format(SPACE))
