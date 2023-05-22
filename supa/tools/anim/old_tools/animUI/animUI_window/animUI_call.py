def run():
	from .window_lib.animUI_mainLayout import createWindow
	from .command_lib.animUI_buttonCommands import buttonCommands
	from .command_lib.animUI_prefs import pref

	animUI_allParameters = pref().readAllParameters()
	createWindow().openWin()
	animUI_winState = animUI_allParameters['winState']
	animUI_tweenCB  = animUI_allParameters['tweenCBState']
	buttonCommands().setWindowState(animUI_winState)
	try:
		buttonCommands().setTweenCBState(animUI_tweenCB)
	except:
		pass
