from smks_core.logging import LOGGER, Indent
from smks_core.pipe import kabaret_tools as kbt
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb import PymelLimbController
from smks_core.rigging.pymonk.maya_limb.builder.guide import ExistingGuidesError

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.features.pymonk.view.limb_type_dialog import \
    LimbTypeDialog

from ..view.asset_edit_widget.graph_widget.context_menus import \
    CharacterContextMenu
from ..view.asset_edit_widget.graph_widget.context_menus import LimbContextMenu
from ._view_controller import ViewController
from ._view_controller import ConfirmDialog
from ._model_controller import ModelController


class Controller(PymelLimbController, ViewController, ModelController):
    def __init__(self, model, view):
        super(Controller, self).__init__()
        self._model = model
        self._view = view
        self.view.set_controller(self)
        self.show_view()

        # If any root_loc exists in the scene, automatically display the
        # character in the view.
        if self.root_pymel_limb:
            self._update_asset_display()

    @property
    def last_selected_limb(self):
        pymel_limb = self.last_selected_pymel_limb
        if pymel_limb:
            limb = self.model.limbs.get(pymel_limb)
            if limb is None:
                limb = self.get_limb(pymel_limb)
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

    def set_selected_graph_nodes(self, selected_limbs):
        self.model.set_selected_graph_nodes(selected_limbs)
        # self.display_last_limb_info()
        self._update_asset_display()

    def get_context_menu(self):
        """
        :return: Either a LimbContextMenu instance, or a CharacterContextMenu
        depending on the fact that some graph nodes are hovered or not.
        :rtype: LimbContextMenu or CharacterContextMenu (ContextMenu)
        """
        if self.hovered_graph_nodes:
            context_menu = LimbContextMenu()
        else:
            context_menu = CharacterContextMenu()
        context_menu.set_controller(self)
        return context_menu

    @staticmethod
    def get_kabaret_asset_name():
        """
        Get asset name from current Maya Kabaret Scene
        """
        try:
            current_task = kbt.get_current_task()
            LOGGER.debug('current_task: {}'.format(current_task))
            asset_instance = kbt.get_asset_from_task(current_task)
            LOGGER.debug('asset_instance: {}'.format(asset_instance))
            asset_name = kbt.get_asset_name(asset_instance)
            LOGGER.debug('asset_name: {}'.format(asset_name))
            return asset_name
        except AttributeError as e:
            LOGGER.warning('Unable to get asset name because: {}'.format(e))
            LOGGER.warning('Returning empty string.')
            return ''
        # return path_tools.get_scene_info('asset')

    def initialize_node_settings_from_pymel_limb(
            self, node, pymel_limb, parent_node=None, indent=0):
        ind = Indent(indent)

        LOGGER.info("{}pymel_limb: '{}'".format(ind.nt(), pymel_limb))
        LOGGER.info("{}parent_node: '{}'".format(ind.nt(), parent_node))

        # Get segments
        segments = pymel_limb.segments.get()
        LOGGER.info("{}segments: '{}'".format(ind.nt(1), segments))

        children = pymel_limb.children
        LOGGER.info("{}children: '{}'".format(ind.nt(1), children))

        position = pymel_limb.graph_position.get()
        if position == (0, 0):
            relative_offset = pymel_limb.graph_offset.get()
            LOGGER.info("{}relative_offset: '{}'".format(
                ind.nt(1), relative_offset))

            # Get position from parent's position
            if parent_node:
                x_offset, y_offset = relative_offset
                position = (
                    parent_node.pos().x() + x_offset,
                    parent_node.pos().y() + y_offset
                )
            else:
                position = relative_offset
            LOGGER.info("{}position: '{}'".format(ind.nt(1), position))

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
            raise ValueError('Expected a pymel_limb, got {}'.format(pymel_limb))
        LOGGER.info('{}drawing children limbs...'.format(ind.nt()))
        LOGGER.info("{}pymel_limb: '{}'".format(ind.nt(1), pymel_limb))

        self.check_pymel_limb(pymel_limb)

        LOGGER.info("{}parent_pymel_limb: '{}'".format(
            ind.nt(2), parent_pymel_limb))

        parent_node = self.get_node_from_pymel_limb(parent_pymel_limb)
        LOGGER.info("{}parent_node: '{}'".format(ind.nt(2), parent_node))

        node = self.view.draw_limb(
            label=pymel_limb.label,
            color=pymel_limb.color.get(),
            parent_node=parent_node)
        LOGGER.info("{}node: '{}'".format(ind.nt(3), node))

        # Register Node (to allow synchronisation from node to instance)
        self.model.register_node(node, pymel_limb)

        # Initialize the node settings (size, color, position, etc..)
        self.initialize_node_settings_from_pymel_limb(
            node, pymel_limb, parent_node=parent_node)

        # Get limb's children
        children = pymel_limb.get_children()
        LOGGER.info('children: {}'.format(children))
        for child in children:
            # Recursively draw Children (if any)
            LOGGER.info("{}child: '{}'".format(ind.nt(4), child))
            self._draw_children_limbs(
                child, parent_pymel_limb=pymel_limb, indent=indent+1)

    def draw_asset(self):
        """
        Initiates the drawing of limbs recursively starting from the root
        """
        # graph_dict = self.root_limb.get_graph_dict()
        # self.view.draw_asset(graph_dict)
        LOGGER.info('Drawing asset...')
        self._draw_children_limbs(self.root_pymel_limb, parent_pymel_limb=None)

    def set_node_size(self, node, size):
        pymel_limb = self.get_pymel_limb_from_node(node)
        pymel_limb.graph_size.set(size)

    def set_graph_position(self, node, position):
        pymel_limb = self.get_pymel_limb_from_node(node)
        if pymel_limb is None:
            raise RuntimeError(
                'Expected a pymel_limb from node {}, got {}'.format(
                    node, pymel_limb))
        pymel_limb.graph_position.set(position)

    def _update_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        LOGGER.info('Updating asset display...')
        self.view.update()
        self.draw_asset()

    def _get_user_name_input(self):
        """
        Get character name from the scene, and query it from user if None
        :return: existing or asset_name
        :rtype: str
        """
        try:
            asset_name = self.asset_name
        except Exception as e:
            LOGGER.info(str(e))
            asset_name = None
            pass

        if asset_name:
            pre_filled_name = asset_name
        else:
            pre_filled_name = self.get_kabaret_asset_name()
        return self.get_asset_name(pre_filled_name)

    def _get_user_limb_type(self):
        """
        Query a limb type from user
        :return: limb type name
        :rtype: str
        """
        self.limb_type_dialog = LimbTypeDialog(self.limb_types)
        limb_type_index = self.limb_type_dialog.exec_()
        LOGGER.info('limb_type_index: {}'.format(limb_type_index))
        limb_type = self.limb_types[limb_type_index]
        LOGGER.info('user limb_type: {}'.format(limb_type))
        return limb_type

    #  __             __        __  ___  ___  __
    # /  ` |__|  /\  |__)  /\  /  `  |  |__  |__)
    # \__, |  | /~~\ |  \ /~~\ \__,  |  |___ |  \
    @undoable
    @notify_user
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        LOGGER.info('self.ui_side: {} ({})'.format(
            self.ui_side, type(self.ui_side)))
        LOGGER.info('self.ui_naming_convention_name: {} ({})'.format(
            self.ui_naming_convention_name,
            type(self.ui_naming_convention_name)))

        root_limb = self.get_limb(
            limb_type=PymonkEnum.ROOT,
            limb_side=self.ui_side,
            pymel_limb=None,
            asset_name=self._get_user_name_input(),
            naming_convention_name=self.ui_naming_convention_name,
        )
        LOGGER.info('root_limb: {}'.format(root_limb))
        LOGGER.info('root_limb.pymel_limb: {}'.format(root_limb.pymel_limb))
        LOGGER.info('self.asset_name: {}'.format(self.asset_name))

        self._update_asset_display()

    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        self.root_pymel_limb.asset_name.set(self._get_user_name_input())
        # self._update_character_name(self.get_character_name())
        self._update_asset_display()

    def apply_preset(self):
        """
        Apply a character preset to the character like biped, quadruped
        insect or arachnid.
        """
        preset = None
        if not preset:
            raise NotImplementedError('Please implement first.')
        self.root_pymel_limb.apply_preset(preset)

    @staticmethod
    def create_limb_guides(pymel_limb, rebuild=False):
        """
        Create given pymel_limb's guides
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        :param rebuild: rebuild state (True/False)
        :type rebuild: boolean
        :return:
        :rtype:
        """
        # Create an instance of GuideBuilder
        guide_builder = GuideBuilder(pymel_limb)

        # Ask the guide_builder to create the guides
        guide_builder.create(rebuild=rebuild)

    @undoable
    @notify_user
    def create_or_rebuild_limb_guides(self):
        """
        Create given limb's guide
        """
        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.info('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            try:
                pymel_limb.create_guides()
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                print('test')
                # If an ExistingGuidesError occurs, ask user if rebuild is wanted
                dialog = ConfirmDialog(
                    '{}.\nWould you like to rebuild them?'.format(e))
                if dialog.exec_():
                    # If yes, run create function again in rebuild mode
                    self.create_limb_guides(pymel_limb, rebuild=True)
                else:
                    # Otherwise, raise the error
                    raise e

    def create_or_rebuild_character_guides(self):
        """
        Create or rebuild character guides
        :param limb_loc: limb loc
        :type limb_loc: LimbLoc
        """
        try:
            self.create_character_guides(self.root_limb)
        except ExistingGuidesError as e:
            print('test')
            # If an ExistingGuidesError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(
                '{}.\nWould you like to rebuild them?'.format(e))
            if dialog.exec_():
                # If yes, run create function again in rebuild mode
                self.create_character_guides(self.root_limb, rebuild=True)
            else:
                # Otherwise, raise the error
                raise e

    def build_rig(self):
        """
        Build the rig for every limb of the character
        """
        self.root_pymel_limb.build_rig()

    def unbuild_rig(self):
        """
        Unbuild the rig for every limb of the character
        """
        self.root_pymel_limb.unbuild_rig()

    #               __   __
    # |    |  |\/| |__) /__`
    # |___ |  |  | |__) .__/
    def reparent_limb(self, limb, parent_limb):
        self.parent_limb(limb, parent_limb)
        self._update_asset_display()
        # self.draw_asset()

    @undoable
    @notify_user
    def add_child_limb_on_hovered(self):
        """
        Create a new limb and add it as a child of hovered limb
        """
        LOGGER.info('Asking user for new child\'s limb type...')
        user_selected_child_type = self._get_user_limb_type()
        LOGGER.info('child type: {}'.format(user_selected_child_type))

        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.info('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            self.add_child_limb_of_type(pymel_limb, user_selected_child_type)
        self._update_asset_display()
        # self.draw_asset()

    @staticmethod
    def rebuild_limb_guide(limb):
        """
        Rebuild given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.unbuild_guides()

    @staticmethod
    def build_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.build()

    @staticmethod
    def delete_guide(limb):
        """
        Delete given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.delete_limb_guide()

    @staticmethod
    def unbuild_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.unbuild()

    @staticmethod
    def rebuild_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.rebuild()

    @staticmethod
    def mirror_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.mirror_limb()

    def delete_limbs(self):
        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.info('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            self.delete_limb(pymel_limb)
        self._update_asset_display()

    @staticmethod
    def update_char_edit_widget_display():
        LOGGER.warning('Cannot update_char_edit_widget_display')
        raise NotImplementedError('Cannot update_char_edit_widget_display')
