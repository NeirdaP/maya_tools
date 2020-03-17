import logging
import maya.cmds as mc

SPACE = ' ' * 4


def get_shapes(item, shape_type='all'):
    shapes = mc.listRelatives(item, shapes=True, noIntermediate=False)
    deformed_shapes = mc.listRelatives(
        item, shapes=True, noIntermediate=True)
    logging.debug('shapes: {}'.format(shapes))
    logging.debug('deformed_shapes: {}'.format(deformed_shapes))
    returned_shapes = []
    for shape in shapes:
        logging.debug('{}- {}'.format(SPACE, shape))
        if shape in deformed_shapes:
            if shape_type in ('deformed', 'all'):
                returned_shapes.append(shape)
        else:
            if shape_type in ('orig', 'all'):
                returned_shapes.append(shape)
    return returned_shapes


def set_intermediate(shapes, state=True):
    changed_shapes = []
    for shape in shapes:
        intermediate_attr = '{}.intermediateObject'.format(shape)
        if mc.getAttr(intermediate_attr) != state:
            logging.info('Setting {} to state {}'.format(
                intermediate_attr, state))
            mc.setAttr(intermediate_attr, state)
            changed_shapes.append(shape)
    return changed_shapes


def transfertUV(
        source_msh, dest_meshes,
        sampleUVSpace=0, delete_history=True, relock=False):
    """Transfert UVs from source_msh to dest_meshes list."""
    default_uv_channel = 'UVChannel_1'
    if sampleUVSpace not in (0, 4):
        raise RuntimeError(
            'sampleUVSpace should be either 0 or 4 (Given Value: {})'.format(
                sampleUVSpace))

    locked_nodes = []
    true_changed_shapes = []
    false_changed_shapes = []
    source_shapes = get_shapes(source_msh, shape_type='deformed')
    logging.info('source_shapes: {}'.format(source_shapes))
    for dest_mesh in dest_meshes:
        logging.info('{}dest_mesh: {}'.format(SPACE, dest_mesh))
        dest_shapes = []
        dest_orig_shapes = get_shapes(dest_mesh, shape_type='orig')
        logging.info('{}- {} dest_orig_shape{}'.format(
            SPACE * 2, len(dest_orig_shapes),
            's' * (len(dest_orig_shapes) > 1)))

        dest_deformed_shapes = get_shapes(dest_mesh, shape_type='orig')
        logging.info('{}- {} deformed shape{}'.format(
            SPACE * 2, len(dest_deformed_shapes),
            's' * (len(dest_deformed_shapes) > 1)))

        if dest_orig_shapes:
            logging.info(
                '{}using dest_orig_shapes as destination_shapes...'.format(
                    SPACE * 3))
            dest_shapes = dest_orig_shapes
            true_changed_shapes += set_intermediate(dest_deformed_shapes, True)
        else:
            logging.info(
                '{}using dest_deformed_shapes as destination_shapes...'.format(
                    SPACE * 3))
            dest_shapes = dest_deformed_shapes
            if dest_orig_shapes:
                true_changed_shapes += set_intermediate(dest_orig_shapes, True)
        false_changed_shapes += set_intermediate(dest_shapes, False)
        logging.info('{}true_changed_shapes: {}'.format(
            SPACE * 4, true_changed_shapes))
        logging.info('{}false_changed_shapes: {}'.format(
            SPACE * 4, false_changed_shapes))
        logging.info('{}- {} destination shape{}'.format(
            SPACE * 4, len(dest_shapes), 's' * (len(dest_shapes) > 1)))

        dest_intermediate_shapes = []
        for shape in dest_shapes:
            if shape not in dest_deformed_shapes:
                dest_intermediate_shapes.append(shape)

        if len(dest_shapes) > 1:
            raise RuntimeError(
                'More than one destination shape found for {}'.format(
                    dest_mesh))
    if false_changed_shapes:
        for attr in false_changed_shapes:
            set_intermediate(false_changed_shapes, False)

    if true_changed_shapes:
        for attr in true_changed_shapes:
            set_intermediate(true_changed_shapes, True)

    #     # detect if mesh has shapes_orig
    #     shapes = mc.listRelatives(dest_mesh, shapes=True)
    #     logging.info('shapes:')
    #     shapes_orig = []
    #     for shape in shapes:
    #         logging.info('{}- {}'.format(SPACE, shape))
    #         # if 'Orig' in shape:
    #         intermediate_attr = '{}.intermediateObject'.format(shape)
    #         if mc.getAttr(intermediate_attr):
    #             if not mc.listConnections(shape):
    #                 logging.info('{}{} is a shape orig'.format(
    #                     SPACE * 2, shape))

    #                 mc.setAttr(intermediate_attr, 0)
    #                 mc.delete(shape, ch=True)
    #                 mc.setAttr(intermediate_attr, 1)
    #                 shapes_orig.append(shape)

    #     if shapes_orig:
    #         logging.info('{}Using shapes_orig as dest_shapes.'.format(
    #             SPACE * 2))
    #         dest_shapes = shapes_orig
    #     else:
    #         logging.info('{}No shape orig found. Using every shape.'.format(
    #             SPACE * 2))
    #         dest_shapes = shapes

    #     if dest_shapes:
    #         for dest_shape in dest_shapes:
    #             logging.info(
    #                 '{}Transferring attributes from {} to {}...'.format(
    #                     SPACE * 2, source_shapes[0], dest_shape))
    #             lock_state = mc.lockNode(dest_shape, query=True)[0]
    #             logging.info('{}lock_state: {}'.format(SPACE * 3, lock_state))
    #             if lock_state:
    #                 logging.warning('{}{} is locked.'.format(
    #                     SPACE * 4, dest_shape))
    #                 locked_nodes.append(dest_shape)
    #                 logging.warning(
    #                     '{}Unlocking {}...'.format(SPACE * 5, dest_shape))
    #                 mc.lockNode(dest_shape, lock=False)
    #             transfert_node = mc.transferAttributes(
    #                 source_shapes[0],
    #                 dest_shape,
    #                 transferPositions=0,
    #                 transferNormals=0,
    #                 transferUVs=2,
    #                 transferColors=2,
    #                 sampleSpace=sampleUVSpace,
    #                 sourceUvSpace=default_uv_channel,
    #                 targetUvSpace=default_uv_channel,
    #                 searchMethod=3,
    #                 flipUVs=0,
    #                 colorBorders=1)
    #             logging.info(
    #                 '{}created transfert_node: {}'.format(
    #                     SPACE * 6, transfert_node))
    #             if delete_history:
    #                 mc.select(dest_mesh)
    #                 mc.DeleteHistory()

    # if locked_nodes and relock:
    #     logging.info('Re-Locking nodes...')
    #     for node in locked_nodes:
    #         logging.info('{}- {}'.format(SPACE, node))
    #         mc.lockNode(node, lock=True)
