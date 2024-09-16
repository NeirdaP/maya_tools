import traceback
from typing import Callable, List

import pymel.core as pm
from pymel.core.nodetypes import Transform, SkinCluster

from smks_core.logging import LOGGER, get_

from smks_core.exceptions import (MissingInfluencesError, NoSkinClusterError,
                                  SelectionError)
from smks_core.maya.controllers.rigging_controller import MayaRiggingController

from smks_core.maya.deformers.skin_clusters.config import MirrorTuple
from smks_core.maya.deformers.skin_clusters.create import create_skin_cluster
from smks_core.maya.deformers.skin_clusters.enums import (SkinClusterArg,
                                                          SurfaceAssociation)
from smks_core.maya.deformers.skin_clusters.get.pymel import (
    get_skin_clusters, get_skin_cluster_config_dict)
from smks_core.maya.deformers.skin_clusters.set.pymel import (
    _add_missing_influences, _update_max_influences_from_config_dict)
from smks_core.maya.deformers.skin_clusters.tools import (
    copy_skin, create_destination_skin_cluster_from_source,
    get_geometries_from_items, make_skin_cluster_unique, restore_skin_clusters)
from smks_core.maya.selection.pymel import get_related_transforms
from smks_core.python.dicts import print_dict
from smks_core.python.object_types import check_type
from smks_core.python.properties import model_property

from supa.lib.py_tools.features.remap_dialog.controller import (
    RemapDialogController)
from supa.lib.py_tools.features.skinning_panel.dialogs.\
    skin_cluster_selection_dialog import SkinClusterSelectionDialog
from supa.lib.py_tools.qt.decorators import notify_user

from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.qt.widgets.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class SkinClusterTuple(object):
    def __init__(self, geometry, skin_clusters, skin_cluster):
        super().__init__()
        self.geometry = geometry
        self.skin_clusters = skin_clusters
        self.skin_cluster = skin_cluster
        self.has_many_skin_clusters = len(skin_clusters) > 1
        self.index = None


class SkinViewController(MayaRiggingController):

    @staticmethod
    def _remap_missing_influences(
            missing_influences_error: MissingInfluencesError) -> dict:
        """
        Cast a RemapDialogController to help user define a remap table
        for missing skinning influences to match missing joints with existing
        joints from the scene through a QDialog.
        Args:
            missing_influences_error: exception instance with a
            missing_influences attribute and a message.

        Returns:
            Remap dict

        Raises:
            MissingInfluencesError: if no remap_dict can be acquired from user.

        """
        missing_influences = missing_influences_error.missing_influences
        remap_controller = RemapDialogController(missing_influences)
        return remap_controller.get_remap_dict_from_user()

    @staticmethod
    def _set_geometry_from_deformable(deformable: Transform,
                                      widget: SkinClusterInputWidget,
                                      callback: Callable) -> List[SkinCluster]:
        """
        Specific controller method for SkinClusterInputWidget that allows to
        fill in the QLineEdit and QComboBox from current selection.
        Args:
            deformable:
            widget: SkinClusterInputWidget instance
            callback: optional callback to connect to the combo_box
        """
        widget.update_selected_geometry(deformable.name())
        skin_clusters = get_skin_clusters(deformable)
        LOGGER.info(f'skin_clusters: {skin_clusters}')
        amount = len(skin_clusters)
        if amount < 2:
            widget.set_combo_box_state(False)
            if amount == 1:
                unique_skin_cluster = skin_clusters[0].name()
                widget.update_selected_skin_cluster(unique_skin_cluster)
        else:
            widget.set_combo_box_state(True)
            skin_cluster_names = [_.name() for _ in skin_clusters]
            widget.update_skin_clusters(skin_cluster_names)
            widget.skin_clusters_combo_box.textActivated.connect(callback)

        LOGGER.info(f'Returning skin_clusters: {skin_clusters}')
        return skin_clusters

    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view

    @property
    def model(self) -> object:
        return self._model

    @property
    def view(self) -> MayaDialog:
        return self._view

    source_item = model_property('source_item', None)
    destination_items = model_property('destination_items', None)
    source_skin_clusters = model_property('source_skin_clusters', None)
    dest_skin_clusters = model_property('dest_skin_clusters', None)
    selected_source_skin_cluster = model_property(
            'selected_source_skin_cluster', None)
    selected_destination_skin_cluster = model_property(
            'selected_destination_skin_cluster', None)

    @property
    def destination_geos(self):
        return get_geometries_from_items(self.destination_items)

    @property
    def destination_geo(self):
        destination_geos = self.destination_geos
        if len(destination_geos) > 1:
            raise SelectionError('Found more than one geometry from '
                                 f'self.destination_items: '
                                 f'{self.destination_items}.')
        elif not destination_geos:
            raise SelectionError('No geometry could be found from '
                                 f'self.destination_items: '
                                 f'{self.destination_items}.')
        geo, components = self.destination_geos.items()
        return geo

    def set_source_item(self, item):
        self.source_item = item

    def _set_selected_source_skin_cluster(self, skin_cluster: str):
        self.selected_source_skin_cluster = skin_cluster
        self.view.source_skin_cluster_widget.update_selected_skin_cluster(
                skin_cluster)

    def _set_selected_destination_skin_cluster(self,
                                               skin_cluster: str):
        LOGGER.info(f'Setting destination skin_cluster...')
        LOGGER.info(f'skin_cluster: {skin_cluster}')
        self.selected_destination_skin_cluster = skin_cluster
        self.view.dest_skin_cluster_widget.update_selected_skin_cluster(
                skin_cluster)
        LOGGER.info(f'self.selected_destination_skin_cluster: '
                    f'{self.selected_destination_skin_cluster}')

    def _set_source_geometry(self, deformable: Transform,
                             widget: SkinClusterInputWidget):
        """
        Use the factorized method set_geometry_from_selection to update the
        view widgets responsible for source_geometry and
        source_skin_clusters, as well as selected_source_skin_cluster,
        if only one source_skin_cluster is found from geometry.
        Args:
            deformable: geometry that can be deformed by a skinCluster.
            widget: QWidget subclass instance of type SkinClusterInputWidget.
        """
        self.source_skin_clusters = self._set_geometry_from_deformable(
                deformable, widget, self._set_selected_source_skin_cluster)
        if len(self.source_skin_clusters) == 1:
            self._set_selected_source_skin_cluster(
                    self.source_skin_clusters[0].nodeName())

    def _set_destination_geometry(self, deformable: Transform,
                                  widget: SkinClusterInputWidget):
        """
        Use the factorized method set_geometry_from_selection to update the
        view widgets responsible for destination_geometry and
        destination_skin_clusters, as well as
        selected_destination_skin_cluster, if only one destination_skin_cluster
        is found from geometry.
        Args:
            deformable: geometry that can be deformed by a skinCluster.
            widget: QWidget subclass instance of type SkinClusterInputWidget.
        """
        skin_clusters = self._set_geometry_from_deformable(
                deformable, widget, self._set_selected_destination_skin_cluster)
        self.dest_skin_clusters = skin_clusters
        if len(self.dest_skin_clusters) == 1:
            self._set_selected_destination_skin_cluster(
                    self.dest_skin_clusters[0].nodeName())

    @staticmethod
    def _prepare_skin_cluster_for_copy_skin(data: SkinClusterTuple) -> int:
        has_many_skin_clusters = len(data.skin_clusters) > 1
        LOGGER.info(f'has_many_skin_clusters: {has_many_skin_clusters}')

        index = None
        if has_many_skin_clusters:
            LOGGER.info(f'Making skinCluster {data.skin_cluster} unique...')
            check_type(data.geometry, Transform)
            check_type(data.skin_cluster, SkinCluster)
            skin_clusters, index = make_skin_cluster_unique(data.geometry,
                                                            data.skin_cluster)
        return index

    @staticmethod
    def _restore_skin_cluster_after_copy_skin(data):
            LOGGER.info(f'Restoring skinCluster {data.skin_cluster}...')
            restore_skin_clusters(data.geometry, data.skin_cluster,
                                  data.skin_clusters, data.index)

    @staticmethod
    def _get_skin_cluster_from_user(geometry: Transform,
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
        result = selection_dialog.exec_()
        if result:
            selected_skin_cluster = selection_dialog.selected_skin_cluster
            return selected_skin_cluster

    # @staticmethod
    # def _get_skin_cluster_from_geometry(geometry):
    #     LOGGER.info(f'Getting skin_cluster nodes from geometry: {geometry}...')
    #     skin_clusters = get_skin_clusters(geometry)
    #     LOGGER.info(f'{get_(1)}skin_clusters: {skin_clusters}')
    #     if not skin_clusters:
    #         raise NoSkinClusterError(f'Expected skinCluster from {geometry}, '
    #                                  f'got: {skin_clusters}.')
    #     if len(skin_clusters) == 1:
    #         return skin_clusters[0]
    #     else:
    #         raise MultipleSkinClustersError('Expected exactly one '
    #                                         'skinCluster node deforming '
    #                                         f'geometry: {geometry}, '
    #                                         f'got: {skin_clusters}')
    #         # return self._get_skin_cluster_from_user(geometry, skin_clusters)

    # def _get_dest_skin_cluster_from_geometry(self, geometry,
    #                                          source_skin_cluster, mirror):
    #     try:
    #         return self._get_skin_cluster_from_geometry(geometry)
    #     except NoSkinClusterError as e:
    #         LOGGER.warning(str(e))
    #         config_dict = get_skin_cluster_config_dict(source_skin_cluster,
    #                                                    mirror)
    #         return get_dest_skin_cluster(geometry, config_dict)

    @staticmethod
    def _update_dest_skin_cluster(skin_cluster, config_dict):
        print_dict(config_dict, 'config_dict')
        _add_missing_influences(skin_cluster,
                                config_dict[SkinClusterArg.INFLUENCE])
        _update_max_influences_from_config_dict(skin_cluster, config_dict)

    def _confirm_skin_cluster_weights_copy(self, source_skin_cluster,
                                           dest_skin_cluster):
        self.confirm_dialog = ConfirmDialog('You are about to copy skin '
                                            'weights from source '
                                            f'skinCluster:\n'
                                            f'{source_skin_cluster}\nto '
                                            f'destination skinCluster:\n'
                                            f'{dest_skin_cluster}.')
        return self.confirm_dialog.exec_()

    def _skin_action(self,
                     source_skin_cluster: SkinCluster,
                     dest_skin_cluster: SkinCluster,
                     source_geo: Transform,
                     destination_geo: Transform,
                     surface_association: SurfaceAssociation,
                     influence_association: tuple,
                     mirror: MirrorTuple=None):
        config_dict = get_skin_cluster_config_dict(source_skin_cluster, mirror)
        if not dest_skin_cluster:
            joints = config_dict.pop(SkinClusterArg.INFLUENCE)
            dest_skin_cluster = create_skin_cluster(destination_geo, joints,
                                                    **config_dict)
            config_dict[SkinClusterArg.INFLUENCE] = joints
        LOGGER.info(f'{get_(1)}dest_skin_cluster: {dest_skin_cluster}')

        if self._confirm_skin_cluster_weights_copy(source_skin_cluster,
                                                   dest_skin_cluster):
            self._update_dest_skin_cluster(dest_skin_cluster, config_dict)

            LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            LOGGER.info(f'surface_association: {surface_association}')
            LOGGER.info(f'surface_association: {influence_association}')
            copy_skin(source_skin_cluster,
                      dest_skin_cluster,
                      source_geo,
                      # destination_geo,
                      mirror=mirror,
                      surface_association=surface_association,
                      influence_association=influence_association)


    def set_source_geometry_from_selection(self):
        deformable = self.selected_deformable
        self._set_source_geometry(deformable,
                                  self.view.source_skin_cluster_widget)
        self.set_source_item(deformable)

    def set_destination_geometry_from_selection(self):
        destination_items = self.selected_items
        geometries = get_related_transforms(destination_items)
        amount = len(geometries)
        if amount == 1:
            self._set_destination_geometry(geometries[0],
                                           self.view.dest_skin_cluster_widget)
            self.destination_items = destination_items
            return

        geometry = geometries[0]
        self._set_destination_geometry(geometry,
                                       self.view.dest_skin_cluster_widget)
        self.destination_items = destination_items

    @notify_user
    def copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        source_item = self.source_item
        source_skin_clusters = self.source_skin_clusters
        source_skin_cluster = pm.PyNode(self.selected_source_skin_cluster)
        dest_items = self.destination_items
        dest_skin_clusters = self.dest_skin_clusters

        dest_skin_cluster = self.selected_destination_skin_cluster
        if dest_skin_cluster:
            dest_skin_cluster = pm.PyNode(dest_skin_cluster)

        assert source_skin_cluster, (f'Expected source_skin_cluster, got: '
                                     f'{source_skin_cluster}')
        assert source_item, f'Expected self.source_item, got: {source_item}'
        assert dest_items, f'Expected dest_items, got: {dest_items}'

        check_type(source_item, Transform)
        check_type(dest_items, list)

        source = SkinClusterTuple(geometry=source_item,
                                  skin_clusters=source_skin_clusters,
                                  skin_cluster=source_skin_cluster)

        source.index = self._prepare_skin_cluster_for_copy_skin(source)

        for geo, components in self.destination_geos.items():
            geometry = pm.PyNode(geo)
            dest = SkinClusterTuple(geometry=geometry,
                                    skin_clusters=dest_skin_clusters,
                                    skin_cluster=dest_skin_cluster)
            dest.index = self._prepare_skin_cluster_for_copy_skin(dest)

            try:
                # copy_skin(source_skin_cluster, dest_skin_cluster, source_item,
                #           component_selection=components)
                self._skin_action(source_skin_cluster, dest_skin_cluster,
                                  source_item, geo)
            except NoSkinClusterError as e:
                LOGGER.warning(str(e))
                confirm_dialog = ConfirmDialog(f'{e}\nWould you like to '
                                               f'create one automatically?')
                if confirm_dialog.exec_():
                    skin_cluster = create_destination_skin_cluster_from_source(
                            source_skin_cluster, geo)
                    self.selected_destination_skin_cluster = skin_cluster
                    copy_skin(source_skin_cluster, skin_cluster, source_item,
                              component_selection=components)
            finally:
                if dest.has_many_skin_clusters:
                    self._restore_skin_cluster_after_copy_skin(dest)

        if source.has_many_skin_clusters:
            self._restore_skin_cluster_after_copy_skin(source)

    def import_skin_weights_on_item(self, skin_data_directory: str, item,
                                    ext: str, remap_dict=None):
        _remap_dict = None
        try:
            self._import_skin_weights_on_item(skin_data_directory, item, ext)
        except MissingInfluencesError as e:
            _remap_dict = self._remap_missing_influences(e)
            if not _remap_dict:
                LOGGER.error(f'Expected a remap_dict for missing influences, '
                             f'got: {_remap_dict}')
                return e

            self._import_skin_weights_on_item(skin_data_directory, item,
                                              ext, remap_dict=_remap_dict)
