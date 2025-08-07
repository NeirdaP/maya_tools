# Sanity checks
_(Pour des raisons de temps, ce readme est en français, mais n'éhisez pas à le traduire)_

## Idée générale
Il y a un fichier checks.py dans `supa/tools/common/` qui va seulement servir à s'insérer dans les maya tools en créant
une classe Checks héritant de Tool, et en paramettrant le bouton avec couleur, nom et icone.

Il y a ensuite un package `supa/lib/py_tools/features/sanity_check` qui contient
tout le reste du code.
À l'intérieur, il y a un package `supa/lib/py_tools/features/sanity_check/view` qui contient tout ce qui va être pour
l'affichage avec QT.
Chaque fichier correspond à un affichage sauf buttons.py qui est pour définir la classe Button.

Dans `sanity_check/__init__.py`, il y a la classe Controller qui contient les méthodes qui sont appelées par d'autres
parties du programme.

Dans `sanity_check/checks.py`, il y a la classe Check ainsi que toutes ses classes filles.
Chaque classe fille (par exemple Name) est un type de check.

## Tuto : comment créer un nouveau check
### Version simple
#### Pour créer un nouveau check, il faut :
- Ouvrir `sanity_check/checks.py`
- Créer une classe en dessous de toutes les autres (pour conserver un ordre cohérent)
- Ajouter `Check` comme classe mère de la nouvelle classe
- Ajouter un `__init__()` avec un `super()` à l'intérieur
- Override le `run()`
- Ajouter une brève docstring avec l'information qui sera affichée en survolant le bouton
- Coder le test en utilisant `self.items` pour avoir tous les objets de la scène
- Dans le code, ajouter un élément à `self.warnings` ou `self.errors` selon la gravité du problème rencontré
- Ajouter un `super()` du run
#### Exemple :

```python
import smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test


class Foo(Check):
    def __init__(self, *args, **kwargs):
        super(Foo, self).__init__(*args, **kwargs)

    def run(self):
        """Run Foo test"""
        self.items = self.all_items  # il est recommende d'actualiser la liste si elle peut changer
        # print(self.items)  # pour verifier que la liste est bien remplie
        for item in self.items:
            if 'foo' not in item.name():
                self.errors[item] = "Does not have 'foo' in its name !"
        smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run()
```

### Version poussée
`WIP`