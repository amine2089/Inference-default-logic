import pytest
from theories import Theorie
from extensions import extensions_de


def test_ajout_et_doublons():
    t = Theorie()
    t.ajouter_formule("p -> o")
    with pytest.raises(ValueError):
        t.ajouter_formule("p -> o")
    with pytest.raises(ValueError):
        t.ajouter_formule("Oiseau(x)")          # variable libre interdite dans W
    t.ajouter_defaut("o : v / v")
    with pytest.raises(ValueError):
        t.ajouter_defaut("o : v / v")


def test_instances_defaut_ouvert():
    t, _ = Theorie.depuis_textes("t", ["Oiseau(tweety)", "Oiseau(polly)"],
                                 ["Oiseau(x) : Vole(x) / Vole(x)"])
    etiq = [e for e, _ in t.instances()]
    assert etiq == ["d1[x=polly]", "d1[x=tweety]"]


@pytest.mark.parametrize("suffixe", ["json", "txt"])
def test_sauvegarde_chargement(tmp_path, suffixe):
    t, _ = Theorie.depuis_textes("nixon", ["Quaker(nixon)", "Republicain(nixon)"],
        ["Quaker(nixon) : Pacifiste(nixon) / Pacifiste(nixon)",
         "Republicain(nixon) : ~Pacifiste(nixon) / ~Pacifiste(nixon)"])
    exts = extensions_de(t)
    chemin = tmp_path / ("nixon." + suffixe)
    t.sauvegarder(chemin, exts)
    t2, _ = Theorie.charger(chemin)
    assert t2.W == t.W and t2.D == t.D
    if suffixe == "json":
        assert len(t2.extensions_sauvegardees) == 2


def test_fichiers_invalides(tmp_path):
    p = tmp_path / "x.json"
    p.write_text("pas du json")
    with pytest.raises(ValueError):
        Theorie.charger(p)
    p.write_text('{"a": 1}')
    with pytest.raises(ValueError):
        Theorie.charger(p)
