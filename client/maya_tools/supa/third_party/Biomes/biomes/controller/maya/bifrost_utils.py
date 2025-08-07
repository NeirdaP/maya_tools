import maya.cmds as cmds


def add_node(graph_path, node_type, name="", parent="/", connect_to=None):
    """
    Adds a node to the graph with the given name
    Beware if you give a name to the node, the created node name might not be the given name
    if a node with the same name already exists at that location
    :param str graph_path: path of the graph to add the node to
    :param str node_type: type of the bifrost node
    :param str name: name to give to the created node
    :param str parent: location of the added node in the graph (root by default)
    :param str connect_to: will try to connect to the given existing node
    :return: node name
    :rtype: str
    WARNING: if a specific name is given, the returned value could not be the exact name of the created node
    as if the name is already taken when renaming it to the correct name, maya will rename it by itself without returning
    it's true name...
    To avoid any problem, make sure the name of the node is unique if you give one
    """
    node_name = cmds.vnnCompound(graph_path, parent, addNode=node_type, connectTo=connect_to)[0]

    if name:
        rename_node(graph_path, node_name, name, parent=parent)
        node_name = name
    return node_name


def rename_node(graph_path, node_name, new_node_name, parent="/"):
    """
    Renames the given node
    :param str graph_path: path of the graph to add the node to
    :param str node_name: name of the node to rename
    :param str new_node_name: new name of the node
    :param str parent: location of the node in the graph (root by default)
    """

    cmds.vnnCompound(graph_path, parent, renameNode=(node_name, new_node_name))


def rename_compound_port(graph_path, node_path, port_name, new_port_name):
    """
    Renames the given port
    :param str graph_path: dag path of the bifrost graph
    :param str node_path: path of the node relative to the graph
    :param str port_name: name of port to rename
    :param str new_port_name: new name for the port
    """
    cmds.vnnCompound(graph_path, node_path, renamePort=(port_name, new_port_name))


def add_input_node(graph_path, name="", parent="/", connect_to=None):
    """
    Adds an input node
    :param str graph_path: dag path of bifrost graph
    :param str name: name of the input node
    :param str parent: parent compound where the new node will be located (root of graph by default)
    :param str connect_to: will try to connect to the given existing node
    :return: input node name
    :rtype: str
    WARNING: See add_node warning
    """
    node_name = cmds.vnnCompound(graph_path, parent, addIONode=True, connectTo=connect_to)[0]
    if name:
        cmds.vnnCompound(graph_path, parent, renameNode=(node_name, name))
        node_name = name
    return node_name


def add_merge_geometry(graph_path, name="", parent="/", connect_to=None):
    """
    Adds a merge geometry node
    :param str graph_path: dag path of the bifrost graph
    :param str name: name of the node
    :param str parent: parent compound where the node will be added (root of graph by default)
    :param str or None connect_to: if given a node name, will try to connect the new node to the given node if possible
    :return: new node name
    :rtype: str
    """
    return add_node(
        graph_path=graph_path,
        node_type="BifrostGraph,Modeling::Common,merge_geometry",
        name=name,
        parent=parent,
        connect_to=connect_to
    )


def add_build_array(graph_path, name="", parent="/", connect_to=None):
    return add_node(
        graph_path=graph_path,
        node_type="BifrostGraph,Core::Array,build_array",
        name=name,
        parent=parent,
        connect_to=connect_to
    )


def pause_graph(graph_path):
    """
    Pause the given graph, making not evaluate it's content
    :param str graph_path: dag path of bifrost graph
    :return: value before graph were pause
    :rtype: bool
    """
    pause_plug = "{}.runOnDemand".format(graph_path)
    paused = cmds.getAttr(pause_plug)
    cmds.setAttr(pause_plug, True)
    return paused


def set_pause_graph(graph_path, value):
    pause_plug = "{}.runOnDemand".format(graph_path)
    cmds.setAttr(pause_plug, value)


def add_input_path(graph_path, node_name, path="", parent="/", port_name="input"):

    if not parent.endswith("/"):
        parent += "/"

    port_type = get_amino_object_type_from_version()
    parent += node_name
    port_options = "pathinfo={path=" + path.replace("|", "/") + \
                   ";setOperation=+;active=true}"
    node = cmds.vnnNode(graph_path, parent, createOutputPort=(port_name, "array<{}>".format(port_type)),
                        portOptions=port_options)
    return node


def get_port_value(graph_path, node_path, port_name):
    """
    Gets the value of a port
    :param str graph_path: dag path of bifrost graph
    :param str node_path: path of node relative to the graph
    :param str port_name: name of port
    :return: value of attribute
    :rtype: Depends on the attribute data type
    """
    return cmds.vnnNode(graph_path, node_path, queryPortDefaultValues=port_name)


def set_port_value(graph_path, node_path, port_name, value):
    """
    Sets the value of a port
    :param str graph_path: dag path of bifrost graph
    :param str node_path: path of node relative to the graph
    :param str port_name: name of port
    :param value: value to set
    """
    cmds.vnnNode(graph_path, node_path, setPortDefaultValues=(port_name, value))


def get_node_output_ports(graph_path, node):
    try:
        output_ports = cmds.vnnCompound(graph_path, node, listPorts=True, outputPort=True)
    except RuntimeError:
        output_ports = cmds.vnnNode(graph_path, node, listPorts=True)
    return output_ports


def connect_node_to_port(graph_path, source_node, destination_port, parent="/"):
    """
    Connect the source port to the destination port
    :param str graph_path: dag path of graph
    :param str source_port: source port ex: '/my_node.port_name' (must exist)
    :param destination_port: destincaton port ex: '/my_node.port_name' (must exist)
    """
    if not parent.endswith("/"):
        parent += "/"
    source_node = parent + source_node
    destination_port = parent + destination_port
    for source_port in get_node_output_ports(graph_path, source_node):
        source_port = parent + source_port
        connect_ports(graph_path, source_port, destination_port)


def disconnect_port(graph_path, node, port_name, parent="/"):
    """
    Disconnect port from all of its connections
    :param graph_path: dag path of graph
    :param str node: node name
    :param str port_name: port name
    :param str parent: root of node
    """
    connected_ports = cmds.vnnNode(
        graph_path,
        parent + node,
        connected=True,
        listConnectedNodes=True,
        connectedTo=port_name
    )
    for connected in connected_ports or []:
        cmds.vnnConnect(
            graph_path,
            parent + node + "." + port_name,
            parent + connected,
            disconnect=True
        )

def add_input_port(graph_path, node, port_name="port", input_type="auto", default_value=None, port_options=None):
    """
    Adds an input port to given node
    :param str graph_path: dag path of the bifrost graph
    :param str node: path of the node relative to the given graph, ex: '/node'
    :param str port_name: name of port
    :param str input_type: input type of the added port
    :param str port_options: port options
    """
    cmds.vnnNode(graph_path, node, createInputPort=(port_name, input_type), portOptions=port_options)


def add_output_port(graph_path, node, port_name="port", output_type="Amino::Object", default_value=None, port_options=None):
    """
    Adds an output port to given node
    :param str graph_path: dag path of the bifrost graph
    :param str node: path of the node relative to the given graph, ex: '/node'
    :param str port_name: name of port
    :param str output_type: output type of the added port
    :param str default_value: default value to set
    :param str port_options: port options, if this is given, will prevail on default_value
    """
    if "Object" in output_type:
        output_type = get_amino_object_type_from_version()

    if " " in default_value:
        output_type = "array<{}>".format(output_type)
    if not port_options and default_value:
        port_options = "pathinfo={path=" + default_value.replace("|", "/") + "}"
    cmds.vnnNode(graph_path, node, createOutputPort=(port_name, output_type), portOptions=port_options)


def add_compound(graph_path, name="compound", parent="/"):
    """
    Adds a compound with the given name
    :param str graph_path: dag path of the bifrost graph to add the compound
    :param str name: name of compound
    :param str parent: parent compound (root of graph by default)
    :return: path of compound from the give graph
    :rtype: str
    """
    name = cmds.vnnCompound(graph_path, parent, create=name)
    return name


def add_asset(graph_path, name="biomes_asset", parent="/"):
    """
    Adds a biomes asset compound
    :param str graph_path: dag path of the bifrost graph to add the compound
    :param str name: name of asset
    :param str parent: parent compound (root of graph by default)
    :return: path of compound from the given graph
    :rtype: str
    """

    name = add_node(
        graph_path=graph_path,
        node_type="BifrostGraph,Biomes::Asset,biomes_asset",
        name=name,
        parent=parent
    )
    cmds.vnnCompound(graph_path, "/" + name, setIsReferenced=False)
    return name


def add_subtract_surface(graph_path, name="subtractive_surface", parent="/"):
    """
    Adds a subtract surface compound
    :param str graph_path: dag path of the bifrost graph to add the compound
    :param str name: name of node
    :param str parent: parent compound (root of graph by default)
    :return: path of compound from the given graph
    :rtype: str
    """
    name = add_node(
        graph_path=graph_path,
        node_type="BifrostGraph,Biomes::Surface,subtract_surface",
        name=name,
        parent=parent
    )
    cmds.vnnCompound(graph_path, "/" + name, setIsReferenced=False)
    return name


def connect_port_to_compound(graph_path, source_port, destination_port, create=True):
    """
    Connect the source port to the destination port
    :param str graph_path: dag path of graph
    :param str source_port: source port ex: '/my_node.port_name' (must exist)
    :param str destination_port: destination port ex: '/my_node.port_name'
    :param bool create: Create the destination port if does not exist
    The source port must be a node port, not a compound port
    The destination_port must be a compound port, not a node port
    """
    try:
        cmds.vnnConnect(graph_path, source_port, destination_port)
    except RuntimeError as e:
        if not create:
            raise RuntimeError("Failed to connect {} to {} in graph {}".format(
                source_port, destination_port, graph_path))

        port_name = ".".join(destination_port.split(".")[1:])
        node = destination_port.split(".")[0]
        add_compound_input_port(graph_path, node, port_name)
        try:
            cmds.vnnConnect(graph_path, source_port, destination_port)
        except RuntimeError:
            raise RuntimeError("Error occurred when creating port '{}', "
                               "if it is a node port use connect_port instead".format(destination_port))


def connect_compound_to_port(graph_path, source_port, destination_port, create=True):
    """
    Connect the source port to the destination port
    :param str graph_path: dag path of graph
    :param str source_port: source port ex: '/my_node.port_name' (must exist)
    :param str destination_port: destination port ex: '/my_node.port_name'
    :param bool create: Create the destination port if does not exist
    The source port must be a node compound, not a node port
    The destination_port must be a node port, not a compound port
    """

    try:
        cmds.vnnConnect(graph_path, source_port, destination_port)
    except RuntimeError as e:
        if not create:
            raise RuntimeError("Failed to connect {} to {} in graph {}".format(
                source_port, destination_port, graph_path))

        port_name = ".".join(destination_port.split(".")[1:])
        node = destination_port.split(".")[0]
        add_compound_input_port(graph_path, node, port_name)
        try:
            cmds.vnnConnect(graph_path, source_port, destination_port)
        except RuntimeError:
            raise RuntimeError("Error occurred when creating port '{}', "
                               "if it is a compound port use connect_port_to_compound instead".format(destination_port))


def is_compound(graph_path, node, parent="/"):
    node_list = cmds.vnnCompound(graph_path, parent, listNodes=True)
    return node in node_list


def connect_ports(graph_path, source_port, destination_port, create=True):
    """
    Connect the source port to the destination port
    :param str graph_path: dag path of graph
    :param str source_port: source port ex: '/my_node.port_name' (must exist)
    :param str destination_port: destinaton port ex: '/my_node.port_name'
    :param bool create: Creates destination port if does not exist
    The destination_port must not be a compound port
    """

    try:
        cmds.vnnConnect(graph_path, source_port, destination_port)
    except RuntimeError as error:
        if not create:
            raise RuntimeError(error)
        port_name = ".".join(destination_port.split(".")[1:])
        destination_node = destination_port.split(".")[0]
        if is_compound(graph_path, destination_node):
            add_input_port(graph_path, destination_node, port_name)
        else:
            add_input_port(graph_path, destination_node, port_name)
        try:
            cmds.vnnConnect(graph_path, source_port, destination_port)
        except RuntimeError:
            raise RuntimeError("Error occurred when connecting port {} to {}".format(source_port, destination_port))


def connect_node_to_compound(graph_path, source_node, destination_compound, parent="/"):
    """
    Connects all outputs from the given source_node to the destination_compound
    Adds input ports to the destination compound if they don't exist
    :param graph_path: dag path of the bifrost graph
    :param source_node: name of the source node
    :param destination_compound: name of destination compound
    :param parent: name of the parent compound where the objects are located, ("root of graph by default")
    """
    if not parent.endswith("/"):
        parent += "/"
    source_node = parent + source_node
    destination_node = parent + destination_compound

    for output_port in get_node_output_ports(graph_path, source_node) or []:
        port_name = output_port.split(".")[-1]
        source_port = "{}.{}".format(source_node, port_name)
        destination_port = "{}.{}".format(destination_node, port_name)
        connect_port_to_compound(graph_path, source_port, destination_port)


def connect_nodes(graph_path, source_node, destination_node, parent="/"):
    """
    Connects all outputs from the given source_node to the destination_node
    Adds input ports to the destination compound if they don't exist
    :param graph_path: dag path of the bifrost graph
    :param source_node: name of the source node
    :param destination_node: name of destination node
    :param parent: name of the parent compound where the objects are located, ("root of graph by default")
    """
    if not parent.endswith("/"):
        parent += "/"
    source_node = parent + source_node
    destination_node = parent + destination_node

    for output_port in get_node_output_ports(graph_path, source_node) or []:
        port_name = output_port.split(".")[-1]
        source_port = "{}.{}".format(source_node, port_name)
        destination_port = "{}.{}".format(destination_node, port_name)
        connect_ports(graph_path, source_port, destination_port)


def node_exists(graph_path, node, parent="/"):
    """
    Checks if the given node exists in the given graph
    :param str graph_path: dag path of bifrost node
    :param str node: node name to check
    :param str parent: parent compound where the node is located (root of graph by default)
    :return: Does the node exist
    :rtype: bool
    """
    return node in cmds.vnnCompound(graph_path, parent, listNodes=True)


def remove_node(graph_path, node, parent="/"):
    """
    Removes the given node
    :param str graph_path: dag path of bifrost node
    :param str node: node name to remove
    :param str parent: parent compound where the node is located (root of graph by default)
    """
    cmds.vnnCompound(graph_path, parent, removeNode=node)


def remove_nodes(graph_path, nodes, parent="/"):
    """
    Removes the given nodes
    :param str graph_path: dag path of bifrost node
    :param list[str] nodes: node names to remove
    :param str parent: parent compound where nodes are located (root of graph by default)
    """
    for node in nodes:
        remove_node(graph_path, node, parent=parent)


def remove_compound_port(graph_path, port, parent="/"):
    cmds.vnnCompound(graph_path, parent, deletePort=port)


def list_ports(graph_path, node):
    """
    Lists ports of given node
    :param str graph_path: dag path of bifrost node
    :param str node: node to list ports
    :return: list of ports
    :rtype: list[str]
    """
    return cmds.vnnNode(graph_path, node, listPorts=True)


def get_amino_object_type_from_version():
    version = get_supported_bifrost_version()
    if version == "2.3.1":
        return "Amino::Object"
    else:
        return "Object"


def get_supported_bifrost_version():
    version = cmds.pluginInfo("bifrostGraph.py", q=True, version=True)[:5]
    version = "".join(version.split("."))
    version = int(version)

    if 0 <= version <= 231:
        return "2.3.1"
    else:
        return "2.7.1"

