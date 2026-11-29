"""
formules.py -- Formules propositionnelles : structures, lecture et affichage.

Une formule est un tuple (immuable, donc utilisable dans des ensembles) :
    ("var", "P(x)")   atome (proposition ou prédicat instancié)
    ("const", True)   Vrai / Faux
    ("not", f)        négation
    ("and"|"or"|"imp"|"iff", f, g)

Conventions de saisie (énoncé du mini-projet) :
    * proposition simple : un mot            p, v, Q
    * prédicat           : majuscule initiale P(x), Oiseau(tweety)
    * variable           : une seule lettre minuscule (x, y, z...)
    * constante          : tout autre argument (karim, tweety...)
Connecteurs : ~ (non)  & (et)  | (ou)  -> (implique)  <-> (équivaut)
"""
import re

VRAI = ("const", True)
FAUX = ("const", False)


def Var(nom):
    return ("var", nom)


def Non(f):
    return ("not", f)


def Et(f, g):
    return ("and", f, g)


def Ou(f, g):
    return ("or", f, g)


def Imp(f, g):
    return ("imp", f, g)


def Equiv(f, g):
    return ("iff", f, g)


# --------------------------------------------------------------------------
# Analyse lexicale
# --------------------------------------------------------------------------
_SYMBOLES = [
    ("<->", "IFF"), ("↔", "IFF"),
    ("->", "IMP"), ("→", "IMP"),
    ("~", "NOT"), ("¬", "NOT"), ("!", "NOT"),
    ("&", "AND"), ("∧", "AND"),
    ("|", "OR"), ("∨", "OR"),
    ("(", "LP"), (")", "RP"), (",", "COMMA"),
]
_CONSTANTES = {"true": True, "vrai": True, "false": False, "faux": False}


def _message_caractere(c, pos):
    if c == "-":
        return "Connecteur inconnu « - » (position %d) : l'implication s'écrit ->" % pos
    if c == "<":
        return "Connecteur inconnu « < » (position %d) : l'équivalence s'écrit <->" % pos
    if c in "=>":
        return ("Symbole « %s » inconnu (position %d) : utilisez -> ou <->" % (c, pos))
    if c in ":/":
        return ("Le symbole « %s » (position %d) est réservé à la saisie d'un défaut "
                "(prérequis : justifications / conséquent)" % (c, pos))
    return "Caractère inattendu « %s » à la position %d" % (c, pos)


def _tokeniser(texte):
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
        else:
            if c.isalnum() or c == "_":
                j = i
                while j < n and (texte[j].isalnum() or texte[j] == "_"):
                    j += 1
                jetons.append(("ID", texte[i:j], i))
                i = j
            else:
                raise ValueError(_message_caractere(c, i + 1))
    jetons.append(("FIN", "", n))
    return jetons



class _Parseur:
    def __init__(self, texte):
        self.jetons = _tokeniser(texte)
        self.k = 0

    def cour(self):
        return self.jetons[self.k]

    def avancer(self):
        jet = self.jetons[self.k]
        self.k = min(self.k + 1, len(self.jetons) - 1)
        return jet

    def analyser(self):
        if self.cour()[0] == "FIN":
            raise ValueError("Formule vide")
        f = self.equiv()
        type_, val, pos = self.cour()
        if type_ != "FIN":
            if type_ == "RP":
                raise ValueError("Parenthèse fermante « ) » en trop (position %d)" % (pos + 1))
            if type_ in ("ID", "LP"):
                raise ValueError("Connecteur manquant avant « %s » (position %d)"
                                 % (val, pos + 1))
            raise ValueError("Symbole inattendu « %s » (position %d)" % (val, pos + 1))
        return f

    def equiv(self):
        g = self.implique()
        while self.cour()[0] == "IFF":
            self.avancer()
            g = Equiv(g, self.implique())
        return g

    def implique(self):
        g = self.ou()
        if self.cour()[0] == "IMP":
            self.avancer()
            return Imp(g, self.implique())      
        return g

    def ou(self):
        g = self.et()
        while self.cour()[0] == "OR":
            self.avancer()
            g = Ou(g, self.et())
        return g

    def et(self):
        g = self.non()
        while self.cour()[0] == "AND":
            self.avancer()
            g = Et(g, self.non())
        return g

    def non(self):
        if self.cour()[0] == "NOT":
            self.avancer()
            return Non(self.non())
        return self.atome()

    def atome(self):
        type_, val, pos = self.cour()
        if type_ == "LP":
            self.avancer()
            if self.cour()[0] == "RP":
                raise ValueError("Parenthèses vides (position %d)" % (pos + 1))
            f = self.equiv()
            if self.cour()[0] != "RP":
                raise ValueError("Parenthèse fermante manquante : celle ouverte "
                                 "à la position %d n'est jamais fermée" % (pos + 1))
            self.avancer()
            return f
        if type_ == "ID":
            self.avancer()
            if self.cour()[0] == "LP":
                return self.predicat(val, pos)
            if val.lower() in _CONSTANTES:
                return VRAI if _CONSTANTES[val.lower()] else FAUX
            return Var(val)
        if type_ == "FIN":
            raise ValueError("Formule incomplète : il manque un opérande à la fin")
        if type_ in ("AND", "OR", "IMP", "IFF"):
            raise ValueError("Opérande manquant avant « %s » (position %d)" % (val, pos + 1))
        if type_ == "RP":
            raise ValueError("Opérande manquant avant « ) » (position %d)" % (pos + 1))
        raise ValueError("Symbole inattendu « %s » (position %d)" % (val, pos + 1))

    def predicat(self, nom, pos):
        if not nom[0].isupper():
            raise ValueError("Le prédicat « %s » (position %d) doit commencer par une "
                             "majuscule, par ex. %s(x)" % (nom, pos + 1, nom.capitalize()))
        self.avancer()                          
        args = []
        while True:
            type_, val, p = self.cour()
            if type_ != "ID":
                raise ValueError("Argument attendu dans le prédicat « %s » (position %d)"
                                 % (nom, p + 1))
            args.append(val)
            self.avancer()
            if self.cour()[0] == "COMMA":
                self.avancer()
                continue
            break
        if self.cour()[0] != "RP":
            raise ValueError("Parenthèse fermante manquante pour le prédicat « %s »" % nom)
        self.avancer()
        return Var("%s(%s)" % (nom, ",".join(args)))


def lire_formule(texte):
    """Transforme un texte en formule ; lève ValueError (message en français)."""
    if not isinstance(texte, str):
        raise ValueError("La formule doit être une chaîne de caractères")
    return _Parseur(texte).analyser()



_PREC = {"iff": 1, "imp": 2, "or": 3, "and": 4, "not": 5, "var": 6, "const": 6}
_UNI = {"not": "¬", "and": " ∧ ", "or": " ∨ ", "imp": " → ", "iff": " ↔ "}
_ASC = {"not": "~", "and": " & ", "or": " | ", "imp": " -> ", "iff": " <-> "}


def afficher_formule(f, ascii=False):
    """Texte de la formule (ascii=True : relisible par lire_formule)."""
    sym = _ASC if ascii else _UNI
    t = f[0]
    if t == "var":
        return f[1]
    if t == "const":
        return ("true" if f[1] else "false") if ascii else ("Vrai" if f[1] else "Faux")
    if t == "not":
        s = afficher_formule(f[1], ascii)
        return sym["not"] + ("(" + s + ")" if _PREC[f[1][0]] < _PREC["not"] else s)
    p = _PREC[t]

    def fils(c, droit):
        s = afficher_formule(c, ascii)
        pc = _PREC[c[0]]
        if pc < p or (pc == p and (t in ("imp", "iff") or droit)):
            return "(" + s + ")"
        return s

    return fils(f[1], False) + sym[t] + fils(f[2], True)



_PRED = re.compile(r"^([A-Za-z_]\w*)\((.*)\)$")


def atomes(f):
    """Ensemble des noms d'atomes d'une formule."""
    t = f[0]
    if t == "var":
        return {f[1]}
    if t == "const":
        return set()
    res = set()
    for sous in f[1:]:
        res |= atomes(sous)
    return res


def variables(formules):
    """Liste triée des atomes d'une liste de formules."""
    res = set()
    for f in formules:
        res |= atomes(f)
    return sorted(res)


def arguments(nom_atome):
    m = _PRED.match(nom_atome)
    return [a.strip() for a in m.group(2).split(",")] if m else []


def est_variable(arg):
    """Une variable est une seule lettre minuscule (x, y, z...)."""
    return len(arg) == 1 and arg.isalpha() and arg.islower()


def variables_libres(f):
    return {a for at in atomes(f) for a in arguments(at) if est_variable(a)}


def constantes_de(f):
    return {a for at in atomes(f) for a in arguments(at) if not est_variable(a)}


def substituer(f, correspondance):
    """Remplace les variables par des constantes ({'x': 'tweety'})."""
    t = f[0]
    if t == "const":
        return f
    if t == "var":
        m = _PRED.match(f[1])
        if not m:
            return f
        args = [correspondance.get(a.strip(), a.strip()) for a in m.group(2).split(",")]
        return Var("%s(%s)" % (m.group(1), ",".join(args)))
    return (t,) + tuple(substituer(s, correspondance) for s in f[1:])
