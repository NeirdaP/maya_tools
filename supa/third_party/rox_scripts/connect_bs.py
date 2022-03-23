import maya.cmds as mc 

global node
node = 'DPK_bcs_skinbody'

# MOUTH

ctr = 'm_mouth_all_bs_anim' 
attr = '.MslideL' 
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=1, v=1)

attr = '.MslideR' 
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=-1, v=1)

attr = '.Mup' 
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=1, v=1)

attr = '.Mdn' 
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)

for i, s in enumerate (sides) : 
    if s == 1 : 
        side = 'L'
        ctr = 'l_mouth_corner_bs_anim' 
        cornermouth (side, ctr)
        
    if s == -1 : 
        side = 'R'
        ctr = 'r_mouth_corner_bs_anim' 
        cornermouth (side, ctr)


def cornermouth(side, ctr):
    attr = '.Min' + side
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=-1, v=1)

    attr = '.Mout' + side
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=1, v=1)

    attr = '.Msmile' + side
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=1, v=1)

    attr = '.Msad' + side 
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)

for i, s in enumerate (sides) : 
    if s == 1 : 
        side = 'L'
        ctr = 'l_lower_lips_out_bs_anim' 
        lowerlip (side, ctr) 
        
    if s == -1 : 
        side = 'R'
        ctr = 'r_lower_lips_out_bs_anim' 
        lowerlip (side,ctr)

def lowerlip (side, ctr) :
    attr = '.MgruntDn' + side
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)

    attr = '.MgruntUp' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=1, v=1)

ctr = 'm_lower_lips_slide_bs_anim'
attr = '.MmidDn'
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)

ctr = 'm_upper_lips_slide_bs_anim'
attr = '.MmidUp'
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)

# BROWS 

for i, s in enumerate (sides) : 
    if s == 1 : 
        side = 'L'
        ctr = 'l_brows_bs_anim' 
        brows (side, ctr)
        
    if s == -1 : 
        side = 'R'
        ctr = 'r_brows_bs_anim' 
        brows (side, ctr)

def brows (side, ctr) : 
    attr = '.EBup' + side
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=1, v=1)

    attr = '.EBdn' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)

    attr = '.EBsqueeze' + side
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=-1, v=1)

    attr = '.EBbupInt' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=1, v=1)

# JAW 

ctr = 'm_jaw_bs_anim'
attr = '.jawSlideL' 
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=2, v=1)
attr = '.jawSlideR' 
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=-2, v=1)

for i, s in enumerate (sides) : 
    if s == 1 : 
        side = 'L'
        ctr = 'l_cheek_bs_anim' 
        cheeks (side, ctr)
        
    if s == -1 : 
        side = 'R'
        ctr = 'r_cheek_bs_anim' 
        cheeks (side, ctr)

# CHEEKS 

def cheeks (side, ctr):

    ctr = 'l_cheek_bs_anim'
    attr = '.puffOutL' 
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=-1, v=1)
    attr = '.puffInL' 
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=-1, v=1)

    ctr = 'r_cheek_bs_anim'
    attr = '.puffOutR' 
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=-1, v=1)
    attr = '.puffInL' 
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.puff'.format(ctr), dv=-1, v=1)

for i, s in enumerate (sides) : 
    if s == 1 : 
        side = 'L'
        ctr = 'l_nostril_bs_anim' 
        nostrils (side, ctr)
        
    if s == -1 : 
        side = 'R'
        ctr = 'r_nostril_bs_anim' 
        nostrils (side, ctr)
        
# NOSTRILS

def nostrils side, ctr) : 

    attr = '.nostrilUp' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=1, v=1)

    attr = '.nostrilOut' + side
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateX'.format(ctr), dv=1, v=1)

# LIDS

for i, s in enumerate (sides) : 
    if s == 1 : 
        side = 'L'
        ctr = 'l_lidUp_bs_anim' 
        lidUp (side, ctr)
        
    if s == -1 : 
        side = 'R'
        ctr = 'r_lidUp_bs_anim' 
        lidUp (side, ctr)

def lidUp (side, ctr) : 
    attr = '.lidUp_open' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=1, v=1)

    attr = '.lidUp_close' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)

for i, s in enumerate (sides) : 
    if s == 1 : 
        side = 'L'
        ctr = 'l_lidUp_bs_anim' 
        lidDn (side, ctr)
        
    if s == -1 : 
        side = 'R'
        ctr = 'r_lidUp_bs_anim' 
        lidDn (side, ctr)

def lidUp (side, ctr) : 
    attr = '.lidDn_open' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=1, v=1)

    attr = '.lidDn_close' + side  
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=0, v=0)
    mc.setDrivenKeyframe(node, at= attr, cd='{}.translateY'.format(ctr), dv=-1, v=1)