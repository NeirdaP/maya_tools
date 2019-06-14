import logging
import maya.cmds
from ..maya import lib as maya_lib, name
from . import lib, create
reload(maya_lib)
reload(name)
reload(lib)
reload(create)

SPACE = ' ' * 4

def check_cam(cam):
    '''
        Check if given cam exists and is valid
    '''
    logger = logging.getLogger('check_cam')
    logger.setLevel(logging.INFO)
    # Check cam input
    cam_shapes = []
    if cam:
        # Check if cam exists
        logger.debug("Checking given cam: '{}'...".format(cam))
        if not maya.cmds.objExists(cam):
            raise RuntimeError('Given cam does not exist!')
        else:
            cam_type = maya.cmds.objectType(cam)
            logger.debug('cam_type: {}'.format(cam_type))
            if cam_type in maya_lib.TRANSFORM_TYPES:
                logger.debug(
                    '{}cam_type is one of the TRANSFORM_TYPES'.format(SPACE))
                cam_shapes = maya.cmds.listRelatives(cam, shapes=True)
                if not cam_shapes:
                    raise RuntimeError('Given cam have no shape!')

            elif cam_type == 'camera':
                logger.warning(
                    "{}Given cam happens to be a 'cameraShape'.".format(SPACE))
                cam_shapes.append(str(cam))
                cam = maya.cmds.listRelatives(cam, parent=True)[0]
                logger.warning(
                    "{}Using it's transform '{}' instead.".format(
                        SPACE * 2, cam))
            else:
                raise RuntimeError(
                    'Unsupported camera type: {}'.format(cam_type))

    logger.info("{}Given cam '{}' is valid.".format(SPACE, cam))
    return cam

def rig_cam(
        cam=None,
        transform_type=lib.DEFAULT_TRANSFORM_TYPE):
    '''
        Rig a given camera (or create a new one) with controlers and optionnal
        aim function
    '''
    logger = logging.getLogger('rig_cam')
    logger.setLevel(logging.INFO)

    cam = check_cam(cam)

    if not cam:
        logger.debug('{}Creating new cam...'.format(SPACE))
        cam = create.create_item(
            transform_type=transform_type,
            shape_type='camera',
            name=lib.DEFAULT_CAM_NAME)
    logger.debug('cam: {}'.format(cam))
