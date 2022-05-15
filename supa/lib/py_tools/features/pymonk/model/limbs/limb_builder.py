# from smks_core.logging import LOGGER, SPACE, Indent
# import maya.cmds as mc
# # from . import lib as pymonk_lib
# # from . import
# # from smks_core.rigging import lib as rigging_lib
# from smks_core.rigging.create import abstract
# from maya_tools.supa.lib.py_tools.features.pymonk.model import shaders


# ALL_TYPES_SETTINGS = {
#     'guide': {
#         'shape': 'nurbsSurface',
#         'preset': 'Sphere',
#     },
#     'base_joint': {
#         'transform': 'joint',
#     },
#     'skin_joint': {
#         'transform': 'joint',
#     },
#     'controller': {
#         'shape': 'nurbsCurve',
#         'direction': [1, 0, 0],
#         'preset': 'Circle',
#     },
# }


# class LimbBuilder(object):
#     #  __  ___      ___    __            ___ ___       __   __   __
#     # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
#     # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
#     #

#     #          ___
#     # | |\ | |  |
#     # | | \| |  |
#     #
#     def __init__(self, limb):
#         super(LimbBuilder, self).__init__()
#         self._limb = limb

#         self._items = {}

#     #  __   __   __   __   ___  __  ___    ___  __
#     # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
#     # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
#     #
#     @property
#     def items(self):
#         return self._items

#     @property
#     def limb(self):
#         return self._limb

#     @property
#     def guides(self):
#         return self._items.get('guides', [])

#     @property
#     def base_joints(self):
#         return self._items.get('base_joints', [])

#     @property
#     def skin_joints(self):
#         return self._items.get('skin_joints', [])

#     @property
#     def controllers(self):
#         return self._items.get('controllers', [])

#     #  __   ___  __   __   __       ___  __   __   __
#     # |  \ |__  /  ` /  \ |__)  /\   |  /  \ |__) /__`
#     # |__/ |___ \__, \__/ |  \ /~~\  |  \__/ |  \ .__/
#     #
#     def undoable(func):
#         """Decorator that allows user notification for any raise exception."""
#         def inner(*args, **kwargs):
#             LOGGER.debug(
#                 "Applying 'undoable' decorator to func: {}...".format(
#                     func.__name__))
#             mc.undoInfo(openChunk=True)
#             try:
#                 func(*args, **kwargs)
#             finally:
#                 mc.undoInfo(closeChunk=True)
#         inner.__name__ = func.__name__
#         inner.__doc__ = func.__doc__
#         return inner

#     #  __   __              ___  ___           ___ ___       __   __   __
#     # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
#     # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
#     #
#     def _get_base_name(self, iteration):
#         name_parts = [self.limb.name, ]
#         if self.limb.segments > 1:
#             name_parts.append(str(iteration + 1))
#         return '_'.join(name_parts)

#     # def _get_suffix(self, _type):
#     #     return rigging_lib.TYPE_SUFFIXES.get(_type, 'item')

#     # def _get_item_name(self, iteration, item_type):
#     #     return '_'.join(
#     #         [self._get_base_name(iteration), self._get_suffix(item_type)])

#     def _get_type_items(self, item_type):
#         return self.items.get(item_type, [])

#     def _get_item(self, iteration, item_type):
#         type_items = self._get_type_items(item_type)
#         if type_items:
#             amount = len(type_items)
#             if iteration >= amount:
#                 raise IndexError(
#                     "iteration ({}) cannot be higher than type_items' length"
#                     " ({})".format(amount))
#             return type_items[iteration]

#     def _get_item_position(self, iteration, item_type):
#         item = self._get_item(iteration, item_type)
#         LOGGER.debug('item: {}'.format(item))
#         return self.limb.get_matrix()

#     def _create_type_items(self, item_type, indent=0):
#         """Build Limb joints and return a list of joints."""
#         ind = Indent(indent)
#         LOGGER.info('{}Creating type items...'.format(ind.nt()))
#         LOGGER.info('{}self.limb: {}'.format(ind.nt(1), self.limb))
#         items = []

#         for i in range(self.limb.segments):
#             type_settings = ALL_TYPES_SETTINGS.get(item_type)
#             LOGGER.info('{}type_settings: {}'.format(ind.nt(1), type_settings))

#             transform_type = type_settings.get('transform', 'transform')
#             shape_type = type_settings.get('shape', None)
#             shape_preset = type_settings.get('preset', None)
#             shape_direction = type_settings.get('direction', [1, 0, 0])
#             transform_type = type_settings.get('transform', 'transform')
#             matrix = self._get_item_position(i, item_type)
#             scale = (1,) * 3
#             # name = self._get_item_name(i, item_type)

#             core_name = self._get_base_name(i)
#             name = self.naming_convention.get_name(
#                 core_name, item_type, side=self.side,
#                 # extra_part=''
#             )

#             LOGGER.info('{}transform_type: {}'.format(
#                 ind.nt(1), transform_type))
#             LOGGER.info('{}shape_type: {}'.format(ind.nt(1), shape_type))
#             LOGGER.info('{}shape_preset: {}'.format(ind.nt(1), shape_preset))
#             LOGGER.info('{}shape_direction: {}'.format(
#                 ind.nt(1), shape_direction))
#             LOGGER.info('{}transform_type: {}'.format(
#                 ind.nt(1), transform_type))
#             LOGGER.info('{}matrix: {}'.format(ind.nt(1), matrix))
#             LOGGER.info('{}scale: {}'.format(ind.nt(1), scale))
#             LOGGER.info('{}name: {}'.format(ind.nt(1), name))

#             item = abstract.dag_node(
#                 transform_type=transform_type,
#                 shape_type=shape_type,
#                 shape_preset=shape_preset,
#                 shape_direction=shape_direction,
#                 matrix=matrix,
#                 scale=scale,
#                 name=name)
#             if items:
#                 # parent item with last created item
#                 mc.parent(item, items[-1])
#             items.append(item)

#         # parent first limb item to parent_limb item
#         if self.limb.parent:
#             LOGGER.debug('{}self.limb.parent.name: {}'.format(
#                 ind.nt(1), self.limb.parent.name))
#             parent_items = self.limb.parent.builder._get_type_items(item_type)
#             LOGGER.debug("{}parent_items of type '{}': {}".format(
#                 ind.nt(1), item_type, parent_items))
#             if parent_items:
#                 mc.parent(items[0], parent_items[-1])
#         else:
#             LOGGER.debug(
#                 '{}No parent found for {}.{}s'.format(
#                     ind.nt(1), self.limb.name, item_type))

#         if item_type == 'guide':
#             shaders.set_guide_display(items, self.limb.color)

#         LOGGER.info('{}items: {}'.format(ind.nt(2), items))
#         return items

#     #  __        __          __            ___ ___       __   __   __
#     # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
#     # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
#     #
#     @undoable
#     def build(self):
#         LOGGER.debug('Building self.char_instance: {}'.format(
#             self.char_instance))
#         LOGGER.debug('{}self.char_instance.name: {}'.format(
#             SPACE, self.char_instance.name))

#         self.build_skeleton()

#     def delete_items(self, item_type):
#         if item_type in self._items:
#             items = self._items[item_type]
#             if items:
#                 for item in items:
#                     try:
#                         mc.delete(item)
#                     except Exception as e:
#                         LOGGER.warning(e)
#         self.items[item_type] = []

#     def create_items(self, item_type):
#         if item_type in self._items:
#             items = self._items[item_type]
#             for item in items:
#                 try:
#                     mc.delete(items)
#                 except Exception as e:
#                     LOGGER.warning(e)
#         self._items[item_type] = self._create_type_items(item_type)
