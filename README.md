---

#### Disclaimer

This repository was developped by the dev team at Supamonks.

The studio is shutting down during the summer of 2026 and, as a last move to give back to the open source community, Supamonks publish its codebase in the hope that it may be useful to anybody who needs it.

It a provided as-is and no support or maintenance will be operated.

---

# Supamonks MayaTools

Supamonks MayaTools is a collection of Python tools for Autodesk Maya, designed to streamline common tasks and improve workflow efficiency.

## Features

- Rigging Dialog: Rigging tools using the smks_core framework.
- Pymonk Dialog: Auto Rigging System using the smks_core framework.

## Installation

1. Clone this repository to your local machine:

   ```bash
   git clone http://supa-git.supamonks.lan/smks/maya_tools.git

## Use

1. Run this script to show the Pycoeur view:

   ```python
   import sys
   import warnings

   smks_path = 'C:\Work\scripts\smks'  # doit contenir le sous dossier 'smks_core'
   maya_tools_path = 'C:\Work\scripts\maya_tools'  # doit contenir le sous dossier 'supa'

   for path in smks_path, maya_tools_path:
      if path not in sys.path:
         sys.path.append(path)
         
   from maya_tools.supa import resources
   from smks_core.src.resources import icons
         
   from maya_tools.supa.lib.py_tools.features.pymonk.model.pymonk_model import PymonkModel
   from maya_tools.supa.lib.py_tools.features.pymonk.view.pycoeur_view import PycoeurView
   from maya_tools.supa.lib.py_tools.features.pymonk.controller.pycoeur_controller import PycoeurGraphController
   from maya_tools.supa.lib.py_tools.qt.exceptions import UserCancelledWarning

   warnings.filterwarnings("ignore", category=UserCancelledWarning)
   model = PymonkModel()
   view = PycoeurView()
   controller = PycoeurGraphController(model=model, view=view)
   controller.set_controller()
   controller.show_view(dockable=True)```

2. Note: 
   - the import commands of both resources and resources.icons might seem uneffective but it actually registers the icons directory for your current Maya session and is mandatory.
   - Please make sur to modify the smks_path and maya_tools_path to suit best your actual installation directory.
