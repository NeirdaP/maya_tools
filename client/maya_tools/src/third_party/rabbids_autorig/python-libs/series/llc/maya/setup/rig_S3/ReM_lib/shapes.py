__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import maya.cmds as mc


# --------------------------------------------------------------------
# GENERAL
# --------------------------------------------------------------------


def isMesh(node):
    """
    :param node: object
    :return: True if node's shapes is mesh
    """
    value = False
    shape = get_lastShape(node)
    node_type = mc.nodeType(shape)
    if node_type == 'mesh':
        value = True
    return value


def getFirstShape(node):
    """ get first shape of node """
    shapes = mc.listRelatives(node, s=True, pa=True) or []
    if shapes:
        shape = shapes[0]
    else:
        shape = node
    return shape


def get_lastShape(node):
    """ get last shape of node """
    shapes = mc.listRelatives(node, ni=True, s=True, pa=True) or []
    if shapes:
        shape = shapes[-1]
    else:
        shape = node
    return shape


def get_shapes(node, **kwargs):
    """ get node shapes """
    # init
    allShapes = ReM_core.getKwargs(kwargs, 'all', 'a', False)
    history = ReM_core.getKwargs(kwargs, 'history', 'hi', False)
    # get shapes
    shapes = mc.listRelatives(node, ni=allShapes, s=True, pa=True) or []
    if history:
        tmp = mc.ls(mc.listHistory(node, lf=True), type='mesh')
    shapes = list(set(shapes) & set(tmp))
    return shapes


def duplicateShape(shape):
    new_dag = mc.duplicate(shape, po=True)[0]
    new_shape = mc.createNode('nurbsCurve', p=new_dag)
    new_shape = mc.rename(new_shape, new_dag + 'Shape')
    mc.connectAttr(shape + '.worldSpace', new_shape + '.create', f=True)
    mc.dgeval(new_shape + '.worldSpace')
    mc.disconnectAttr(shape + '.worldSpace', new_shape + '.create')
    return new_dag, new_shape


def get_meshShells(mesh):
    """
    :param mesh: as mesh object
    :return: all shells for this mesh
    """
    # check mesh
    if not isMesh(mesh):
        raise ValueError('[get_meshShells] The given node is not a mesh')
    shells = []
    mc.select(mesh + '.vtx[*]')
    vertex_set = mc.sets()
    shells_number = mc.polyEvaluate(mesh, s=True)
    for i in xrange(shells_number):
        mc.select(vertex_set)
        mc.select(mc.ls(sl=True, fl=True)[0])
        mc.ConvertSelectionToShell()
        shells.append(mc.ls(sl=True, fl=True))
        shell_set = mc.sets()
        new_set = mc.sets(shell_set, sub=vertex_set)
        if new_set:
            mc.select(new_set)
            mc.delete(vertex_set)
            vertex_set = mc.sets()
        mc.delete(shell_set)
    mc.delete(vertex_set)
    return shells


# --------------------------------------------------------------------
# PARENT
# --------------------------------------------------------------------


@ReM_core.undoable
def attachShape(*nodes, **kwargs):
    """ attach shape on selection """
    # init
    nodes = ReM_core.convertToList(nodes)
    replace = ReM_core.getKwargs(kwargs, 'replace', 'r', False)
    instance = ReM_core.getKwargs(kwargs, 'instance', 'i', False)
    first = ReM_core.getKwargs(kwargs, 'first', 'f', False)
    move = ReM_core.getKwargs(kwargs, 'move', 'm', False)
    # attach shapes
    if first:
        dag_shape = nodes[0]
        shapes = mc.listRelatives(dag_shape, ni=True, s=True, f=True) or []
        nodes = list(nodes)
        del nodes[0]
        for i, shape in enumerate(shapes):
            if i > 0:
                replace = False
            parentShape(shape, nodes, r=replace, i=instance, m=move)
    else:
        dag_shapes = [nodes[i] for i in xrange(0, len(nodes), 2)]
        nodes = [nodes[i + 1] for i in xrange(0, len(nodes), 2)]
        for dag_shape, node in zip(dag_shapes, nodes):
            shapes = mc.listRelatives(dag_shape, ni=True, s=True, f=True) or []
            for i, shape in enumerate(shapes):
                if i > 0:
                    replace = False
                parentShape(shape, node, r=replace, i=instance, m=move)


@ReM_core.undoable
def parentShape(shape, *nodes, **kwargs):
    """ parent shape to nodes """
    # init
    nodes = ReM_core.convertToList(nodes)
    replace = ReM_core.getKwargs(kwargs, 'replace', 'r', False)
    instance = ReM_core.getKwargs(kwargs, 'instance', 'i', False)
    move = ReM_core.getKwargs(kwargs, 'move', 'm', True)
    dag = mc.listRelatives(shape, p=True, f=True)[0]
    for node in nodes:
        if instance:
            mc.parent(shape, node, s=True, add=True)
        else:
            tmp_dag, tmp_shape = duplicateShape(shape)
            if replace:
                shapes = mc.listRelatives(node, ni=True, s=True, f=True) or []
                if shapes:
                    mc.delete(shapes)
            if not move and not instance:
                tmp_dag = mc.parent(tmp_dag, node)
                mc.makeIdentity(tmp_dag , apply=True)
            mc.parent(tmp_shape, node, r=True, s=True)
            mc.rename(tmp_shape, node + 'Shape')
            mc.setAttr(node + '.displayHandle', 0)
            mc.delete(tmp_dag)
    if not instance:
        mc.delete(shape)
        shapes = mc.listRelatives(dag, ni=True, s=True, f=True) or []
        if not shapes:
            mc.delete(dag)


# --------------------------------------------------------------------
# CURVES
# --------------------------------------------------------------------


@ReM_core.undoable
def createCurve(*nodes, **kwargs):
    """ addShape on selection """
    # args and kwargs
    nodes = ReM_core.convertToList(nodes)
    form = ReM_core.getKwargs(kwargs, 'form', 'f', 'circle')
    axis = ReM_core.getKwargs(kwargs, 'axis', 'a', 'Y')
    replace = ReM_core.getKwargs(kwargs, 'replace', 'r', False)
    instance = ReM_core.getKwargs(kwargs, 'instance', 'i', False)
    move = ReM_core.getKwargs(kwargs, 'move', 'm', True)
    scale = ReM_core.getKwargs(kwargs, 'scale', 's', (1, 1, 1))
    # form
    shape = ''
    exec 'shape = make_' + form + '()'
    # orient shape
    if axis == 'X':
        mc.setAttr(shape + '.rotate', 0, 0, -90)
    elif axis == '-X':
        mc.setAttr(shape + '.rotate', 0, 0, 90)
    elif axis == 'Y':
        mc.setAttr(shape + '.rotate', 0, 0, 0)
    elif axis == '-Y':
        mc.setAttr(shape + '.rotate', 0, 0, 180)
    elif axis == 'Z':
        mc.setAttr(shape + '.rotate', 90, 0, 0)
    elif axis == '-Z':
        mc.setAttr(shape + '.rotate', -90, 0, 0)
    mc.setAttr(shape + '.scale', scale[0], scale[1], scale[2])
    mc.makeIdentity(shape, apply=True)
    # attach shape to node
    shape = mc.listRelatives(shape, ni=True, s=True, f=True)[0]
    if nodes:
        parentShape(shape, nodes, r=replace, i=instance, m=move)
        mc.select(nodes)


def save_curve(crv):
    # check if close
    close = True
    per = False
    form = mc.getAttr(crv + '.form')
    degree = mc.getAttr(crv + '.degree')
    if form == 0:
        close = False
    elif form == 2:
        per = True
    # get cv position
    cvs_position = mc.xform(crv + ".cv[*]", q=True, ws=True, t=True)
    cvs_position = [round(cv, 3) for cv in cvs_position]
    cvs_position = zip(cvs_position[::3], cvs_position[1::3], cvs_position[2::3])
    if close:
        for i in xrange(degree):
            cvs_position.append(cvs_position[i])
    # get knot
    knots = [i for i in xrange(len(cvs_position))]
    if close:
        index = -1
        for i in xrange(degree):
            index += -i
            knots.insert(0, index)
        knots = knots[:index]
    # print def
    print 'def make_curve(name=\'c_curve\'):'.format()
    print '\t""" make a curve """'
    print '\tcvPos =', cvs_position
    print '\tknot =', knots
    print '\tcurve = mc.curve(d={0}, per={1}, p=cvPos, k=knot)'.format(degree, per)
    print '\tcurve = mc.rename(curve, name)'
    print '\treturn curve'


def make_line(name='c_line'):
    """ make a line """
    cvPos = [(0.0, 0.0, 0.0), (0.0, 1.0, 0.0)]
    knot = [0, 1]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_cross(name='c_curve'):
    """ make a cross """
    cvPos = [(0.0, 1.0, 0.0), (0.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), (0.0, 0.0, -1.0)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_circle(name='c_circle'):
    """ create a circle curve """
    cvPos = [(0.784, 0.0, -0.784), (-0.0, 0.0, -1.108), (-0.784, 0.0, -0.784), (-1.108, 0.0, -0.0),
             (-0.784, -0.0, 0.784), (-0.0, -0.0, 1.108), (0.784, -0.0, 0.784), (1.108, -0.0, 0.0), (0.784, 0.0, -0.784),
             (-0.0, 0.0, -1.108), (-0.784, 0.0, -0.784)]
    knot = [-2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    curve = mc.curve(d=3, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_sphere(name='c_sphere'):
    """ make a curve """
    cvPos = [(0.0, 0.0, 1.0), (0.0, 0.259, 0.966), (0.0, 0.5, 0.866), (0.0, 0.707, 0.707), (0.0, 0.866, 0.5),
             (0.0, 0.966, 0.259), (0.0, 1.0, 0.0), (-0.0, 0.966, -0.259), (-0.0, 0.866, -0.5), (-0.0, 0.707, -0.707),
             (-0.0, 0.5, -0.866), (-0.0, 0.259, -0.966), (-0.0, 0.0, -1.0), (-0.0, -0.259, -0.966),
             (-0.0, -0.5, -0.866), (-0.0, -0.707, -0.707), (-0.0, -0.866, -0.5), (-0.0, -0.966, -0.259),
             (0.0, -1.0, 0.0), (0.0, -0.966, 0.259), (0.0, -0.866, 0.5), (0.0, -0.707, 0.707), (0.0, -0.5, 0.866),
             (0.0, -0.259, 0.966), (-0.0, -0.0, 1.0), (0.259, 0.0, 0.966), (0.5, 0.0, 0.866), (0.707, 0.0, 0.707),
             (0.866, 0.0, 0.5), (0.966, 0.0, 0.259), (1.0, 0.0, 0.0), (0.966, -0.0, -0.259), (0.866, -0.0, -0.5),
             (0.707, -0.0, -0.707), (0.5, -0.0, -0.866), (0.259, -0.0, -0.966), (-0.0, -0.0, -1.0),
             (-0.259, -0.0, -0.966), (-0.5, -0.0, -0.866), (-0.707, -0.0, -0.707), (-0.866, -0.0, -0.5),
             (-0.966, -0.0, -0.259), (-1.0, 0.0, 0.0), (-0.966, 0.259, 0.0), (-0.866, 0.5, 0.0), (-0.707, 0.707, 0.0),
             (-0.5, 0.866, 0.0), (-0.259, 0.966, 0.0), (-0.0, 1.0, 0.0), (0.259, 0.966, -0.0), (0.5, 0.866, -0.0),
             (0.707, 0.707, -0.0), (0.866, 0.5, -0.0), (0.966, 0.259, -0.0), (1.0, 0.0, -0.0), (0.966, -0.259, -0.0),
             (0.866, -0.5, -0.0), (0.707, -0.707, -0.0), (0.5, -0.866, -0.0), (0.259, -0.966, -0.0), (-0.0, -1.0, 0.0),
             (-0.259, -0.966, 0.0), (-0.5, -0.866, 0.0), (-0.707, -0.707, 0.0), (-0.866, -0.5, 0.0),
             (-0.966, -0.259, 0.0), (-1.0, 0.0, 0.0), (-0.966, -0.0, 0.259), (-0.866, -0.0, 0.5), (-0.707, -0.0, 0.707),
             (-0.5, -0.0, 0.866), (-0.259, -0.0, 0.966), (0.0, 0.0, 1.0), (0.0, 0.259, 0.966), (0.0, 0.5, 0.866)]
    knot = [-2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26,
            27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53,
            54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_square(name='c_square'):
    """ create a square curve """
    cvPos = [(1.0, 0.0, -1.0), (-1.0, 0.0, -1.0), (-1.0, 0.0, 1.0), (1.0, 0.0, 1.0), (1.0, 0.0, -1.0)]
    knot = [0, 1, 2, 3, 4]
    curve = mc.curve(d=1, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_roundedSquare(name='c_roundedSquare'):
    """ create a rounded square curve """
    cvPos = [(1.0, 0.0, -0.9), (1.0, 0.0, -0.3), (1.0, 0.0, 0.3), (1.0, 0.0, 0.9), (1.0, 0.0, 0.959), (0.959, 0.0, 1.0),
             (0.9, 0.0, 1.0), (0.3, 0.0, 1.0), (-0.3, 0.0, 1.0), (-0.9, 0.0, 1.0), (-0.959, 0.0, 1.0),
             (-1.0, 0.0, 0.959), (-1.0, 0.0, 0.9), (-1.0, 0.0, 0.3), (-1.0, 0.0, -0.3), (-1.0, 0.0, -0.9),
             (-1.0, 0.0, -0.959), (-0.959, 0.0, -1.0), (-0.9, 0.0, -1.0), (-0.3, 0.0, -1.0), (0.3, 0.0, -1.0),
             (0.9, 0.0, -1.0), (0.959, 0.0, -1.0), (1.0, 0.0, -0.959), (1.0, 0.0, -0.9), (1.0, 0.0, -0.9),
             (1.0, 0.0, -0.3), (1.0, 0.0, 0.3)]
    knot = [-2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26,
            27]
    curve = mc.curve(d=3, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_cube(name='c_cube'):
    """ make a cube curve """
    cvPos = [(-1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, -1.0), (-1.0, 1.0, -1.0), (-1.0, 1.0, 1.0),
             (-1.0, -1.0, 1.0), (-1.0, -1.0, -1.0), (1.0, -1.0, -1.0), (1.0, -1.0, 1.0), (-1.0, -1.0, 1.0),
             (1.0, -1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, -1.0), (1.0, -1.0, -1.0), (-1.0, -1.0, -1.0),
             (-1.0, 1.0, -1.0)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_singleArrow1(name='c_singleArrow1'):
    """ make a curve """
    cvPos = [(0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.3, 0.45, -0.0), (0.0, 1.0, 0.0), (-0.3, 0.45, -0.0)]
    knot = [0, 1, 2, 3, 4]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_singleArrow2(name='c_singleArrow2'):
    """ make a arrow curve """
    cvPos = [(0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.45, -0.3), (-0.0, 0.45, 0.3), (0.0, 1.0, 0.0), (-0.3, 0.45, 0.0),
             (0.3, 0.45, 0.0), (0.0, 1.0, 0.0)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_singleArrow3(name='c_singleArrow3'):
    """ make a arrow curve """
    cvPos = [(0.125, -0.0, 0.0), (0.125, 0.45, 0.0), (0.3, 0.45, 0.0), (0.0, 1.0, 0.0), (-0.3, 0.45, -0.0),
             (-0.125, 0.45, -0.0), (-0.125, 0.0, 0.0), (0.125, -0.0, 0.0)]
    knot = [-1, 0, 1, 2, 3, 4, 5, 6]
    curve = mc.curve(d=1, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_singleCurvedArrow1(name='c_curvedArrowSingle1'):
    """ make a single arrow curve with single line """
    cvPos = [(-0.875, 0.0, -0.457), (-0.833, 0.0, -0.536), (-0.728, 0.0, -0.684), (-0.518, 0.0, -0.855),
             (-0.269, 0.0, -0.962), (0.0, 0.0, -0.999), (0.269, 0.0, -0.962), (0.518, 0.0, -0.855),
             (0.728, 0.0, -0.684), (0.833, 0.0, -0.536), (0.875, 0.0, -0.457), (0.921, 0.0, -0.716),
             (0.875, 0.0, -0.457), (0.606, -0.053, -0.504)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_singleCurvedArrow2(name='c_curvedArrowSingle2'):
    """ make a single arrow curve with double line """
    cvPos = [(0.955, 0.0, -0.236), (0.921, 0.0, -0.716), (0.875, 0.0, -0.457), (0.833, 0.0, -0.536),
             (0.728, 0.0, -0.684), (0.518, 0.0, -0.855), (0.269, 0.0, -0.962), (-0.0, 0.0, -0.999),
             (-0.269, 0.0, -0.962), (-0.518, 0.0, -0.855), (-0.728, 0.0, -0.684), (-0.833, 0.0, -0.536),
             (-0.875, 0.0, -0.457), (-0.791, 0.0, -0.414), (-0.754, 0.0, -0.485), (-0.659, 0.0, -0.619),
             (-0.468, 0.0, -0.773), (-0.243, 0.0, -0.871), (-0.0, 0.0, -0.904), (0.243, 0.0, -0.871),
             (0.468, 0.0, -0.773), (0.659, 0.0, -0.619), (0.754, 0.0, -0.485), (0.791, 0.0, -0.414),
             (0.534, 0.0, -0.469), (0.955, 0.0, -0.236)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25]
    curve = mc.curve(d=1, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_doubleArrow1(name='c_doubleArrow1'):
    """ make a curve """
    cvPos = [(-0.45, 0.0, 0.3), (-1.0, 0.0, 0.0), (-0.45, 0.0, -0.3), (-1.0, 0.0, 0.0), (1.0, 0.0, 0.0),
             (0.45, 0.0, -0.3), (1.0, 0.0, 0.0), (0.45, 0.0, 0.3)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_doubleArrow2(name='c_doubleArrow2'):
    """ make a curve """
    cvPos = [(-0.45, 0.0, 0.3), (-0.45, 0.0, 0.125), (0.45, 0.0, 0.125), (0.45, 0.0, 0.3), (1.0, 0.0, 0.0),
             (0.45, 0.0, -0.3), (0.45, 0.0, -0.125), (-0.45, 0.0, -0.125), (-0.45, 0.0, -0.3), (-1.0, 0.0, 0.0),
             (-0.45, 0.0, 0.3)]
    knot = [-1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    curve = mc.curve(d=1, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_doubleCurvedArrow1(name='c_curvedArrowDouble1'):
    """ make a double arrow curve with single line """
    cvPos = [(0.606, 0.0, -0.504), (0.875, 0.0, -0.457), (0.921, 0.0, -0.716), (0.875, 0.0, -0.457),
             (0.833, 0.0, -0.536), (0.728, 0.0, -0.684), (0.518, 0.0, -0.855), (0.269, 0.0, -0.962), (0.0, 0.0, -0.999),
             (-0.269, 0.0, -0.962), (-0.518, 0.0, -0.855), (-0.728, 0.0, -0.684), (-0.833, 0.0, -0.536),
             (-0.875, 0.0, -0.457), (-0.921, 0.0, -0.716), (-0.875, 0.0, -0.457), (-0.606, 0.0, -0.504)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_doubleCurvedArrow2(name='c_curvedArrowDouble2'):
    """ make a double arrow curve with double line """
    cvPos = [(0.955, 0.0, -0.236), (0.921, 0.0, -0.716), (0.875, 0.0, -0.457), (0.833, 0.0, -0.536),
             (0.728, 0.0, -0.684), (0.518, 0.0, -0.855), (0.269, 0.0, -0.962), (-0.0, 0.0, -0.999),
             (-0.269, 0.0, -0.962), (-0.518, 0.0, -0.855), (-0.728, 0.0, -0.684), (-0.833, 0.0, -0.536),
             (-0.875, 0.0, -0.457), (-0.921, 0.0, -0.716), (-0.955, 0.0, -0.236), (-0.534, 0.0, -0.469),
             (-0.791, 0.0, -0.414), (-0.754, 0.0, -0.485), (-0.659, 0.0, -0.619), (-0.468, 0.0, -0.773),
             (-0.243, 0.0, -0.871), (-0.0, 0.0, -0.904), (0.243, 0.0, -0.871), (0.468, 0.0, -0.773),
             (0.659, 0.0, -0.619), (0.754, 0.0, -0.485), (0.791, 0.0, -0.414), (0.534, 0.0, -0.469),
             (0.955, 0.0, -0.236)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28]
    curve = mc.curve(d=1, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_quadrupleArrow1(name='c_quadrupleArrow1'):
    """ make a quadruple arrow curve with single line """
    cvPos = [(0.3, 0.0, 0.45), (0.0, 0.0, 1.0), (-0.3, 0.0, 0.45), (0.0, 0.0, 1.0), (-0.0, 0.0, -1.0),
             (0.3, 0.0, -0.45), (-0.0, 0.0, -1.0), (-0.3, 0.0, -0.45), (-0.0, 0.0, -1.0), (0.0, 0.0, 0.0),
             (-1.0, 0.0, 0.0), (-0.45, 0.0, -0.3), (-1.0, 0.0, 0.0), (-0.45, 0.0, 0.3), (-1.0, 0.0, 0.0),
             (1.0, 0.0, -0.0), (0.45, 0.0, 0.3), (1.0, 0.0, -0.0), (0.45, 0.0, -0.3), (1.0, 0.0, -0.0)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_quadrupleArrow2(name='c_quadrupleArrow2'):
    """ make a quadruple arrow curve with double line """
    cvPos = [(-0.45, 0.0, 0.3), (-0.45, 0.0, 0.125), (-0.125, 0.0, 0.125), (-0.125, 0.0, 0.45), (-0.3, 0.0, 0.45),
             (0.0, 0.0, 1.0), (0.3, 0.0, 0.45), (0.125, 0.0, 0.45), (0.125, 0.0, 0.125), (0.45, 0.0, 0.125),
             (0.45, 0.0, 0.3), (1.0, 0.0, 0.0), (0.45, 0.0, -0.3), (0.45, 0.0, -0.125), (0.125, 0.0, -0.125),
             (0.125, 0.0, -0.45), (0.3, 0.0, -0.45), (0.0, 0.0, -1.0), (-0.3, 0.0, -0.45), (-0.125, 0.0, -0.45),
             (-0.125, 0.0, -0.125), (-0.45, 0.0, -0.125), (-0.45, 0.0, -0.3), (-1.0, 0.0, 0.0), (-0.45, 0.0, 0.3)]
    knot = [-1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]
    curve = mc.curve(d=1, per=True, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_singleHandle(name='c_singleHandle'):
    """ make a single handle """
    cvPos = [(0.0, 0.672, 0.0), (0.238, 0.771, 0.0), (0.336, 1.008, 0.0), (0.238, 1.246, 0.0), (0.0, 1.345, 0.0),
             (-0.238, 1.246, 0.0), (-0.336, 1.008, 0.0), (-0.238, 0.771, 0.0), (0.0, 1.008, 0.0), (0.238, 1.246, 0.0),
             (0.336, 1.008, 0.0), (0.238, 0.771, 0.0), (0.0, 1.008, 0.0), (-0.238, 1.246, 0.0), (-0.336, 1.008, 0.0),
             (-0.238, 0.771, 0.0), (0.0, 0.672, 0.0), (0.0, 0.0, 0.0)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_doubleHandle(name='c_doubleHandle'):
    """ make a double handle """
    cvPos = [(0.672, 0.0, 0.0), (0.771, 0.0, 0.238), (1.008, 0.0, 0.336), (1.246, 0.0, 0.238), (1.345, 0.0, 0.0),
             (1.246, 0.0, -0.238), (1.008, 0.0, -0.336), (0.771, 0.0, -0.238), (1.008, 0.0, 0.0), (1.246, 0.0, 0.238),
             (1.008, 0.0, 0.336), (0.771, 0.0, 0.238), (1.008, 0.0, 0.0), (1.246, 0.0, -0.238), (1.008, 0.0, -0.336),
             (0.771, 0.0, -0.238), (0.672, 0.0, 0.0), (-0.672, 0.0, -0.0), (-0.771, 0.0, 0.238), (-1.008, 0.0, 0.336),
             (-1.246, 0.0, 0.238), (-1.008, 0.0, -0.0), (-0.771, 0.0, -0.238), (-1.008, 0.0, -0.336),
             (-1.246, 0.0, -0.238), (-1.008, 0.0, -0.0), (-0.771, 0.0, 0.238), (-1.008, 0.0, 0.336),
             (-1.246, 0.0, 0.238), (-1.345, 0.0, -0.0), (-1.246, 0.0, -0.238), (-1.008, 0.0, -0.336),
             (-0.771, 0.0, -0.238), (-0.672, 0.0, -0.0)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28,
            29, 30, 31, 32, 33]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_quadrupleHandle(name='c_curve'):
    """ make a quadruple handle """
    cvPos = [(0.672, 0.0, -0.0), (0.771, 0.0, 0.238), (1.008, 0.0, 0.336), (1.246, 0.0, 0.238), (1.345, 0.0, -0.0),
             (1.246, 0.0, -0.238), (1.008, 0.0, -0.336), (0.771, 0.0, -0.238), (1.008, 0.0, -0.0), (1.246, 0.0, 0.238),
             (1.008, 0.0, 0.336), (0.771, 0.0, 0.238), (1.008, 0.0, -0.0), (1.246, 0.0, -0.238), (1.008, 0.0, -0.336),
             (0.771, 0.0, -0.238), (0.672, 0.0, -0.0), (0.0, 0.0, 0.0), (0.0, 0.0, -0.672), (-0.238, 0.0, -0.771),
             (-0.336, 0.0, -1.008), (-0.238, 0.0, -1.246), (0.0, 0.0, -1.008), (0.238, 0.0, -0.771),
             (0.336, 0.0, -1.008), (0.238, 0.0, -1.246), (0.0, 0.0, -1.008), (-0.238, 0.0, -0.771),
             (-0.336, 0.0, -1.008), (-0.238, 0.0, -1.246), (0.0, 0.0, -1.345), (0.238, 0.0, -1.246),
             (0.336, 0.0, -1.008), (0.238, 0.0, -0.771), (0.0, 0.0, -0.672), (-0.0, 0.0, 0.672), (-0.238, 0.0, 0.771),
             (-0.336, 0.0, 1.008), (-0.238, 0.0, 1.246), (-0.0, 0.0, 1.345), (0.238, 0.0, 1.246), (0.336, 0.0, 1.008),
             (0.238, 0.0, 0.771), (-0.0, 0.0, 1.008), (-0.238, 0.0, 1.246), (-0.336, 0.0, 1.008), (-0.238, 0.0, 0.771),
             (-0.0, 0.0, 1.008), (0.238, 0.0, 1.246), (0.336, 0.0, 1.008), (0.238, 0.0, 0.771), (-0.0, 0.0, 0.672),
             (0.0, 0.0, 0.0), (-0.672, 0.0, 0.0), (-0.771, 0.0, 0.238), (-1.008, 0.0, 0.336), (-1.246, 0.0, 0.238),
             (-1.008, 0.0, 0.0), (-0.771, 0.0, -0.238), (-1.008, 0.0, -0.336), (-1.246, 0.0, -0.238),
             (-1.008, 0.0, 0.0), (-0.771, 0.0, 0.238), (-1.008, 0.0, 0.336), (-1.246, 0.0, 0.238), (-1.345, 0.0, 0.0),
             (-1.246, 0.0, -0.238), (-1.008, 0.0, -0.336), (-0.771, 0.0, -0.238), (-0.672, 0.0, 0.0)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28,
            29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55,
            56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_rigAdd(name='c_rigAdd'):
    """ make a rigAdd curve """
    cvPos = [(0.0, 0.0, 0.0), (0.6, 0.0, 0.0), (0.8, 0.2, 0.0), (1.0, 0.0, 0.0), (0.8, -0.2, 0.0), (0.6, 0.0, 0.0),
             (0.8, 0.0, 0.2), (1.0, 0.0, 0.0), (0.8, 0.0, -0.2), (0.8, 0.2, 0.0), (0.8, 0.0, 0.2), (0.8, -0.2, 0.0),
             (0.8, 0.0, -0.2), (0.6, 0.0, 0.0), (0.0, 0.0, 0.0), (-0.6, 0.0, 0.0), (-0.8, 0.2, 0.0), (-1.0, 0.0, 0.0),
             (-0.8, -0.2, 0.0), (-0.6, 0.0, 0.0), (-0.8, 0.0, 0.2), (-1.0, 0.0, 0.0), (-0.8, 0.0, -0.2),
             (-0.8, 0.2, 0.0), (-0.8, 0.0, 0.2), (-0.8, -0.2, 0.0), (-0.8, 0.0, -0.2), (-0.6, 0.0, 0.0),
             (0.0, 0.0, 0.0), (0.0, 0.6, 0.0), (0.0, 0.8, -0.2), (0.0, 1.0, 0.0), (0.0, 0.8, 0.2), (0.0, 0.6, 0.0),
             (-0.2, 0.8, 0.0), (0.0, 1.0, 0.0), (0.2, 0.8, 0.0), (0.0, 0.8, 0.2), (-0.2, 0.8, 0.0), (0.0, 0.8, -0.2),
             (0.2, 0.8, 0.0), (0.0, 0.6, 0.0), (0.0, 0.0, 0.0), (0.0, -0.6, 0.0), (0.0, -0.8, -0.2), (0.0, -1.0, 0.0),
             (0.0, -0.8, 0.2), (0.0, -0.6, 0.0), (-0.2, -0.8, 0.0), (0.0, -1.0, 0.0), (0.2, -0.8, 0.0),
             (0.0, -0.8, -0.2), (-0.2, -0.8, 0.0), (0.0, -0.8, 0.2), (0.2, -0.8, 0.0), (0.0, -0.6, 0.0),
             (0.0, 0.0, 0.0), (0.0, 0.0, -0.6), (0.0, 0.2, -0.8), (0.0, 0.0, -1.0), (0.0, -0.2, -0.8), (0.0, 0.0, -0.6),
             (-0.2, 0.0, -0.8), (0.0, 0.0, -1.0), (0.2, 0.0, -0.8), (0.0, 0.2, -0.8), (-0.2, 0.0, -0.8),
             (0.0, -0.2, -0.8), (0.2, 0.0, -0.8), (0.0, 0.0, -0.6), (0.0, 0.0, 0.0), (0.0, 0.0, 0.6), (0.0, 0.2, 0.8),
             (0.0, 0.0, 1.0), (0.0, -0.2, 0.8), (0.0, 0.0, 0.6), (-0.2, 0.0, 0.8), (0.0, 0.0, 1.0), (0.2, 0.0, 0.8),
             (0.0, 0.2, 0.8), (-0.2, 0.0, 0.8), (0.0, -0.2, 0.8), (0.2, 0.0, 0.8), (0.0, 0.0, 0.6)]
    knot = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28,
            29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55,
            56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82,
            83]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    return curve


def make_empty(name='c_empty'):
    """ create an empty curve """
    cvPos = [(0, 0, 0)]
    knot = [0]
    curve = mc.curve(d=1, per=False, p=cvPos, k=knot)
    curve = mc.rename(curve, name)
    mc.delete('c_empty.cv[0]')
    return curve
