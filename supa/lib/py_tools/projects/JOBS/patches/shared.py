import traceback

from maya import cmds
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER, get_
from smks_core.maya.nodes.attributes.set.pymel import set_default_value
from smks_core.maya.decorators import undoable
from smks_core.maya.nodes.xforms.pymel import (get_world_matrix,
                                               set_world_matrix)
from smks_core.maya.rigging.blendshape_tools import add_input_blendshape
from smks_core.python.lists import plural

from supa.lib.py_tools.projects.JOBS.patches.config import (LINEUP_SIZE_ATTR,
                                                            WIRE_NAME)
from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog


def unlock_lineup_size():
    LOGGER.info('Unlocking lineup size...')
    pm.setAttr(f'{LINEUP_SIZE_ATTR}', lock=False)


def connect_blendshapes():
    """
    Connect blendshapes with a bs_geo suffix into their corresponding _msh
    suffix geometries.
    :return:
    """
    try:
        bs_geos = pm.ls(sl=True)
        if not bs_geos:
            bs_geos = pm.ls('*_bs_geo')
        for bs_geo in bs_geos:
            msh_name = bs_geo.nodeName().replace('_bs_geo', '_msh')
            meshes = pm.ls(msh_name, r=True)
            assert len(meshes) == 1, f'Expected only one msh, found: {meshes}'
            msh = meshes[0]
            print(f'{bs_geo} -> {msh}')
            add_input_blendshape(bs_geo, msh, front_of_chain=True,
                                 prefix='', topology_check=True,
                                 naming_convention=None,
                                 blendshape_weight=1)
    except Exception:
        traceback.print_exc()


def add_geometries_to_wire(geometries, wire=WIRE_NAME):
    plr = plural(geometries, plural_suffix='ies',
                             singular_suffix='y')
    label = f'geometr{plr}'
    dialog = ConfirmDialog(f'Do you want to add {len(geometries)} {label} to '
                           f'the {wire} deformer?')
    if dialog.exec_():
        for geometry in geometries:
            LOGGER.info(f'Adding geometry: {geometry} to wire: {wire}')
            if not isinstance(geometry, Transform):
                raise TypeError(f'Expected Transform, got: {geometry}')
            cmds.deformer(wire, edit=True, frontOfChain=True,
                          g=geometry.name())


def set_enum_dv(full_attr: str, search: str):
    """
    Look for search in given enum values and set it as the default value.
    Args:
        full_attr:
        search:

    Returns:
        Newly set default value.

    Raises:
        AssertionError: if the search str can be found in more than one
        of the enum values.

    """
    attr = pm.PyNode(full_attr)
    LOGGER.info(f'attr: {attr}')
    LOGGER.info(f'search: {search}')

    enum = pm.getEnums(attr)
    LOGGER.info(f'enum: {enum}')
    valid_keys = [key for key in enum.keys() if search in key.lower()]
    assert len(valid_keys) == 1, (f'Expected exactly one valid key, got: '
                                  f'{valid_keys}')
    valid_key = valid_keys[0]
    LOGGER.info(f'{get_(1)}valid_key: {valid_key}')
    attr.set(valid_key)
    dv = enum.get(valid_key)
    LOGGER.info(f'{get_(1)}dv: {dv}')
    set_default_value(attr, dv)
    LOGGER.info('')
    return dv


@undoable
def patch_dog_controllers():

    shape_offsets = [('l_ear_chain_anim_?Shape.cv[*]', (0, 8.070506, 0)),
                     ('r_ear_chain_anim_?Shape.cv[*]', (0, -8.070506, 0)),
                     ('tail_chain_anim_?Shape.cv[*]', (0, 10.097053, 0))]
    for shape_cvs, offset in shape_offsets:
        cmds.select(shape_cvs, r=True)
        cmds.move(*offset, r=True, os=True, wd=True)
        cmds.select(cl=True)

def postit_visibility():
    """
    from supa.lib.py_tools.projects.JOBS.patches.shared import postit_visibility
    postit_visibility()
    Returns:

    """
    for shape in pm.ls('pr_postIt004_postIt*_mshShapeDeformed'):
        pm.select(f'{shape}.e[0]', f'{shape}.e[3:5]', f'{shape}.e[7:8]',
                  f'{shape}.e[10:11]', r=True)
        shape_xform = shape.getParent()
        crv_xform_name, node = pm.polyToCurve(form=2, degree=1,
                                              conformToSmoothMeshPreview=1,
                                              n=f'{shape_xform}_anim')
        crv_xform = pm.PyNode(crv_xform_name)
        crv_xform.getShape().lineWidth.set(2.5)
        print(crv_xform)
        pm.xform(cpc=True)
        pm.addAttr(crv_xform, at='bool', ln='geometry_visibility',
                   k=True, dv=True)

        print(shape_xform)
        pm.connectAttr(f'{crv_xform}.geometry_visibility', shape_xform.v)


def get_incomming_constraints(node):
    return list(set(pm.listConnections(node, type='constraint', s=True,
                                       d=False)))


def create_null_parent(node: PyNode, matrix_ref: PyNode=None,
                       extra_part=None):
    if extra_part is None:
        extra_part = ''

    if matrix_ref is None:
        matrix = get_world_matrix(node)
    else:
        matrix = get_world_matrix(matrix_ref)
    orig_null = pm.createNode('transform', n=f'{node}{extra_part}_null',
                                   parent=node.getParent())
    set_world_matrix(orig_null, matrix)
    pm.parent(node, orig_null)
    return orig_null


def  patch_serviette_serveur001():
    serviette_anim_null = pm.PyNode('servietteserveur001_main_1_null')
    serviette_skin_null = pm.PyNode('servietteserveur001_main_0_fk_fk_chain_connected_null')
    l_bend_skin = pm.PyNode('l_arm_bend2_follower_1_skin')
    r_bend_skin = pm.PyNode('r_arm_bend2_follower_1_skin')

    orig_null = create_null_parent(serviette_anim_null, extra_part='_orig')
    constraint_null = create_null_parent(orig_null, matrix_ref=l_bend_skin)

    serviette_anim_null.t.connect(serviette_skin_null.t)
    serviette_anim_null.r.connect(serviette_skin_null.r)
    serviette_anim_null.s.connect(serviette_skin_null.s)

    constraints = get_incomming_constraints(serviette_anim_null)
    pm.delete(constraints)
