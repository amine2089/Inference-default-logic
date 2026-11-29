
from collections import OrderedDict

from theories import Theorie
from formules import afficher_formule
from extensions import extensions_de, decrire_extension

EXEMPLES = OrderedDict([
    ("1. Tweety est un oiseau (cours, ex. 1)", (
        "Un défaut normal : Tweety vole. Extension unique Th({Oiseau, Vole}).",
        ["Oiseau(tweety)"],
        ["Oiseau(tweety) : Vole(tweety) / Vole(tweety)"], 1)),

    ("2. Tweety est un pingouin (cours, ex. 2)", (
        "Le défaut est bloqué : l'extension est Th(W) et contient ~Vole(tweety).",
        ["Oiseau(tweety)", "Pingouin(tweety)", "Pingouin(tweety) -> ~Vole(tweety)"],
        ["Oiseau(tweety) : Vole(tweety) / Vole(tweety)"], 1)),

    ("3. Deux extensions (cours, ex. 3)", (
        "W={A}, d1 = A : B / C, d2 = A : ~C / ~B. E1 = Th({A,C}), E2 = Th({A,~B}).",
        ["A"], ["A : B / C", "A : ~C / ~B"], 2)),

    ("4. Le diamant de Nixon (cours, ex. 4)", (
        "Quaker -> pacifiste, Républicain -> non pacifiste : 2 extensions.",
        ["Quaker(nixon)", "Republicain(nixon)"],
        ["Quaker(nixon) : Pacifiste(nixon) / Pacifiste(nixon)",
         "Republicain(nixon) : ~Pacifiste(nixon) / ~Pacifiste(nixon)"], 2)),

    ("5. Aucune extension (cours)", (
        "W vide, D = { : A / ~A }. Le défaut détruit sa propre justification.",
        [], [": A / ~A"], 0)),

    ("6. Contrôle final (cours)", (
        "d1 = : A / B, d2 = : C / ~A. Sans contrôle final on accepterait à tort B. "
        "Extension unique Th({~A}).",
        [], [": A / B", ": C / ~A"], 1)),

    ("7. Défaut ouvert, deux oiseaux", (
        "Oiseau(x) : Vole(x) / Vole(x) est instancié pour tweety et polly ; "
        "il est bloqué pour tweety (pingouin).",
        ["Oiseau(tweety)", "Oiseau(polly)", "Pingouin(tweety)",
         "Pingouin(tweety) -> ~Vole(tweety)"],
        ["Oiseau(x) : Vole(x) / Vole(x)"], 1)),
])


def charger_exemple(nom):
    _, W, D, _ = EXEMPLES[nom]
    return Theorie.depuis_textes(nom, W, D)


def demo():
    
    for nom in EXEMPLES:
        t, _ = charger_exemple(nom)
        print("=" * 72)
        print(nom)
        print("  " + EXEMPLES[nom][0])
        print("  W =", [afficher_formule(f) for f in t.W])
        for i, d in enumerate(t.D, 1):
            print("  d%d = %s   (%s)" % (i, d, d.type()))
        exts = extensions_de(t)
        if not exts:
            print("  -> AUCUNE extension")
        for k, e in enumerate(exts, 1):
            info = decrire_extension(e, k)
            print("  -> %s = %s" % (info["nom"], info["base"]))
            print("       littéraux : %s | défauts appliqués : %s"
                  % (info["litteraux"], info["defauts"]))
