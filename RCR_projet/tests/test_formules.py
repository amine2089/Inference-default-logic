import pytest
from formules import (lire_formule, afficher_formule, Var, Non, Et, Imp, VRAI,
                      variables_libres, substituer)


def test_priorites_et_associativite():
    assert lire_formule("p & q | r") == ("or", ("and", Var("p"), Var("q")), Var("r"))
    assert lire_formule("p -> q -> r") == Imp(Var("p"), Imp(Var("q"), Var("r")))


def test_predicat_et_negation():
    assert lire_formule("~Oiseau(tweety)") == Non(Var("Oiseau(tweety)"))
    assert lire_formule("P(x, y)") == Var("P(x,y)")


def test_constantes():
    assert lire_formule("true") == VRAI


@pytest.mark.parametrize("texte", ["", "p &", "(p", "p)", "p q", "P(", "p(x)", "p => q",
                                   "p : q", "()", "& p"])
def test_formules_incorrectes(texte):
    with pytest.raises(ValueError):
        lire_formule(texte)


def test_aller_retour_ascii():
    for t in ["p -> ~v", "(p | q) & ~r", "A <-> (B -> C)", "~(p & q)"]:
        f = lire_formule(t)
        assert lire_formule(afficher_formule(f, ascii=True)) == f


def test_variables_et_substitution():
    f = lire_formule("Oiseau(x) -> Vole(x)")
    assert variables_libres(f) == {"x"}
    assert substituer(f, {"x": "tweety"}) == lire_formule("Oiseau(tweety) -> Vole(tweety)")
