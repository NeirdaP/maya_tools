# Python program to write JSON
# to a file


import json

def get_info () :
    ctr = name + '_ctr_guide'
    children = mc.listRelatives(ctr, allDescendents=True)
    for i, c in enumerate(children):
        color = mc.getAttr(c + '.overrideColor')

def write_json_file () :
    # Data to be written
    dictionary = {

    "item_type" : "controller",
    "side" : side,
    "name" : name,
    "parent" : parent,
    "shape_type" : nurbsCurve,
    "matrix" : matrix,
    "scale" : scale,
    "shape_direction" : shape_direction,
    "shape_preset" : shape_preset,
    "color" : color,
    }

    # Serializing json
    json_object = json.dumps(dictionary, indent=4)

    # Writing to sample.json
    with open("sample.json", "w") as outfile:
        outfile.write(json_object)

def read_json_file () :

    # Opening JSON file
    with open('sample.json', 'r') as openfile:
    # Reading from json file
        json_object = json.load(openfile)

    print(json_object)
    print(type(json_object))