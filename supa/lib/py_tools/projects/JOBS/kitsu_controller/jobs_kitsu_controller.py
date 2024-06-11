from typing import Any

from smks_core.pipe.kitsu.config import KitsuKey
from smks_core.pipe.kitsu.controller import KitsuController
from supa.lib.py_tools.projects.JOBS.kitsu_controller.config import (
    Priority, SubDataKey, PROJECT_NAME)
from supa.lib.py_tools.projects.JOBS.patches.config import HEELS_PROPS


class JobsKitsuController(KitsuController):
    """
    JOBS project KitsuController subclass.
    Defines JOBS specific ways to get characters, based on the
    valid_priorities property

    Properties:
        - character_priorities: tuple of valid priorities to identify
        characters
        from.
         - characters: list of asset names

    """
    @staticmethod
    def _is_valid_sub_data(asset, key, valid_values):
        return asset[KitsuKey.DATA].get(key) in valid_values

    @classmethod
    def _filter_assets_by_sub_data(
            cls, assets, key: SubDataKey, valid_values: list) -> list:
        """
        Get a list of asset names that have a corresponding sub_data value.
        Especially usefully to identify characters that have a
        specific priority sub data.
        Args:
            key:
            valid_values:

        Returns:
            List of filtered asset names
        """
        return [asset[KitsuKey.NAME] for asset in assets if
                cls._is_valid_sub_data(asset, key, valid_values)]

    def __init__(self):
        super().__init__(project_name=PROJECT_NAME)

    @property
    def character_priorities(self) -> list:
        return [priority.value for priority in Priority]

    @property
    def adult_priorities(self) -> list:
        return [Priority.METIER.value, Priority.SECONDARY.value]

    @property
    def characters(self) -> list:
        """
        On Jobs project, characters can be identified by referring to heir
        priorities that can either be:
         - Priority.CAMARADE
         - Priority.METIER.
         - Priority.SECONDARY
        Returns: list of asset names
        """
        return self._filter_assets_by_sub_data(self.assets,
                                               SubDataKey.PRIORITY,
                                               self.character_priorities)

    def get_asset_sub_data(self, asset_name: str, sub_data: SubDataKey) -> Any:
        """
        Args:
            asset_name: kitsu asset_name
            sub_data: sub data key

        Returns:
            kitsu value stored in the sub_data key, from the dict returned
            by an asset 'data' key
        """
        asset = self.get_asset(asset_name)
        return asset[KitsuKey.DATA].get(sub_data)

    def get_asset_priority(self, asset_name) -> str:
        """
        Args:
            asset_name: kitsu asset name

        Returns:
            priority string value.
        """
        return self.get_asset_sub_data(asset_name, SubDataKey.PRIORITY)

    def get_asset_tags(self, asset_name) -> str:
        """

        Args:
            asset_name: kitsu asset name

        Returns:

        """
        return self.get_asset_sub_data(asset_name, SubDataKey.TAGS)

    def is_adult(self, asset_name: str) -> bool:
        """
        Args:
            asset_name: kitsu asset name

        Returns:
            True if corresponding kitsu asset, is an adult.
        """
        return self.get_asset_priority(asset_name) in self.adult_priorities

    def is_woman(self, asset_name):
        tags = self.get_asset_tags(asset_name)
        if tags is None:
            return False
        return 'Femme' in tags

    def has_eyelashes(self, asset_name):
        return self.is_woman(asset_name)

    def needs_heels_patch(self, asset_name) -> bool:
        """
        Args:
            asset_name: kitsu asset name

        Returns:
            True if corresponding kitsu asset has any high heels prop in its
            casting.
        """
        return any([cast in HEELS_PROPS
                    for cast in self.get_asset_casting(asset_name)])
