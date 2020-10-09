################
### Overview ###
################

AnimPolish is a set of deformation tools that can be used on any polygon geometry in Maya 2015+,
whether or not it's animated. Some of the tools can also be used on nurbs curves. The tools are
intended to be used as a final step on finished animation. However, depending on your workflow,
you may still be able to update animation after working in the polish step. Hover over any UI
element to see summarized instructions about each tool.


​
####################
### Installation ###
####################

Installing AnimPolish is extremely simple since it does not use any plug-ins. This also means
you can install at most studios and schools, as well as at home. To install, simply unzip the
download and copy the "js_animPolish" directory into "maya/scripts". The end result should be
"maya/scripts/js_animPolish". The "maya" directory is usually found on your home drive or in
"Documents".

In a fresh Maya session, copy/paste the following code into a Python tab of the script editor
and either run it or middle-mouse drag it to a shelf to make a button:

import js_animPolish.js_animPolish_ui as js_animPolish_ui
reload (js_animPolish_ui)
js_animPolish_ui.ui ()

Or, if you find that you see UI bugs such as double buttons, try the following instead (running
this way will prevent docking):

import js_animPolish.js_animPolish_ui as js_animPolish_ui
reload (js_animPolish_ui)
js_animPolish_ui.ui (None)



##################################
### Note On Shared Directories ###
##################################

Dear TD: If multiple users run this tool from a shared directory, you might want to fill in the
custom "user_data_directory" variable at the top of "js_animPolish_ui.py". I'd recommend writing
some custom code above it to query the current user and concatenate a final path. If you don't,
the "Save/Load Settings" and "Copy/Paste Attrs" tools will end up overwriting eachother between
users.



#############
### Links ###
#############

Documentation:
http://www.joshsobelrigs.com/animpolish-documentation

Check For Updates:
https://www.joshsobelrigs.com/animpolish-updates

Contact:
https://www.joshsobelrigs.com/contact