from maya import cmds as mc

from smks_core.logging import LOGGER

from smks_core.pipe import path_tools
from smks_core.pipe import skinning as pipe_skin
from smks_core.pipe import versioning
from smks_core.rigging.pymonk.maya_limb.pymonk_maya_controller \
    import PymonkMayaController
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.\
    skin_proxy_builder import SkinProxyBuilder
from smks_core.rigging.skinning import INFLUENCE_ASSOCIATIONS, copy_skin, \
    InfluenceAssociationsEnum, SurfaceAssociationsEnum

from smks_core.utils.maya import exceptions
from smks_core.utils.maya.skinning.get import get_skin_cluster
from smks_core.utils.python.properties import model_property

from smks_core.rigging import skinning as rig_skin

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt.widgets import skinning_widget

from . import skin_view as view
from . import skin_dialogs as dialogs

from smks_core.pipe import tools
from smks_core.utils.maya import selection
from smks_core.rigging import skinning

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
        self._model = model
        self.influence_association1 = InfluenceAssociationsEnum.LABEL
        self.influence_association2 = InfluenceAssociationsEnum.NAME
        self.influence_association3 = InfluenceAssociationsEnum.ONE_TO_ONE
        self.surface_association = SurfaceAssociationsEnum.CLOSEST_COMPONENT
        self.pre_inter = 0
        self.post_inter = 0

        self.confirm_dialog = None

        self.view = view.View()
        self.view.set_controller(self)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    deformable_items = model_property('deformable_items', None)
    source_item = model_property('source_item', None)
    destination_items = model_property('destination_items', None)
    influence_association1 = model_property('influence_association1', None)
    influence_association2 = model_property('influence_association2', None)
    influence_association3 = model_property('influence_association3', None)
    surface_association = model_property('surface_association', None)
    pre_inter = model_property('pre_inter', None)
    post_inter = model_property('post_inter', None)

    @property
    def model(self):
        return self._model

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
    def influence_association(self):
        return [_ for _ in (self.influence_association1,
                            self.influence_association2,
                            self.influence_association3) if _]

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

    def set_surface_association(self, text):
        self.surface_association = text
        LOGGER.info(f'self.surface_association: {self.surface_association}')

    #         ___
    # \  / | |__  |  |
    #  \/  | |___ |/\|
    def show(self):
        self.view.show()
        self.view.initialize()

    def set_influence_association1(self, index):
        self.influence_association1 = INFLUENCE_ASSOCIATIONS[index]
        LOGGER.info(f'self.influence_association1: '
                    f'{self.influence_association1}')
        LOGGER.info(f'self.influence_association: {self.influence_association}')

    def set_influence_association2(self, index):
        self.influence_association2 = INFLUENCE_ASSOCIATIONS[index]
        LOGGER.info(f'self.influence_association2: '
                    f'{self.influence_association2}')
        LOGGER.info(f'self.influence_association: {self.influence_association}')

    def set_influence_association3(self, index):
        self.influence_association3 = INFLUENCE_ASSOCIATIONS[index]
        LOGGER.info(f'self.influence_association3: '
                    f'{self.influence_association3}')
        LOGGER.info(f'self.influence_association: {self.influence_association}')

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

    def _skin_action(self, mirror):
        selected_deformables = self.selected_deformables
        destination_geometries = selected_deformables[:-1]
        source_geo = selected_deformables[-1]
        LOGGER.debug(f'destination_geometries ({len(destination_geometries)}): '
                     f'{destination_geometries}')
        LOGGER.debug(f'source_geo: {source_geo}')

        for destination_geo in destination_geometries:
            LOGGER.debug(f'destination_geo: {destination_geo}')
            copy_skin(source_geo=source_geo, destination_geo=destination_geo,
                      mirror=mirror,
                      surface_association=self.surface_association,
                      influence_association=self.influence_association)

    def copy_skin(self):
        """
        Copy Skin.

        Select destination items and a source item last.
        """
        self._skin_action(mirror=None)

    def _mirror_skin(self):
        """
        Mirror Skin.

        Select destination items and a source item last.
        """
        self._skin_action(mirror=self._get_mirror())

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
    def copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        skinning.copy_skin_vertices(self.source_item, self.destination_items)

    def _export_skin(self):
        LOGGER.debug('_export_skin...')

        skinning.export_skin(
            self.deformable_item,
            self._get_file_path(), progress_dialog=self.progress_dialog)
        LOGGER.debug('Export Done.')
        return True

    def _run_export_skin(self):
        """Export skin weights."""
        # file_path = self._get_file_path()
        LOGGER.debug(
            'Exporting Skin to self.file_path: {}'.format(self.file_path))

        if tools.check_file_exists(self.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            self.confirm_dialog = smart_dialogs.ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                LOGGER.warning('Export cancelled.')
                return False

        mc.evalDeferred(self._export_skin)

    def _import_skin(self):
        """Import Skin Weights."""
        skinning.import_skin(self.deformable_item, self.file_path)

    def _restore_skin(self):
        """Apply skin data from selected skin backup null item."""
        selected_transforms = selection.get_selected_transforms()
        skinning.restore_skin(geometry=self.deformable_item,
                              skin_backup=selected_transforms[0])

    def set_source_item(self, items):
        amounts = len(items)
        if amounts > 1:
            raise IndexError(f'Expected a single item, got {amounts}')
        self.source_item = items[0]
        LOGGER.info(f'self.source_item: {self.source_item}')

    def set_destination_items(self, items):
        self.destination_items = items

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
