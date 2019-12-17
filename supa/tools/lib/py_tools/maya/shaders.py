"""Shaders Module."""
import os
import logging
import maya.cmds


SPACE = ' ' * 4


def getSGfromShader(shader=None):
    """Get the corresponding shadingGroup from a shader's name."""
    if shader:
        if maya.cmds.objExists(shader):
            connected_shading_engines = maya.cmds.listConnections(
                shader, d=True, et=True, t='shadingEngine')
            if len(connected_shading_engines) is 1:
                return connected_shading_engines[0]
    return None


def assignObjectListToShader(objList=None, shader=None):
    """
    Assign the shader to the object list.

    arguments:
        objList: list of objects or faces
        shader: Name of the shader to assigne on every object.
    """
    # assign selection to the shader
    shaderSG = getSGfromShader(shader)
    if objList:
        if shaderSG:
            maya.cmds.sets(objList, e=True, forceElement=shaderSG)
        else:
            logging.debug(
                '{}The provided shader didn\'t return any shaderSG'
                .format(SPACE * 3))
    else:
        logging.debug('{}No objects to assign shader to'.format(SPACE * 2))


def create_new_lambert(base_name):
    """Create a new lambert shader named: base_name + '_lambert'."""
    # define the new shader's name
    shader_name = base_name + "_lambert"

    # check if it already exists
    if maya.cmds.objExists(shader_name):
        logging.debug(
            "{}An object called '{}' already exists. Aborting Shader "
            "Creation.".format(SPACE * 2, shader_name))
        return []

    else:
        shading_engine = shader_name + 'SG'

        # check if it already exists
        if maya.cmds.objExists(shader_name):
            logging.debug(
                "{}An object called: '{}' already exists. Aborting "
                "Shader Creation.".format(SPACE * 3, shading_engine))
            return []

        else:
            logging.debug(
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

            logging.debug(
                "{}Created shading_node: '%s'."
                .format(SPACE * 3, shading_node))
            logging.debug(
                "{}Created shading_engine: '{}'."
                .format(SPACE * 3, shading_engine))

            return [shading_node, shading_engine]


def assign_lambert(meshes, shader_base_name, debug=False):
    """Assign a lamber shader to given meshes."""
    # creating a new lambert shader for eyes
    shading_node, shading_engine = create_new_lambert(shader_base_name)

    if not shading_node:
        logging.debug("{}'{}' doesn't exist...".format(SPACE * 2, shading_node))
        return

    if not shading_engine:
        logging.debug(
            "{}'{}' doesn't exist...'".format(SPACE * 2, shader_base_name))
        return

    assignObjectListToShader(meshes, shading_node)
    maya.cmds.sets(meshes, e=True, forceElement=shading_engine)

    return shading_node


def connect_file_to_shader(asset_name, shader, texture_file_path, maps_amount):
    """Connect a file to a shader's color attribute."""
    if not shader:
        return

    # check if shader exists
    logging.debug(
        "{}Checking if shader '{}' exists...".format(SPACE, shader))
    if not maya.cmds.objExists(shader):
        logging.debug(
            "{}Given shader '{}' doesn't exist. Aborting file "
            "connection.".format(SPACE * 2, shader))
        return
    logging.debug("{}Given shader '{}' exists.".format(SPACE, shader))

    # check if texture file exists
    logging.debug(
        "{}Checking if texture_file '{}' exists..."
        .format(SPACE, texture_file_path))

    if not os.path.isfile(texture_file_path):
        logging.debug(
            "{}Given texture_file could not be found at: '{}'. "
            "Aborting file connection.".format(SPACE * 2, texture_file_path))
        return
    logging.debug("{}Given texture_file exists.".format(SPACE))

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
        logging.debug(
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

    logging.debug('{}maps_amount: {}'.format(SPACE, maps_amount))
    if maps_amount > 1:
        # sets the UV tiling mode to 3 UDIM (Mari)
        maya.cmds.setAttr(file + '.uvTilingMode', 3)


def remove_all_shaders():
    """Remove All Shaders."""
    # Remove Anim Curves
    logging.debug('{}Removing Shaders...'.format(SPACE))

    maya.cmds.select(clear=True)
    logging.debug(
        '{}Looking for every shading_item in the scene...'.format(SPACE))

    # list anim_curves (only time typed curves to avoid drivenKey removal)
    shading_items = maya.cmds.ls(
        typ=(
            "anisotropic", "lambert", "blinn", "phong", "phongE",
            "surfaceShader", "layeredShader", "envFog", "rampShader",
            "lightFog", "shadingEngine", "place2dTexture", "file"))

    if len(shading_items):
        logging.debug('{}shading_items:'.format(SPACE * 2))
        shading_clean = []

        for item in shading_items:
            if item.endswith('_eye_geo_cgfxShaderSG'):
                logging.debug('{}Remove {} from list'.format(SPACE * 4, item))
            else:
                logging.debug('{}'.format(SPACE * 4, item))
                shading_clean.append(item)

        for item in shading_clean:
            shading_item = str(item)
            logging.debug("{}Deleting: '{}'...".format(SPACE * 3, shading_item))

            if maya.cmds.objExists(shading_item):
                try:
                    # delete curve
                    maya.cmds.delete(shading_item)
                    if not maya.cmds.objExists(shading_item):
                        logging.debug('{}Done.'.format(SPACE * 6))
                    else:
                        logging.debug(
                            '{}Cannot delete: {}.'
                            .format(SPACE * 6, shading_item))
                except Exception:
                    logging.debug('{}Error occured.'.format(SPACE * 5))
            else:
                logging.debug("{}Doesn't exist.".format(SPACE * 4))

    logging.debug('{}Shaders Removed.'.format(SPACE))


def restore_shaders(items):
    """Re Apply shaders from intermediate shapes to non intermediate shapes."""
    for item in items:
        logging.info('{}- item: {}'.format(SPACE, item))
        all_shapes = maya.cmds.listRelatives(item, shapes=True)
        no_intermediate_shapes = maya.cmds.listRelatives(
            item, shapes=True, noIntermediate=True)

        intermediate_shapes = []
        for shape in all_shapes:
            if shape not in no_intermediate_shapes:
                intermediate_shapes.append(shape)

        lost_shading_engines = []
        logging.info('{}intermediate_shapes:'.format(SPACE))
        for shape in intermediate_shapes:
            logging.info('{}- {}'.format(SPACE * 2, shape))
            # get shaders
            shading_engines = maya.cmds.listConnections(
                shape, type='shadingEngine')
            if shading_engines:
                lost_shading_engines += shading_engines


        logging.info('{}no_intermediate_shapes:'.format(SPACE))
        for shape in no_intermediate_shapes:
            logging.info('{}- {}'.format(SPACE * 2, shape))

            logging.info('{}Connecting shader...'.format(SPACE * 3))
            try:
                lost_shading_engine = lost_shading_engines[0]
                connection_index = 0
                members_attr = '{}.dagSetMembers'.format(lost_shading_engine)
                shaded_members = maya.cmds.listAttr(members_attr, multi=True)
                maya.cmds.connectAttr(
                    '{}.instObjGroups[0]'.format(shape),
                    '{}[{}]'.format(members_attr, len(shaded_members)), f=True)
            except Exception as e:
                logging.info('{}{}'.format(SPACE * 4, '-' * 80))
                print(e)
                logging.info('{}{}'.format(SPACE * 4, '-' * 80))

