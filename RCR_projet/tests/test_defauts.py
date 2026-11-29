import pytest
from defauts import lire_defaut, avertissements_defaut
from formules import lire_formule as L, VRAI


def test_lecture_complete():
    d = lire_defaut("o : v, w / v")
    assert d.prerequis == L("o") and d.justifications == (L("v"), L("w")) and d.consequent == L("v")


def test_prerequis_vide():
    assert lire_defaut(": A / ~A").prerequis == VRAI


def test_justifications_avec_predicats():
    d = lire_defaut("P(x,y) : Q(x,y), R(x) / Q(x,y)")
    assert len(d.justifications) == 2


@pytest.mark.parametrize("texte", ["", "a b / c", "a : b c", "a / b : c", "a : b : c / d",
                                   "a : b / c / d", "a : / c", "a : b / ", "a : b,, c / d",
                                   "a & : b / c", "a : b / )"])
def test_defauts_incorrects(texte):
    with pytest.raises(ValueError):
        lire_defaut(texte)


def test_types():
    assert lire_defaut("a : b / b").type() == "normal"
    assert lire_defaut("a : b & c / b").type() == "semi-normal"
    assert lire_defaut("a : b / c").type() == "général"


def test_avertissement_justification_incoherente():
    d = lire_defaut("a : x & ~x / c")
    assert any("incohérente" in a for a in avertissements_defaut(d))


def test_avertissement_autodestruction():
    assert avertissements_defaut(lire_defaut(": A / ~A"))
    assert not avertissements_defaut(lire_defaut("a : b / b"))
