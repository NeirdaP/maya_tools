# coding: utf-8
# ## Author : Juline BRETON ##

def recurse(dic, keys=()):
    if type(dic) == dict:
        for key in dic:
            for rv in recurse(dic[key], keys + (key,)):
                yield rv
    else:
        yield (keys, dic)

def search_keys(dic):
    lKeys = []
    lVal = []
    for key, val in recurse(dic):
    #print '{}: {}'.format(key, val)
        if not key[0] in lKeys:
            lKeys.append(key[0])
        if not val in lVal:
            lVal.append(val)
    return lKeys, lVal

def iter_search_keys(dic):
    lKeys, lVal = search_keys(dic)
    for val in lVal:
        if len(val) >= 1:
            if type(val[0]) == dict:
                newKeys = iter_search_keys(val[0])
                if newKeys:
                    for key in newKeys or []:
                        lKeys.append(key)
    return lKeys

'''
## TEST ##
lKeys = iterSearch(dicLoc)
print 'lKeys = ', lKeys
'''

