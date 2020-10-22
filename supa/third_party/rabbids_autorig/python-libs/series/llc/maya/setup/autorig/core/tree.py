
import maya.cmds as mc

class Tree(object):
    name	= ''
    child	= []

    def __init__(self,name):
        self.name	= name
        self.child	= []

    def add_child(self,child):
        self.child.append(child)

    def print_tree(self,depth=0):

        print '\t'*depth,self.name

        for ch in self.child:
            ch.print_tree(depth+1)

    def find(self,name):
        if self.name==name:
            return self

        for ch in self.child:

            f = ch.find(name)
            if f:
                return f

        return None

    def create_ns(self,root=''):
        print 'Creating',self.name
        mc.namespace(add=self.name, parent=':' + root)

        for ch in self.child:
            ch.create_ns(root+':'+self.name)



if __name__ == '__main__':

    root=Tree('Root')

    child1  = Tree('Child1')
    child2  = Tree('Child2')

    root.add_child(child1)
    root.add_child(child2)

    root.print_tree()

    print root.find('Child1')
    print root.find('Child4')

    root.find('Child1').add_child(Tree('Child10'))

    print root.print_tree()