import warnings

from smks_core.logging import LOGGER, SPACE
from smks_core.rigging.pymonk.assets.asset import Asset
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingGuidesError
from smks_core.utils.python.json_tools import get_ordered_dict_from_file
from supa.lib.py_tools.features.pymonk.view.dialogs.set_parameters_dialog \
    import SetParametersDialog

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
        limb_model = self.asset_controller.get_last_selected_limb_model()
        if not limb_model:
            return None
        limb = self.model.limbs.get(limb_model)
        if limb is None:
            limb = self.asset_controller.get_initialized_pymel_limb(
                limb_model)
            self.model.register_limb(limb, limb_model)
            return limb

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
    def hovered_limb_models(self):
        """pymel_limbs corresponding to the graph nodes currently hovered by
        user mouse in the graph view.
        Note: if a contextMenu is cast, this property returns an empty list.
        To act on hovered_limb_models when a contextMenu is active, please
        use target_limb_models property instead."""
        return self.model.limbs.get_hovered_limb_models()

    @property
    def guides_root_grp(self):
        return self.root_limb_model.get_connected_element('guides_root_grp')

    @property
    def anim_grp(self):
        return self.root_limb_model.get_connected_element('anim_grp')

    @property
    def system_grp(self):
        return self.root_limb_model.get_connected_element('system_grp')

    @property
    def current_root_limb_model(self):
        current_index = self.model.current_root_limb_model_index
        return self.root_limb_models[current_index]

    @property
    def current_asset(self):
        return Asset(self.current_root_limb_model)

    def _get_context_menu(self):
        """
        :return: Either a LimbContextMenu instance, or a AssetContextMenu
        depending on the fact that some graph nodes are hovered or not.
        :rtype: LimbContextMenu or CharacterContextMenu (ContextMenu)
        """
        graph = self.view.current_graph
        model = graph.model

        if model.hovered_graph_nodes:
            context_menu = LimbContextMenu()
            context_menu.set_model(model)
        else:
            context_menu = AssetContextMenu()

        context_menu.set_controller(self)
        return context_menu

    @staticmethod
    def get_edge_color(limb):
        edge_color = PymonkEnum.GREY
        if limb.is_followed:
            edge_color = PymonkEnum.YELLOW
        LOGGER.debug(f'Returning {edge_color}')
        return edge_color

    def _recursive_draw_limb(self, graph, limb_model, parent_limb_model=None,
                             indent=0):
        """
        Recursive function that goes through all children limbs in given
        limb's hierarchy.
        :param limb_model: PymelLimb instance
        :type limb_model: PymelLimb
        :param parent_limb_model: parent limb, optional
        :type parent_limb_model: PymelLimb or None
        :param indent: logging only indentation depth
        :type indent: int
        :raise ValueError: if pymel_limb is False (Empty or None)
        """
        assert graph, f'Expected a graph, got: {graph}'

        if not isinstance(limb_model, MayaLimbModel):
            raise ValueError(f'Expected a limb_model, got {limb_model}')
        self.asset_controller.check_pymel_limb(limb_model)

        # Set new node's position
        parent_node = graph.model.get_node_from_limb_model(parent_limb_model)

        limb = MayaLimb(limb_model)

        edge_color = self.get_edge_color(limb)
        node = graph.draw_limb(limb_model, limb, edge_color,
                               parent_node=parent_node)

        # Get limb's children
        children = limb_model.get_children()
        for child in children:
            # Recursively draw children (if any)
            self._recursive_draw_limb(graph, child,
                                      parent_limb_model=limb_model,
                                      indent=indent+1)

    def get_and_open_context_menu(self):
        """
        Get the appropriate context menu (Limb of Asset) and then ask the
        view to place it
        """
        menu = self._get_context_menu()
        self.view.place_and_open_context_menu(menu)

    # @staticmethod
    # def get_node_settings_from_limb(limb, indent=0):
    #
    #     """
    #     Get a dict of keyword arguments for node settings based on limb's
    #     attributes.
    #     :param limb: limb_model associated with node
    #     :type limb: MayaLimb
    #     :param indent:
    #     :type indent: int
    #     :return: node setting as a keyword arguments dict.
    #     :rtype: dict
    #     """
    #     ind = Indent(indent)
    #     kwargs = {'label': limb.label, 'limb_color': limb.color,
    #               'edge_color': limb.edge_color}
    #     # Apply other node settings
    #     settings = (AttributesEnum.SEGMENTS,
    #                 AttributesEnum.GRAPH_DIRECTION,
    #                 AttributesEnum.ADD_FK,
    #                 AttributesEnum.ADD_IK,
    #                 AttributesEnum.ADD_RIBBON,
    #                 AttributesEnum.ADD_IK_SPLINE)
    #     # missing_attributes = []
    #     for attr_name in settings:
    #         LOGGER.info(f"{ind.nt(1)}Getting {limb}.{attr_name}...")
    #         value = limb.get_attribute_or_default_value(attr_name)
    #         LOGGER.info(f"{ind.nt(1)}{attr_name} value: {value}")
    #         kwargs[attr_name] = value
    #     # if missing_attributes:
    #     #     node.set_missing_attributes(missing_attributes)
    #     LOGGER.info(f'Returning kwargs:')
    #     for k, v in kwargs.items():
    #         LOGGER.info(f'{k}: {v}')
    #     return kwargs

    def draw_asset(self, asset):
        """
        Initiates the drawing of given asset limbs starting from its
        root_limb_model.
        """
        graph = self.view.current_graph
        graph.initialize()
        self._recursive_draw_limb(graph, asset.model, parent_limb_model=None)

    # Set methods
    # def set_pymel_graph_size(self):
    #     sizes_to_update = self.model.sizes_to_update
    #     LOGGER.debug(f'sizes_to_update: {sizes_to_update}')
    #     for pymel_limb, size in sizes_to_update:
    #         LOGGER.debug('Setting graph_size...')
    #         LOGGER.debug(f'pymel_limb: {pymel_limb}')
    #         LOGGER.debug(f'size: {size}')
    #         pymel_limb.set_locked_attribute(AttributesEnum.GRAPH_SIZE, size)
    #     self.model.clear_sizes_to_update()

    def store_graph_position(self):
        """
        Set the graph_position attribute of any pymel_limb that is declared
        in the positions_to_update list of the model.
        """
        positions_to_update = self.model.positions_to_update
        LOGGER.debug(f'positions_to_update: {positions_to_update}')
        for limb_model, position in positions_to_update:
            LOGGER.debug('Setting graph_position...')
            LOGGER.debug(f'limb_model: {limb_model}')
            LOGGER.debug(f'position: {position}')

            parent_limb_model = limb_model.get_parent()
            LOGGER.debug(f'parent_pymel_limb: {parent_limb_model}')
            if parent_limb_model is None:
                parent_position = (0, 0)
            else:
                parent_position = parent_limb_model.graph_position.get()
            offset = [p - pp for p, pp in zip(position, parent_position)]

            limb_model.set_locked_attribute(AttributesEnum.GRAPH_POSITION,
                                            (0, 0))
            limb_model.set_locked_attribute(AttributesEnum.GRAPH_OFFSET,
                                            offset)

        self.model.clear_positions_to_update()

    # update methods
    def update_current_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self.view.initialize()
        asset = self.current_asset
        LOGGER.info(f'Current asset is now: {asset.name}')
        # self.view.set_asset_name(asset.name)
        self.draw_asset(asset)

    def fit_view(self):
        """
        Fit the view so that the entire graph is visible.
        """
        self.view.current_graph.fit_view()
        self.set_mode(index)

    def select_limb_from_graph_node(self):
        """
        Select pymel_limbs base on currently selected graph_nodes in the view
        """
        model = self.view.current_graph.model
        selected_limb_models = model.get_selected_limb_models()
        self.asset_controller.select_maya_nodes(selected_limb_models)

    # create methods
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        super(PymonkController, self).create_asset()
        self.update_current_asset_display()

    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        super(PymonkController, self).rename_asset()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        super(PymonkController, self).select_and_apply_preset()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        target_limb_models = self.model.limbs.target_limb_models
        for pymel_limb in target_limb_models:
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
        self.update_current_asset_display()

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        :return:
        :rtype:
        """
        super(PymonkController, self).mirror_asset_limbs()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def delete_asset_limbs(self):
        super(PymonkController, self).delete_asset_limbs()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def set_follower_limbs(self):
        super(PymonkController, self).set_follower_limbs()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def mirror_limb_guides(self):
        LOGGER.debug(f'Mirroring {len(self.model.limbs.target_limb_models)} '
                     f'target limb guides...')
        # custom_shapes = self._get_user_custom_shapes()
        custom_shapes = False
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        for target_limb in self.model.limbs.target_limb_models:
            LOGGER.debug(f'{SPACE}- target_limb guides {target_limb}...')
            self.asset_controller.mirror_limb_guides(
                target_limb, custom_shapes=custom_shapes)

    @undoable
    @notify_user
    def mirror_limb_guides_with_custom_shapes(self):
        LOGGER.debug(f'Mirroring {len(self.model.limbs.target_limb_models)} '
                     f'target limb guides...')
        # custom_shapes = self._get_user_custom_shapes()
        custom_shapes = True
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        for target_limb in self.model.limbs.target_limb_models:
            LOGGER.debug(f'{SPACE}- target_limb guides {target_limb}...')
            self.asset_controller.mirror_limb_guides(
                target_limb, custom_shapes=custom_shapes)

    @undoable
    @notify_user
    def mirror_asset_guides(self):
        root = self.root_limb_model
        asset_depth = self.asset_controller.recursive_get_depth(root)
        LOGGER.debug(f'Mirroring {asset_depth} limbs...')
        self.asset_controller.recursive_mirror_limb_guides(
            root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
            custom_shapes=False)

    @undoable
    @notify_user
    def mirror_asset_guides_with_custom_shapes(self):
        root = self.root_limb_model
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
        self.update_current_asset_display()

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
        self.update_current_asset_display()

    @undoable
    @notify_user
    def add_child_limb_on_hovered(self):
        """
        Create a new limb and add it as a child of hovered limb, then update
        graph view asset display.
        """
        super(PymonkController, self).add_child_limb_on_hovered()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        super(PymonkController, self).parent_selected_limbs()
        self.update_current_asset_display()

    def delete_hovered_limb(self):
        """
        Delete all targeted pymel limbs and update graph view display
        :return:
        :rtype:
        """
        super(PymonkController, self).delete_target_limb_model()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def set_limb_model_attributes(self, node):
        """
        Display a window to modify settable PymelLimb attributes and update
        graph view asset display.
        """
        model = self.view.current_graph.model
        limb_model = model.get_limb_model_from_node(node)

        limb_type_dialog = SetParametersDialog()
        limb_type_dialog.set_model(model)
        limb_type_dialog.set_controller(self)
        limb_type_dialog.set_default_values_from_limb_model(limb_model)
        if not limb_type_dialog.exec_():
            raise UserCancelledWarning()

        # pymel_limb.segments.set(self.model_controller.model.user_segments)
        # pymel_limb.ik_fk.set(self.model_controller.model.user_ik_fk)
        # pymel_limb.orient_switch.set(
        #     self.model_controller.model.user_orient_switch)

        limb_model.set_attributes_from_dict(model.user_attributes_dict)
        global_index = limb_model.get_attribute(
            AttributesEnum.GLOBAL_INDEX).get()

        self.asset_controller.rename_existing_pymel_limbs_of_same_type(
            limb_type=limb_model.otherType.get(),
            side=limb_model.get_side_name())

        self.update_current_asset_display()

    def set_mode(self, index):
        mode_label = self.modes[index]
        LOGGER.info(f'Getting {mode_label} mode callback...')
        callback = self.mode_callbacks.get(mode_label)
        LOGGER.info(f'callback: {callback}')
        callback()

    def set_controller(self):
        super(PymonkController, self).set_controller()
        if self.assets:
            self.update_current_asset_display()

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
        LOGGER.info(f'self.root_limb_model: {self.root_limb_model}')
        LOGGER.info(f'self.guides_root_grp: {self.guides_root_grp}')
        LOGGER.info(f'self.system_grp: {self.system_grp}')
        self.hide_items((self.guides_root_grp, self.system_grp))
        self.show_item(self.root_limb_model)
        self.maya_controller.set_maya_to_limbs_mode()

    def set_guides_mode(self):
        self.message('Guides mode')
        self.hide_items((self.root_limb_model, self.system_grp))
        self.show_item(self.guides_root_grp)
        self.maya_controller.set_maya_to_guides_mode()

    def set_animation_mode(self):
        self.message('Animation mode')
        self.hide_items((self.guides_root_grp, self.system_grp))
        self.show_item(self.anim_grp)
        self.maya_controller.set_maya_to_animation_mode()

    def set_root_limb_model_index(self, index):
        self.model.set_root_limb_model_index(index)
        self.update_current_asset_display()
