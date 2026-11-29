
import sys
from functools import lru_cache

from formules import Non, atomes, afficher_formule, Var

sys.setrecursionlimit(20000)


def _codage_cnf(formules):
    """Forme clausale équi-satisfiable (Tseitin). Clauses = listes d'entiers."""
    numeros, memo, clauses, compteur = {}, {}, [], [0]

    def neuf():
        compteur[0] += 1
        return compteur[0]

    def lit(f):
        if f in memo:
            return memo[f]
        t = f[0]
        if t == "var":
            if f[1] not in numeros:
                numeros[f[1]] = neuf()
            r = numeros[f[1]]
        elif t == "const":
            r = neuf()
            clauses.append([r] if f[1] else [-r])
        elif t == "not":
            r = -lit(f[1])
        else:
            a, b = lit(f[1]), lit(f[2])
            v = neuf()
            if t == "and":
                clauses.extend([[-v, a], [-v, b], [v, -a, -b]])
            elif t == "or":
                clauses.extend([[-v, a, b], [v, -a], [v, -b]])
            elif t == "imp":
                clauses.extend([[-v, -a, b], [v, a], [v, -b]])
            elif t == "iff":
                clauses.extend([[-v, -a, b], [-v, a, -b], [v, a, b], [v, -a, -b]])
            else:
                raise ValueError("opérateur inconnu : %s" % t)
            r = v
        memo[f] = r
        return r

    for f in formules:
        clauses.append([lit(f)])
    return clauses


def _simplifier(clauses, litteral):
    """Affecte `litteral` à vrai ; None si une clause devient vide."""
    sortie = []
    for c in clauses:
        if litteral in c:
            continue
        if -litteral in c:
            c = [x for x in c if x != -litteral]
            if not c:
                return None
        sortie.append(c)
    return sortie


def _dpll(clauses):
    while True:
        unite = next((c[0] for c in clauses if len(c) == 1), None)
        if unite is None:
            break
        clauses = _simplifier(clauses, unite)
        if clauses is None:
            return False
    if not clauses:
        return True
    choix = min(clauses, key=len)[0]
    for lit in (choix, -choix):
        reste = _simplifier(clauses, lit)
        if reste is not None and _dpll(reste):
            return True
    return False


@lru_cache(maxsize=None)
def _sat(ensemble):
    return _dpll(_codage_cnf(sorted(ensemble, key=repr)))


@lru_cache(maxsize=None)
def _conseq(ensemble, phi):
    return not _sat(ensemble | frozenset([Non(phi)]))


# --------------------------------------------------------------------------
# API publique
# --------------------------------------------------------------------------
def satisfiable(formules):
    return _sat(frozenset(formules))


def coherent(formules):
    """Un ensemble est cohérent s'il est satisfiable."""
    return satisfiable(formules)


def consequence(formules, phi):
    """formules |= phi (tout ensemble incohérent a toutes les conséquences)."""
    return _conseq(frozenset(formules), phi)


def tautologie(f):
    return consequence([], f)


def equivalents_ensembles(A, B):
    """Th(A) = Th(B)."""
    return all(consequence(B, f) for f in A) and all(consequence(A, f) for f in B)


def noyau_incoherent(formules):
    """Indices d'un sous-ensemble incohérent minimal ([] si cohérent)."""
    formules = list(formules)
    if coherent(formules):
        return []
    noyau, i = list(range(len(formules))), 0
    while i < len(noyau):
        essai = noyau[:i] + noyau[i + 1:]
        if not coherent([formules[k] for k in essai]):
            noyau = essai
        else:
            i += 1
    return noyau


def litteraux_deduits(formules, atomes_a_tester=None):
    
    formules = list(formules)
    if not coherent(formules):
        return []
    if atomes_a_tester is None:
        atomes_a_tester = set()
        for f in formules:
            atomes_a_tester |= atomes(f)
    res = []
    for a in sorted(atomes_a_tester):
        v = Var(a)
        if consequence(formules, v):
            res.append(v)
        elif consequence(formules, Non(v)):
            res.append(Non(v))
    return res


def afficher_ensemble(formules, ascii=False):
    return "{" + ", ".join(afficher_formule(f, ascii) for f in formules) + "}"
