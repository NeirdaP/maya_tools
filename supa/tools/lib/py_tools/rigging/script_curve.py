"""Script Curve."""
import logging
import maya.cmds

SPACE = ' ' * 4


def get_curve_script(curve_item, store_shape_name=False, suffix='scripted'):
    """
    Script Curve.

    Return a list of dictionnaries to pass as arguments to recreate the same
    shape(s) as the given curve_item.
    """
    logger = logging.getLogger(':')
    logger.setLevel(logging.INFO)

    # Check if given curve_item exists
    if not maya.cmds.objExists(curve_item):
        logger.error("Given curve_item '{}' does not exist".format(curve_item))
        return None
    # --------------------------------------------------------------------------

    # Get curve_item shapes
    shapes = maya.cmds.listRelatives(curve_item, shapes=True, fullPath=True)

    if not shapes:
        logger.error("Given curve_item '{}' has no shape".format(curve_item))
        return None
    logger.debug('shapes:')
    for shape in shapes:
            logger.debug('{}- {}'.format(SPACE, shape))
    # --------------------------------------------------------------------------

    shape_dicts = []
    for shape in shapes:
        # Check if given curve_item is a nurbs curve object -------------------
        if not maya.cmds.objectType(shape) == 'nurbsCurve':
            logger.error(
                "shape '{}' is not of nurbsCurve type ({})"
                .format(shape, maya.cmds.objectType(shape)))
            pass
        # ----------------------------------------------------------------------

        # Get shape's CVs -----------------------------------------------------
        logger.debug('{}Get shape_cvs...'.format(SPACE * 2))
        shape_cvs = maya.cmds.ls(
            '{}.cv[*]'.format(shape), sn=True, fl=True)
        logger.debug('{}shape_cvs:'.format(SPACE * 3))
        for shape_cv in shape_cvs:
            logger.debug('{}- {}'.format(SPACE * 4, shape_cv))
        # ----------------------------------------------------------------------

        # Get shape's form ----------------------------------------------------
        logger.debug('{}Get periodic state...'.format(SPACE * 2))
        form = maya.cmds.getAttr('{}.form'.format(shape))
        logger.debug('{}form: {}'.format(SPACE * 3, form))

        periodic = False
        if form:
            periodic = True
        logger.debug('{}periodic: {}'.format(SPACE * 3, periodic))
        # ----------------------------------------------------------------------

        # Get shape's degree --------------------------------------------------
        logger.debug('{}Get degree...'.format(SPACE * 2))
        degree = maya.cmds.getAttr('{}.degree'.format(shape))
        logger.debug('{}degree: {}'.format(SPACE * 3, degree))
        # ----------------------------------------------------------------------

        # Get points --------------------------------------------------
        logger.debug('{}Get points...'.format(SPACE * 2))
        cv_amount = len(shape_cvs)
        max_cvs = int(cv_amount)
        if periodic:
            max_cvs = cv_amount + degree
        points = []
        for i in range(max_cvs):
            logger.debug('{}i: {}/{}'.format(SPACE * 3, i, max_cvs))
            n = int(i)
            if i > cv_amount - 1:
                n = i - cv_amount
            logger.debug('{}n: {}/{}'.format(SPACE * 3, n, max_cvs))
            cv = shape_cvs[n]
            points.append(maya.cmds.xform(cv, q=True, os=True, t=True))
            logger.debug('')
        logger.debug('{}points:'.format(SPACE * 3))
        for point in points:
            logger.debug('{}- {}'.format(SPACE * 4, point))
        # ----------------------------------------------------------------------

        # Get knots_list --------------------------------------------------
        logger.debug('{}Get knots...'.format(SPACE * 2))

        knot_offset = 0
        if periodic:
            knot_offset -= (degree - 1)
        logger.debug('{}knot_offset: {}'.format(SPACE * 3, knot_offset))

        points_amount = len(points)
        knots_end = points_amount + (degree - 1)
        logger.debug('{}knots_end: {}'.format(SPACE * 3, knots_end))

        knots = []
        for i in range(knots_end):
            if not periodic:
                if i < degree:
                    k = 0
                elif i > knots_end - degree:
                    pass
                else:
                    k += 1
            else:
                k = i + knot_offset
            logger.debug('{}k: {}'.format(SPACE * 4, k))
            knots.append(k)
        logger.debug('{}knots:'.format(SPACE * 3))
        for knot in knots:
            logger.debug('{}- {}'.format(SPACE * 4, knot))

        override_color = maya.cmds.getAttr('.'.join([shape, 'overrideColor']))

        # ---------------------------------------------------------------------

        # Build name ----------------------------------------------------------
        name = '_'.join((shape, suffix))

        shape_dict = {}
        shape_dict[str('degree')] = degree
        shape_dict[str('periodic')] = periodic
        shape_dict[str('point')] = points
        shape_dict[str('knot')] = knots
        if store_shape_name:
            shape_dict[str('name')] = name
        shape_dict[str('overrideColor')] = override_color
        # ----------------------------------------------------------------------
        shape_dicts.append(shape_dict)

    return {curve_item: shape_dicts}


def get_curve_scripts(items):
    """Get Curve Scripts from Items."""
    logging.info('Getting curve scripts from items...')
    curve_scripts = {}
    for item in items:
        logging.info('{}- {}'.format(SPACE, item))
        curve_script = get_curve_script(item)
        logging.info('{}curve_script: {}'.format(SPACE * 2, curve_script))
        curve_scripts.update(curve_script)

    logging.info('curve_scripts: {}'.format(curve_scripts))
    return curve_scripts


def generate_test_curves():
    """Create test curves."""
    # This command creates a curve with five control vertices,
    # with a knot vector. Notice that there must be
    # (number of CVs + degree - 1) knots and that the knot
    # vector must be non-decreasing.
    maya.cmds.curve(
        p=[(0, 0, 0), (3, 5, 6), (5, 6, 7), (9, 9, 9), (12, 10, 2)],
        k=[0, 0, 0, 1, 2, 2, 2])

    # This command creates a closed (or "periodic") curve with
    # four distinct CVs. You must specify a knot vector when the
    # "-per" flag is used. Notice that the first "degree" points
    # are the same as the last "degree" points (ie. the first three
    # points are the same as the last three points). Notice also
    # that the knot spacing between the first "degree" knots must
    # be the same as the spacing between the last "degree" knots
    # (ie. the space between the 1st and 2nd knots is the same as
    # the space between the 7th and 8th knots, and the space between
    # the 2nd and 3rd knots is the same as the space between the
    # 8th and 9th knots). There must be space between the first
    # "degree" knots, unlike the previous example, where the first
    # "degree" knots are the same.
    maya.cmds.curve(
        per=True,
        p=[
            (0, 0, 0), (3, 5, 6), (5, 6, 7), (9, 9, 9), (0, 0, 0), (3, 5, 6),
            (5, 6, 7)],
        k=[-2, -1, 0, 1, 2, 3, 4, 5, 6]
    )
