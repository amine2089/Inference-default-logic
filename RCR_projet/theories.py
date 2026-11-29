
import itertools
import json

from formules import lire_formule, afficher_formule, variables_libres, constantes_de
from defauts import lire_defaut, avertissements_defaut


class Theorie:

    def __init__(self, nom="Théorie sans titre"):
        self.nom = nom
        self.W = []
        self.D = []
        self.extensions_sauvegardees = None      

    # -- édition de W et de D ---------------------------------------------
    def ajouter_formule(self, texte):
        f = lire_formule(texte)
        if variables_libres(f):
            raise ValueError("W ne contient que des formules closes : « %s » a une "
                             "variable libre (%s)"
                             % (afficher_formule(f), ", ".join(sorted(variables_libres(f)))))
        if f in self.W:
            raise ValueError("Cette formule est déjà dans W : « %s »" % afficher_formule(f))
        self.W.append(f)
        return f

    def supprimer_formule(self, i):
        del self.W[i]

    def ajouter_defaut(self, texte):
        """Retourne (défaut, liste d'avertissements)."""
        d = lire_defaut(texte)
        if d in self.D:
            raise ValueError("Ce défaut existe déjà dans D : « %s »" % d.afficher())
        self.D.append(d)
        return d, avertissements_defaut(d, self.W)

    def supprimer_defaut(self, i):
        del self.D[i]

    def vider(self):
        self.__init__()

    @classmethod
    def depuis_textes(cls, nom, textes_W, textes_D):
        """Construit une théorie ; retourne (théorie, avertissements)."""
        t, av = cls(nom), []
        for k, txt in enumerate(textes_W, 1):
            try:
                t.ajouter_formule(txt)
            except ValueError as e:
                raise ValueError("Formule n°%d de W (« %s ») : %s" % (k, txt, e))
        for k, txt in enumerate(textes_D, 1):
            try:
                _, a = t.ajouter_defaut(txt)
            except ValueError as e:
                raise ValueError("Défaut n°%d de D (« %s ») : %s" % (k, txt, e))
            av.extend("d%d : %s" % (k, x) for x in a)
        return t, av

    
    def constantes(self):
        res = set()
        for f in self.W:
            res |= constantes_de(f)
        for d in self.D:
            res |= d.constantes()
        return sorted(res)

    def instances(self):
        """Liste de (étiquette, défaut clos). Un défaut avec variables est
        remplacé par ses instances sur toutes les constantes (cours, diapo 8)."""
        cst, res = self.constantes(), []
        for k, d in enumerate(self.D, 1):
            vs = d.variables()
            if not vs:
                res.append(("d%d" % k, d))
                continue
            for combo in itertools.product(cst, repeat=len(vs)):
                m = dict(zip(vs, combo))
                etiq = "d%d[%s]" % (k, ", ".join("%s=%s" % (v, c) for v, c in m.items()))
                res.append((etiq, d.instancier(m)))
        return res

    def avertissements_instances(self):
        av = []
        if any(d.variables() for d in self.D) and not self.constantes():
            av.append("Des défauts contiennent des variables mais aucune constante "
                      "n'existe dans la théorie : ils n'ont aucune instance.")
        return av

    # -- sauvegarde -------------------------------------------------------------
    def en_dict(self, extensions=None):
        data = {"format": "theorie-defauts", "version": 1, "nom": self.nom,
                "W": [afficher_formule(f, ascii=True) for f in self.W],
                "D": [d.afficher(ascii=True) for d in self.D]}
        if extensions is not None:
            data["extensions"] = [e.en_dict() for e in extensions]
        return data

    def sauvegarder(self, chemin, extensions=None):
        if str(chemin).lower().endswith(".txt"):
            lignes = ["# " + self.nom, "[W]"]
            lignes += [afficher_formule(f, ascii=True) for f in self.W]
            lignes += ["", "[D]"] + [d.afficher(ascii=True) for d in self.D]
            with open(chemin, "w", encoding="utf-8") as fic:
                fic.write("\n".join(lignes) + "\n")
            return
        with open(chemin, "w", encoding="utf-8") as fic:
            json.dump(self.en_dict(extensions), fic, ensure_ascii=False, indent=2)

    # -- chargement ----------------------------------------------------------------
    @classmethod
    def charger(cls, chemin):
        """Retourne (théorie, avertissements). Lève ValueError si le fichier est invalide."""
        if str(chemin).lower().endswith(".txt"):
            return cls._charger_texte(chemin)
        try:
            with open(chemin, "r", encoding="utf-8") as fic:
                data = json.load(fic)
        except json.JSONDecodeError as e:
            raise ValueError("Fichier JSON invalide : %s" % e)
        except OSError as e:
            raise ValueError("Impossible de lire le fichier : %s" % e)
        if (not isinstance(data, dict) or not isinstance(data.get("W"), list)
                or not isinstance(data.get("D"), list)):
            raise ValueError("Ce fichier n'est pas une théorie des défauts "
                             "(clés « W » et « D » attendues)")
        if not all(isinstance(x, str) for x in data["W"] + data["D"]):
            raise ValueError("« W » et « D » doivent être des listes de chaînes")
        t, av = cls.depuis_textes(str(data.get("nom", "Théorie chargée")),
                                  data["W"], data["D"])
        brut = data.get("extensions")
        if isinstance(brut, list) and all(isinstance(e, dict) and "base" in e for e in brut):
            t.extensions_sauvegardees = brut
        return t, av

    @classmethod
    def _charger_texte(cls, chemin):
        try:
            with open(chemin, "r", encoding="utf-8") as fic:
                lignes = fic.read().splitlines()
        except OSError as e:
            raise ValueError("Impossible de lire le fichier : %s" % e)
        W, D, section = [], [], None
        for ligne in (l.strip() for l in lignes):
            if not ligne or ligne.startswith("#"):
                continue
            if ligne.upper() == "[W]":
                section = "W"
            elif ligne.upper() == "[D]":
                section = "D"
            elif section == "W":
                W.append(ligne)
            elif section == "D":
                D.append(ligne)
            else:
                raise ValueError("Ligne « %s » avant toute section : commencez par [W] "
                                 "ou [D]" % ligne)
        nom = str(chemin).replace("\\", "/").split("/")[-1]
        return cls.depuis_textes(nom, W, D)
