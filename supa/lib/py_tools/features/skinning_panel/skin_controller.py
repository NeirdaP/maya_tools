from smks_core.logging import LOGGER

from smks_core.pipe import path_tools
from smks_core.pipe import skinning as pipe_skin
from smks_core.pipe import versioning
from smks_core.rigging.pymonk.maya_limb.pymonk_maya_controller \
    import PymonkMayaController
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.\
    skin_proxy_builder import SkinProxyBuilder

from smks_core.utils.maya import exceptions
from smks_core.utils.maya.skinning.get import get_skin_cluster
from smks_core.utils.python.properties import model_property

from smks_core.rigging import skinning as rig_skin

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt.widgets import skinning_widget

from . import skin_view as view
from . import skin_dialogs as dialogs

from smks_core.utils.maya import naming as maya_name
from ...qt.widgets.skin_proxy_ui import SkinProxyNameInputDialog


class SkinningPanelController(PymonkMayaController):
    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = dialogs.SelectionDialog(len(selected_items))
        user_choice = new_dialog.exec_()
        if not user_choice:
            LOGGER.warning('Aborted by user')
            return False
        else:
            return user_choice

    def __init__(self, model):
        super(SkinningPanelController, self).__init__()
        self.model = model

        self.confirm_dialog = None

        # Update Model --------------------------------------------------------
        extra_models = (skinning_widget.SkinToolsModel, )
        for extra_model in extra_models:
            self.model.extend_model(extra_model())

        self.view = view.View()
        self.view.set_controller(self)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    deformable_items = model_property('deformable_items', None)

    @property
    def scene_type(self):
        return 'skin'

    @property
    def version(self):
        return 'last'

    #       __   __   ___
    # |\/| /  \ |  \ |__  |
    # |  | \__/ |__/ |___ |___
    @property
    def pre_inter(self):
        return self.model.pre_inter

    @property
    def post_inter(self):
        return self.model.post_inter

    @property
    def deformable_item(self):
        return self.deformable_items[0] if self.deformable_items else ''

    @deformable_item.setter
    def deformable_item(self, item_name):
        self.deformable_items = [item_name, ]

    @property
    def selected_skinned_items(self):
        return self.get_only_skinned_items(self.selected_deformables)

    @property
    def skinned_item(self):
        return self.get_only_skinned_items([self.deformable_item, ])[0]

    #         ___
    # \  / | |__  |  |
    #  \/  | |___ |/\|
    @property
    def file_path(self):
        return self.view.file_path

    @property
    def file_export_path(self):
        if self.view.increment:
            return versioning.increment_path(self.file_path)
        else:
            return self.file_path

    @property
    def surface_association(self):
        return self.model.surface_association

    @property
    def influence_association(self):
        return self.model.influence_association

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def is_skinned(item):
        if get_skin_cluster(item) is None:
            raise exceptions.NoSkinClusterError(f'Item \'{item}\' is not '
                                                f'deformed by any skinCluster.')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def get_only_skinned_items(cls, items):
        """
        Filter given items list to return only those who's shapes are directly
        deformed by a skinCluster node.
        :param items: input items list.
        :type items: list
        :return: list of items deformed by a skinCluster.
        :rtype: list
        """
        skinned_items = []
        non_skinned_items = []
        for item in items:
            try:
                cls.is_skinned(item)
                skinned_items.append(item)
            except exceptions.NoSkinClusterError:
                non_skinned_items.append(item)
        if non_skinned_items:
            message = 'not deformed by any skinCluster.'
            if len(items) == len(non_skinned_items):
                if len(items) == 1:
                    raise exceptions.NoSkinClusterError(f'\'{items[0]}\' is '
                                                        f'{message}')
                else:
                    raise exceptions.NoSkinClusterError(f'items are {message}')

            message = f'{message}\nDo you want to ignore'
            if len(items) > 1:
                message = f'{len(non_skinned_items)}/{len(items)} items are ' \
                          f'{message} then?'
            else:
                message = f'\'{items[0]}\' is {message} it?'
            confirm_dialog = smart_dialogs.ConfirmDialog(message)
            if not confirm_dialog.exec_():
                raise RuntimeError('Operation cancelled. :)')

        return skinned_items

    #         ___
    # \  / | |__  |  |
    #  \/  | |___ |/\|
    def show(self):
        self.view.show()
        self.view.initialize()

    @notify_user
    def create_skin_proxy(self):
        """Create a skin proxy from the selected joints."""
        selected_items = self.selected_items
        plural = 's' * (len(selected_items) > 1)
        LOGGER.debug(f'{len(selected_items)} item{plural} selected: '
                     f'{selected_items}')
        LOGGER.debug(f'self.pre_inter: {self.pre_inter}')
        LOGGER.debug(f'self.post_inter: {self.post_inter}')

        name = maya_name.get_base_name(selected_items[0])
        my_instance = SkinProxyNameInputDialog(name)
        if my_instance.exec_():
            for pymel_limb in self.selected_pymel_limbs:
                limb_settings = self.get_limb_settings_from_pymel_limb(
                    pymel_limb)
                skin_proxy_builder = SkinProxyBuilder(pymel_limb, limb_settings)
                skin_proxy_builder.items = pymel_limb.get_connected_elements(
                    'skin_joints')
                skin_proxy_builder.pre_inter = self.pre_inter
                skin_proxy_builder.post_inter = self.post_inter
                skin_proxy_builder.name = my_instance.textValue()

                skin_proxy_builder.build()

    @notify_user
    def update_deformable_item(self):
        """Get skin file path for export."""
        self.deformable_item = self.view.get_deformable_item()
        LOGGER.info(f'self.deformable_item: {self.deformable_item}')
        self.view.set_item(self.deformable_item)

    @notify_user
    def import_skin(self):
        """
        Import skin weights from Json file located at "Import / Export file
        path" onto selected "Single Item" deformer history. A skinCluster node
        will be created for it if none deforms it yet.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        rig_skin.restore_skin(item=self.deformable_item,
                              file_path=self.file_path)

    @notify_user
    def export_skin(self):
        """
        Export skin Weights into a Json file at given Import / Export file path
        file path may be incremented if "Incremental Export" is checked.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        LOGGER.debug(f'Checking if file already exists at path: '
                     f'{self.file_export_path}')
        if path_tools.check_file_exists(self.file_export_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            self.confirm_dialog = smart_dialogs.ConfirmDialog(message)
            if not self.confirm_dialog.exec_():
                raise RuntimeError('Export aborted by user.')

        LOGGER.debug(f'Exporting Skin to file_export_path: '
                     f'{self.file_export_path}')

        skin_backup = rig_skin.export_skin(
            self.skinned_item, self.file_export_path)
        if not skin_backup:
            raise RuntimeError('Export Failed: No Skin Backup created.')

        self.select_items([self.deformable_item])
        self.update_deformable_item()
        LOGGER.info('Successfully exported skin.')

    @notify_user
    def mass_import_skin(self, **kwargs):
        """
        Import skin weights from associated Json files corresponding to all the
        selected deformable items.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        pipe_skin.mass_skin_restore(self.selected_deformables, **kwargs)

    @notify_user
    def mass_export_skin(self):
        """
        Export skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        pipe_skin.mass_skin_export(self.selected_skinned_items)
        self.select_items(self.selected_deformables)
        LOGGER.info('Successfully exported skin.')
