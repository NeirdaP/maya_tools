## CUSTOM SCRIPTS
#exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReversePose.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReversePose.py', 'exec'))
#exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReverseSel.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReverseSel.py', 'exec'))
#exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/switchIKFK.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/switchIKFK.py', 'exec'))

from supa.lib.py_tools._archive.cgirard_utilities.mirrorReverse_pose import mirrorReverse_pose
from supa.tools.anim.spl.utilities_lib.commands_utilities.switchIKFK import switchIKFK
from supa.tools.anim.spl.utilities_lib.commands_utilities.mirrorReverse.mirrorReverse_selection import mirrorReverse_selection

class callCustScript:
	def __init__(self, choice):
		self.choice = choice
		if   self.choice == 1:
			#print "Mirror Pose"
			#mirrorReversePose("mirror")
			mirrorReverse_pose().mirrorReverse(False, True, False)
		elif self.choice == 2:
			#print "Mirror Sel"
			#mirrorReverseSel('mirror')
			mirrorReverse_selection(True, False)
		elif self.choice == 3:
			#print "Reverse Pose"
			#mirrorReversePose('flip')
			mirrorReverse_pose().mirrorReverse(True, False, False)
		elif self.choice == 4:
			#print "Reverse Sel"
			#mirrorReverseSel('flip')
			mirrorReverse_selection(False, True)
		elif self.choice == 5:
			switchIKFK().switch()

