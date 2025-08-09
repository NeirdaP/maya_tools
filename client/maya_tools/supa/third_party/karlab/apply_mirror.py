from maya_tools.supa.third_party.karlab import connectMirrorMeshes as conn

# definir ici les namespaces du Rig de Dave et celui du Rig Mirror
src_ns = 'Dave_id0'
dest_ns = 'DaveMirror_id0'

conn.connectMirrorMeshes(src_ns, dest_ns)
