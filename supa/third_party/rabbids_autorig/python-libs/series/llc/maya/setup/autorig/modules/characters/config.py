# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

#### class ConfigAxis ####
class ConfigAxis(object):
    base = "TeamTO"
    if base == "TeamTO":
        aimJointsHead = {"aimOrient": (0, 1, 0), "aimUpV": (0, 0, 1), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (0, 0, 1)}
        rotateOrderHead = {"rotateOrderStart": 3, "rotateOrder": 3, "rotateOrderEnd": 3}
        aimJointsNeck = {"aimOrient": (0, 1, 0), "aimUpV": (0, 0, 1), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (0, 0, 1)}
        rotateOrderNeck = {"rotateOrderStart": 3, "rotateOrder": 3, "rotateOrderEnd": 3}

        aimJointsSpine = {"aimOrient": (0, 1, 0), "aimUpV": (0, 0, 1), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (0, 0, 1)}
        rotateOrderSpine = {"rotateOrderStart": 3, "rotateOrder": 3, "rotateOrderEnd": 3}
        aimJointsTail = {"aimOrient": (0, 1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderTail = {"rotateOrderStart": 3, "rotateOrder": 3, "rotateOrderEnd": 3}

        aimJointsShouldL = {"aimOrient": (0, 1, 0), "aimUpV": (-1, 0, 0), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderShouldL = {"rotateOrderStart": 1, "rotateOrder": 4, "rotateOrderEnd": 0}
        aimJointsScapulaL = {"aimOrient": (0, 1, 0), "aimUpV": (-1, 0, 0), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderScapulaL = {"rotateOrderStart": 1, "rotateOrder": 4, "rotateOrderEnd": 0}
        aimJointsArmL = {"aimOrient": (0, 1, 0), "aimUpV": (-1, 0, 0), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderArmL = {"rotateOrderStart": 1, "rotateOrder": 4, "rotateOrderEnd": 0}
        aimJointsHandL = {"aimOrient": (0, 1, 0), "aimUpV": (0, 0, 1), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (0, 0, 1)}
        rotateOrderHandL = {"rotateOrderStart": 0, "rotateOrder": 0, "rotateOrderEnd": 0}
        aimJointsFingerL = {"aimOrient": (0, 1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderFingerL = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 4}
        aimJointsThumbL = {"aimOrient": (0, -1, 0), "aimUpV": (-1, 0, 0), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderThumbL = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 4}

        aimJointsShouldR = {"aimOrient": (0, -1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (-1, 0, 0)}
        rotateOrderShouldR = {"rotateOrderStart": 1, "rotateOrder": 4, "rotateOrderEnd": 0}
        aimJointsScapulaR = {"aimOrient": (0, -1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (-1, 0, 0)}
        rotateOrderScapulaR = {"rotateOrderStart": 1, "rotateOrder": 4, "rotateOrderEnd": 0}
        aimJointsArmR = {"aimOrient": (0, -1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (-1, 0, 0)}
        rotateOrderArmR = {"rotateOrderStart": 1, "rotateOrder": 4, "rotateOrderEnd": 0}
        aimJointsHandR = {"aimOrient": (0, -1, 0), "aimUpV": (0, 0, 1), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (0, 0, 1)}
        rotateOrderHandR = {"rotateOrderStart": 0, "rotateOrder": 0, "rotateOrderEnd": 0}
        aimJointsFingerR = {"aimOrient": (0, -1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderFingerR = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 4}
        aimJointsThumbR = {"aimOrient": (0, -1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderThumbR = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 4}

        aimJointsLegL = {"aimOrient": (0, 1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (1, 0, 0), "aimUpVEnd": (0, 1, 0)}
        rotateOrderLegL = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 5}
        aimJointsFootL = {"aimOrient": (0, 1, 0), "aimUpV": (0, 0, 1), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (0, 0, 1)}
        rotateOrderFootL = {"rotateOrderStart": 0, "rotateOrder": 0, "rotateOrderEnd": 0}
        aimJointsToeL = {"aimOrient": (0, 1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, -1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderToeL = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 4}

        aimJointsLegR = {"aimOrient": (0, -1, 0), "aimUpV": (-1, 0, 0), "aimOrientEnd": (-1, 0, 0), "aimUpVEnd": (0, -1, 0)}
        rotateOrderLegR = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 5}
        aimJointsFootR = {"aimOrient": (0, -1, 0), "aimUpV": (0, 0, 1), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (0, 0, 1)}
        rotateOrderFootR = {"rotateOrderStart": 0, "rotateOrder": 0, "rotateOrderEnd": 0}
        aimJointsToeR = {"aimOrient": (0, -1, 0), "aimUpV": (1, 0, 0), "aimOrientEnd": (0, 1, 0), "aimUpVEnd": (1, 0, 0)}
        rotateOrderToeR = {"rotateOrderStart": 4, "rotateOrder": 4, "rotateOrderEnd": 4}

    elif base == "Base":
        print "a completer"
