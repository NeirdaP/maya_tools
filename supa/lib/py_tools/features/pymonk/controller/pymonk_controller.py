import warnings

from smks_core.logging import LOGGER, Indent, SPACE
from smks_core.rigging.pymonk.limbs.limb import Limb
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingGuidesError
from smks_core.utils.python.json_tools import get_ordered_dict_from_file

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import \
    ConfirmDialog

from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menu \
    import AssetContextMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menu  \
    import LimbContextMenu
from supa.lib.py_tools.features.pymonk.controller.pymonk_base_controller \
    import PymonkBaseController
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkController(PymonkBaseController):
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model, view):
        super(PymonkController, self).__init__(model, view)

        self.modes = (self.ModesEnum.LIMBS, self.ModesEnum.GUIDES,
                      self.ModesEnum.ANIMS)

        self.mode_callbacks = {self.ModesEnum.LIMBS: self.set_limbs_mode,
                               self.ModesEnum.GUIDES: self.set_guides_mode,
                               self.ModesEnum.ANIMS: self.set_animation_mode}

    @property
    def last_selected_limb(self):
        pymel_limb = self.asset_controller.last_selected_pymel_limb
        if pymel_limb:
            limb = self.model.limbs.get(pymel_limb)
            if limb is None:
                limb = self.asset_controller.get_initialized_pymel_limb(
                    pymel_limb)
                self.model.register_limb(limb, pymel_limb)
                return limb
        else:
            return None

    @property
    def last_selected_limb_color(self):
        return self.last_selected_limb.color

    @property
    def last_selected_limb_name(self):
        if self.last_selected_limb:
            return self.last_selected_limb.name
        else:
            return None

    @property
    def last_selected_limb_parent(self):
        if self.last_selected_limb:
            return self.last_selected_limb.parent
        else:
            return None

    @property
    def hovered_pymel_limbs(self):
        """pymel_limbs corresponding to the graph nodes currently hovered by
        user mouse in the graph view.
        Note: if a contextMenu is cast, this property returns an empty list.
        To act on hovered_pymel_limbs when a contextMenu is active, please
        use target_pymel_limbs property instead."""
        return self.model.limbs.hovered_pymel_limbs

    @property
    def guides_root_grp(self):
        return self.root_pymel_limb.get_connected_element('guides_root_grp')

    @property
    def anim_grp(self):
        return self.root_pymel_limb.get_connected_element('anim_grp')

    @property
    def system_grp(self):
        return self.root_pymel_limb.get_connected_element('system_grp')

    def _get_context_menu(self):
        """
        :return: Either a LimbContextMenu instance, or a AssetContextMenu
        depending on the fact that some graph nodes are hovered or not.
        :rtype: LimbContextMenu or CharacterContextMenu (ContextMenu)
        """
        if self.model.limbs.hovered_graph_nodes:
            context_menu = LimbContextMenu()
        else:
            context_menu = AssetContextMenu()
        context_menu.set_controller(self)
        return context_menu

    def _recursive_draw_limb(self, pymel_limb, parent_pymel_limb=None,
                             indent=0):
        """
        Recursive function that goes through all children limbs in given
        limb's hierarchy.
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        :param parent_pymel_limb: parent limb, optional
        :type parent_pymel_limb: PymelLimb or None
        :param indent: logging only indentation depth
        :type indent: int
        :raise ValueError: if pymel_limb is False (Empty or None)
        """
        ind = Indent(indent)
        if not pymel_limb:
            raise ValueError(f'Expected a pymel_limb, got {pymel_limb}')
        self.asset_controller.check_pymel_limb(pymel_limb)
        settings = (('limbs', self.model.limbs,
                     self.view.draw_limb_in_asset_structure_graph),
                    ('guides', self.model.guides,
                     self.view.draw_limb_in_guides_graph),
                    ('controllers', self.model.controllers,
                     self.view.draw_limb_in_picker_graph))
        for mode, model, draw_method in settings:
            parent_node = model.get_node_from_pymel_limb(parent_pymel_limb)
            limb_color = pymel_limb.color.get()
            node = draw_method(label=pymel_limb.label,
                               color=limb_color,
                               edge_color=pymel_limb.get_edge_color(
                                   parent_pymel_limb),
                               parent_node=parent_node)

            # Register Node (to allow synchronisation from node to instance)
            model.register_node(node, pymel_limb)

            # Initialize the node settings (size, color, position, etc..)
            self.initialize_node_settings_from_pymel_limb(
                node, pymel_limb, parent_node=parent_node)

            if mode == 'guides':
                guides = pymel_limb.get_guides()
                for guide in guides:
                    self.view.draw_guides_in_guides_graph(
                        # guide_color =
                        label=guide.nodeName(), color=limb_color,
                        parent_node=node)
            elif mode == 'controllers':
                anims = pymel_limb.get_anims()
                for anim in anims:
                    self.view.draw_controllers_in_picker_graph(
                        label=anim.nodeName(), color=limb_color,
                        parent_node=node)
            else:
                pass

        # Get limb's children
        children = pymel_limb.get_children()
        for child in children:
            # Recursively draw children (if any)
            self._recursive_draw_limb(child, parent_pymel_limb=pymel_limb,
                                      indent=indent+1)

    def get_and_open_context_menu(self):
        """
        Get the appropriate context menu (Limb of Asset) and then ask the
        view to place it
        """
        menu = self._get_context_menu()
        self.view.place_and_open_context_menu(menu)

    @staticmethod
    def _get_valid_position(limb, parent_node):
        """
        Return a valid_position relative position in case position is (0, 0)
        :param limb:
        :type limb: Limb
        :param parent_node:
        :type parent_node: QGraphicsItem
        :return: 2D coordinates
        :rtype: (int, int)
        """
        ind = Indent(0)
        position = limb.get_attribute_or_default_value(
            AttributesEnum.GRAPH_POSITION)
        if position == (0, 0):
            # relative_offset = pymel_limb.graph_offset.get()
            relative_offset = limb.get_attribute_or_default_value(
                AttributesEnum.GRAPH_OFFSET)
            LOGGER.debug(f"{ind.nt(1)}relative_offset: '{relative_offset}'")

            # Get position from parent's position
            if parent_node:
                x_offset, y_offset = relative_offset
                position = (parent_node.pos().x() + x_offset,
                            parent_node.pos().y() + y_offset)
            else:
                position = relative_offset
            LOGGER.debug(f"{ind.nt(1)}position: '{position}'")
        return position

    def initialize_node_settings_from_pymel_limb(self, node, pymel_limb,
                                                 parent_node=None, indent=0):
        ind = Indent(indent)

        LOGGER.debug(f"{ind.nt()}pymel_limb: '{pymel_limb}'")
        LOGGER.debug(f"{ind.nt()}parent_node: '{parent_node}'")

        # Get Limb from PymelLimb
        limb = MayaLimb(pymel_limb)
        LOGGER.info(f"{ind.nt()}limb: '{limb}'")

        # Set new node's position
        position = self._get_valid_position(limb, parent_node)
        self.view.set_node_position(node, position)

        # Apply other node settings
        settings = ((AttributesEnum.SEGMENTS, node.set_segments),
                    (AttributesEnum.GRAPH_DIRECTION, node.set_direction),
                    (AttributesEnum.ADD_FK, node.set_add_fk),
                    (AttributesEnum.ADD_IK, node.set_add_ik),
                    (AttributesEnum.ADD_RIBBON, node.set_add_ribbon))
        missing_attributes = []
        for attr_name, set_callback in settings:
            value = limb.get_attribute_or_default_value(attr_name)
            LOGGER.debug(f"{ind.nt(1)}{attr_name} value: {value}")
            try:
                set_callback(value)
            except Exception as e:
                LOGGER.warning(str(e))
                missing_attributes.append(attr_name)
        if missing_attributes:
            node.set_missing_attributes(missing_attributes)

    def draw_asset(self):
        """
        Initiates the drawing of limbs recursively starting from the root
        """
        self._recursive_draw_limb(self.root_pymel_limb, parent_pymel_limb=None)

    # Set methods
    def set_pymel_graph_size(self):
        sizes_to_update = self.model.sizes_to_update
        LOGGER.debug(f'sizes_to_update: {sizes_to_update}')
        for pymel_limb, size in sizes_to_update:
            LOGGER.debug('Setting graph_size...')
            LOGGER.debug(f'pymel_limb: {pymel_limb}')
            LOGGER.debug(f'size: {size}')
            pymel_limb.set_locked_attribute(AttributesEnum.GRAPH_SIZE, size)
        self.model.clear_sizes_to_update()

    def set_pymel_limb_graph_position(self):
        """
        Set the graph_position attribute of any pymel_limb that is declared
        in the positions_to_update list of the model.
        """
        positions_to_update = self.model.positions_to_update
        LOGGER.debug(f'positions_to_update: {positions_to_update}')
        for pymel_limb, position in positions_to_update:
            LOGGER.debug('Setting graph_position...')
            LOGGER.debug(f'pymel_limb: {pymel_limb}')
            LOGGER.debug(f'position: {position}')

            parent_pymel_limb = pymel_limb.get_parent()
            LOGGER.debug(f'parent_pymel_limb: {parent_pymel_limb}')
            if parent_pymel_limb is None:
                # LOGGER.warning(f'pymel_limb {pymel_limb} has no parent. '
                #                f'Calculating it\'s new position from the '
                #                f'origin.')
                parent_position = (0, 0)
            else:
                parent_position = parent_pymel_limb.graph_position.get()
            offset = [p - pp for p, pp in zip(position, parent_position)]

            pymel_limb.set_locked_attribute(AttributesEnum.GRAPH_POSITION,
                                            position)
            pymel_limb.set_locked_attribute(AttributesEnum.GRAPH_OFFSET,
                                            offset)

        self.model.clear_positions_to_update()

    # update methods
    def update_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self.view.initialize()
        self.view.update_asset_name_display()
        self.draw_asset()

    def fit_view(self):
        """
        Fit the view so that the entire graph is visible.
        """
        self.view.fit_view()

    def select_limb_from_graph_node(self):
        """
        Select pymel_limbs base on currently selected graph_nodes in the view
        """
        self.asset_controller.select_maya_limb(
            self.model.limbs.selected_pymel_limbs)

    # create methods
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        super(PymonkController, self).create_asset()
        self.update_asset_display()

    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        super(PymonkController, self).rename_asset()
        self.update_asset_display()

    @undoable
    @notify_user
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        super(PymonkController, self).select_and_apply_preset()
        self.update_asset_display()

    @undoable
    @notify_user
    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        for pymel_limb in target_pymel_limbs:
            try:
                self.asset_controller.build_limb_guides(pymel_limb)
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    self.delete_target_limbs_guides()
                    self.asset_controller.build_limb_guides(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e

    @undoable
    @notify_user
    def mirror_limb(self):
        super(PymonkController, self).mirror_limb()
        self.update_asset_display()

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        :return:
        :rtype:
        """
        super(PymonkController, self).mirror_asset_limbs()
        self.update_asset_display()

    @undoable
    @notify_user
    def delete_asset_limbs(self):
        super(PymonkController, self).delete_asset_limbs()
        self.update_asset_display()

    @undoable
    @notify_user
    def set_follower_limbs(self):
        super(PymonkController, self).set_follower_limbs()
        self.update_asset_display()

    @undoable
    @notify_user
    def mirror_limb_guides(self):
        LOGGER.debug(f'Mirroring {len(self.model.limbs.target_pymel_limbs)} '
                     f'target limb guides...')
        # custom_shapes = self._get_user_custom_shapes()
        custom_shapes = False
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        for target_limb in self.model.limbs.target_pymel_limbs:
            LOGGER.debug(f'{SPACE}- target_limb guides {target_limb}...')
            self.asset_controller.mirror_limb_guides(
                target_limb, custom_shapes=custom_shapes)

    @undoable
    @notify_user
    def mirror_limb_guides_with_custom_shapes(self):
        LOGGER.debug(f'Mirroring {len(self.model.limbs.target_pymel_limbs)} '
                     f'target limb guides...')
        # custom_shapes = self._get_user_custom_shapes()
        custom_shapes = True
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        for target_limb in self.model.limbs.target_pymel_limbs:
            LOGGER.debug(f'{SPACE}- target_limb guides {target_limb}...')
            self.asset_controller.mirror_limb_guides(
                target_limb, custom_shapes=custom_shapes)

    @undoable
    @notify_user
    def mirror_asset_guides(self):
        root = self.root_pymel_limb
        asset_depth = self.asset_controller.recursive_get_depth(root)
        LOGGER.debug(f'Mirroring {asset_depth} limbs...')
        self.asset_controller.recursive_mirror_limb_guides(
            root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
            custom_shapes=False)

    @undoable
    @notify_user
    def mirror_asset_guides_with_custom_shapes(self):
        root = self.root_pymel_limb
        asset_depth = self.asset_controller.recursive_get_depth(root)
        LOGGER.debug(f'Mirroring {asset_depth} limbs...')
        self.asset_controller.recursive_mirror_limb_guides(
            root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
            custom_shapes=True)

    @undoable
    @notify_user
    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs configuration.
        """
        user_file_path = self._get_asset_structure_export_file_path(load=True)
        LOGGER.info(f'user_file_path: {user_file_path}')
        # write_file(self.get_guides_matrix(), user_file_path)
        asset_structure_dict = get_ordered_dict_from_file(user_file_path)
        self.asset_controller.apply_preset(asset_structure_dict)
        self.update_asset_display()

    #               __   __
    # |    |  |\/| |__) /__`
    # |___ |  |  | |__) .__/
    def reparent_limb(self, *args, **kwargs):
        """
        Run reparent_limb method and then update graph view asset display
        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        """
        super(PymonkController, self).reparent_limb(*args, **kwargs)
        self.update_asset_display()

    @undoable
    @notify_user
    def add_child_limb_on_hovered(self):
        """
        Create a new limb and add it as a child of hovered limb, then update
        graph view asset display.
        """
        super(PymonkController, self).add_child_limb_on_hovered()
        self.update_asset_display()

    @undoable
    @notify_user
    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        super(PymonkController, self).parent_selected_limbs()
        self.update_asset_display()

    def delete_hovered_limb(self):
        """
        Delete all targeted pymel limbs and update graph view display
        :return:
        :rtype:
        """
        super(PymonkController, self).delete_target_pymel_limb()
        self.update_asset_display()

    def set_pymel_limb_attributes(self):
        """
        Display a window to modify settable PymelLimb attributes and update
        graph view asset display.
        """
        super(PymonkController, self).set_pymel_limb_attributes()
        self.update_asset_display()

    def set_mode(self, index):
        mode_label = self.modes[index]
        LOGGER.info(f'Getting {mode_label} mode callback...')
        callback = self.mode_callbacks.get(mode_label)
        LOGGER.info(f'callback: {callback}')
        callback()

    def set_controller(self):
        super(PymonkController, self).set_controller()
        if self.root_pymel_limb:
            self.update_asset_display()

    def hide_item(self, *args, **kwargs):
        try:
            self.maya_controller.hide(*args, **kwargs)
        except Exception as e:
            self.message(str(e))

    def hide_items(self, items, *args, **kwargs):
        for item in items:
            self.hide_item(item, *args, **kwargs)

    def show_item(self, *args, a=True, **kwargs):
        try:
            self.maya_controller.show_hidden(*args, a=a, **kwargs)
        except Exception as e:
            self.message(str(e))

    def set_limbs_mode(self):
        self.message('Limbs mode')
        LOGGER.info(f'self.root_pymel_limb: {self.root_pymel_limb}')
        LOGGER.info(f'self.guides_root_grp: {self.guides_root_grp}')
        LOGGER.info(f'self.system_grp: {self.system_grp}')
        self.hide_items((self.guides_root_grp, self.system_grp))
        self.show_item(self.root_pymel_limb)
        self.maya_controller.set_maya_to_limbs_mode()

    def set_guides_mode(self):
        self.message('Guides mode')
        self.hide_items((self.root_pymel_limb, self.system_grp))
        self.show_item(self.guides_root_grp)
        self.maya_controller.set_maya_to_guides_mode()

    def set_animation_mode(self):
        self.message('Animation mode')
        self.hide_items((self.guides_root_grp, self.system_grp))
        self.show_item(self.anim_grp)
        self.maya_controller.set_maya_to_animation_mode()
