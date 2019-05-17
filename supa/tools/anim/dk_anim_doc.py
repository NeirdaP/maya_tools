DOC = \
"""
//dkAnim.mel v .96
//Written by Daniel Kramer
//daniel@visionart.com
//June 11 2000

//v .1 - Inital Release
//v .2 - fixed bugs with breakdown keys
//v .3 - Added prompt for overwriting files
//v .4 - Found a bug in Maya that was causing some of the tangents to read in wrong.. 
//	 simply excecuting that tangent command twice seems to do the trick.
//v .5 - dkAnim no longer stores setDriven key relationships.. it wasn't ment to catch them
// 	 and was basically empty useless info in the file.
//v .6 - Now dkAnim saves unkeyed attributes for the nodes.  You can choose to read them or not by 
//	 checking "Load Un-Keyed Attributes"
//     - Fixed bug where node names with a "." in them weren't handled correctly
//v .7 - Re-designed UI to make it a bit clearer.
//     - Removed "Save Explicit Node Paths" from writer.. this is now always done
//     - Added "Load Explicit Node Paths" to reader.. this way the full path is always
//	 saved in the file and you can choose to use them or not at read time
//     - Fixed bug that froze Maya if you selected Search and Replace but the search field was blank
//
//Date - July 9th 2000
//v .8 - Streamlined script procedures a bit to greatly increase speed of both read and write procs.  
//	 Increases in speed are anywhere from 2 to 7 times faster for read and write operations!
//     - Fixed a bug which incorrectly assigned tangents as "fixed" when they were some other type (like "spline").. 
//       The curves ended up looking the same though so it was hard to spot this... hopfully it didn't cause a 
//       loss or curruption of data. This was a bug in the write proc.
//     - Fixed a bug where breakdown keys weren't always assigned correctly.. again this didn't really affect the values
//       of the anim curves at all.. so this shouldn't have caused too much headache. This was a bug in the read proc.
// 
//Date - July 10th 2000
//v .9 - Added "Channel Scope" to read options.  This allows you to selectivly choose channels to import from a .dkanim file
//
//Date - July 11th 2000
//v .95- New channel scope speed improvments on very large .dkanim files.  By hiding and shrinking
//	 The listbox large files load in a ton faster (from 35sec to 7sec in my one test case)
//     - Addition of NT only dialog box for browse button.  Thanks to Cid Newman for adding this
//	 Feature for me since I don't have access to NT Maya.  Apparently this is a better
//	 File browser then the one I was using, but it's only available for NT.
//
//Date - July 21st 2000
//v .96- Apparently attributeQuery mel command doesn't work as expected on character sets.. as a 
//	 result dkAnim was failing to read in animation onto character sets.  This version checks
//	 for the attribute using 'ls' instead and fixes the problem
//     - dkAnim also wrote out channels as "static" when they were being controled
//	 by something other then a channel (like a point constraint).. now it skips 
//	 over those attributes that are controled by other nodes.
/*
----------------------------
ToDo:
----------------------------

I have a few ideas to improve the script, other ideas are welcome:

1) replace, insert, offset options.
2) add a frame range on the read side
3) build a UI to limit which channels are read into a file.  This way if you 
wrote out animation for an entire character you could extract just a few or a 
single channel from that file.
4) probably going to re-structure it slightly so that you don't have to use
the UI for dkAnim at all.. you could just call the read and write procedures
directly.  This would be cool for incorperating dkAnim import/export into
other scripts.



To run type:

dkAnim 

	dkAnim.mel is for Importing or Exporting animation channels in Maya.
I wrote dkAnim out of pure frustration with Maya's Animation Import/Export 
plugin.  Specifically I was transferring animation from a stripped down Fast
Anim file to my full blown Hi-Rez Render file and channels were getting assigned
to the wrong objects in many cases.  Maya's plugin seems to save channels based 
on hierarchy of your nodes, not necessarily node names.  This can be nice but if
your hierarchy changes slightly you may get weird results.. channels getting
assigned to the wrong nodes..etc.  I have also run into files that simply would
not accept the .anim file at all for no reason that I could fathom.

	dkAnim relies on node names to map channels to objects.  This way you 
can be sure that if you save a channel attached to Hip.tx that it will get to
Hip.tx in the destination file.  There are a few options to tweak this which I
will describe below in the ReadOptions Section.

	The other nice feature of dkAnim is that is saves all keyable 
attributes for selected nodes.. not just keyed ones.  So if an animator has 
changed a value of an animation control w/out keying it.. that will get saved 
in the .dkanim file and can optionally be transferred into a new file if you
wish.

	dkAnim saves all features of a keyframe and curve to the file.. so 
tangency, weight, pre-infinity, post-infinity, breakdown state.. etc.. it's all
preserved unlike Maya's plugin which can corrupt or loose your data.

	dkAnim has been tested on a Feature Film production for tranfering 
animation between character files for a farily complex character.  It should be
fairly solid at this point but bugs may show up on different setups.. just 
mail me and I will try and squash them.

	On the bad side.. dkAnim can be slow.  It's much slower then Maya's 
plugin (That's just the nature of a mel script vs. a plugin).  Also reading in 
animation can consume memory which doesn't seem to free.. I'm not sure 
why this is but with very large files this might be an issue.  For me having 
consistant animation transfer is worth these tradeoffs though.

Usege: dkAnim

----------------------------
WriteOptions:
----------------------------

*Type in a path and name of a .dkanim file in the text field.  You can use the
browse button but it has a limitation.. you can't selected a dir name with the
Maya file requester unfortunately.  You could select some other file in the dir
of your choice and then change the name by hand in the text field.

*Save Hierarchy:  
	When checked dkAnim will save channels for the selected nodes
and all nodes below them. If unchecked then only selected node channels will be
saved.  

*Write Anim 
	Write anim to file specified.  This will save all the keyable 
attribues (keyed or not) to a file. For attribues with keyframes all the 
keys are saved for objects scoped.. not just keys in your frame range. 

----------------------------
ReadOptions:
----------------------------

*Warning:
	dkAnim only inserts new keyframes.. so if you want to replace a curve
completely you will first have to delete all the keyframes in your object 
before reading animation onto it.  This is a simple step using the 
Edit->Keys->Delete Keys option in Maya.


*Type in a path and name of a .dkanim file in the text field, or use browse 
button to search for one.

*Use Search and Replace:
	When checked the 2 fields below it are active.  This is used to tweak 
channel names in a saved .dkAnim file.  For example if you saved animation 
on an object named "A_Hip" and you want to read that onto an object named 
"B_Hip" you could type "A_" in the "Search For:" field and "B_" in the
"Replace With:" field.

*Add Prefix:
	This will add whatever you type to the beginning of all node names in 
the saved .dkAnim file.  If you wrote out animation on an object named "Hip" and
you are reading that onto an object named "A_Hip" .. just type A_ in the 
"Add Prefix:" field.  

*Add To Top Nodes Only (prefix option):
	When checked the above prefix will only be added to nodes that are at 
the root of a hierarchy (top most parent).


*Load Explicit Node Paths:
	When a .dkAnim file is saved each node name is long listed.. that means
that the node name contains the full path to that object in it's hierarchy.  
This is done because in Maya it's possible to have 2 nodes with the same name 
as long as they are parented under different objects.  So with this checked 
dkAnim will look for an object with not only the same name.. but parented under
the same nodes.  If you have re-parented your object or changed some of the 
names in the hierarchy to that object then you'll need to uncheck this option. 
If you are sure that you don't have 2 node names that are identical in your file
then it's perfectly safe to uncheck this option.

*Load Un-Keyed Attributes:
	Many times when animating you might set a value of an attribute without
actually keying it..  This happens all the time in fact.  dkAnim actually saves
all of these un-keyed values for your nodes in the .dkAnim file.. if this is 
checked then those values are transferred to the new file.

*Limit Channels to Scope
	This control goes along with the "Define Channel Scope" button.  Point
the readOptions line to a valid .dkanim file and hit the "Define Channel Scope"
button. This will list all channels that exist in the .dkanim file after being
filtered though the various readOptions.  If you don't have 
"Load Un-keyed Attributes" checked then only keyed anim curves will be loaded 
into the channel scope box.  To use the feature make sure to highlight some 
channels and click down the "Limit Channels to Scope" checkbox to activate the
feature.  
	If you update any of the search and replace fields or any other readOption
control you will need to hit "Refresh" in the channel scope window to see the
update. The is an information message that tries to tell you when the channel box is out of
sinc after you change options.  The refresh also tries to keep the same selection you had 
prior to a refresh.. this is handy for clicking off full paths.. selecting the nodes.. then 
clicking full paths back on and retaining the selection.

*Add and Remove Channel Scope
	These are to help you define a channel scope with wildCards.  
"""