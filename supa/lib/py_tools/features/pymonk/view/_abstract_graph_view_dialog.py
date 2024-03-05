from supa.lib.py_tools.features.pymonk.view._abstract_view_dialog import \
    _AbstractViewDialog


class _AbstractGraphViewDialog(_AbstractViewDialog):
    """
    Abstract view dialog.

    This class provides an abstract base class for view dialogs, which are
    responsible for displaying and interacting with Pymonk assets.

    **Attributes:**

    * `_controller` ([`Controller`]): The controller for this dialog.
    * `menu` ([`QMenu`]): The context menu for this dialog.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    dialog.
    * `set_asset_name`(asset_name: str): Sets the asset name for this dialog.
    * `fit_view`(): Fits the view to the current asset.
    * `place_and_open_context_menu`(menu: `QMenu`): Places and opens the
    context menu for this dialog.
    """

    # Make this unique enough if using it to clear previous instance!
    ui_name = '_abstract_graph_view_dialog'
    icon_name = 'pymonk_yellow'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def limbs_graph(self):
        return self.asset_edit_widget.limbs_graph

    @property
    def guides_graph(self):
        return self.asset_edit_widget.guides_graph

    @property
    def anim_picker_graph(self):
        return self.asset_edit_widget.anim_picker_graph

    @property
    def graphs(self):
        return self.asset_edit_widget.graphs

    @property
    def current_graph(self):
        return self.asset_edit_widget.current_graph

    def initialize(self):
        """Update character instances combo box."""
        self.asset_edit_widget.initialize()

    def get_limb_loc_from_node(self, *args, **kwargs):
        return self.asset_edit_widget.get_limb_loc_from_node(*args, **kwargs)

    def set_controller(self, _controller):
        super().set_controller(_controller)
        controller = self.controller

        self.refresh_button.subscribe(controller.update_current_asset_display)
        self.fit_view_button.subscribe(controller.fit_view)
        self.set_background_button.subscribe(controller.set_background_path)
        self.set_patch_button.subscribe(controller.set_patch_file_path)
        self.asset_edit_widget.set_controller(controller)
