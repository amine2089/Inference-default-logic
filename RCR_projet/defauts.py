
from dataclasses import dataclass

from formules import (VRAI, lire_formule, afficher_formule, variables_libres,
                      constantes_de, substituer)
from raisonnement import coherent


@dataclass(frozen=True)
class Defaut:
    prerequis: tuple
    justifications: tuple
    consequent: tuple

    
    def afficher(self, ascii=False):
        pre = "" if self.prerequis == VRAI else afficher_formule(self.prerequis, ascii)
        just = ", ".join(afficher_formule(b, ascii) for b in self.justifications)
        cons = afficher_formule(self.consequent, ascii)
        return "%s : %s / %s" % (pre, just, cons) if pre else ": %s / %s" % (just, cons)

    def __str__(self):
        return self.afficher()

   
    def est_normal(self):
        return len(self.justifications) == 1 and self.justifications[0] == self.consequent

    def est_semi_normal(self):
        if len(self.justifications) != 1 or self.est_normal():
            return False
        j = self.justifications[0]
        return j[0] == "and" and self.consequent in (j[1], j[2])

    def type(self):
        if self.est_normal():
            return "normal"
        if self.est_semi_normal():
            return "semi-normal"
        return "général"

    def _formules(self):
        return (self.prerequis, self.consequent) + tuple(self.justifications)

    def variables(self):
        res = set()
        for f in self._formules():
            res |= variables_libres(f)
        return sorted(res)

    def constantes(self):
        res = set()
        for f in self._formules():
            res |= constantes_de(f)
        return res

    def instancier(self, correspondance):
        return Defaut(substituer(self.prerequis, correspondance),
                      tuple(substituer(b, correspondance) for b in self.justifications),
                      substituer(self.consequent, correspondance))


def _decouper_virgules(texte):
    """Découpe sur les virgules hors parenthèses (P(x,y) reste entier)."""
    morceaux, prof, cour = [], 0, []
    for c in texte:
        prof += (c == "(") - (c == ")")
        if c == "," and prof == 0:
            morceaux.append("".join(cour))
            cour = []
        else:
            cour.append(c)
    morceaux.append("".join(cour))
    return morceaux


FORME = "prérequis : justifications / conséquent"


def lire_defaut(texte):
    """Lit « prérequis : just1, just2 / conséquent ». Lève ValueError sinon."""
    if not isinstance(texte, str) or not texte.strip():
        raise ValueError("Défaut vide. Forme attendue : " + FORME)
    nb_dp, nb_barre = texte.count(":"), texte.count("/")
    if nb_dp == 0:
        raise ValueError("Le symbole « : » est manquant. Forme attendue : " + FORME)
    if nb_barre == 0:
        raise ValueError("Le symbole « / » est manquant. Forme attendue : " + FORME)
    if nb_dp > 1:
        raise ValueError("Le défaut contient %d symboles « : » ; il en faut un seul" % nb_dp)
    if nb_barre > 1:
        raise ValueError("Le défaut contient %d symboles « / » ; il en faut un seul" % nb_barre)
    if texte.index(":") > texte.index("/"):
        raise ValueError("Le « : » doit précéder le « / ». Forme attendue : " + FORME)

    pre_txt, reste = texte.split(":")
    just_txt, cons_txt = reste.split("/")

    if pre_txt.strip() == "":
        prerequis = VRAI                      
    else:
        try:
            prerequis = lire_formule(pre_txt)
        except ValueError as e:
            raise ValueError("Prérequis incorrect « %s » : %s" % (pre_txt.strip(), e))

    if just_txt.strip() == "":
        raise ValueError("Il faut au moins une justification entre « : » et « / »")
    justifications = []
    for morceau in _decouper_virgules(just_txt):
        if morceau.strip() == "":
            raise ValueError("Justification vide (virgule en trop ?)")
        try:
            justifications.append(lire_formule(morceau))
        except ValueError as e:
            raise ValueError("Justification incorrecte « %s » : %s" % (morceau.strip(), e))

    if cons_txt.strip() == "":
        raise ValueError("Le conséquent (après « / ») est vide")
    try:
        consequent = lire_formule(cons_txt)
    except ValueError as e:
        raise ValueError("Conséquent incorrect « %s » : %s" % (cons_txt.strip(), e))

    return Defaut(prerequis, tuple(justifications), consequent)


def avertissements_defaut(d, W=None):
   
    av = []
    for b in d.justifications:
        sb = afficher_formule(b)
        if not coherent([b]):
            av.append("La justification « %s » est incohérente : le défaut ne sera "
                      "jamais applicable." % sb)
        elif W is not None and not d.variables() and not coherent(list(W) + [b]):
            av.append("La justification « %s » est contredite par W : le défaut est "
                      "bloqué tant que W ne change pas." % sb)
        elif not coherent([d.consequent, b]):
            av.append("Le conséquent « %s » contredit la justification « %s » : appliqué, "
                      "le défaut détruit sa propre justification (théorie possiblement "
                      "sans extension)." % (afficher_formule(d.consequent), sb))
    if d.prerequis != VRAI and not coherent([d.prerequis]):
        av.append("Le prérequis « %s » est incohérent : le défaut ne sera jamais "
                  "applicable." % afficher_formule(d.prerequis))
    return av
