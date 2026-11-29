from formules import lire_formule as L
from raisonnement import (satisfiable, coherent, consequence, tautologie,
                          equivalents_ensembles, noyau_incoherent, litteraux_deduits)


def test_satisfiabilite():
    assert satisfiable([L("p"), L("p -> q")])
    assert not satisfiable([L("p"), L("~p")])
    assert not satisfiable([L("false")])


def test_consequence():
    assert consequence([L("p"), L("p -> q")], L("q"))
    assert not consequence([L("p -> q")], L("q"))
    assert consequence([], L("p | ~p"))
    assert consequence([L("p"), L("~p")], L("zzz"))        # incohérent => tout


def test_tautologie_equivalence():
    assert tautologie(L("(p -> q) <-> (~q -> ~p)"))
    assert equivalents_ensembles([L("p & q")], [L("p"), L("q")])
    assert not equivalents_ensembles([L("p")], [L("p"), L("q")])


def test_noyau_et_litteraux():
    assert sorted(noyau_incoherent([L("a"), L("b"), L("~a")])) == [0, 2]
    assert noyau_incoherent([L("a")]) == []
    lits = litteraux_deduits([L("p"), L("p -> ~v")])
    assert L("p") in lits and L("~v") in lits
