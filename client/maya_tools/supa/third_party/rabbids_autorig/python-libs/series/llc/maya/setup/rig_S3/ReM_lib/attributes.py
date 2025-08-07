__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import sys
import maya.cmds as mc


def addFloat(*nodes, **kwargs):
    """ add float attribute on node """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', '')
    mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'keyable')
    default = ReM_core.getKwargs(kwargs, 'default', 'dv', 0)
    valMin = ReM_core.getKwargs(kwargs, 'min', 'min', 0)
    valMax = ReM_core.getKwargs(kwargs, 'max', 'max', 1)
    # mode
    keyable = True
    if mode == 'displayable' or mode == 'hidden':
        keyable = False
    # add attribute
    for node in nodes:
        if mc.attributeQuery(name, n=node, ex=True):
            mc.warning('[addFloat] - attribute ' + name + ' already exists on ' + node)
            continue
        mc.addAttr(node, ln=name, at='double', k=keyable)
        if mode == 'displayable':
            mc.setAttr(node + '.' + name, e=True, channelBox=True)
        if 'default' in kwargs or 'dv' in kwargs:
            mc.addAttr(node + '.' + name, e=True, dv=default)
            mc.setAttr(node + '.' + name, default)
        if valMin is not None and 'min' in kwargs:
            mc.addAttr(node + '.' + name, e=True, hnv=True, min=valMin)
        if valMax is not None and 'max' in kwargs:
            mc.addAttr(node + '.' + name, e=True, hxv=True, max=valMax)


def addInteger(*nodes, **kwargs):
    """ add integer attribute on node """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', '')
    mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'keyable')
    hasDefault = ReM_core.getKwargs(kwargs, 'hasDefault', 'hd', True)
    default = ReM_core.getKwargs(kwargs, 'default', 'def', 0)
    hasMax = ReM_core.getKwargs(kwargs, 'hasMax', 'hmax', False)
    valMax = ReM_core.getKwargs(kwargs, 'max', 'max', 0)
    hasMin = ReM_core.getKwargs(kwargs, 'hasMin', 'hmin', False)
    valMin = ReM_core.getKwargs(kwargs, 'min', 'min', 0)
    # mode
    if mode == 'keyable':
        keyable = True
    elif mode == 'displayable':
        keyable = False
    elif mode == 'hidden':
        keyable = False
    # add attribute
    for node in nodes:
        if mc.attributeQuery(name, n=node, ex=True):
            mc.warning('[addInteger] - attribute ' + name + ' already exists on ' + node)
            continue
        mc.addAttr(node, ln=name, at='long', k=keyable)
        if mode == 'displayable':
            mc.setAttr('{0}.{1}'.format(node, name), e=True, channelBox=True)
        if hasDefault or 'default' in kwargs:
            mc.addAttr('{0}.{1}'.format(node, name), e=True, dv=default)
            mc.setAttr('{0}.{1}'.format(node, name), default)
        if hasMin or 'min' in kwargs:
            mc.addAttr('{0}.{1}'.format(node, name), e=True, hnv=True, min=valMin)
        if hasMax or 'max' in kwargs:
            mc.addAttr('{0}.{1}'.format(node, name), e=True, hxv=True, max=valMax)


def addBool(*nodes, **kwargs):
    """ add bool attribute on selection """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', '')
    mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'keyable')
    value = ReM_core.getKwargs(kwargs, 'value', 'v', True)
    if mode == 'keyable':
        keyable = True
    elif mode == 'displayable':
        keyable = False
    elif mode == 'hidden':
        keyable = False
    for node in nodes:
        if mc.attributeQuery(name, n=node, ex=True):
            mc.warning('[addBool] - attribute ' + name + ' already exists on ' + node)
            continue
        mc.addAttr(node, ln=name, at='bool', k=keyable)
        mc.setAttr('{0}.{1}'.format(node, name), value)
        if mode == 'displayable':
            mc.setAttr('{0}.{1}'.format(node, name), e=True, channelBox=True)


def addEnum(*nodes, **kwargs):
    """ add spinner attribute on selection """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', '')
    mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'keyable')
    enums = ReM_core.getKwargs(kwargs, 'enums', 'e', [])
    value = ReM_core.getKwargs(kwargs, 'value', 'v', 0)
    # convert enums to enums
    enums = ':'.join(enums)
    # add attribute
    if mode == 'keyable':
        keyable = True
    elif mode == 'displayable':
        keyable = False
    elif mode == 'hidden':
        keyable = False
    for node in nodes:
        if mc.attributeQuery(name, n=node, ex=True):
            mc.warning('[addEnum] - attribute ' + name + ' already exists on ' + node)
            continue
        mc.addAttr(node, ln=name, at='enum', k=keyable, en=enums)
        mc.setAttr(node + '.' + name, value)
        if mode == 'displayable':
            mc.setAttr(node + '.' + name, e=True, channelBox=True)


def addMulti(*nodes, **kwargs):
    """ add integer attribute on node """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', '')
    attr_type = ReM_core.getKwargs(kwargs, 'type', 't', 'string')
    items = ReM_core.getKwargs(kwargs, 'items', 'i', [])
    # add attribute
    for node in nodes:
        if attr_type == 'string':
            if not mc.attributeQuery(name, n=node, ex=True):
                mc.addAttr(node, ln=name, multi=True, dt='string')
            for i, item in enumerate(items):
                mc.setAttr('{0}.{1}[{2}]'.format(node, name, i), item, type='string')
        elif attr_type == 'float':
            if not mc.attributeQuery(name, n=node, ex=True):
                mc.addAttr(node, ln=name, multi=True, at='float')
        elif attr_type == 'message':
            if not mc.attributeQuery(name, n=node, ex=True):
                mc.addAttr(node, ln=name, multi=True, at='message')
            for i, item in enumerate(items):
                mc.connectAttr(item, '{0}.{1}[{2}]'.format(node, name, i), f=True)


@ReM_core.undoable
def moveAttributes(node, *attributes, **kwargs):
    # init
    attributes = ReM_core.convertToList(attributes)
    up = ReM_core.getKwargs(kwargs, 'up', 'u', False)
    down = ReM_core.getKwargs(kwargs, 'down', 'd', False)
    # get user attributes
    user_attribute = mc.listAttr(node, ud=True)
    # exit if it's maya attributes
    for attr in attributes:
        if attr not in user_attribute:
            sys.exit('selected attributes is static and cannot be shifted')
    # unlock all user attributes
    locked_attribute = mc.listAttr(node, ud=True, l=True)
    if locked_attribute:
        for attr in locked_attribute:
            try:
                mc.setAttr('{0}.{1}'.format(node, attr), l=False)
            except RuntimeError:
                pass
    # get all connections
    connections = {}
    for attr in user_attribute:
        in_connections = mc.listConnections(node + '.' + attr, s=True, d=False, p=True, c=True) or []
        out_connections = mc.listConnections(node + '.' + attr, s=False, d=True, p=True, c=True) or []
        connections[node + '.' + attr] = {}
        connections[node + '.' + attr]['in'] = in_connections
        connections[node + '.' + attr]['out'] = out_connections
    # disconnect connections
    for attr, conn in connections.iteritems():
        for i in xrange(0, len(conn['in']), 2):
            ref = mc.referenceQuery(conn['in'][i+1], inr=True)
            if not ref:
                lock = mc.getAttr(conn['in'][i+1], l=True)
                mc.setAttr(conn['in'][i+1], l=False)
                mc.disconnectAttr(conn['in'][i+1], conn['in'][i])
                if lock:
                    mc.setAttr(conn['in'][i+1], l=True)
        for i in xrange(0, len(conn['out']), 2):
            ref = mc.referenceQuery(conn['out'][i+1], inr=True)
            if not ref:
                lock = mc.getAttr(conn['out'][i+1], l=True)
                mc.setAttr(conn['out'][i+1], l=False)
                mc.disconnectAttr(conn['out'][i], conn['out'][i+1])
                if lock:
                    mc.setAttr(conn['out'][i+1], l=True)
    # move attr
    if down:
        tuple(reversed(attributes))
    for attr in attributes:
        user_attribute = mc.listAttr(node, ud=True)
        attribute_pos = user_attribute.index(attr)
        if down:
            mc.deleteAttr(node, at=user_attribute[attribute_pos])
            mc.undo()
            for x in xrange(attribute_pos+2, len(user_attribute), 1):
                mc.deleteAttr(node, at=user_attribute[x])
                mc.undo()
        elif up:
            if user_attribute[attribute_pos-1]:
                mc.deleteAttr(node, at=user_attribute[attribute_pos-1])
                mc.undo()
            for x in xrange(attribute_pos+1, len(user_attribute), 1):
                mc.deleteAttr(node, at=user_attribute[x])
                mc.undo()
    # reconnect connections
    for attr, conn in connections.iteritems():
        for i in xrange(0, len(conn['in']), 2):
            ref = mc.referenceQuery(conn['in'][i+1], inr=True)
            if not ref:
                lock = mc.getAttr(conn['in'][i+1], l=True)
                mc.setAttr(conn['in'][i+1], l=False)
                mc.connectAttr(conn['in'][i+1], conn['in'][i], f=True)
                if lock:
                    mc.setAttr(conn['in'][i+1], l=True)
        for i in xrange(0, len(conn['out']), 2):
            ref = mc.referenceQuery(conn['out'][i+1], inr=True)
            if not ref:
                lock = mc.getAttr(conn['out'][i+1], l=True)
                mc.setAttr(conn['out'][i+1], l=False)
                mc.connectAttr(conn['out'][i], conn['out'][i+1], f=True)
                if lock:
                    mc.setAttr(conn['out'][i+1], l=True)
    # relocked attributes
    if locked_attribute:
        for attr in locked_attribute:
            mc.setAttr('{0}.{1}'.format(node, attr), l=True)


@ReM_core.undoable
def transferAttributes(nodeFrom, nodeTo, **kwargs):
    # kwargs
    debug = ReM_core.getKwargs(kwargs, 'debug', 'd', False)
    attributes = ReM_core.getKwargs(kwargs, 'attributes', 'at', ())
    deleteOld = ReM_core.getKwargs(kwargs, 'deleteOld', 'do', True)
    allConnections = ReM_core.getKwargs(kwargs, 'allConnections', 'ac', False)
    # attributes to transfer
    if not attributes:
        _from = mc.listAttr(nodeFrom, ud=True, s=True, c=True) or []
        _to = mc.listAttr(nodeTo, ud=True, s=True, c=True) or []
        attributes = [a for a in _from if a not in _to]
    else:
        attributes = ReM_core.convertToList(attributes)
    if debug:
        print '[transferAttributes] --- attributes:', attributes
    # copy attributes
    for attr in attributes:
        attrType = mc.attributeQuery(attr, n=nodeFrom, at=True)
        attrLock = mc.getAttr(nodeFrom + '.' + attr, l=True)
        inConn = mc.listConnections(nodeFrom + '.' + attr, s=True, d=False, p=True) or []
        outConn = mc.listConnections(nodeFrom + '.' + attr, s=False, d=True, p=True) or []
        if debug:
            print '\t', attr
            print '\t\ttype:', attrType
            print '\t\tlock:', attrLock
        if attrType == 'enum':
            enums = mc.attributeQuery(attr, n=nodeFrom, le=True) or []
            addEnum(nodeTo, name=attr, enums=enums, mode='keyable')
            if debug:
                print '\t\tenums:', enums
        elif attrType == 'double':
            default = mc.attributeQuery(attr, n=nodeFrom, ld=True)[0]
            vmin = mc.attributeQuery(attr, n=nodeFrom, min=True)[0]
            vmax = mc.attributeQuery(attr, n=nodeFrom, max=True)[0]
            addFloat(nodeTo, name=attr, d=default, min=vmin, max=vmax)
            if debug:
                print '\t\tdefault:', default
                print '\t\tmin:', vmin
                print '\t\tmax:', vmax
        elif attrType == 'long':
            default = mc.attributeQuery(attr, n=nodeFrom, ld=True)[0]
            vmin = mc.attributeQuery(attr, n=nodeFrom, min=True)[0]
            vmax = mc.attributeQuery(attr, n=nodeFrom, max=True)[0]
            addInteger(nodeTo, name=attr, d=default, min=vmin, max=vmax)
            if debug:
                print '\t\tdefault:', default
                print '\t\tmin:', vmin
                print '\t\tmax:', vmax
        # transfer connections
        for conn in inConn:
            mc.connectAttr(conn, nodeTo + '.' + attr, f=True)
            if debug:
                print '\t\tin:', conn
        for conn in outConn:
            mc.connectAttr(nodeTo + '.' + attr, conn, f=True)
            if debug:
                print '\t\tout:', conn
        # lock if needed
        if attrLock:
            mc.setAttr(nodeTo + '.' + attr, l=attrLock)
        # delete old
        if deleteOld:
            mc.setAttr(nodeFrom + '.' + attr, l=False)
            mc.deleteAttr(nodeFrom + '.' + attr)
    if allConnections:
        mc.copyAttr(nodeFrom, nodeTo, ic=True, oc=True, v=False)


@ReM_core.undoable
def setKeyframe(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    attributes = ReM_core.convertToList(ReM_core.getKwargs(kwargs, 'attributes', 'at', ''))
    # loop
    for node in nodes:
        keyable_attributes = mc.listAttr(node, v=True, k=True) or []
        for attr in attributes:
            if attr == 'all':
                for at in keyable_attributes:
                    mc.setKeyframe(node, at=at)
            elif attr == 'translate':
                if 'translateX' in keyable_attributes:
                    mc.setKeyframe(node, at='translateX')
                if 'translateY' in keyable_attributes:
                    mc.setKeyframe(node, at='translateY')
                if 'translateZ' in keyable_attributes:
                    mc.setKeyframe(node, at='translateZ')
            elif attr == 'rotate':
                if 'rotateX' in keyable_attributes:
                    mc.setKeyframe(node, at='rotateX')
                if 'rotateY' in keyable_attributes:
                    mc.setKeyframe(node, at='rotateY')
                if 'rotateZ' in keyable_attributes:
                    mc.setKeyframe(node, at='rotateZ')
            elif attr == 'scale':
                if 'scaleX' in keyable_attributes:
                    mc.setKeyframe(node, at='scaleX')
                if 'scaleY' in keyable_attributes:
                    mc.setKeyframe(node, at='scaleY')
                if 'scaleZ' in keyable_attributes:
                    mc.setKeyframe(node, at='scaleZ')
            else:
                if attr in keyable_attributes:
                    mc.setKeyframe(node, at=attr)


@ReM_core.undoable
def disconnectAttribute(node, attribute, **kwargs):
    # init
    source = ReM_core.getKwargs(kwargs, 'source', 's', False)
    destination = ReM_core.getKwargs(kwargs, 'destination', 'd', False)
    deleteNode = ReM_core.getKwargs(kwargs, 'deleteNode', 'dn', False)
    connectable_attributes = mc.listAttr(node, c=True) or []
    # disconnect attribute
    if attribute in connectable_attributes:
        if source:
            connections = mc.listConnections(node + '.' + attribute, s=True, d=False, p=True, c=True, scn=True) or []
            for dst, src in zip(connections[::2], connections[1::2]):
                mc.disconnectAttr(src, dst)
                if deleteNode:
                    mc.delete(src.split('.')[0])
        if destination:
            connections = mc.listConnections(node, s=False, d=True, p=True, c=True, scn=True) or []
            for dst, src in zip(connections[::2], connections[1::2]):
                mc.disconnectAttr(src, dst)
                if deleteNode:
                    mc.delete(src.split('.')[0])


def disconnectAttributes(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    attributes = ReM_core.convertToList(ReM_core.getKwargs(kwargs, 'attributes', 'at', ''))
    source = ReM_core.getKwargs(kwargs, 'source', 's', False)
    destination = ReM_core.getKwargs(kwargs, 'destination', 'd', False)
    deleteNode = ReM_core.getKwargs(kwargs, 'deleteNode', 'dn', False)
    # loop
    for node in nodes:
        connectable_attributes = mc.listAttr(node, c=True) or []
        for attr in attributes:
            if attr == 'all':
                for at in connectable_attributes:
                    disconnectAttribute(node, at, source=source, destination=destination, deleteNode=deleteNode)
            elif attr == 'translate':
                disconnectAttribute(node, 'translateX', source=source, destination=destination, deleteNode=deleteNode)
                disconnectAttribute(node, 'translateY', source=source, destination=destination, deleteNode=deleteNode)
                disconnectAttribute(node, 'translateZ', source=source, destination=destination, deleteNode=deleteNode)
            elif attr == 'rotate':
                disconnectAttribute(node, 'rotateX', source=source, destination=destination, deleteNode=deleteNode)
                disconnectAttribute(node, 'rotateY', source=source, destination=destination, deleteNode=deleteNode)
                disconnectAttribute(node, 'rotateZ', source=source, destination=destination, deleteNode=deleteNode)
            elif attr == 'scale':
                disconnectAttribute(node, 'scaleX', source=source, destination=destination, deleteNode=deleteNode)
                disconnectAttribute(node, 'scaleY', source=source, destination=destination, deleteNode=deleteNode)
                disconnectAttribute(node, 'scaleZ', source=source, destination=destination, deleteNode=deleteNode)
            else:
                if attr in connectable_attributes:
                    disconnectAttribute(node, attr, source=source, destination=destination, deleteNode=deleteNode)


def getConnection(node, conn):
    """ get skincluster for node """
    connection = None
    history = mc.listHistory(node)
    connections = mc.ls(history, type=conn)
    if connections:
        connection = connections[0]
    return connection


def deleteConnections(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    connection = ReM_core.getKwargs(kwargs, 'connection', 'c', '')
    input_connection = ReM_core.getKwargs(kwargs, 'input', 'in', True)
    output_connection = ReM_core.getKwargs(kwargs, 'output', 'out', True)
    # delete connections
    for node in nodes:
        if connection:
            if mc.connectionInfo(connection, isDestination=True):
                mc.disconnectAttr(node, connection)
            if mc.connectionInfo(connection, isSource=True):
                mc.disconnectAttr(connection, node)
            break
        if input_connection:
            conn = mc.listConnections(node, d=False, s=True, p=True) or []
            for c in conn:
                mc.disconnectAttr(c, node)
        if output_connection:
            conn = mc.listConnections(node, d=True, s=False, p=True) or []
            for c in conn:
                mc.disconnectAttr(node, c)