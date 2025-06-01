"""Rigging_Panel Loader Module."""
import traceback


try:
    from supa.lib.py_tools.features.skinning_panel.api import (
        run_skinning_panel)
    run_skinning_panel()

except Exception as e:
    traceback.print_exc()
