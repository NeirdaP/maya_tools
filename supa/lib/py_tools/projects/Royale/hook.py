import traceback
import sys
from smks_studio.flow.organ.project.bank import asset

try:
    print('sys.argv:', sys.argv)

    flow_shad_anim = globals().get('flow_shad_anim')

    print('flow_shad_anim:', flow_shad_anim)
    print('flow_shad_anim.name():', flow_shad_anim.name())
    print('flow_shad_anim.asset:', flow_shad_anim.asset)
    print('flow_shad_anim.asset.name():', flow_shad_anim.asset.name())
    print('type(flow_shad_anim.asset):', type(flow_shad_anim.asset))
    print('type(asset.Prop)', type(asset.Prop))
    print('type is Prop: {}'.format(type(flow_shad_anim.asset) is asset.Prop))
    print('flow_shad_anim.get_work_file():', flow_shad_anim.get_work_file())

except Exception:
    traceback.print_exc()
