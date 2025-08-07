# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures


## definir le projet
base = "TeamTO"
if base == "TeamTO":
    prefixName = {0: "tpl", 1: "rg", 2: "c", 3: "bf", 4: "upv", 5: "cs", 6: "ev", 7: "cv", 8: "lt", 9: "gp",
                  10: "st", 11: "mr", 12: "geo", 13: "Part", 14: "bfW", 15: "rgUpV", 16: "gpRg", 17: "gpRgUpV",
                  18: "jt", 19: "loft", 20: "rgCv", 21: "shapeAttr", 22: "transAttr",
                  23: "ptOnSurf", 24: "matrixObj", 25: "matrixMult", 26: "matrixDecomp", 27: "transf", 28: "cTpl",
                  29: "cTplUV", 30: "o", 31: "root", 32: "cons", 33: "jtsCons", 34: "hook", 35: "ik", 36: "footRoll",
                  37: "rootFtRoll", 38: "DistDim", 39: "jts", 40:"BallRoll", 41:"aim", 42:"rootUpV",
                  43:"rootCons", 44:"bufUpV", 45:"sk", 46:"buf", 47:"cns", 48:"bufBase", 49:"bfC", 51:"tplUpV",
                  52:"tplJt", 53:"tplBf", 54:"ao", 55:"eff", 56:"j", 57:"end", 58:"scl", 59:"orig", 60:"chain",
                  61:"sclFootRoll",
                  'inf': 'inf', 'tpl': 'tpl', 'rigGrp': 'rig', "set":"set", "skin":"skin",
                  "buf":"buf", "sk":"sk", "c":"c","root":"root","rootJts":"rootJts","cv":"cv","matrixDecomp":"matrixDecomp",
                  "matrixMult":"matrixMult","matrixDecomp2":"matrixDecomp2","matrixMult2":"matrixMult2","mltDiv":"mltDiv",
                  "dblLin":"dblLin","addDblLin":"addDblLin", "o":"o", "cns":"cns", "cnsO":"cnsO","jtsCons":"jtsCons",
                  "cons":"cons", "hook":"hook", "distDim":"distDim","jts":"jts","jt":"jt","upv":"upv","ballRoll":"ballRoll",
                  "footRoll":"footRoll","rootFtRoll":"rootFtRoll","bf":"bf","scl":"scl","chain":"chain","ik":"ik",
                  "bfC":"bfC","bufUpV":"bufUpV","rootUpV":"rootUpV","bufBase":"bufBase","lookAt":"lookAt","aim":"aim",
                  "eyeTarget":"eyeTarget","clav":"clav","j":"j","ao":"ao","end":"end","eff":"eff","rootCons":"rootCons",
                  "orig":"orig","exp":"exp","bufBase":"bufBase","sclFootRoll":"sclFootRoll","bfC":"bfC","matrixFour":"matrixFour",
                  "transfNode":"transfNode","matrixDecompCog":"matrixDecompCog","scaleGlobal":"scaleGlobal",
                  "stretch":"stretch","power":"power","invers":"invers","loft":"loft","surf":"surf","gp":"gp",
                  "pointOnSurf":"pointOnSurf","closPtSurf":"closPtSurf", 'checker':'chk', 'cTpl':'cTpl' }



    pfxNames = {0: "tpl", 1: "rg", 2: "c", 3: "bf", 4: "upv", 5: "cs", 6: "ev", 7: "cv", 8: "lt", 9: "gp",
                  10: "st", 11: "mr", 12: "geo", 13: "Part", 14: "bfW", 15: "rgUpV", 16: "gpRg", 17: "gpRgUpV",
                  18: "jt", 19: "loft", 20: "rgCv", 21: "shapeAttr", 22: "transAttr",
                  23: "ptOnSurf", 24: "matrixObj", 25: "matrixMult", 26: "matrixDecomp", 27: "transf", 28: "cAdj",
                  29: "cAdjUV", 30: "o", 31: "root", 32: "cons", 33: "jtsCons", 34: "hook", 35: "ik", 36: "footRoll",
                  37: "rootFtRoll", 38: "DistDim", 39: "jts", 40: "BallRoll", 'tpl': 'tpl', 'rigGrp': 'rig',
                  'root': 'root', 'pose': 'pose', 'off': 'off', 'sk': 'sk', 'jnt': 'jnt'}


    sideName = {"Right": "R", "Left": "L", "Middle": "M", "Front": "F", "Back": "B", "Top": "T", "Down": "D"}

    arm = 'arm'
    wor = "WORLD"
    loc = "WALK"
    fly = "FLY"
    cog = "cog"
    pel = "pelvisIK"
    spine = "spine"
    tho = "spineIK"
    nec = "neck"
    hea = "head"
    lok = "lookAt"
    sca = "Scap"
    cla = "clav"
    sho = "shoulder"
    elb = "elbow"
    shB = "shoulderBend"
    elbP = "elbowPoint"
    elbB = "elbowBend"
    han = "hand"
    hanIk = "handIK"
    thu = "thumb"
    poi = "point"
    mid = "middle"
    rin = "ring"
    pinky = "pinky"
    fin = "fingers"
    tai = "tail"
    hip = "hip"
    leg = "leg"
    kne = "knee"
    foo = "foot"
    hipB = "hipBend"
    kneP = "kneePoint"
    kneB = "kneeBend"
    polV = "poleVector"
    oShape = "Shape"
    oScale = "Scale"
    oParent = "Parent"
    oPoint = "Point"
    oExpression = "Exp"
    pelv = "pelvis"
    upV = "upVector"
    tampPolV = "tampPolVector"
    toe = "toe"
    toes = "toes"
    toe2 = "toes"
    toeThum = "toeThumb"
    toePoin = "toePoint"
    toeMidd = "toeMiddle"
    toeRin = "toeRing"
    toePink = "toePinky"
    toeExtra = "toeExtra"
    toesGlobal = "toesGlobal"
    toesBaseGlobal = "toesBaseGlobal"
    eye = "eye"
    eyes = "eyes"
    heel = "heel"
    handle = "handle"
    fingerExtra = "fingerExtra"
    fingerGlobal = "fingerGlobal"
    fingerBaseGlobal = "fingerBaseGlobal"
    switch = "switch"
    stomp = "stomp"
    retract = "retract"
    wrist = 'wrist'
    hankle = 'hankle'

    topNode = 'ALL'
    RIG = 'RIG'

    ## side naming##############################
    chkSideRight = ['Right', 'R', '_R']
    chkSideLeft = ['Left', 'L', '_L']
    dicSide = {}

    #LEFT
    dicSide['L'] = 'L'

    #RIGHT
    dicSide['R'] = 'R'



    #NAMESPACES__________________________________________________________________
    nsTpl = 'TPL'
    nsArm = 'ARM'
    nsBase = 'WORLD'
    nsEye = 'EYES'
    nsFinger = 'FINGER'
    nsFoot = 'FOOT'
    nsHand = 'HAND'
    nsHead = 'HEAD'
    nsLeg = 'LEG'
    nsNeck = 'NECK'
    nsClavicle = 'CLAVICLE'
    nsSpine = 'SPINE'
    nsTail = 'TAIL'
    nsThumb = 'THUMB'
    nsToe = 'TOE'

    #NAME HOOKS__________________________________________________________________
    hookRoot = 'hook_root'
    hookPelvis = 'hook_pelvis'
    hookShoulders = 'hook_shoulders'
    hookHead = 'hook_head'

    switchs= {'root': 'SWITCHS'}

    # NAME ATTRS__________________________________________________________________
    tplRollDock = 'isRollDock'
    tplRollHook = 'isRollHook'
    tplAutoClavDock = 'isAutoClavDock'
    tplAutoClavHook = 'isAutoClavHook'
    clavHook = 'clavicleHook'
    autoClavReparent = 'autoClavReparent'
    tplMirorLink = 'moduleMirror'
    tplEndSpine = 'isEndSpine'
    dicMirrorType ={'trans':'trsMirror', 'behavior':'jntMirror'}
    isDataNode = 'isModuleDataNode'
    autoClav = 'autoClav'

    #NAME ARC ROOT_________________________________________________________________

    nArc = {'arm': ['root_shouldArc', 'root_bicepsArc', 'root_elbowArc', 'root_forearmArc', 'root_wristArc'],
            'leg': ['root_hipArc', 'root_thighArc', 'root_kneeArc', 'root_shinArc', 'root_ankleArc']}





elif base == "Base":
    print "a completer"


def nameFormat(prefix, name, side, inc, order=[0, 1, 2, 3], option=None, *args, **kwargs):
    #nameBuilder
    # no inc of the name ###
    incStat = None
    if incStat == None:
        # no side of the name
        if side == "":
            nameFormat = ('{%s}_{%s}{%s}' % (order[0], order[1], order[2])).format(prefix, name, side)
        else:
            nameFormat = ('{%s}_{%s}_{%s}' % (order[0], order[1], order[2])).format(prefix, name, side)
    elif incStat == "inc":
        # no side of the name
        if side == "":
            nameFormat = ('{%s}_{%s}_{%s}{%s}' % (order[0], order[1], order[2], order[3])).format(prefix, name,
                                                                                                  side, inc)
        else:
            nameFormat = ('{%s}_{%s}_{%s}_{%s}' % (order[0], order[1], order[2], order[3])).format(prefix, name,
                                                                                                   side, inc)
    return nameFormat
