from __future__ import print_function

import os
from pathlib import Path

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.resources import get_paired_icon, NoPairedIconError


def retrieve_icon_name_from_script_path(script_path: Path):
    try:
        return get_paired_icon(script_path)
    except NoPairedIconError as e:
        LOGGER.warning(str(e))

    basename = script_path.stem
    LOGGER.debug(f"Finding icon {basename}")

    try:
        from smks_core.src.resources import get_icon_path_from_name
        if os.path.exists(get_icon_path_from_name(str(basename))):
            return basename
    except ValueError:
        pass
