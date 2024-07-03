from maya import cmds as mc

import pymel.core as pm
from pymel.core.nodetypes import SkinCluster, Transform

from smks_core.exceptions import NoSkinClusterError, MissingInfluencesError

from smks_core.logging import LOGGER, get_
from smks_core.maya.deformers.skin_clusters.get.pymel import (
    get_skin_cluster_config_dict, get_skin_clusters)
from smks_core.maya.naming import get_base_name

from smks_core.maya.deformers.skin_clusters.tools import (
    copy_skin, export_skin_weights_to_file, import_skin_weights_from_file,
    MirrorTuple, _get_dest_skin_cluster,
    create_destination_skin_cluster_from_source, get_geometries_from_items)
from smks_core.maya.deformers.skin_clusters.constants import \
    INFLUENCE_ASSOCIATIONS
from smks_core.maya.deformers.skin_clusters.enums import (SurfaceAssociation,
                                                          InfluenceAssociation)
from smks_core.maya.selection.pymel import get_related_transforms

from smks_core.pymonk.builders.rig_builders.skin_proxy_builder import (
    SkinProxyBuilder)
from smks_core.pymonk.controllers.pymonk_pipe_controller import (
    PymonkPipeController)

from smks_core.python.file_paths import check_file_exists
from smks_core.pipe.file_paths import increment_file_path
from smks_core.python.time import measure_elapsed_time

from smks_core.python.properties import model_property
from supa.lib.py_tools.features.path_manager.xport_path_controller import (
    XportPathController)
from supa.lib.py_tools.features.skinning_panel.dialogs.\
    skin_cluster_selection_dialog import SkinClusterSelectionDialog

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.qt.widgets.create_skin_proxy_widget import (
    SkinProxyNameInputDialog)
from supa.lib.py_tools.features.skinning_panel.dialogs.selection_dialog import(
    SelectionDialog)
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class SkinningPanelController(SkinViewController):
    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = SelectionDialog(len(selected_items))
        user_choice = new_dialog.exec_()
        if not user_choice:
            LOGGER.warning('Aborted by user')
            return False
        else:
            return user_choice

    def __init__(self, model, view):
        super().__init__(model)
        self._view = view

        self.influence_association1 = InfluenceAssociation.LABEL
        self.influence_association2 = InfluenceAssociation.NAME
        self.influence_association3 = InfluenceAssociation.ONE_TO_ONE
        self.surface_association = SurfaceAssociation.CLOSEST_COMPONENT
        self.pre_inter = 0
        self.post_inter = 0

        self.confirm_dialog = None

        self.pipe_controller = PymonkPipeController()

        file_path_widget = self.view.get_file_path_widget()
        self.xport_path_controller = XportPathController(
                self.model, file_path_widget)
        self.xport_path_controller.set_pipe_controller(self.pipe_controller)

        self.view.set_controller(self)
        self.set_surface_association(SurfaceAssociation.CLOSEST_POINT)


    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    source_item = model_property('source_item', None)
    destination_items = model_property('destination_items', None)
    influence_association1 = model_property('influence_association1', None)
    influence_association2 = model_property('influence_association2', None)
    influence_association3 = model_property('influence_association3', None)
    surface_association = model_property('surface_association', None)
    pre_inter = model_property('pre_inter', None)
    post_inter = model_property('post_inter', None)
    skin_cluster_geometry = model_property('skin_cluster_geometry', None)
    default_file_path = model_property('default_file_path', None)

    @property
    def view(self):
        return self._view

    @view.setter
    def view(self, view):
        self._view = view
        self._view.set_controller(self)

    @property
    def scene_type(self):
        return 'skin'

    @property
    def version(self):
        return 'last'

    @property
    def file_path(self):
        return self.default_file_path

    #       __   __   ___
    # |\/| /  \ |  \ |__  |
    # |  | \__/ |__/ |___ |___

    #         ___
    # \  / | |__  |  |
    #  \/  | |___ |/\|
    @property
    def file_export_path(self):
        if self.view.increment:
            return increment_file_path(self.file_path)
        else:
            return self.file_path

    @property
    def influence_association(self):
        return tuple([_ for _ in (self.influence_association1,
                                  self.influence_association2,
                                  self.influence_association3) if _])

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
        skinned, non_skinned = cls.sort_skinned_and_non_skinned_items(items)
        if non_skinned:
            message = 'not deformed by any skinCluster.'
            if len(items) == len(non_skinned):
                if len(items) == 1:
                    raise NoSkinClusterError(f'\'{items[0]}\' is {message}')
                else:
                    raise NoSkinClusterError(f'items are {message}')

            message = f'{message}\nDo you want to ignore'
            if len(items) > 1:
                message = f'{len(non_skinned)}/{len(items)} items are ' \
                          f'{message} then?'
            else:
                message = f'\'{items[0]}\' is {message} it?'
            confirm_dialog = ConfirmDialog(message)
            if not confirm_dialog.exec_():
                raise RuntimeError('Operation cancelled. :)')

        return skinned

    def set_surface_association(self, text):
        self.surface_association = text

    #         ___
    # \  / | |__  |  |
    #  \/  | |___ |/\|
    def set_influence_association1(self, index):
        self.influence_association1 = INFLUENCE_ASSOCIATIONS[index]

    def set_influence_association2(self, index):
        self.influence_association2 = INFLUENCE_ASSOCIATIONS[index]

    def set_influence_association3(self, index):
        self.influence_association3 = INFLUENCE_ASSOCIATIONS[index]

    @notify_user
    def create_skin_proxy(self):
        """Create a skin proxy from the selected joints."""
        selected_items = self.selected_items
        plural = 's' * (len(selected_items) > 1)

        name = get_base_name(selected_items[0])
        my_instance = SkinProxyNameInputDialog(name)
        if my_instance.exec_():
            for pymel_limb in self.selected_limb_models:
                limb_settings = self.get_limb_settings_from_pymel_limb(
                    pymel_limb)
                skin_proxy_builder = SkinProxyBuilder(pymel_limb, limb_settings)
                skin_proxy_builder.items = pymel_limb.get_connected_elements(
                    'skin_joints')
                skin_proxy_builder.pre_inter = self.pre_inter
                skin_proxy_builder.post_inter = self.post_inter
                skin_proxy_builder.name = my_instance.textValue()

                skin_proxy_builder.build()

    @staticmethod
    def _get_skin_cluster_from_user(
            geometry: Transform,
            skin_clusters: list) -> SkinCluster:
        """
        Ask the user to select a single skin cluster among a list of
        skinCluster nodes.
        Args:
            skin_clusters: list of skinCluster nodes.

        Returns:
            single skinCluster node.

        """
        selection_dialog = SkinClusterSelectionDialog(geometry, skin_clusters)
        LOGGER.info(f'executing dialog: {selection_dialog} ...')

        result = selection_dialog.exec_()
        LOGGER.info(f'result: {result}')
        if result:
            selected_skin_cluster = selection_dialog.selected_skin_cluster
            LOGGER.info(f'selected_skin_cluster: {selected_skin_cluster}')
            return selected_skin_cluster

    def _get_skin_cluster_from_geometry(self, geometry):
        LOGGER.info(f'Getting skin_cluster nodes from geometry: {geometry}...')
        skin_clusters = get_skin_clusters(geometry)
        LOGGER.info(f'{get_(1)}skin_clusters: {skin_clusters}')
        if not skin_clusters:
            raise NoSkinClusterError(f'Expected skinCluster from {geometry}, '
                                     f'got: {skin_clusters}.')
        if len(skin_clusters) == 1:
            return skin_clusters[0]
        else:
            return self._get_skin_cluster_from_user(geometry, skin_clusters)

    def _get_dest_skin_cluster_from_geometry(self, geometry):
        try:
            return self._get_skin_cluster_from_geometry(geometry)
        except NoSkinClusterError as e:
            LOGGER.warning(str(e))
            return None

    def _skin_action(self, mirror: MirrorTuple=None):
        selected_deformables = self.selected_deformables
        destination_geometries = selected_deformables[:-1]
        source_geo = selected_deformables[-1]
        # source_skin_cluster = self._get_skin_cluster_from_geometry(source_geo)
        source_skin_cluster = self.source_skin_cluster
        LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')

        for destination_geo in destination_geometries:
            dest_skin_cluster = self._get_dest_skin_cluster_from_geometry(
                    destination_geo)
            if dest_skin_cluster is None:
                config_dict = get_skin_cluster_config_dict(
                        self.source_skin_cluster, mirror)

                dest_skin_cluster = _get_dest_skin_cluster(
                        self.destination_geo, config_dict)
            LOGGER.info(f'{get_(1)}dest_skin_cluster: {dest_skin_cluster}')

            self.confirm_dialog = ConfirmDialog('You are about to copy skin '
                                                'weights from source '
                                                f'skinCluster:\n'
                                                f'{source_skin_cluster}\nto '
                                                f'destination skinCluster:\n'
                                                f'{dest_skin_cluster}.')
            if self.confirm_dialog.exec_():
                copy_skin(source_skin_cluster,
                          dest_skin_cluster,
                          mirror=mirror,
                          surface_association=self.surface_association,
                          influence_association=self.influence_association)

    def copy_skin(self):
        """
        Copy Skin.

        Select destination items and a source item last.
        """
        LOGGER.info('running copy_skin...')
        self._skin_action(mirror=None)

    def _mirror_skin(self):
        """
        Mirror Skin.

        Select destination items and a source item last.
        """
        self._skin_action(mirror=self._get_mirror())

    @notify_user
    def set_skin_cluster_geometry(self, geometry):
        """Get skin file path for export."""
        self.skin_cluster_geometry = geometry
        LOGGER.info(f'geometry: {geometry}')
        assert geometry, (f'Expected geometry, got: {geometry} of type: '
                          f'{type(geometry)}.')
        self.xport_path_controller.set_skin_cluster_geometry(geometry)

    @notify_user
    def import_skin(self):
        """
        Import skin weights from Json file located at "Import / Export file
        path" onto selected "Single Item" deformer history. A skinCluster node
        will be created for it if none deforms it yet.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        _remap_dict = None
        item = self.skin_cluster_geometry
        file_path = self.file_path
        try:
            assert pm.PyNode(item)
            LOGGER.info(f'item: {item}')
            LOGGER.info(f'file_path: {file_path}')
            LOGGER.info(f'remap_dict: {None}')
            import_skin_weights_from_file(item, file_path, remap_dict=None)
        except MissingInfluencesError as e:
            _remap_dict = self._remap_missing_influences(e)
            LOGGER.info(f'_remap_dict: {_remap_dict}')
            if not _remap_dict:
                LOGGER.error(f'Expected a remap_dict for missing influences, '
                             f'got: {_remap_dict}')
                return e

            LOGGER.info(f'_remap_dict: {_remap_dict}')
            import_skin_weights_from_file(item=item, file_path=file_path,
                                          remap_dict=_remap_dict)


    @notify_user
    @measure_elapsed_time
    def export_skin(self):
        """
        Export skin Weights into a Json file at given Import / Export file path
        file path may be incremented if "Incremental Export" is checked.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        skin_cluster_geometry = self.skin_cluster_geometry
        skin_cluster_geometries = (skin_cluster_geometry, )
        if check_file_exists(self.file_export_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            self.confirm_dialog = ConfirmDialog(message)
            if not self.confirm_dialog.exec_():
                raise RuntimeError('Export aborted by user.')

        export_skin_weights_to_file(self.skinned_item, self.file_export_path)

        self.select_items(skin_cluster_geometries)
        self.set_skin_cluster_geometry(skin_cluster_geometry)
        LOGGER.info('Successfully exported skin.')

    @notify_user
    def copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        source_skin_cluster = self.selected_source_skin_cluster
        dest_skin_cluster = self.selected_destination_skin_cluster
        source_item = self.source_item
        dest_items = self.destination_items
        assert source_skin_cluster, (f'Expected source_skin_cluster, got: '
                                     f'{source_skin_cluster}')
        assert source_item, f'Expected self.source_item, got: {source_item}'
        assert dest_items, f'Expected dest_items, got: {dest_items}'

        destination_geos = get_geometries_from_items(dest_items)

        for geo, components in destination_geos.items():
            try:
                copy_skin(source_skin_cluster, dest_skin_cluster, source_item,
                          component_selection=components)
            except NoSkinClusterError as e:
                LOGGER.warning(str(e))
                confirm_dialog = ConfirmDialog(
                    f'{e}\nWould you like to create '
                    f'one automatically?')
                if confirm_dialog.exec_():
                    skin_cluster = create_destination_skin_cluster_from_source(
                            source_skin_cluster, geo)
                    self.selected_destination_skin_cluster = skin_cluster

    def _export_skin(self, file_path=None):
        item = self.deformable_item
        if not file_path:
            file_path = self.file_path
        export_skin_weights_to_file(item, file_path)

        return True

    def _run_export_skin(self):
        """Export skin weights."""
        # file_path = self._get_file_path()
        if check_file_exists(self.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            self.confirm_dialog = ConfirmDialog(message)
            confirm_export = self.confirm_dialog.exec_()
            if not confirm_export:
                LOGGER.warning('Export cancelled.')
                return False

        mc.evalDeferred(self._export_skin)

    def _import_skin(self, file_path=None):
        """Import Skin Weights."""
        if not file_path:
            file_path = self.file_path
        import_skin_weights_from_file(self.deformable_item, file_path)

    def _restore_skin(self, file_path=None):
        """Apply skin data from selected skin backup null item."""
        if not file_path:
            file_path = self.file_path
        import_skin_weights_from_file(self.deformable_item, file_path)

    def copy_skin_from_proxy(self, source_skin_proxy,
                             mirror: MirrorTuple=None):
        assert isinstance(source_skin_proxy, pm.nt.Transform), (
            f'Expected a transform node, got: {source_skin_proxy}')
        selected_deformables = self.selected_deformables

        for destination_geo in selected_deformables:
            LOGGER.info(f'Copying skin weights from {source_skin_proxy} to '
                        f'{destination_geo}...')
            copy_skin(source_geo=source_skin_proxy,
                      destination_geo=destination_geo,
                      mirror=mirror,
                      surface_association=self.surface_association,
                      influence_association=self.influence_association)

    def set_source_item(self, item):
        self.source_item = item

    def set_destination_items(self, items):
        self.destination_items = items

    @notify_user
    def export_skin_weights_from_selected(self):
        super().export_skin_weights_from_selected()

    @notify_user
    def import_skin_weight_on_selected(self):
        super().import_skin_weight_on_selected()

    def get_color_from_path(self, *args, **kwargs) -> tuple:
        return self.xport_path_controller.get_color_from_path(*args,
                                                              **kwargs)

    def reset(self):
        return self.xport_path_controller.reset()

    def browse(self):
        return self.xport_path_controller.browse()

    def set_source_geometry_from_selection(self):
        deformable = self.selected_deformable
        self.set_source_geometry(deformable,
                                 self.view.source_skin_cluster_widget)
        self.set_source_item(deformable)

    def set_destination_geometry_from_selection(self):
        destination_items = self.selected_items
        geometries = get_related_transforms(destination_items)
        amount = len(geometries)
        assert amount == 1, f'Expected exactly 1 geometry, got: {amount}'
        geometry = geometries[0]
        self.set_destination_geometry(geometry,
                                      self.view.dest_skin_cluster_widget)
        self.set_destination_items(destination_items)
