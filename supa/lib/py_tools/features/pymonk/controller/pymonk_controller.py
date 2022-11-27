from smks_core.logging import LOGGER, Indent
from smks_core.pipe import kabaret_tools as kbt
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.asset_controller import AssetController
from smks_core.rigging.pymonk.asset_structures import AssetStructures
from smks_core.rigging.pymonk.limb_settings import LimbSettings
from smks_core.rigging.pymonk.maya_limb.builders.guide_builder import \
    ExistingGuidesError
from smks_core.rigging.pymonk.maya_limb.builders.rig import ExistingRigError

from supa.lib.py_tools.qt.exceptions import UserCancelledError
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.features.pymonk.view.dialogs import SelectDialog
from supa.lib.py_tools.features.pymonk.view.dialogs import ConfirmDialog
from supa.lib.py_tools.features.pymonk.view.dialogs import SetParametersDialog


from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menu import \
    AssetContextMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menu import \
    LimbContextMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.selection_context_menu \
    import SelectContextMenu
from ._view_controller import ViewController
from ._model_controller import ModelController


class PymonkController(AssetController, ViewController, ModelController):
    def __init__(self, model, view):
        super(PymonkController, self).__init__()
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
                limb = self.get_initialized_pymel_limb(pymel_limb)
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

    def _get_context_menu(self):
        """
        :return: Either a LimbContextMenu instance, or a CharacterContextMenu
        depending on the fact that some graph nodes are hovered or not.
        :rtype: LimbContextMenu or CharacterContextMenu (ContextMenu)
        """
        if self.hovered_graph_nodes:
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
        :return: asset_structure
        :rtype: AssetStructure
        """
        asset_structures = AssetStructures()
        # asset_structure_dialog = SelectDialog(asset_structures.names(),
        #                                       title='Select Preset')
        asset_structure_menu = SelectContextMenu(asset_structures.names())
        asset_structure_menu.set_controller(self)
        selected_asset_structure_name = self.view.place_and_open_context_menu(
            asset_structure_menu)
        asset_structure = AssetStructures.get_from_name(selected_asset_structure_name)
        LOGGER.info('asset_structure: {} ({})'.format(asset_structure, type(asset_structure)))
        return asset_structure

        # result = None
        # # result = asset_structure_dialog.exec_()
        # LOGGER.info('result: {}'.format(result))
        # if not result:
        #     raise UserCancelledError()
        # asset_structure_index = result - 1
        # LOGGER.debug('asset_structure_index: {}'.format(asset_structure_index))
        # asset_structure = asset_structures.get_from_index(asset_structure_index)
        # return asset_structure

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

        LOGGER.debug("{}pymel_limb: '{}'".format(ind.nt(), pymel_limb))
        LOGGER.debug("{}parent_node: '{}'".format(ind.nt(), parent_node))

        # Get segments
        segments = pymel_limb.segments.get()
        LOGGER.debug("{}segments: '{}'".format(ind.nt(1), segments))

        children = pymel_limb.children
        LOGGER.debug("{}children: '{}'".format(ind.nt(1), children))

        position = pymel_limb.graph_position.get()
        if position == (0, 0):
            relative_offset = pymel_limb.graph_offset.get()
            LOGGER.debug("{}relative_offset: '{}'".format(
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
            LOGGER.debug("{}position: '{}'".format(ind.nt(1), position))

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
        LOGGER.debug('{}drawing children limbs...'.format(ind.nt()))
        LOGGER.debug("{}pymel_limb: '{}'".format(ind.nt(1), pymel_limb))

        self.check_pymel_limb(pymel_limb)

        LOGGER.debug("{}parent_pymel_limb: '{}'".format(
            ind.nt(2), parent_pymel_limb))

        parent_node = self.get_node_from_pymel_limb(parent_pymel_limb)
        LOGGER.debug("{}parent_node: '{}'".format(ind.nt(2), parent_node))

        node = self.view.draw_limb(
            label=pymel_limb.label,
            color=pymel_limb.color.get(),
            parent_node=parent_node)
        LOGGER.debug("{}node: '{}'".format(ind.nt(3), node))

        # Register Node (to allow synchronisation from node to instance)
        self.model.register_node(node, pymel_limb)

        # Initialize the node settings (size, color, position, etc..)
        self.initialize_node_settings_from_pymel_limb(
            node, pymel_limb, parent_node=parent_node)

        # Get limb's children
        children = pymel_limb.get_children()
        LOGGER.debug('children: {}'.format(children))
        for child in children:
            # Recursively draw Children (if any)
            LOGGER.debug("{}child: '{}'".format(ind.nt(4), child))
            self._draw_children_limbs(
                child, parent_pymel_limb=pymel_limb, indent=indent+1)

    def draw_asset(self):
        """
        Initiates the drawing of limbs recursively starting from the root
        """
        # graph_dict = self.root_limb.get_graph_dict()
        # self.view.draw_asset(graph_dict)
        LOGGER.debug('Drawing asset...')
        self._draw_children_limbs(self.root_pymel_limb, parent_pymel_limb=None)

    # Set methods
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

    # update methods
    def _update_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        LOGGER.debug('Updating asset display...')
        self.view.update()
        self.draw_asset()

    def select_limb_from_graph_node(self):
        """
        Select pymel_limbs base on currently selected graph_nodes in the view
        """
        self.select_maya_limb(self.selected_pymel_limbs)

    # get methods
    def _get_user_name_input(self):
        """
        Get character name from the scene, and query it from user if None
        :return: existing or asset_name
        :rtype: str
        """
        try:
            asset_name = self.asset_name
        except Exception as e:
            LOGGER.warning(str(e))
            asset_name = None
            pass

        if asset_name:
            pre_filled_name = asset_name
        else:
            pre_filled_name = self.get_kabaret_asset_name()
        return self.get_asset_name(pre_filled_name)

    @staticmethod
    def _get_user_limb_type():
        """
        Query a limb type from user
        :return: limb type name
        :rtype: str
        """
        limb_type_dialog = SelectDialog(
            LimbSettings.get_names(), title='Select limb type')
        result = limb_type_dialog.exec_()
        if not result:
            raise UserCancelledError()

        limb_type_index = result - 1
        LOGGER.info('limb_type_index: {}'.format(limb_type_index))
        limb_type = LimbSettings.get_name_from_index(limb_type_index)
        LOGGER.debug('user limb_type: {}'.format(limb_type))
        return limb_type

    # create methods
    @undoable
    @notify_user
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        LOGGER.debug('self.ui_side: {} ({})'.format(
            self.ui_side, type(self.ui_side)))
        LOGGER.debug('self.ui_naming_convention_name: {} ({})'.format(
            self.ui_naming_convention_name,
            type(self.ui_naming_convention_name)))

        root_limb = self.get_initialized_pymel_limb(
            limb_type=PymonkEnum.ROOT,
            limb_side=self.ui_side,
            pymel_limb=None,
            asset_name=self._get_user_name_input(),
            naming_convention_name=self.ui_naming_convention_name,
        )
        LOGGER.debug('root_limb: {}'.format(root_limb))
        LOGGER.debug('root_limb.pymel_limb: {}'.format(root_limb.pymel_limb))
        LOGGER.debug('self.asset_name: {}'.format(self.asset_name))

        self._update_asset_display()

    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        # self.root_pymel_limb.asset_name.set(self._get_user_name_input())
        self.asset_name = self._get_user_name_input()
        # self._update_character_name(self.get_character_name())
        self._update_asset_display()

    @undoable
    @notify_user
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        # ask user for a preset type (asset_structure)
        LOGGER.info('Asking user for asset_structure...')
        user_selected_asset_structure = self._get_user_asset_structure()

        LOGGER.debug('user_selected_asset_structure: {}'.format(
            user_selected_asset_structure))
        if user_selected_asset_structure is None:
            raise RuntimeError('Unable to get user\'s asset structure choice.')

        # ask user confirmation for altering existing asset structure
        if self.root_pymel_limb.get_children():
            dialog = ConfirmDialog(
                'Root already has attached limbs that may be overwritten by new preset.'
                '\nDo you want to continue?')
            if not dialog.exec_():
                raise UserCancelledError()

        # apply preset
        self.apply_preset(user_selected_asset_structure)
        self._update_asset_display()

    @undoable
    @notify_user
    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            try:
                self.create_limb_guides(pymel_limb)
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(
                    '{}.\nWould you like to rebuild them?'.format(e))
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    self.delete_guide()
                    self.create_limb_guides(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e

    @undoable
    @notify_user
    def create_or_rebuild_asset_guides(self):
        """
        Create or rebuild asset guides for every limb of the asset
        """
        try:
            self.create_asset_guides(self.root_pymel_limb)
        except ExistingGuidesError as e:
            # If an ExistingGuidesError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(
                '{}.\nWould you like to rebuild them?'.format(e))
            if dialog.exec_():
                # If yes, delete guides then run create function
                self.delete_asset_guides(self.root_pymel_limb)
                self.create_asset_guides(self.root_pymel_limb)
            else:
                # Otherwise, raise the error
                raise e

    @undoable
    @notify_user
    def build_rig(self):
        """
        Build the rig for every limb of the asset
        """
        try:
            self.create_asset_rig(self.root_pymel_limb)
        except ExistingRigError as e:
            # If an ExistingGuidesError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(
                '{}.\nWould you like to rebuild them?'.format(e))
            if dialog.exec_():
                # If yes, delete guides then run create function
                self.delete_asset_rig(self.root_pymel_limb)
                self.create_asset_rig(self.root_pymel_limb)
            else:
                # Otherwise, raise the error
                raise e
        except Exception:
            raise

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
        LOGGER.debug('Asking user for new child\'s limb type...')
        user_selected_child_type = self._get_user_limb_type()
        LOGGER.debug('child type: {}'.format(user_selected_child_type))

        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            self.add_child_limb_of_type(pymel_limb, user_selected_child_type)
        self._update_asset_display()
        # self.draw_asset()

    @undoable
    @notify_user
    def build_limb(self):
        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            try:
                self.create_limb_rig(pymel_limb)
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                print('test')
                # If an ExistingGuidesError occurs, ask user if rebuild is wanted
                dialog = ConfirmDialog(
                    '{}.\nWould you like to rebuild them?'.format(e))
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    self.delete_limb_rig(pymel_limb)
                    self.create_limb_rig(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e

    @undoable
    @notify_user
    def delete_guide(self):
        """
        Delete given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            self.delete_limb_guides(pymel_limb)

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
        """
        Delete a pymel limb
        :return:
        :rtype:
        """
        target_pymel_limbs = self.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            self.delete_limb(pymel_limb)
        self._update_asset_display()

    @undoable
    @notify_user
    def set_parameters_to_pymel_limb(self):
        if len(self.selected_pymel_limbs) > 1:
            raise IndexError('Expected single pymel limb, got {}'.format(
                len(self.selected_pymel_limbs)))

        pymel_limb = self.selected_pymel_limbs[0]
        pymel_limb_name = pymel_limb
        segments = pymel_limb.segments.get()

        param_dict = {'pymelLimb_name': str(pymel_limb_name),
                      'segments': segments}
        limb_type_dialog = SetParametersDialog(param_dict)
        limb_type_dialog.set_controller(self)
        if not limb_type_dialog.exec_():
            raise UserCancelledError()
        pymel_limb.segments.set(self.model.user_segments)
        self._update_asset_display()
