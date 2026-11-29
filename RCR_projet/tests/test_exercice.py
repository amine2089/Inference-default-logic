"""Exemples du cours (chapitre 3) avec les résultats attendus."""
import pytest
from exemples import EXEMPLES, charger_exemple
from extensions import extensions_de, consequence_sceptique, consequence_credule
from formules import lire_formule as L


@pytest.mark.parametrize("nom", list(EXEMPLES))
def test_nombre_d_extensions(nom):
    t, _ = charger_exemple(nom)
    assert len(extensions_de(t)) == EXEMPLES[nom][3]


def test_tweety():
    exts = extensions_de(charger_exemple("1. Tweety est un oiseau (cours, ex. 1)")[0])
    assert consequence_sceptique(exts, L("Vole(tweety)")).reponse


def test_pingouin():
    exts = extensions_de(charger_exemple("2. Tweety est un pingouin (cours, ex. 2)")[0])
    assert consequence_sceptique(exts, L("~Vole(tweety)")).reponse
    assert not consequence_credule(exts, L("Vole(tweety)")).reponse


def test_nixon():
    exts = extensions_de(charger_exemple("4. Le diamant de Nixon (cours, ex. 4)")[0])
    assert consequence_credule(exts, L("Pacifiste(nixon)")).reponse
    assert consequence_credule(exts, L("~Pacifiste(nixon)")).reponse
    assert not consequence_sceptique(exts, L("Pacifiste(nixon)")).reponse
    assert not consequence_sceptique(exts, L("~Pacifiste(nixon)")).reponse


def test_controle_final():
    exts = extensions_de(charger_exemple("6. Contrôle final (cours)")[0])
    assert consequence_sceptique(exts, L("~A")).reponse
    assert not consequence_credule(exts, L("B")).reponse


def test_defaut_ouvert():
    exts = extensions_de(charger_exemple("7. Défaut ouvert, deux oiseaux")[0])
    assert consequence_sceptique(exts, L("Vole(polly)")).reponse
    assert consequence_sceptique(exts, L("~Vole(tweety)")).reponse
