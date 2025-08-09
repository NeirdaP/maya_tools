from maya_tools.supa.lib.py_tools.spl import parameters
from maya_tools.supa.lib.py_tools.spl import anim_export
from maya_tools.supa.lib.py_tools.spl import anim_import

# reload(anim_export)
# reload(anim_import)

# from spl_window.spl_utilities_lib.parameters import \
# parameters as var
# import sys
# path = var.path_utilities()
# if path not in sys.path:
#     sys.path.append(path)

# import commands_utilities.anim_importExport.anim_export as anim_export
# import commands_utilities.anim_importExport.anim_import as anim_import

var = parameters.Parameters()


class SplAnim():
    def export_anim(self, filePath, timeline):
        exp = anim_export.anim_export(filePath)
        exp.write_anim(isAnim=True, timeline=timeline)

    def import_anim(
            self, filePath, hierarchie=True, ns=None, timeOffset=0.0,
            isReverse=False, replaceAnim=False, data_SNR=None):
        imp = anim_import.anim_import(filePath)
        imp.read_anim(
            hierarchie=hierarchie, timeOffset=timeOffset,
            reverseAnim=isReverse, replaceAnim=replaceAnim, data_SNR=data_SNR)

    def export_static(self, filePath):
        exp = anim_export.anim_export(filePath)
        exp.write_anim(isStatic=True)

    def import_static(self, filePath, hierarchie=False):
        imp = anim_import.anim_import(filePath)
        imp.read_static(hierarchie=hierarchie)
