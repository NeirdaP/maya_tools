"""Shaders Module."""
import os
import logging
import maya.cmds
from supa.tools.lib.py_tools import list_tools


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


def get_shader_connections(shape):
    """Return given shape's shader connections."""
    connections = maya.cmds.listConnections(
        shape, type='shadingEngine', p=True, c=True)
    src_attrs = []
    dest_attrs = []
    for connection in connections:
        if shape in connection:
            src_attrs.append(connection)
        else:
            dest_attrs.append(connection)

    shader_connections = []
    for src, dest in zip(src_attrs, dest_attrs):
        logging.info('{} -> {}'.format(src, dest))
        shader_connections.append([src, dest])
    return shader_connections


def get_new_dest_attr(dest_attr, indent=0):
    """Return a well computed dest_attribute with proper unused index."""
    logging.info(
        '{}[INPUT]: dest_attr: {}'.format(SPACE * (0 + indent), dest_attr))

    dest_attr_parts = dest_attr.split('.')
    raw_dest_attr = dest_attr.split('[')[0]
    new_parts = []
    for i, part in enumerate(dest_attr_parts):
        new_part = str(part)
        if i:
            logging.info('{}- {}'.format(SPACE * (1 + indent), part))
            logging.info(
                '{}Extracting digits...'.format(SPACE * (2 + indent)))
            digits = list_tools.extract_digits(part)
            if digits:
                amnt = len(digits)
                logging.info(
                    '{}Part has {} digit{}: {}'.format(
                        SPACE * (4 + indent), amnt, 's' * (1 - amnt), digits))
                if len(digits) > 1:
                    raise RuntimeError(
                        'More than one digit has been found in part: {}'
                        .format(part))
                digit = digits[0]
                logging.info(
                    '{}digit: {}'.format(SPACE * (5 + indent), digit))

                new_digit = len(maya.cmds.listAttr(
                    raw_dest_attr, multi=True))
                logging.info(
                    '{}new_digit: {}'.format(SPACE * (5 + indent), new_digit))

                sub_parts = part.split('[')
                new_part = '['.join(
                    [_.replace(str(digit), str(new_digit)) for _ in sub_parts])
                logging.info(
                    '{}new_part: {}'.format(SPACE * (6 + indent), new_part))
        new_parts.append(new_part)

    logging.info('{}new_parts'.format(SPACE * (0 + indent)))
    for part in new_parts:
        logging.info('{}- {}'.format(SPACE * (1 + indent), part))

    new_dest_attr = '.'.join(new_parts)

    logging.info('{}[OUTPUT]: new_dest_attr: {}'.format(
        SPACE * (0 + indent), new_dest_attr))
    return new_dest_attr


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

        connection_dict = {}
        logging.info('{}intermediate_shapes:'.format(SPACE))
        for shape in intermediate_shapes:
            logging.info('{}- {}'.format(SPACE * 2, shape))
            shader_connections = get_shader_connections(shape)
            if shader_connections:
                logging.info('{}Found {} shader_connections'.format(
                    SPACE * 3, len(shader_connections)))
                connection_dict[shape] = shader_connections

        logging.info(
            '{}found {} shading plugs'.format(SPACE, len(connection_dict)))
        for shape, connection in connection_dict.iteritems():
            logging.info('{}- {}'.format(SPACE * 2, shape))
            logging.info('{}{}'.format(SPACE * 3, connection))

        logging.info('{}no_intermediate_shapes:'.format(SPACE))
        for shape in no_intermediate_shapes:
            logging.info('{}- {}'.format(SPACE * 2, shape))

            logging.info('{}Connecting shader...'.format(SPACE * 3))
            lost_shading_engine = None
            for interm_shape, connections in connection_dict.iteritems():
                logging.info('{}interm_shape: {}'.format(
                    SPACE * 4, interm_shape))
                logging.info('{}connections:'.format(SPACE * 4))
                for src_attr, dest_attr in connections:
                    logging.info(
                        '{}- {} -> {}'.format(SPACE, src_attr, dest_attr))
                    logging.info(
                        '{}src_attr: {}'.format(SPACE * 4, src_attr))
                    src_attr_parts = src_attr.split('.')
                    src_attr_parts[0] = shape
                    new_src_attr = '.'.join(src_attr_parts)
                    logging.info(
                        '{}new_src_attr: {}'.format(
                            SPACE * 5, new_src_attr))

                    logging.info(
                        '{}dest_attr: {}'.format(SPACE * 4, dest_attr))
                    new_dest_attr = get_new_dest_attr(dest_attr, indent=5)
                    logging.info(
                        '{}new_dest_attr: {}'.format(
                            SPACE * 5, new_dest_attr))

                    logging.info('{}Connecting {} -> {}...'.format(
                        SPACE * 4, new_src_attr, new_dest_attr))
                    try:
                        maya.cmds.connectAttr(new_src_attr, new_dest_attr)
                    except RuntimeError:
                        print 'Found a runtime Error'
