from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
from . import lib as pymonk_lib
from smks_core.rigging import lib as rigging_lib
from smks_core.rigging.create import abstract
from maya_tools.supa.lib.py_tools.features.pymonk.model import shaders


class LimbBuilder(object):
    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #

    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self, limb):
        super(LimbBuilder, self).__init__()
        self._limb = limb

        self._items = {}

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def items(self):
        return self._items

    @property
    def limb(self):
        return self._limb

    @property
    def guides(self):
        return self._items.get('guides', [])

    @property
    def base_joints(self):
        return self._items.get('base_joints', [])

    @property
    def skin_joints(self):
        return self._items.get('skin_joints', [])

    @property
    def controllers(self):
        return self._items.get('controllers', [])

    #  __   ___  __   __   __       ___  __   __   __
    # |  \ |__  /  ` /  \ |__)  /\   |  /  \ |__) /__`
    # |__/ |___ \__, \__/ |  \ /~~\  |  \__/ |  \ .__/
    #
    def undoable(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            LOGGER.debug(
                "Applying 'undoable' decorator to func: {}...".format(
                    func.__name__))
            mc.undoInfo(openChunk=True)
            try:
                func(*args, **kwargs)
            finally:
                mc.undoInfo(closeChunk=True)
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    #
    def _get_base_name(self, iteration):
        name_parts = [self.limb.name, ]
        if self.limb.segments > 1:
            name_parts.append(str(iteration + 1))
        return '_'.join(name_parts)

    def _get_suffix(self, _type):
        return rigging_lib.TYPE_SUFFIXES.get(_type, 'item')

    def _get_item_name(self, iteration, item_type):
        return '_'.join(
            [self._get_base_name(iteration), self._get_suffix(item_type)])

    def _get_type_items(self, item_type):
        return self.items.get(item_type, [])

    def _get_item(self, iteration, item_type):
        type_items = self._get_type_items(item_type)
        if type_items:
            amount = len(type_items)
            if iteration >= amount:
                raise IndexError(
                    "iteration ({}) cannot be higher than type_items' length"
                    " ({})".format(amount))
            return type_items[iteration]

    def _get_item_position(self, iteration, item_type):
        item = self._get_item(iteration, item_type)
        LOGGER.debug('item: {}'.format(item))
        return self.limb.get_matrix()

    def _create_type_items(self, item_type):
        """Build Limb joints and return a list of joints."""
        LOGGER.info('self.limb: {}'.format(self.limb))
        items = []

        for i in range(self.limb.segments):
            item_dict = pymonk_lib.get_item_dict(item_type)
            LOGGER.info('item_dict: {}'.format(item_dict))
            item = abstract.dag_node(
                transform_type=item_dict.get('transform', 'transform'),
                shape_type=item_dict.get('shape', None),
                shape_preset=item_dict.get('preset', None),
                shape_direction=item_dict.get('direction', [1, 0, 0]),
                ref_transform=None,
                matrix=self._get_item_position(i, item_type),
                scale=(1,) * 3,
                name=self._get_item_name(i, item_type))
            if items:
                # parent item with last created item
                mc.parent(item, items[-1])
            items.append(item)

        # parent first limb item to parent_limb item
        if self.limb.parent:
            LOGGER.debug('self.limb.parent.name: {}'.format(
                self.limb.parent.name))
            parent_items = self.limb.parent.builder._get_type_items(item_type)
            LOGGER.debug("{}parent_items of type '{}': {}".format(
                SPACE, item_type, parent_items))
            if parent_items:
                mc.parent(items[0], parent_items[-1])
        else:
            LOGGER.debug(
                '{}No parent found for {}.{}s'.format(
                    SPACE, self.limb.name, item_type))

        if item_type == 'guide':
            shaders.set_guide_display(items, self.limb.color)

        LOGGER.info('{}items: {}'.format(SPACE * 2, items))
        return items

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    @undoable
    def build(self):
        LOGGER.debug('Building self.char_instance: {}'.format(
            self.char_instance))
        LOGGER.debug('{}self.char_instance.name: {}'.format(
            SPACE, self.char_instance.name))

        self.build_skeleton()

    def delete_items(self, item_type):
        if item_type in self._items:
            items = self._items[item_type]
            if items:
                for item in items:
                    try:
                        mc.delete(item)
                    except Exception as e:
                        LOGGER.warning(e)
        self.items[item_type] = []

    def create_items(self, item_type):
        if item_type in self._items:
            items = self._items[item_type]
            for item in items:
                try:
                    mc.delete(items)
                except Exception as e:
                    LOGGER.warning(e)
        self._items[item_type] = self._create_type_items(item_type)
