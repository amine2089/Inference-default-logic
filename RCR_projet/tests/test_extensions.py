from theories import Theorie
from formules import lire_formule as L
from extensions import (extensions_de, consequence_sceptique, consequence_credule,
                        niveau_acceptation, expliquer_extension)


def theorie(W, D):
    t, _ = Theorie.depuis_textes("t", W, D)
    return t


def test_sans_defaut_une_extension_Th_W():
    exts = extensions_de(theorie(["p"], []))
    assert len(exts) == 1 and exts[0].contient(L("p"))


def test_sceptique_credule_niveaux():
    t = theorie(["A"], ["A : B / C", "A : ~C / ~B"])
    exts = extensions_de(t)
    assert len(exts) == 2
    assert consequence_sceptique(exts, L("A")).reponse
    assert consequence_sceptique(exts, L("C | ~B")).reponse
    assert not consequence_sceptique(exts, L("C")).reponse
    assert consequence_credule(exts, L("C")).reponse
    assert consequence_credule(exts, L("~B")).reponse
    assert not consequence_credule(exts, L("B")).reponse
    assert [niveau_acceptation(t.W, exts, L(x)) for x in ("A", "C | ~B", "C", "B")] == [1, 2, 3, 4]


def test_aucune_extension_cas_limite():
    exts = extensions_de(theorie([], [": A / ~A"]))
    assert exts == []
    assert consequence_sceptique(exts, L("A")).reponse
    assert not consequence_credule(exts, L("A")).reponse
    assert niveau_acceptation([], exts, L("A")) is None


def test_W_incoherent():
    exts = extensions_de(theorie(["p", "~p"], ["p : q / q"]))
    assert len(exts) == 1 and not exts[0].coherente


def test_explication():
    t = theorie(["Oiseau(tweety)", "Pingouin(tweety)", "Pingouin(tweety) -> ~Vole(tweety)"],
                ["Oiseau(tweety) : Vole(tweety) / Vole(tweety)"])
    ext = extensions_de(t)[0]
    (etiq, statut, texte), = expliquer_extension(ext, t.instances())
    assert statut == "bloqué" and "réfutée" in texte
