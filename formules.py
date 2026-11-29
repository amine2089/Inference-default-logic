'''
Formula structures and the parser together: the connectors, lire_formule(texte)
 (text to formula, with error messages), 
afficher_formule (formula back to text), and helpers such as atomes and variables
'''

"""
formules.py -- Formules propositionnelles représentées par des CLASSES,
avec le parseur (lecture) et l'afficheur (écriture) dans le même fichier.

Hiérarchie de classes :

    Formule              (classe de base)
     ├── Var             atome : p, v, Q, Oiseau(tweety)
     ├── Const           Vrai / Faux
     ├── Non             ~f
     └── Binaire         deux sous-formules : gauche, droite
          ├── Et         f & g
          ├── Ou         f | g
          ├── Imp        f -> g
          └── Equiv      f <-> g

Toutes les classes sont « frozen » : une formule ne change jamais après sa
création. Deux formules identiques sont égales (==) et ont le même hash, donc on
peut les mettre dans des ensembles (set) et des dictionnaires.

 text typed by the user  ──(parser)──►  formula objects  ──(printer)──►  text on screen
      "p & q -> r"                      Imp(Et(p,q), r)                    "p ∧ q → r"
"""
from dataclasses import dataclass


# ==========================================================================
# 1. LES CLASSES
# ==========================================================================
class Formule:
    """Classe de base. Chaque sous-classe sait s'afficher et lister ses atomes."""
    priorite = 0        # sert à décider quand mettre des parenthèses à l'affichage

    def afficher(self, ascii=False):
        raise NotImplementedError

    def atomes(self):
        """Ensemble des noms d'atomes qui apparaissent dans la formule."""
        raise NotImplementedError

    def __str__(self):
        return self.afficher()


@dataclass(frozen=True)
class Var(Formule):
    nom: str                    # "p"  ou  "Oiseau(tweety)"
    priorite = 6

    def afficher(self, ascii=False):
        return self.nom

    def atomes(self):
        return {self.nom}


@dataclass(frozen=True)
class Const(Formule):
    valeur: bool                # True = Vrai, False = Faux
    priorite = 6

    def afficher(self, ascii=False):
        if ascii:
            return "true" if self.valeur else "false"
        return "Vrai" if self.valeur else "Faux"

    def atomes(self):
        return set()


VRAI = Const(True)
FAUX = Const(False)


@dataclass(frozen=True)
class Non(Formule):
    sous: Formule
    priorite = 5

    def afficher(self, ascii=False):
        s = self.sous.afficher(ascii)
        if self.sous.priorite < self.priorite:      # ~(p & q), pas ~p & q
            s = "(" + s + ")"
        return ("~" if ascii else "¬") + s

    def atomes(self):
        return self.sous.atomes()


@dataclass(frozen=True)
class Binaire(Formule):
    """Parent commun de Et, Ou, Imp, Equiv (évite de répéter le code)."""
    gauche: Formule
    droite: Formule
    sym_ascii = "?"
    sym_unicode = "?"
    assoc = "gauche"            # côté où l'on peut enchaîner sans parenthèses

    def afficher(self, ascii=False):
        def fils(f, cote):
            s = f.afficher(ascii)
            # parenthèses si le fils est moins prioritaire, ou de même priorité
            # mais du « mauvais » côté de l'associativité
            if f.priorite < self.priorite or (f.priorite == self.priorite
                                               and cote != self.assoc):
                s = "(" + s + ")"
            return s
        sym = self.sym_ascii if ascii else self.sym_unicode
        return fils(self.gauche, "gauche") + sym + fils(self.droite, "droite")

    def atomes(self):
        return self.gauche.atomes() | self.droite.atomes()


@dataclass(frozen=True)
class Et(Binaire):
    priorite = 4
    sym_ascii, sym_unicode, assoc = " & ", " ∧ ", "gauche"


@dataclass(frozen=True)
class Ou(Binaire):
    priorite = 3
    sym_ascii, sym_unicode, assoc = " | ", " ∨ ", "gauche"


@dataclass(frozen=True)
class Imp(Binaire):
    priorite = 2
    sym_ascii, sym_unicode, assoc = " -> ", " → ", "droite"     # a->b->c = a->(b->c)


@dataclass(frozen=True)
class Equiv(Binaire):
    priorite = 1
    sym_ascii, sym_unicode, assoc = " <-> ", " ↔ ", "gauche"


def afficher_formule(f, ascii=False):
    """ascii=True : texte relisible par lire_formule (utile pour sauvegarder)."""
    return f.afficher(ascii)


# ==========================================================================
# 2. LE PARSEUR
#    texte  --(tokeniser)-->  liste de jetons  --(Parseur)-->  objet Formule
# ==========================================================================

# 2a. Tokeniser : découper le texte en « mots » (jetons).
#     Les symboles longs d'abord : "<->" avant "->" avant "-".
_SYMBOLES = [
    ("<->", "IFF"), ("↔", "IFF"),
    ("->", "IMP"), ("→", "IMP"),
    ("~", "NOT"), ("¬", "NOT"), ("!", "NOT"),
    ("&", "AND"), ("∧", "AND"),
    ("|", "OR"), ("∨", "OR"),
    ("(", "LP"), (")", "RP"), (",", "COMMA"),
]
_CONSTANTES = {"true": True, "vrai": True, "false": False, "faux": False}


def _tokeniser(texte):
    """Retourne une liste de (type, valeur, position). Termine par ("FIN", "", n)."""
    jetons, i, n = [], 0, len(texte)
    while i < n:
        c = texte[i]
        if c.isspace():
            i += 1
            continue
        for symbole, nom in _SYMBOLES:
            if texte.startswith(symbole, i):
                jetons.append((nom, symbole, i))
                i += len(symbole)
                break
        else:                                   # aucun symbole : mot ou erreur
            if c.isalnum() or c == "_":
                j = i
                while j < n and (texte[j].isalnum() or texte[j] == "_"):
                    j += 1
                jetons.append(("ID", texte[i:j], i))
                i = j
            elif c in ":/":
                raise ValueError("Le symbole « %s » (position %d) est réservé à la saisie "
                                 "d'un défaut : il ne peut pas être dans une formule"
                                 % (c, i + 1))
            else:
                raise ValueError("Caractère inattendu « %s » à la position %d"
                                 % (c, i + 1))
    jetons.append(("FIN", "", n))
    return jetons


# 2b. Grammaire (de la priorité la plus faible à la plus forte) :
#
#   equiv   :=  implique ( "<->" implique )*        enchaîne vers la gauche
#   implique:=  ou [ "->" implique ]                récursif à droite
#   ou      :=  et ( "|" et )*
#   et      :=  non ( "&" non )*
#   non     :=  "~" non  |  atome
#   atome   :=  "(" equiv ")"  |  ID [ "(" ID ("," ID)* ")" ]
#
# Une méthode par règle. Chaque niveau appelle le niveau juste au-dessus
# (plus prioritaire) : c'est ça qui donne les bonnes priorités.
class _Parseur:
    def __init__(self, texte):
        self.jetons = _tokeniser(texte)
        self.k = 0                              # position dans la liste de jetons

    def courant(self):
        return self.jetons[self.k]

    def avancer(self):
        jet = self.jetons[self.k]
        self.k = min(self.k + 1, len(self.jetons) - 1)
        return jet

    def analyser(self):
        if self.courant()[0] == "FIN":
            raise ValueError("Formule vide")
        f = self.equiv()
        type_, val, pos = self.courant()
        if type_ != "FIN":                      # il reste du texte non consommé
            if type_ == "RP":
                raise ValueError("Parenthèse fermante « ) » en trop (position %d)" % (pos + 1))
            if type_ in ("ID", "LP"):
                raise ValueError("Connecteur manquant avant « %s » (position %d)"
                                 % (val, pos + 1))
            raise ValueError("Symbole inattendu « %s » (position %d)" % (val, pos + 1))
        return f

    def equiv(self):
        f = self.implique()
        while self.courant()[0] == "IFF":       # boucle : a<->b<->c = (a<->b)<->c
            self.avancer()
            f = Equiv(f, self.implique())
        return f

    def implique(self):
        f = self.ou()
        if self.courant()[0] == "IMP":          # récursion : a->b->c = a->(b->c)
            self.avancer()
            return Imp(f, self.implique())
        return f

    def ou(self):
        f = self.et()
        while self.courant()[0] == "OR":
            self.avancer()
            f = Ou(f, self.et())
        return f

    def et(self):
        f = self.non()
        while self.courant()[0] == "AND":
            self.avancer()
            f = Et(f, self.non())
        return f

    def non(self):
        if self.courant()[0] == "NOT":
            self.avancer()
            return Non(self.non())              # ~~p : le non peut se répéter
        return self.atome()

    def atome(self):
        type_, val, pos = self.courant()
        if type_ == "LP":                       # ( formule )
            self.avancer()
            if self.courant()[0] == "RP":
                raise ValueError("Parenthèses vides (position %d)" % (pos + 1))
            f = self.equiv()                    # on repart du niveau le plus bas
            if self.courant()[0] != "RP":
                raise ValueError("Parenthèse fermante manquante : celle ouverte à la "
                                 "position %d n'est jamais fermée" % (pos + 1))
            self.avancer()
            return f
        if type_ == "ID":
            self.avancer()
            if self.courant()[0] == "LP":       # prédicat : Nom(arg1, arg2...)
                return self.predicat(val, pos)
            if val.lower() in _CONSTANTES:
                return Const(_CONSTANTES[val.lower()])
            return Var(val)                     # proposition simple : p, Q
        if type_ == "FIN":
            raise ValueError("Formule incomplète : il manque un opérande à la fin")
        if type_ in ("AND", "OR", "IMP", "IFF"):
            raise ValueError("Opérande manquant avant « %s » (position %d)" % (val, pos + 1))
        if type_ == "RP":
            raise ValueError("Opérande manquant avant « ) » (position %d)" % (pos + 1))
        raise ValueError("Symbole inattendu « %s » (position %d)" % (val, pos + 1))

    def predicat(self, nom, pos):
        # Convention de l'énoncé : prédicat = majuscule initiale (P(x)).
        if not nom[0].isupper():
            raise ValueError("Le prédicat « %s » (position %d) doit commencer par une "
                             "majuscule, par ex. %s(x)" % (nom, pos + 1, nom.capitalize()))
        self.avancer()                          # consomme "("
        args = []
        while True:
            type_, val, p = self.courant()
            if type_ != "ID":
                raise ValueError("Argument attendu dans le prédicat « %s » (position %d)"
                                 % (nom, p + 1))
            args.append(val)
            self.avancer()
            if self.courant()[0] == "COMMA":
                self.avancer()
                continue
            break
        if self.courant()[0] != "RP":
            raise ValueError("Parenthèse fermante manquante pour le prédicat « %s »" % nom)
        self.avancer()
        return Var("%s(%s)" % (nom, ",".join(args)))


def lire_formule(texte):
    """Transforme un texte en objet Formule. Lève ValueError (message en français)."""
    if not isinstance(texte, str):
        raise ValueError("La formule doit être une chaîne de caractères")
    return _Parseur(texte).analyser()