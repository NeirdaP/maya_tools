from supa.tools.anim.spl.utilities_lib.commands_utilities.anim_importExport import anim_export, anim_import


class spl_anim():
    def export_anim(self, filePath, timeline):
        exp = anim_export.anim_export(filePath)
        exp.write_anim(isAnim=True, timeline=timeline)

    def import_anim(self, filePath, hierarchie=True, ns=None, timeOffset=0.0, isReverse=False, replaceAnim=False, data_SNR=None):
        imp = anim_import.anim_import(filePath)
        imp.read_anim(hierarchie=hierarchie, timeOffset=timeOffset, reverseAnim=isReverse, replaceAnim=replaceAnim, data_SNR=data_SNR)

    def export_static(self, filePath):
        exp = anim_export.anim_export(filePath)
        exp.write_anim(isStatic=True)

    def import_static(self, filePath, hierarchie=False):
        imp = anim_import.anim_import(filePath)
        imp.read_static(hierarchie=hierarchie)