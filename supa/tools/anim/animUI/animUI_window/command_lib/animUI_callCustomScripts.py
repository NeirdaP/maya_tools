# CUSTOM SCRIPTS
exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReversePose.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReversePose.py', 'exec'))
exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReverseSel.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReverseSel.py', 'exec'))
exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/switchIKFK.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/switchIKFK.py', 'exec'))


class callCustScript:
	def __init__(self, choice):
		self.choice = choice
		if   self.choice == 1:
			#print("Mirror Pose")
			mirrorReversePose("mirror")
		elif self.choice == 2:
			#print("Mirror Sel")
			mirrorReverseSel('mirror')
		elif self.choice == 3:
			#print("Reverse Pose")
			mirrorReversePose('flip')
		elif self.choice == 4:
			#print("Reverse Sel")
			mirrorReverseSel('flip')
		elif self.choice == 5:
			switchIKFK().switch()

