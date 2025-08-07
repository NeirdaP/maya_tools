# ----------------------------------------------------------------------------------------------
#
# extractDeltas.py
# v1.4
#
# extract a modeled corrective shape from a deformed skinned mesh
#
# original c++ extract deltas plugin by James Jacobs
#
# python conversion, improvements and maintenance by Ingo Clemens
# www.braverabbit.com
#
# brave rabbit, Ingo Clemens 2014
#
# versions:
#
# 1.4 - included mel scripts
# 1.3 - improved shape comparison without the need of blendshapes
# 1.2 - added the vertex list flag to work only on a given component list
# 1.1 - optimized performance because it now works on sculpted points only
#         (0.06 - c++ version, 1.88 - version 1.0, 0.14 - version 1.1)
# 1.0 - initial python conversion
#
# ----------------------------------------------------------------------------------------------

# ----------------------------------------------------------------------------------------------
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# ----------------------------------------------------------------------------------------------

# ----------------------------------------------------------------------------------------------
#
#     USE AND MODIFY AT YOUR OWN RISK!!
#
# ----------------------------------------------------------------------------------------------


import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import sys

kPluginCmdName = 'relaxCmd'


# --------------------------------------------------------------------------------
# argument flags
# --------------------------------------------------------------------------------

helpFlag = '-h'
helpFlagLong = '-help'

strengthFlag = '-s'
strengthFlagLong = '-strength'

iterationsFlag = '-i'
iterationsFlagLong = '-iterations'

stepsFlag = '-stp'
stepsFlagLong = '-steps'

boundariesFlag = '-b'
boundariesFlagLong = '-boundaries'

helpText = ''
helpText += '\n Description: Relax a polygon mesh or a selection of vertices.'
helpText += '\n'
helpText += '\n Flags: relaxCmd    -h		-help			<n/a>	This message'
helpText += '\n                    -s		-strength		<float>	The strength of the relax, default value 0.5'
helpText += '\n                    -i		-iterations		<int>	How many iterations for the relax, default value 1'
helpText += '\n                    -stp		-steps			<int>	The number of step in the current iteration, default value 3'
helpText += '\n                    -b		-boundaries		<bool>	If the border edges are process, default value true'
helpText += '\n Usage: Execute the command with the following arguments:'
helpText += '\n Execute: relaxCmd [-s float] [-i float] [-stp int] [-b boolean] [selectionList]'

# --------------------------------------------------------------------------------
# main command
# --------------------------------------------------------------------------------

class RelaxCmd(OpenMayaMPx.MPxCommand):

    def __init__(self):
        OpenMayaMPx.MPxCommand.__init__(self)

        self.strength = .5
        self.iterations = 1
        self.steps = 3
        self.boundaries = True

        self.meshDagPath = None
        self.geometryIt = None
        self.positions = OpenMaya.MPointArray()
        self.relaxPositions = OpenMaya.MPointArray()

    def doIt(self, args):
        """
        Fill the class with all the necessary data
        :param args: Maya MArgList 
        """

        # parse the arguments
        argData = OpenMaya.MArgDatabase(self.syntax(), args)

        # help flag
        if argData.isFlagSet(helpFlag):
            self.setResult(helpText)
            return

        # strength flag
        if argData.isFlagSet(strengthFlag):
            self.strength = argData.flagArgumentDouble(strengthFlag, 0)

        # iterations flag
        if argData.isFlagSet(iterationsFlag):
            self.iterations = argData.flagArgumentDouble(iterationsFlag, 0)

        # steps Flag
        if argData.isFlagSet(stepsFlag):
            self.steps = argData.flagArgumentInt(stepsFlag, 0)

        # boundaries Flag
        if argData.isFlagSet(boundariesFlag):
            self.boundaries = argData.flagArgumentBool()(boundariesFlag, 0)

        # check the selection
        selectionList = OpenMaya.MSelectionList()
        argData.getObjects(selectionList)
        if selectionList.length():
            # vertexComponentIter = OpenMaya.MItSelectionList(selectionList, OpenMaya.MFn.kMeshVertComponent)
            # while not vertexComponentIter.isDone():
            selectionListIt = OpenMaya.MItSelectionList(selectionList)
            while not selectionListIt.isDone():
				dagPath = OpenMaya.MDagPath()
				component = OpenMaya.MObject()
				selectionListIt.getDagPath(dagPath, component)
				print('PartialName: {0}'.format(dagPath.partialPathName()))
				if not component.isNull() and component.hasFn(OpenMaya.MFn.kSingleIndexedComponent):
					singleIndexedComponentFn = OpenMaya.MFnSingleIndexedComponent(component)
					elements = OpenMaya.MIntArray()
					singleIndexedComponentFn.getElements(elements)
					for i in xrange(elements.length()):
						print('\tComponent element:{0}'.format(elements[i]))

				selectionListIt.next()

        return self.redoIt()

    def redoIt(self):
        pass

    def undoIt(self):
        pass

    def isUndoable(self):
        return True


# --------------------------------------------------------------------------------
# define the syntax, needed to make it work with mel and python
# --------------------------------------------------------------------------------

# creator
def cmdCreator():
    return OpenMayaMPx.asMPxPtr(RelaxCmd())

def syntaxCreator():
	"""
	Create the MSyntax object for the command used by maya to parse the command's flags
	"""
	syntax = OpenMaya.MSyntax()
	syntax.addFlag(helpFlag, helpFlagLong)
	syntax.addFlag(strengthFlag, strengthFlagLong, OpenMaya.MSyntax.kDouble)
	syntax.addFlag(iterationsFlag, iterationsFlagLong, OpenMaya.MSyntax.kDouble)
	syntax.addFlag(stepsFlag, stepsFlagLong, OpenMaya.MSyntax.kLong)
	syntax.addFlag(boundariesFlag, boundariesFlagLong, OpenMaya.MSyntax.kBoolean)
	syntax.useSelectionAsDefault(True)
	syntax.setObjectType(OpenMaya.MSyntax.kSelectionList, 0)

	return syntax

# initialization
def initializePlugin(mobject):
    pluginFn = OpenMayaMPx.MFnPlugin(mobject, 'Olivier Georges', '1.0', 'Any')
    try:
        pluginFn.registerCommand(kPluginCmdName, cmdCreator, syntaxCreator)
    except:
        sys.stderr.write('Failed to register command: %s\n' % kPluginCmdName)
        raise

def uninitializePlugin(mobject):
    pluginFn = OpenMayaMPx.MFnPlugin(mobject)
    try:
        pluginFn.deregisterCommand(kPluginCmdName)
    except:
        sys.stderr.write('Failed to unregister command: %s\n' % kPluginCmdName)
        raise

