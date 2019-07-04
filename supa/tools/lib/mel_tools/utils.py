

def convertListToMelStringArr(pyList):
    '''convert python list into a string array that MEL understands'''
    pyList = str([str(x) for x in pyList])
    pyList = pyList.replace("'", "\"")
    pyList = pyList.replace("[", "{")
    pyList = pyList.replace("]", "}")
    return pyList
