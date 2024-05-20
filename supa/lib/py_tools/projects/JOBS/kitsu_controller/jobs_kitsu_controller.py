from smks_core.pipe.kitsu.config import KitsuKey
from smks_core.pipe.kitsu.controller import KitsuController
from supa.lib.py_tools.projects.JOBS.kitsu_controller.config import (
    Priority, SubDataKey, PROJECT_NAME)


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
