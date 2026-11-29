"""
extensions.py -- Calcul des extensions (Reiter) et conséquences sceptique/crédule.

Algorithme du cours (diapo 14), exploré dans tous les ordres possibles :
  1. E <- Th(W)
  2. choisir un défaut non encore appliqué, applicable : prérequis prouvé dans E
     et aucune négation de justification dans E ; alors E <- Th(E U {conséquent})
  3. répéter jusqu'à ce qu'aucun défaut ne soit applicable (processus fermé)
  4. contrôle final : aucun défaut appliqué n'est bloqué par le E final
  5. recommencer pour chaque choix possible -> toutes les extensions
E est représenté par une liste génératrice (W + conséquents appliqués).
"""
from dataclasses import dataclass, field

from formules import Non as non, afficher_formule, variables, VRAI
from raisonnement import (consequence, coherent, equivalents_ensembles,
                          litteraux_deduits)


class ErreurCalcul(Exception):
    pass



def prerequis_prouve(E, d):
    return d.prerequis == VRAI or consequence(E, d.prerequis)


def defaut_bloque(E, d):
    """Bloqué : la négation d'une justification est déjà dans E."""
    return any(consequence(E, non(b)) for b in d.justifications)


def defaut_applicable(E, d):
    return prerequis_prouve(E, d) and not defaut_bloque(E, d)



class Extension:
    def __init__(self, W, instances, ordre):
        self.ordre = list(ordre)                           
        self.etiquettes = [instances[i][0] for i in self.ordre]
        self.appliques = [instances[i][1] for i in self.ordre]
        base = []
        for f in list(W) + [d.consequent for d in self.appliques]:
            if f not in base:
                base.append(f)
        self.base = base
        self.coherente = coherent(base)
        toutes = list(W) + [x for _, d in instances for x in
                            (d.prerequis, d.consequent) + tuple(d.justifications)]
        self.litteraux = litteraux_deduits(base, variables(toutes)) if self.coherente else []

    def contient(self, phi):
        return consequence(self.base, phi)

    def texte_base(self, ascii=False):
        return "Th({" + ", ".join(afficher_formule(f, ascii) for f in self.base) + "})"

    def texte_litteraux(self):
        if not self.coherente:
            return "(extension incohérente : elle contient toutes les formules)"
        return ", ".join(afficher_formule(l) for l in self.litteraux) or "(aucun)"

    def texte_defauts(self):
        return ", ".join(self.etiquettes) or "(aucun)"

    def en_dict(self):
        return {"base": [afficher_formule(f, ascii=True) for f in self.base],
                "litteraux": [afficher_formule(l, ascii=True) for l in self.litteraux],
                "defauts_appliques": list(self.etiquettes),
                "coherente": self.coherente}


def calculer_extensions(W, instances, max_etats=200000):
    """W : formules ; instances : liste de (étiquette, Defaut clos)."""
    W, instances = list(W), list(instances)
    D = [d for _, d in instances]
    visites, trouvees = set(), []

    def explorer(ordre, appliques):
        if appliques in visites:                 
            return
        visites.add(appliques)
        if len(visites) > max_etats:
            raise ErreurCalcul("Calcul interrompu : plus de %d états explorés." % max_etats)
        E = W + [D[i].consequent for i in ordre]
        if any(defaut_bloque(E, D[i]) for i in ordre):
            return
        applicables = [i for i in range(len(D))
                       if i not in appliques and defaut_applicable(E, D[i])]
        if not applicables:                     
            ext = Extension(W, instances, ordre)
            if not any(equivalents_ensembles(o.base, ext.base) for o in trouvees):
                trouvees.append(ext)
            return
        for i in applicables:
            explorer(ordre + [i], appliques | frozenset([i]))

    explorer([], frozenset())
    return trouvees


def extensions_de(theorie, max_etats=200000):
    return calculer_extensions(theorie.W, theorie.instances(), max_etats)



@dataclass
class ResultatConsequence:
    mode: str
    phi: tuple
    reponse: bool
    avec: list = field(default_factory=list)       
    sans: list = field(default_factory=list)
    aucune_extension: bool = False

    def texte(self):
        phi = afficher_formule(self.phi)
        if self.aucune_extension:
            if self.mode == "sceptique":
                return ("La théorie n'a aucune extension : « %s » est conséquence sceptique "
                        "(vrai à vide, 'dans toutes les extensions' d'un ensemble vide)." % phi)
            return ("La théorie n'a aucune extension : « %s » n'est pas conséquence "
                    "crédule." % phi)
        nom = lambda ks: ", ".join("E%d" % k for k in ks)
        if self.mode == "sceptique":
            if self.reponse:
                return "OUI : « %s » est dans toutes les extensions (%s)." % (phi, nom(self.avec))
            return ("NON : « %s » n'est pas dans %s (elle est dans : %s)."
                    % (phi, nom(self.sans), nom(self.avec) or "aucune"))
        if self.reponse:
            return "OUI : « %s » est dans au moins une extension (%s)." % (phi, nom(self.avec))
        return "NON : « %s » n'est dans aucune extension." % phi


def _repartition(extensions, phi):
    avec, sans = [], []
    for k, e in enumerate(extensions, 1):
        (avec if e.contient(phi) else sans).append(k)
    return avec, sans


def consequence_sceptique(extensions, phi):
    avec, sans = _repartition(extensions, phi)
    return ResultatConsequence("sceptique", phi, not sans, avec, sans, not extensions)


def consequence_credule(extensions, phi):
    avec, sans = _repartition(extensions, phi)
    return ResultatConsequence("crédule", phi, bool(avec), avec, sans, not extensions)


# -- créativité : niveau d'acceptation (diapo 22) et explication des défauts ---------
NIVEAUX = {
    1: "Niveau 1 : fait certain, φ ∈ Th(W) (sceptique et crédule l'acceptent).",
    2: "Niveau 2 : φ n'est pas dans Th(W) mais figure dans TOUTES les extensions "
       "(sceptique et crédule).",
    3: "Niveau 3 : φ figure dans certaines extensions seulement (crédule uniquement).",
    4: "Niveau 4 : φ ne figure dans aucune extension (refusée par tous).",
}


def niveau_acceptation(W, extensions, phi):
    """1 à 4 (hiérarchie du cours) ; None s'il n'y a aucune extension."""
    if not extensions:
        return None
    if consequence(W, phi):
        return 1
    avec, sans = _repartition(extensions, phi)
    if not sans:
        return 2
    return 3 if avec else 4


def expliquer_extension(ext, instances):
    """Pour chaque défaut (instance), pourquoi il est appliqué ou non dans ext.
    Retourne [(étiquette, statut, texte)]."""
    res = []
    appliques = set(ext.etiquettes)
    for etiq, d in instances:
        pre_ok = prerequis_prouve(ext.base, d)
        refutees = [b for b in d.justifications if consequence(ext.base, non(b))]
        if etiq in appliques:
            rang = ext.etiquettes.index(etiq) + 1
            pre = ("prérequis vide" if d.prerequis == VRAI
                   else "prérequis « %s » prouvé" % afficher_formule(d.prerequis))
            res.append((etiq, "appliqué",
                        "appliqué en position %d : %s, justification(s) non réfutée(s) ; "
                        "ajoute « %s »." % (rang, pre, afficher_formule(d.consequent))))
            continue
        raisons = []
        if not pre_ok:
            raisons.append("le prérequis « %s » n'est pas prouvé" % afficher_formule(d.prerequis))
        if refutees:
            raisons.append("la justification « %s » est réfutée (l'extension prouve sa "
                           "négation)" % afficher_formule(refutees[0]))
        res.append((etiq, "bloqué" if refutees else "non prouvé",
                    "non appliqué : " + " et ".join(raisons or ["raison inconnue"]) + "."))
    return res


def decrire_extension(ext, numero):
    return {"nom": "E%d" % numero, "base": ext.texte_base(),
            "litteraux": ext.texte_litteraux(), "defauts": ext.texte_defauts()}

def conflits_entre_defauts(W, instances):
    """Retourne [(etiq_i, etiq_j, raison)].
    Conflit : W + conséquents de di et dj bloque di ou dj.
    (i == j : le défaut détruit sa propre justification ;
     etiq_j = None : le défaut est déjà bloqué par W seul.)"""
    res = []
    n = len(instances)
    for i in range(n):
        ei, di = instances[i]
        if defaut_bloque(list(W), di):
            res.append((ei, None, "bloqué dès le départ : W réfute sa justification"))
            continue
        for j in range(i, n):
            ej, dj = instances[j]
            E = list(W) + [di.consequent, dj.consequent]
            if i == j:
                if defaut_bloque(E, di):
                    res.append((ei, ei, "son conséquent réfute sa propre justification"))
            else:
                if defaut_bloque(list(W), dj):
                    continue
                if defaut_bloque(E, di):
                    res.append((ei, ej, "appliquer %s réfute une justification de %s"
                                % (ej, ei)))
                elif defaut_bloque(E, dj):
                    res.append((ei, ej, "appliquer %s réfute une justification de %s"
                                % (ei, ej)))
    return res