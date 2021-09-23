# import sys
import logging
import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.python import math_tools
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
# from smks_core.utils.maya import display
from smks_core.utils.maya import exceptions as maya_err
from smks_core.utils.maya import hierarchy
from smks_core.utils.maya import joints
from smks_core.utils.maya import skinning as maya_skin
from smks_core.rigging import connections
from smks_core.rigging import exceptions as rig_err
from smks_core.rigging import naming
from smks_core.rigging import safe_duplicate
from smks_core.rigging import skinning as rig_skin
from smks_core.pipe import lib
from smks_core.pipe import attributes as pipe_attributes
from smks_core.pipe import kabaret_tools as kbt
# from smks_core.pipe import tools as pipe_tools

GLM_SUFFIX = str(lib.GLM_SUFFIX)
GRP_SUFFIX = 'grp'
COLOR_ATTR_NAME = 'color'
ENUM_LIST = 'blue:red'
SWITCH_ATTR = 'switchcolor.inputs[0].alpha'
CONTROLLERS = ('placer_Ctrl', 'superROOT', 'c_position_anim')
SPACE = ' ' * 4


class GmlGeoError(Exception):
    def __init__(self, message):
        super(GmlGeoError, self).__init__(message)


def add_color_attr(controller):
    alpha_switch_attr = pm.Attribute(SWITCH_ATTR)
    color_attr = attributes.add_attr(
        controller, 'enum', ln=COLOR_ATTR_NAME, en=ENUM_LIST)
    pm.connectAttr(color_attr, alpha_switch_attr)
    return color_attr

# from functools import partial
# import maya.cmds as cmds


# def delete_cube(cube):
#     if cmds.objExists(cube):
#         cmds.delete(cube)


# cube = "pCube1"
# cid = cmds.scriptJob(ac=["pCube2.translateY", partial(delete_cube, cube)])

def set_script_job(attr_name, item):
    """Create a new script job to watch over team color attribute changes"""
    from functools import partial
    from maya import cmds

    def update_vray_attr_sub_value(item, searched_key, new_sub_value):
        vray_user_attr = '{}.vrayUserAttributes'.format(item)
        previous_value = cmds.getAttr(vray_user_attr)
        print('previous_value: {}'.format(previous_value))

        value_dict = {}
        for sub_value in previous_value.split(';'):
            split_parts = sub_value.split('=')
            print('{}split_parts: {}'.format(SPACE * 2, split_parts))
            key, value = split_parts
            if key == searched_key:
                value_dict[key] = new_sub_value
            else:
                value_dict[key] = value
        if searched_key not in value_dict.keys():
            value_dict[searched_key] = new_sub_value

        new_parts = []
        for key, value in value_dict.iteritems():
            new_parts.append('{}={}'.format(key, value))
        print('new_parts: {}'.format(new_parts))

        new_value = ';'.join(new_parts)
        print('new_value: {}'.format(new_value))
        if previous_value == new_value:
            print('previous and new values are identical!')

        print('Updating vray_user_attr \'{}\' with new_value: {}'.format(
            vray_user_attr, new_value))
        cmds.setAttr(vray_user_attr, new_value, type="string")

    def detect_color_change(attr_name, item, searched_key='color'):
        """Function to be run when team color attribute changes"""
        color = cmds.getAttr(attr_name, asString=True)
        pipe_attributes.update_vray_attr_sub_value(
            item, searched_key=searched_key, new_sub_value=color)

    script_job = cmds.scriptJob(
        attributeChange=[attr_name, partial(
            detect_color_change, attr_name=attr_name, item=item)])
    logging.info('{}script_job: {}'.format(SPACE, script_job))

    if script_job is None:
        raise RuntimeError('Unable to set scriptJob')


# def set_script_node(attr_name):
#     """
#     :param command: Maya python command (string)
#     :return: None
#     :rtype: NoneType
#     """
#     # script_node = mc.scriptNode(
#     #     st=2, bs=command, n='script', stp='python')
#     # logging.info('script_node: {}'.format(script_node))

#     # mel_command = ("""
#     #     global string $attr_name;
#     #     $attr_name = "superROOT.color";
#     #     global proc update_color(){
#     #         global string $attr_name;
#     #         string $value = `getAttr msh_grp.vrayUserAttributes`;
#     #         print($value + "\\n");
#     #         if(`getAttr $attr_name`){
#     #             print("red\\n");
#     #             setAttr -type "string" msh_grp.vrayUserAttributes
#     #                 "ASSETNAME=Giant;TYPENAME=CHARS;CHARS=sel;color=red";
#     #         }
#     #         else{
#     #             print("blue\\n");
#     #             setAttr -type "string" msh_grp.vrayUserAttributes
#     #                 "ASSETNAME=Giant;TYPENAME=CHARS;CHARS=sel;color=blue";
#     #         }

#     #     }
#     #     scriptJob -attributeChange $attr_name update_color;
#     # """)

#     python_cmd = """
#         def set_script_job(attr_name, item):
#             logging.info('Setting script job...')

#             callbacks = {
#                 'placer_Ctrl.color': detect_placer_Ctrl_color,
#                 'superROOT.color': detect_superROOT_color,
#                 'c_position_anim.color': detect_c_position_anim_color,
#             }
#             # attr_name = mc.ls(callbacks.keys())[0]
#             logging.info('attr_name: {}'.format(attr_name))

#             callback = callbacks.get(attr_name)
#             logging.info('callback: {}'.format(callback))

#             script_job_cmd = (
#                 'cmds.scriptJob(attributeChange=[{}, {}])'.format(attr_name, callback))
#             logging.info('script_job_cmd:')
#             print script_job_cmd

#             script_job = mc.scriptJob(
#                 attributeChange=[attr_name, callback])
#             logging.info('{}script_job: {}'.format(SPACE, script_job))

#             if script_job is None:
#                 raise RuntimeError('Unable to set scriptJob')
#     """
#     mc.scriptNode(st=1, bs=python_cmd, n='color_switch', stp='python')


def set_script_node_example():
    from functools import partial
    import maya.cmds as cmds

    def delete_cube(cube):
        if cmds.objExists(cube):
            cmds.delete(cube)

    cube = "pCube1"
    script_job_id = mc.scriptJob(
        st=1, n='color_switch', stp='python',
        attributeChange=["pCube2.translateY", partial(delete_cube, cube)])
    logging.info('Created new scriptJob (id): {}'.format(script_job_id))


def set_script_node():
    # from functools import partial
    import maya.cmds as cmds

    cmds.scriptJob(killAll=True)
    # royale_tools.set_script_job('superROOT.color', item='msh_grp')

    set_script_job_cmd = """
global string $item;
global string $attr_name;
global string $current_color;
global int $color_switch_script_job;

string $items[] = `ls -type \"transform\" \"msh_grp\" \"DEFORM\"`;
string $controllers[] = `ls -type \"transform\" \"superROOT\" \"placer_Ctrl\" \"c_position_anim\"`;
$item = $items[0];
$attr_name = ($controllers[0] + \".color\");

global proc update_vray_attr_sub_value(){
    global string $item;
    global string $current_color;

    string $searched_key = \"color\";
    global string $current_color;
    string $vray_user_attr = $item + \".vrayUserAttributes\";
    string $previous_value = `getAttr $vray_user_attr`;
    print(\"$previous_value: \" + $previous_value + \"\\n\");

    string $value_array[] = stringToStringArray($previous_value, \";\");
    int $found_key = 0;
    for($i=0; $i<`size $value_array`; $i++){
        string $sub_value = $value_array[$i];
        print(\"$sub_value: \" + $sub_value + \"\\n\");
        string $split_parts[] = stringToStringArray($sub_value, \"=\");
        if($split_parts[0] == $searched_key){
            $value_array[$i] = ($split_parts[0] + \"=\" + $current_color);
            $found_key = 1;
        }
    }

    // get new value
    string $new_value = $new_value = stringArrayToString($value_array, \";\");
    if($found_key == 0){
        $new_value += ($searched_key + \"=\" + $current_color);
    }
    print(\"$new_value: \" + $new_value + \"\\n\");
    if($previous_value == $new_value){
        print(\"previous and new values are identical!\\n\");
    }
    else{
        print(\"Updating vray_user_attr '\" + $vray_user_attr + \"' with new_value: \" + $new_value + \"...\\n\");
        setAttr $vray_user_attr -type \"string\" $new_value;
        print(\"vray_user_attr value is now: '\" + `getAttr $vray_user_attr` + \"\\n\");
    }
}

global proc detect_color_change(){
    global string $item;
    global string $attr_name;
    global string $current_color;
    $current_color = `getAttr -asString $attr_name`;
    update_vray_attr_sub_value();
}

$color_switch_script_job = `scriptJob -attributeChange $attr_name detect_color_change`;

print(\"$color_switch_script_job: \" + $color_switch_script_job);

"""

    script_node_id = mc.scriptNode(
        scriptType=1, beforeScript=set_script_job_cmd, n='color_switch')
    logging.info('Created new scriptNode (id): {}'.format(script_node_id))


def rig_color_switch():
    controller = mc.ls(CONTROLLERS, type='transform')[0]
    # Add Color Switch
    logging.info(
        '{}Adding color_switch to controller \'{}\'...'.format(
            SPACE, controller))
    color_attribute = '{}.color'.format(controller)
    exists = mc.objExists(color_attribute)
    logging.info('{}Checking if color_attribute \'{}\' exists...{}'.format(
        SPACE, color_attribute, exists))
    if not exists:
        logging.warning('{}color_attribute \'{}\' does not exist.'.format(
            SPACE * 2, color_attribute))
        logging.info('{}Adding color_attribute...'.format(SPACE * 3))
        color_attribute = str(add_color_attr(controller))
    else:
        logging.info('Skipping attribute creation.')
    logging.info('{}color_attribute: \'{}\''.format(
        SPACE * 4, color_attribute))
    if not mc.objExists('switchcolor'):
        raise RuntimeError('Asset has no \'switchcolor\' node.')

    # color_attribute = str(add_color_attr(controller))

    # Update VrayUserAttribute
    asset = kbt.get_asset()
    item = mc.ls('msh_grp', 'DEFORM', type='transform')[0]
    kbt.update_vray_attr(item, asset)

    # Set Script Job
    set_script_job(color_attribute, item)


def parent_cape_offsets(side='l'):
    l_items = pm.ls('{}_cape*skin'.format(side))
    c_items = pm.ls('c_cape*skin')
    for l_item, c_item in zip(l_items, c_items):
        pm.parent(l_item, c_item)


def get_item_type(item):
    transform_type = item.type()
    shape_type = item.getShape().type() if item.getShape() else None

    if shape_type is None:
        return transform_type
    else:
        if transform_type == 'joint' and shape_type == 'nurbsCurve':
            return 'joint_controller'
        elif transform_type == 'transform' and shape_type == 'nurbsCurve':
            return 'controller'
        else:
            return shape_type


def get_single_identical_value_from_list(input_list, tolerance=0.0):
    logging.debug('getting single identical value from list...')

    logging.debug('{}input_list:'.format(SPACE))
    for item in input_list:
        logging.debug('{}- {}'.format(SPACE * 2, item))

    logging.debug('{}tolerance: {}'.format(SPACE, tolerance))

    work_list = []
    if tolerance:
        for i, item in enumerate(input_list):
            if i:
                if math_tools.is_close(input_list[i - 1], input_list[i]):
                    continue
            work_list.append(item)
    else:
        work_list = list(input_list)

    reduced_list = list(set(work_list))
    if len(work_list) > 1:
        logging.warning(
            'more than one identical_value has been found in input list')
        return reduced_list
    elif len(reduced_list) == 1:
        return reduced_list[0]


def get_global_scale(items, tolerance=0.001):
    global_scales = []
    logging.info('Getting global_scale from {} items...'.format(len(items)))
    for item in items:
        logging.debug('{}- {}'.format(SPACE, item))
        scale = pm.xform(item, q=True, ws=True, s=True)
        logging.debug('{}- {} (scale: {})'.format(SPACE, item, scale))
        global_scales.append(
            get_single_identical_value_from_list(scale, tolerance=tolerance))

    logging.debug('global_scales: {}'.format(global_scales))
    global_scale = get_single_identical_value_from_list(
        global_scales, tolerance=tolerance)
    logging.debug('global_scale: {}'.format(global_scale))
    if isinstance(global_scale, list) and len(global_scale) > 1:
        raise rig_err.GlobalScaleError(
            'More than one global scale has been found')
    else:
        logging.info('{}global_scale: {}'.format(SPACE, global_scale))
        return global_scale


def set_global_scale(skin_grp, global_scale):
    logging.info('Setting global_scale to skin_grp \'{}\'...'.format(skin_grp))
    for value in pm.xform(skin_grp, q=True, ws=True, s=True):
        if not math_tools.is_close(value, global_scale):
            pm.xform(skin_grp, ws=True, s=(global_scale,) * 3)


def get_best_parent(item, reference_list, indentation=0):
    """
    :return: item's first maya relative that appears in reference_list
    :rtype: pm.nt.Transform
    """
    logging.info('{}Looking for item {}\'s relatives...'.format(
        SPACE * (1 + indentation), item))
    # relatives = pm.listRelatives(item, allParents=True)
    all_parents = hierarchy.get_all_parents(item)

    logging.debug('reference_list:')
    for ref_item in reference_list:
        logging.debug('{}- {} ({})'.format(
            SPACE * (1 + indentation), ref_item, get_item_type(ref_item)))

    logging.info('all_parents: ')
    for degree, relative in enumerate(all_parents):
        logging.info('{}- [{}] {} ({})'.format(
            SPACE * (2 + indentation), degree, relative,
            get_item_type(relative)))
        if relative.name() == item.name():
            logging.info(
                '{}relative {} is the same as item {} and will be ignored'
                .format(SPACE * (3 + indentation), relative, item))
        else:
            if relative in reference_list:
                logging.info(
                    '{}relative {} is the closest relative ({}) to item {}'
                    .format(SPACE * (3 + indentation), relative, degree, item))
                return relative

    logging.info('{}No relative appear in the reference_list'.format(
        SPACE * (1 + indentation)))
    return None


def smart_parent(glm_influences, all_influences):
    """
    parent each glm_influence to its best glm parent
    """
    parented_influences = []
    for influence in all_influences:
        logging.debug('{}- {}'.format(SPACE, influence))

        best_parent = get_best_parent(influence, all_influences)
        logging.debug('{}best_parent: {}'.format(SPACE * 2, best_parent))

        if best_parent is not None:
            glm_influence = glm_influences.get(influence)
            logging.debug('{}glm_influence: {}'.format(
                SPACE * 2, glm_influence))
            glm_parent = glm_influences.get(best_parent)
            logging.debug('{}glm_parent: {}'.format(SPACE * 2, glm_parent))
            if glm_parent is None:
                raise RuntimeError(
                    'best_parent {} does not seem to have a corresponding '
                    'glm_parent')
            pm.parent(glm_influence, glm_parent)
            parented_influences.append(glm_influence)

    logging.info(
        '{}/{} influence joints are parented to another influence joint.'
        .format(len(parented_influences), len(all_influences)))

    return parented_influences


def get_all_influences(skinned_geometry, remove_unused=True):
    """
    :return: joints that influence given geometries
    :rtype: list
    """
    logging.info('Getting influences from {}...'.format(skinned_geometry))
    all_influences = []
    # Get shapes
    # shapes = skin.get_shapes(geo)
    if maya_skin.get_skin_cluster(skinned_geometry):
        maya_skin.remove_unused_influences(skinned_geometry)
        all_influences = maya_skin.get_skin_influences(skinned_geometry)
    else:
        raise maya_err.NoSkinClusterError(
            'Given geometry \'{}\' has no skin cluster. Ignoring it.'
            .format(skinned_geometry))
    logging.info('{}Found {} influences on geometry {}'.format(
        SPACE, len(all_influences), skinned_geometry))
    return all_influences


def create_glm_influences(all_influences):
    """
    duplicate influences to create glm_influences
    :return: list of duplicate skin influences (joints)
    :rtype: list
    """
    logging.info('Creating glm_influences from {} influences...'.format(
        len(all_influences)))
    glm_influences = {}
    for influence in all_influences:
        glm_influence_name = '{}_{}'.format(influence, GLM_SUFFIX)
        if not pm.objExists(glm_influence_name):
            glm_influence = pm.duplicate(
                influence, po=True, n=glm_influence_name)[0]
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append('{}.{}{}'.format(
                        glm_influence, channel, axis))
            attributes.lock_attributes(
                attrs, lock=False, keyable=True, channelBox=True)
            attributes.lock_attributes(
                [glm_influence.radius], lock=False, keyable=False,
                channelBox=True)
        else:
            glm_influence = pm.PyNode(glm_influence_name)
        joints.set_draw_style([glm_influence], 0)
        glm_influences[influence] = glm_influence

    logging.info('Sucessfully created {} glm_influences'.format(
        len(glm_influences)))
    return glm_influences


def get_glm_geometry(geometry, use_out_msh=True):
    """
    :return: clean duplicate of given geometry with no ghost shape
    :rtype: pm.nt.Transform
    """
    if use_out_msh:
        logging.info('Getting glm_geometry from out_msh...')
        out_msh = connections.get_out_msh(geometry)
        logging.info('{}out_msh: {}'.format(SPACE, out_msh))
        if out_msh is None:
            raise GmlGeoError('out_msh is None!')
        elif not connections.is_mesh(out_msh):
            raise GmlGeoError('out_msh is not a mesh!')
        return safe_duplicate.safe_duplicate(out_msh, suffix=GLM_SUFFIX)
    else:
        logging.info('Getting glm_geometry from \'{}\'...'.format(
            geometry))
        return safe_duplicate.safe_duplicate(
            geometry, suffix=GLM_SUFFIX, disable_deformers=False)


def create_constraints(glm_influences):
    logging.info('Creating_constraints...')
    for src, dest in glm_influences.iteritems():
        pm.parentConstraint(src, dest)
        pm.scaleConstraint(src, dest)


def create_grp(name, parent=None):
    logging.info('Creating a group named \'{}\''.format(name))
    group_name = '{}_{}'.format(name, GRP_SUFFIX)
    logging.debug('{}Looking for a group already named {}...'.format(
        SPACE, group_name))
    logging.debug('{}'.format(SPACE * 2, pm.objExists(group_name)))
    if not pm.objExists(group_name):
        logging.info('{}Creating group \'{}\'...'.format(
            SPACE * 3, group_name))
        return pm.createNode('transform', p=parent, n=group_name)
    else:
        logging.info('{}Group {} already exists.'.format(
            SPACE * 3, group_name))
        return pm.PyNode(group_name)


@decorators.undoable
def reparent(joints=[]):
    if not joints:
        joints = pm.ls('*_glm', type='joint')
    logging.info('Reparenting {} joints...'.format(len(joints)))
    for jnt in joints:
        logging.info('{}- {}'.format(SPACE, jnt))
        name = jnt.shortName()

        parent_name = naming.get_parent_name_from_digits(name)
        if parent_name:
            logging.debug('{}looking for parent named {}...'.format(
                SPACE * 2, parent_name))
            parents = pm.ls(parent_name, type='joint')
            logging.debug('{}parents: \'{}\''.format(SPACE * 2, parents))
            if not parents:
                logging.debug(
                    'No existing parent could be found from digits for \'{}\''
                    .format(jnt))
            if len(parents) > 1:
                raise IndexError(
                    'More than one parent has been found for jnt \'{}\''
                    .format(jnt))
            if parents:
                logging.debug('{}Parenting \'{}\' to \'{}\'...'.format(
                    SPACE * 2, jnt, parents[0]))
                pm.parent(jnt, parents[0])


@decorators.undoable
def create_golaem_rig(skinned_geometries, use_out_msh=True, suffix=GLM_SUFFIX):
    """
    Create a new version of the given skinned geometry with an alternate set of
     influence joints adding a suffix
    """
    if not skinned_geometries:
        raise RuntimeError('Please provide at least one skinned geometry.')

    # Create new groups
    glm_grp = create_grp(suffix)
    glm_skin_grp = create_grp('{}_skin'.format(suffix), parent=glm_grp)
    glm_geo_grp = create_grp('{}_geo'.format(suffix), parent=glm_grp)

    all_glm_geometries = {}
    all_glm_influences = {}
    for geo in skinned_geometries:
        try:
            # Geometry
            glm_geo = get_glm_geometry(geo, use_out_msh=use_out_msh)
            if not glm_geo:
                raise GmlGeoError('No glm_geo was created')
            pm.parent(glm_geo, glm_geo_grp)

            # Influences
            source_influences = get_all_influences(geo)
            global_scale = get_global_scale(source_influences)
            set_global_scale(glm_skin_grp, global_scale)

            glm_influences = create_glm_influences(source_influences)
            all_glm_influences.update(glm_influences)

            # Parent Golaem influences to glm_grp
            pm.parent(glm_influences.values(), glm_skin_grp)

            skin_influences = list(glm_influences.values())
            logging.info('skin_influences {}: {}'.format(
                len(skin_influences), skin_influences))

            skin_cluster = maya_skin.create_skin_cluster(
                glm_geo, skin_influences)
            logging.info('skin_cluster: {}'.format(skin_cluster))

            rig_skin.transfert_skin(geo, glm_geo)
            # raise RuntimeError('transferred skin')

            maya_skin.normalize_weights(glm_geo, skin_cluster)

            all_glm_geometries[geo] = glm_geo

            create_constraints(glm_influences)
            reparent(glm_influences.values())

        except (GmlGeoError, maya_err.NoSkinClusterError) as e:
            logging.info(
                'geometry: {} has been ignored because: {}.'.format(
                    geo, e.message))

    pm.select(skinned_geometries, replace=True)


# crowd_root_jnt = 'crowd_root_jnt'
