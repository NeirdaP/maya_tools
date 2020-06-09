# coding: utf8

# Copyright (c) 2016-2020 Karlab
# This file is part of "Karlab Lib", Python Maya library and covered by the MIT License.


from __future__ import unicode_literals

"""
Lib to query and manage geometry.

- Source geometry can be polygon mesh, nurbs curves and nurbs surfaces.
"""


from maya import cmds


__author__ = 'Karlab'
__contact__ = 'contact@karlab.fr'
__copyright__ = 'Copyright 2016-2020, Karlab'
__license__ = 'MIT'


# -----------------------------------------------------------------------------
# Geom functions
# -----------------------------------------------------------------------------

def getLastShapeOrig(src_geo):
    """
    Return the last shape orig of the given geometry (the deeper in history).

    @param src_geo : geometry (tansform or shape)
    @return : last shapeOrig name
    """
    # check arguments
    try:
        srcShape = cmds.filterExpand(src_geo, fp=True, sm=[9, 10, 12])[0]
        len(srcShape)
    except TypeError:
        cmds.warning('#! [WARN] [getLastShapeOrig] : Please give an existing Source Geometry !')
        return None
    except:
        raise

    # get the destination's shapeOrig (last connected one) and connect source.out > destShapeOrig.in
    srcPar = cmds.listRelatives(srcShape, pa=True, p=True)[0]
    # all geom's shapeOrigs (even floating/non-connected ones)
    shapeOrigs = cmds.ls(srcPar, dag=True, io=True, type='shape')
    # all shapeOrigs connected in geom's history
    # ordered from closest to final shape first (upstream) to deepest (most downstream)
    histOrigs = cmds.ls(cmds.listHistory(srcPar, breadthFirst=True), io=True, type='shape')

    if not len(shapeOrigs) or not len(histOrigs):
        return None

    # Get shapeOrigs that are : from the geom + connected in history
    # cmds.select(histOrigs, r=True)
    # geomHistOrigs = cmds.ls(shapeOrigs, sl=True, io=True, type='shape')
    geomHistOrigs = [shp for shp in histOrigs if shp in shapeOrigs]

    # Get last shapeOrig in case of multi-shapes
    lastOrig = geomHistOrigs[-1]

    inAttr = '.create'
    if cmds.objectType(lastOrig) == 'mesh':
        inAttr = '.inMesh'

    if cmds.connectionInfo((lastOrig + inAttr), isDestination=True):
        msg = "#! [getLastShapeOrig] : "
        msg += "The shapeOrig [" + lastOrig + "] has an incoming connection !"
        msg += " >> Skipping... (You'd rather update that incoming source) "
        cmds.warning(msg)

    return lastOrig


def updateGeomTopo(new_topo, geom_to_upd, keep_con=False):
    """
    Update a geometry's topology with a new one.

    - update via an 'outMesh/inMesh' like connection

    @param new_topo     : geom having the new topology
    @param geom_to_upd  : geom that will be updated (having the old topo)
    @param keep_con     : keep the 'out/in' connection between the 2 geometries, False by default.
    """
    # check selection
    srcGeoInfo = GeomInfo(new_topo)
    destGeoInfo = GeomInfo(geom_to_upd)

    srcTrsf = srcGeoInfo.trsf
    dstTrsf = destGeoInfo.trsf

    if not srcTrsf or not dstTrsf:
        return

    # check source/dest type
    srcType = srcGeoInfo.type
    dstType = destGeoInfo.type

    if not srcType == dstType:
        msg = '#! [WARN] [updateGeomTopo] : '
        cmds.warning(msg + 'Source and destination objects must have the same type !')
        return

    # define out connection depending on object type
    outSourcePlug = (srcTrsf + srcGeoInfo.outAttr)

    # get the destination's shapeOrig (last connected one)
    dstOrig = destGeoInfo.shpOrig

    # connect source.out > destShapeOrig.in
    if dstOrig:
        # skip if shapeOrig has an incoming connection
        if destGeoInfo.shpOrigIsConn:
            return

        # define in connection depending on object type
        inDestPlug = (dstOrig + destGeoInfo.inAttr)

        # freeze destination's vtx values to avoid offsets
        if dstType == "mesh" and not destGeoInfo.shpOrigIsRef:
            cmds.setAttr((dstOrig + ".intermediateObject"), 0)
            # NOTE : using this rather than polyCollapseTweaks() to ensure an undoable out/in connection
            cmds.polyNormal(dstOrig, normalMode=2, userNormalMode=0, ch=True)
            cmds.delete(dstOrig, ch=True)
            cmds.setAttr((dstOrig + ".intermediateObject"), 1)

        # connect in/out plugs (source > destShapeOrig)
        cmds.connectAttr(outSourcePlug, inDestPlug, f=True)
        cmds.getAttr((dstOrig + destGeoInfo.outAttr), silent=True)  # forces evaluation

        # disconnect in/out plugs depending on keep_con option
        if not keep_con:
            cmds.disconnectAttr(outSourcePlug, inDestPlug)
    else:
        # if NO history, backup shading assignment before connecting out/inMesh
        #    >> a direct out/in connection would break the group parts & the shading
        dstShp = destGeoInfo.shp

        # define in connection depending on object type
        inDestPlug = (dstShp + destGeoInfo.inAttr)

        # Freeze destination's vtx values to avoid offsets
        if dstType == "mesh" and not destGeoInfo.shpIsRef:
            # NOTE : using this rather than polyCollapseTweaks() to ensure an undoable out/in connection
            cmds.polyNormal(dstShp, normalMode=2, userNormalMode=0, ch=True)
            cmds.delete(dstShp, ch=True)
            cmds.removeMultiInstance(dstShp + '.pnts[0]')

        # Backup shading assignement (if there's one) in a temp obj
        shaders = set(cmds.listSets(object=dstShp, ets=True, type=1) or [])
        shdsSize = len(shaders)

        # multiple shaders case
        if shdsSize > 1:
            tmpPXY = cmds.duplicate(dstShp, renameChildren=True, returnRootsOnly=True)[0]
            tmpPXYShp = cmds.filterExpand(tmpPXY, fp=True, sm=[9, 10, 12])[0]

        # Connect in/out plugs (source > destShapeOrig)
        cmds.connectAttr(outSourcePlug, inDestPlug, f=True)
        cmds.getAttr((dstShp + destGeoInfo.outAttr), silent=True)  # forces evaluation

        # Disconnect in/out plugs depending on keep_con option
        if not keep_con:
            cmds.disconnectAttr(outSourcePlug, inDestPlug)

        # Restore shading assignment
        if shdsSize == 1:
            cmds.sets(dstShp, e=True, forceElement=list(shaders)[0])
        elif shdsSize > 1 and dstType == 'mesh':
            cmds.transferShadingSets(tmpPXYShp, dstShp, sampleSpace=1)
            cmds.getAttr((dstShp + destGeoInfo.outAttr), silent=True)  # forces evaluation
            cmds.delete(tmpPXY)
        elif shdsSize > 1:
            cmds.sets(dstShp, e=True, forceElement=list(shaders)[0])

    # return all updated objects
    cmds.select(dstTrsf)
    return dstTrsf


# -----------------------------------------------------------------------------
# Geom Class
# -----------------------------------------------------------------------------

class GeomInfo(object):
    """
    Gives information on Geometry.

    - Geom type
    - Reference status
    - Components type and total number
    """

    VALID_TYPES = ['mesh', 'nurbsCurve', 'nurbsSurface']

    ###########################################
    # - Init procs
    ###########################################

    def __init__(self, src_geo=None):
        """
        Init an empty class, and fill in source geometry if given by user.

        @param src_geo  : geometry (tansform or shape)
        """
        # define vars
        self.trsf = src_geo
        self.shp = src_geo

    def __repr__(self):
        """Print Geom class attributes."""
        txt = ''
        txt += '\n# #############################'
        txt += '\n# - Geometry Infos :'
        txt += '\n# #############################'
        txt += '\n'
        txt += '\n - trsf          : {}'.format(self.trsf)
        txt += '\n - shp           : {}'.format(self.shp)
        txt += '\n - firstParent   : {}'.format(self.firstParent)
        txt += '\n - shpOrig       : {}'.format(self.shpOrig)
        txt += '\n - type          : {}'.format(self.type)
        txt += '\n - isValid       : {}'.format(self.isValid)
        txt += '\n - isRef         : {}'.format(self.isRef)
        txt += '\n - shpIsRef      : {}'.format(self.shpIsRef)
        txt += '\n - shpOrigIsRef  : {}'.format(self.shpOrigIsRef)
        txt += '\n - shpOrigIsConn : {}'.format(self.shpOrigIsConn)
        txt += '\n - inAttr        : {}'.format(self.inAttr)
        txt += '\n - outAttr       : {}'.format(self.outAttr)
        txt += '\n - outWAttr      : {}'.format(self.outWAttr)
        txt += '\n - compPat       : {}'.format(self.compPat)
        txt += '\n - compNum       : {}'.format(self.geoCompNum)
        txt += '\n'

        return txt

    @property
    def trsf(self):
        """Return geometry transform."""
        return self._trsf

    @trsf.setter
    def trsf(self, src_geo):
        """Check that given object is a valid geometry, and store it's transform."""
        # check that input object is a geometry
        try:
            self._trsf = cmds.filterExpand(src_geo, fp=False, sm=[9, 10, 12])[0]
            len(self._trsf)
        except TypeError:
            self._trsf = None
        except:
            raise

    @property
    def shp(self):
        """Return geometry 'final' or downstream shape."""
        return self._shp

    @shp.setter
    def shp(self, src_geo):
        """Check that given object is a valid geometry, and store it's downstream shape."""
        # check that input object is a geometry
        try:
            self._shp = cmds.filterExpand(src_geo, fp=True, sm=[9, 10, 12])[0]
            len(self._shp)
        except TypeError:
            cmds.warning('#! [WARN] [GeomInfo.shp] : Please give an existing Source Geometry !')
            self._shp = None
        except:
            raise

    @property
    def firstParent(self):
        """Get given geometry first parent (ie. the transform above)."""
        curPar = None
        if self._trsf:
            curPar = cmds.listRelatives(self._trsf, p=True, path=True)
            if curPar is not None:
                curPar = curPar[0]
            else:
                curPar = ''

        return curPar

    # WIP
    @property
    def shpOrig(self):
        """Get the input geometry's shapeOrig (if any)."""
        if not self._shp:
            return None
        else:
            return getLastShapeOrig(self._shp)

    @property
    def type(self):
        """Get the geometry type : Mesh, NurbsCurve, NurbsSurface..."""
        if self._shp:
            return cmds.objectType(self._shp)
        else:
            return None

    @property
    def isValid(self):
        """Check if the geometry type is supported."""
        geomType = self.type

        if not geomType:
            return None
        elif geomType not in GeomInfo.VALID_TYPES:
            return False
        else:
            return True

    @property
    def isRef(self):
        """Check if input geometry (transform) is referenced."""
        if self._trsf:
            return cmds.referenceQuery(self._trsf, isNodeReferenced=True)
        else:
            return None

    @property
    def shpIsRef(self):
        """Check if the final geometry shape is referenced."""
        if self._shp:
            return cmds.referenceQuery(self._shp, isNodeReferenced=True)
        else:
            return None

    @property
    def shpOrigIsRef(self):
        """Check if the shape Orig is referenced."""
        shpOrig = self.shpOrig
        if shpOrig:
            return cmds.referenceQuery(shpOrig, isNodeReferenced=True)
        else:
            return None

    @property
    def shpOrigIsConn(self):
        """Check if the shape Orig has an incomming connection."""
        shpOrig = self.shpOrig
        if cmds.connectionInfo((shpOrig + self.inAttr), isDestination=True):
            return True
        else:
            return False

    @property
    def inAttr(self):
        """Get the 'input geometry' attibute (ie. inMesh)."""
        if not self.isValid:
            return None

        if self.type == "nurbsCurve" or self.type == "nurbsSurface":
            return '.create'
        elif self.type == "mesh":
            return '.inMesh'

    @property
    def outAttr(self):
        """Get the 'output geometry' attibute (ie. outMesh)."""
        if not self.isValid:
            return None

        if self.type == "nurbsCurve" or self.type == "nurbsSurface":
            return '.local'
        elif self.type == "mesh":
            return '.outMesh'

    @property
    def outWAttr(self):
        """Get the 'world output geometry' attibute (ie. worldMesh)."""
        if not self.isValid:
            return None

        if self.type == "nurbsCurve" or self.type == "nurbsSurface":
            return '.worldSpace'
        elif self.type == "mesh":
            return '.worldMesh'

    @property
    def compPat(self):
        """Get the geometry's component pattern (ie. .vtx[*])."""
        if not self._shp:
            return None

        if self.type == "nurbsCurve":
            return '.cv[*]'
        if self.type == "nurbsSurface":
            return '.cv[*][*]'
        elif self.type == "mesh":
            return '.vtx[*]'

    # WIP
    @property
    def geoCompNum(self):
        """Get the geometry's component number."""
        if self._shp:
            if 'vtx' in self.compPat:
                return cmds.polyEvaluate(self._shp, v=True)
            else:
                # TODO : compute CVs number
                return None
        else:
            return None


class GeomTools(GeomInfo):
    """
    Geometry tools to duplicate, update topology, and manipulate it.

    @param src_geo  : the source geometry
    """

    ###########################################
    # - Init procs
    ###########################################

    def __init__(self, src_geo=None):
        """
        Init an empty class, and fill in source geometry if given by user.

        @param src_geo  : geometry (tansform or shape)
        """
        # define vars
        self.trsf = src_geo
        self.shp = src_geo

    ###########################################
    # - Build procs
    ###########################################

    def dupli(self, new_name=None, parent_to_world=False, copy_shaders=False):
        """
        Duplicate given geometry.

        @param new_name        : the name that will be given to the new geom.
        @param parent_to_world : parent dupli geom to world/root, or keep it under same parent as source (default)
        @param copy_shaders    : copy source geom shaders, or assign initial shading group / lambert1 (default)

        @return : str - the duplicated geometry (ie. the transform name)
        """
        srcGeo = self.trsf
        srcShp = self.shp
        srcPar = self.firstParent
        srcType = self.type

        if not srcGeo or not srcShp:
            cmds.warning('#! [WARN] [GeomTools.dupli] : Please give an existing Source Geometry !')
            return None

        # define new geom's name
        newName = new_name

        if not new_name:
            curFrame = str(int(cmds.currentTime(q=True)))
            # Remove any existing nameSpace and pipes
            cleanName = srcGeo.replace('|', '_')
            cleanName = cleanName.split(':')[-1]
            newName = (cleanName + '_frm' + curFrame)

        if cmds.objExists(newName):
            newName = (newName + '_#')

        # create the new object
        if parent_to_world or not srcPar:
            dupliTrsf = cmds.createNode('transform', n=newName)
        else:
            dupliTrsf = cmds.createNode('transform', n=newName, p=srcPar)
        cmds.createNode(srcType, p=dupliTrsf, n=(dupliTrsf + 'Shape'))

        # connect in/out plugs
        inAttr = self.inAttr
        outAttr = self.outAttr

        cmds.connectAttr((srcShp + outAttr), (dupliTrsf + inAttr), f=True)
        cmds.getAttr((dupliTrsf + outAttr), silent=True)  # force evaluation
        cmds.disconnectAttr((srcShp + outAttr), (dupliTrsf + inAttr))

        # assign default material
        if srcType == 'nurbsCurve':
            pass
        elif copy_shaders and srcType == 'mesh':
            cmds.transferShadingSets(srcGeo, dupliTrsf, sampleSpace=1)
            cmds.getAttr((dupliTrsf + outAttr), silent=True)  # forces evaluation
        elif copy_shaders and srcType == 'nurbsSurface':
            sgToAssign = 'initialShadingGroup'
            sgs = cmds.listSets(ets=True, object=srcGeo, type=1)
            if sgs:
                sgToAssign = sgs[0]
            cmds.sets(dupliTrsf, e=True, forceElement=sgToAssign)
        else:
            cmds.sets(dupliTrsf, e=True, forceElement='initialShadingGroup')

        cmds.select(dupliTrsf, r=True)
        return dupliTrsf

    def lockGeom(self, lock=True):
        """
        Lock or Unlock all components on the geometry.

        @param lock : lock all comps if True, unlock them if False
        """
        # define component list depending on geom type
        # NOTE : lock parent attribute (.pnts) rather than all plugs (.pnts[*] are terribly slower)
        if 'vtx' in self.compPat:
            allComps = (self.shp + '.pnts')
        elif 'cv' in self.compPat:
            allComps = (self.shp + '.cp')
        else:
            msg = '#! [WARN] [GeomTools.lockGeom] : '
            cmds.warning(msg + 'Source Geometry type must be Nurbs or Poly !')
            return

        # lock or unlock components depending on options
        cmds.setAttr(allComps, lock=lock)

        lockState = 'Locked' if lock else 'Unlocked'
        shpName = cmds.ls(self.shp)[0]
        print '# [GeomTools] : All components {} on "{}"'.format(lockState, shpName),

    def resetPoints(self):
        """
        Remove and reset all components offsets (aka .pnts) stored in the mesh's shape.

        NOTES :
        - WILL NOT modify tweak nodes.
        - Only works on poly.
        - because nurbs/lattice/bezier 'controlPoint' attributes can not be deleted.
        """
        shp = self.shp
        if not shp or self.type != "mesh":
            cmds.warning('#! [WARN] [GeomTools.resetPoints] : Works only on poly mesh...')
            return

        # create a temp mesh to use it's '.pnts' plug
        tmpMsh = cmds.createNode('transform', name='TMP_msh')
        tmpMshShp = cmds.createNode('mesh', p=tmpMsh, name='TMP_mshShape')

        tweakLocation = cmds.connectionInfo('%s.tweakLocation' % shp, sfd=True)

        if tweakLocation:
            cmds.disconnectAttr(tweakLocation, '%s.tweakLocation' % shp)

        # delete all pnts - even the 'ghost' plugs
        # NOTE : flush with an empty plug is dramatically faster than using removeMultiInstance
        tmpMshPlug = (tmpMshShp + '.pnts')
        geoPlug = (shp + '.pnts')

        cmds.connectAttr(tmpMshPlug, geoPlug)
        cmds.disconnectAttr(tmpMshPlug, geoPlug)
        cmds.removeMultiInstance(geoPlug + '[0]')

        if tweakLocation:
            cmds.connectAttr(tweakLocation, '%s.tweakLocation' % shp)

        cmds.delete(tmpMsh)

    def freezePoints(self):
        """
        Bake all components offsets (aka .pnts) stored in the mesh's shape.

        NOTES :
        - WILL NOT modify tweak nodes.
        - Only works on poly.
        - because nurbs/lattice/bezier 'controlPoint' attributes can not be deleted.
        """
        msg = '#! [WARN] [GeomTools.freezePoints] : '
        shp = self.shp

        if not shp or self.type != "mesh":
            cmds.warning(msg + 'Works only on poly mesh...')
            return

        # ne pas appliquer le freeze en cas d'historique, sinon cela le supprimerait...
        if cmds.listHistory(shp, pdo=True):
            shortName = cmds.ls(shp, sn=True)
            cmds.warning(msg + 'Skipping given mesh {} as it has history...'.format(shortName))
            return

        try:
            cmds.polyCollapseTweaks(shp)
        except:
            pass
        cmds.select(cl=True)
        cmds.removeMultiInstance(shp + '.pnts[0]')
