from smks_core.logging import LOGGER, Indent, SPACE
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.asset_structures import AssetStructures

from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError

from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.features.pymonk.view.dialogs import ConfirmDialog

from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menu \
    import AssetContextMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menu  \
    import LimbContextMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.controller.pymonk_base_controller \
    import PymonkBaseController


class PymonkController(PymonkBaseController):
    def __init__(self, model, view):
        super(PymonkController, self).__init__(model, view)

    @property
    def model(self):
        return self.model_controller.model

    @property
    def root_pymel_limb(self):
        return self.asset_controller.root_pymel_limb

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
        return self.model_controller.hovered_pymel_limbs

    def set_selected_graph_nodes(self, selected_limbs):
        super(PymonkController, self).set_selected_graph_nodes(selected_limbs)
        self.update_asset_display()

    def _get_context_menu(self):
        """
        :return: Either a LimbContextMenu instance, or a CharacterContextMenu
        depending on the fact that some graph nodes are hovered or not.
        :rtype: LimbContextMenu or CharacterContextMenu (ContextMenu)
        """
        if self.model_controller.hovered_graph_nodes:
            context_menu = LimbContextMenu()
        else:
            context_menu = AssetContextMenu()
        context_menu.set_controller(self)
        return context_menu

    def get_and_open_context_menu(self):
        menu = self._get_context_menu()
        self.view.place_and_open_context_menu(menu)

    def _get_user_asset_structure(self):
        """
        Ask user to select an asset_structure
        :return: selected asset_structure
        :rtype: AssetStructure
        """
        asset_structures = AssetStructures()
        # dialog = SelectListDialog(asset_structures.names())
        # dialog.exec_()
        asset_structure_menu = SelectContextMenu(
            asset_structures.names(), color=PymonkEnum.YELLOW)
        asset_structure_menu.set_controller(self)
        selected_asset_structure_name = \
            self.view.place_and_open_context_menu(
                asset_structure_menu)
        asset_structure = AssetStructures.get_from_name(
            selected_asset_structure_name)
        return asset_structure

    def initialize_node_settings_from_pymel_limb(
            self, node, pymel_limb, parent_node=None, indent=0):
        ind = Indent(indent)

        LOGGER.debug(f"{ind.nt()}pymel_limb: '{pymel_limb}'")
        LOGGER.debug(f"{ind.nt()}parent_node: '{parent_node}'")

        # Get segments
        segments = pymel_limb.segments.get()
        LOGGER.debug(f"{ind.nt(1)}segments: '{segments}'")

        children = pymel_limb.children
        LOGGER.debug(f"{ind.nt(1)}children: '{children}'")

        position = pymel_limb.graph_position.get()
        if position == (0, 0):
            relative_offset = pymel_limb.graph_offset.get()
            LOGGER.debug(f"{ind.nt(1)}relative_offset: '{relative_offset}'")

            # Get position from parent's position
            if parent_node:
                x_offset, y_offset = relative_offset
                position = (
                    parent_node.pos().x() + x_offset,
                    parent_node.pos().y() + y_offset
                )
            else:
                position = relative_offset
            LOGGER.debug(f"{ind.nt(1)}position: '{position}'")

        # Set new node's position
        self.view.set_node_position(node, position)

        # Set Segments
        if segments:
            node.set_segments(segments)

    def _draw_children_limbs(
            self, pymel_limb, parent_pymel_limb=None, indent=0):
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
        parent_node = self.model_controller.get_node_from_pymel_limb(
            parent_pymel_limb)

        node = self.view.draw_limb(
            label=pymel_limb.label,
            color=pymel_limb.color.get(),
            parent_node=parent_node)

        # Register Node (to allow synchronisation from node to instance)
        self.model.register_node(node, pymel_limb)

        # Initialize the node settings (size, color, position, etc..)
        self.initialize_node_settings_from_pymel_limb(
            node, pymel_limb, parent_node=parent_node)

        # Get limb's children
        children = pymel_limb.get_children()
        for child in children:
            # Recursively draw Children (if any)
            self._draw_children_limbs(
                child, parent_pymel_limb=pymel_limb, indent=indent+1)

    def draw_asset(self):
        """
        Initiates the drawing of limbs recursively starting from the root
        """
        # graph_dict = self.root_limb.get_graph_dict()
        # self.view.draw_asset(graph_dict)
        self._draw_children_limbs(self.root_pymel_limb, parent_pymel_limb=None)

    # Set methods
    def set_node_size(self, node, size):
        pymel_limb = self.model_controller.get_pymel_limb_from_node(node)
        pymel_limb.graph_size.set(size)

    def set_graph_position(self, node, position):
        pymel_limb = self.model_controller.get_pymel_limb_from_node(node)
        if pymel_limb is None:
            raise RuntimeError(f'Expected a pymel_limb from node {node}, '
                               f'got {pymel_limb}')
        pymel_limb.graph_position.set(lock=False)
        pymel_limb.graph_position.set(position, lock=True)

    # update methods
    def update_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self.view.update()
        self.draw_asset()

    def select_limb_from_graph_node(self):
        """
        Select pymel_limbs base on currently selected graph_nodes in the view
        """
        self.asset_controller.select_maya_limb(
            self.model_controller.selected_pymel_limbs)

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
        # ask user for a preset type (asset_structure)
        user_selected_asset_structure = self._get_user_asset_structure()
        if user_selected_asset_structure is None:
            raise RuntimeError('Unable to get user\'s asset structure choice.')

        # ask user confirmation for altering existing asset structure
        if self.root_pymel_limb.get_children():
            dialog = ConfirmDialog(
                'Root already has attached limbs that may be overwritten by new'
                'preset.\nDo you want to continue?')
            if not dialog.exec_():
                raise UserCancelledWarning()

        # apply preset
        self.asset_controller.apply_preset(user_selected_asset_structure)
        self.update_asset_display()

    @undoable
    @notify_user
    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        target_pymel_limbs = self.target_pymel_limbs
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
                    self.delete_guide()
                    self.asset_controller.build_limb_guides(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e

    @undoable
    @notify_user
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset_controller.delete_asset_guides(self.root_pymel_limb)

    @undoable
    @notify_user
    def create_or_rebuild_asset_guides(self):
        """
        Create or rebuild asset guides for every limb of the asset
        """
        try:
            self.asset_controller.create_asset_guides(self.root_pymel_limb)
        except ExistingGuidesError as e:
            # If an ExistingGuidesError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
            if dialog.exec_():
                # If yes, delete guides then run create function
                self.asset_controller.delete_asset_guides(self.root_pymel_limb)
                self.asset_controller.create_asset_guides(self.root_pymel_limb)
            else:
                # Otherwise, raise the error
                raise e

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        :return:
        :rtype:
        """
        self.asset_controller.mirror_asset_limbs(self.root_pymel_limb)
        self.update_asset_display()

    @undoable
    @notify_user
    def mirror_limb_guides(self):
        LOGGER.debug(f'Mirroring {len(self.target_pymel_limbs)} target limb'
                     'guides...')
        for target_limb in self.target_pymel_limbs:
            LOGGER.debug(f'{SPACE}- target_limb guides {target_limb}...')
            self.asset_controller.mirror_limb_guides(target_limb)

    @undoable
    @notify_user
    def mirror_asset_guides(self):
        LOGGER.debug(f'Mirroring {len(self.target_pymel_limbs)} target limb'
                     'guides...')
        self.asset_controller.mirror_asset_guides(self.root_pymel_limb)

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
        :return:
        :rtype:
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

    def delete_limbs(self):
        """
        Delete all targeted pymel limbs and update graph view display
        :return:
        :rtype:
        """
        super(PymonkController, self).delete_limbs()
        self.update_asset_display()

    @undoable
    @notify_user
    def set_pymel_limb_attributes(self):
        """
        Display a window to modify settable PymelLimb attributes and update
        graph view asset display.
        """
        super(PymonkController, self).set_pymel_limb_attributes()
        self.update_asset_display()

    def set_controller(self):
        super(PymonkController, self).set_controller()
        # If any root_loc exists in the scene, automatically display the
        # character in the view.
        if self.root_pymel_limb:
            self.update_asset_display()
