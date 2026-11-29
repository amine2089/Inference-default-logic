

import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox, filedialog

from formules import lire_formule, afficher_formule
from raisonnement import noyau_incoherent
from theories import Theorie
from extensions import (extensions_de, consequence_sceptique, consequence_credule,
                        niveau_acceptation, expliquer_extension, decrire_extension,
                        NIVEAUX, ErreurCalcul)
from exemples import EXEMPLES, charger_exemple

AIDE = ("Formules : ~ (non)   & (et)   | (ou)   -> (implique)   <-> (équivaut)   true / false\n"
        "Propositions : p, v, Q      Prédicats : majuscule initiale, ex. Oiseau(tweety)\n"
        "Variable : une seule lettre minuscule (x) ; constante : tout autre mot (tweety)\n"
        "Défaut : prérequis : just1, just2 / conséquent   (prérequis vide autorisé)\n"
        "Un défaut avec variable, ex. Oiseau(x) : Vole(x) / Vole(x), est instancié\n"
        "sur toutes les constantes de la théorie.")


class Application(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Logique des défauts — extensions de Reiter (RCR · 4-ING-IA · USTHB)")
        self.geometry("1150x800")
        self.minsize(960, 660)
        self.theorie = Theorie()
        self.extensions = None          
        self.chemin = None
        self.police = tkfont.nametofont("TkFixedFont").copy()
        self.police.configure(size=11)
        self._construire()
        self._rafraichir_listes()
        self._ecrire([("Bienvenue.\n", "titre"), (AIDE + "\n", "info")])

    # ------------------------------------------------------------------ vue
    def _construire(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(3, weight=2)

        barre = ttk.Frame(self, padding=(8, 6))
        barre.grid(row=0, column=0, sticky="ew")
        for texte, cmd in (("Nouveau", self.nouveau), ("Ouvrir", self.ouvrir),
                           ("Enregistrer", self.enregistrer)):
            ttk.Button(barre, text=texte, command=cmd).pack(side="left", padx=2)
        mb = ttk.Menubutton(barre, text="Exemples ▾")
        menu = tk.Menu(mb, tearoff=0)
        for nom in EXEMPLES:
            menu.add_command(label=nom, command=lambda n=nom: self.charger_un_exemple(n))
        mb["menu"] = menu
        mb.pack(side="left", padx=2)
        ttk.Button(barre, text="Aide syntaxe",
                   command=lambda: messagebox.showinfo("Syntaxe", AIDE)).pack(side="right")

        corps = ttk.Frame(self, padding=(8, 0))
        corps.grid(row=1, column=0, sticky="nsew")
        corps.rowconfigure(0, weight=1)
        for c in (0, 1):
            corps.columnconfigure(c, weight=1, uniform="col")

        # --- Monde W
        cw = ttk.LabelFrame(corps, text=" MONDE W ", padding=8)
        cw.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        cw.columnconfigure(1, weight=1)
        cw.rowconfigure(2, weight=1)
        ttk.Label(cw, text="Formule :").grid(row=0, column=0, sticky="w")
        self.ent_formule = ttk.Entry(cw, font=self.police)
        self.ent_formule.grid(row=0, column=1, sticky="ew", padx=4)
        self.ent_formule.bind("<Return>", lambda e: self.ajouter_formule())
        bw = ttk.Frame(cw)
        bw.grid(row=1, column=0, columnspan=2, sticky="w", pady=4)
        ttk.Button(bw, text="Ajouter formule", command=self.ajouter_formule).pack(side="left", padx=2)
        ttk.Button(bw, text="Supprimer", command=self.supprimer_formule).pack(side="left", padx=2)
        self.liste_w = self._liste(cw, 2)
        ttk.Button(cw, text="Vérifier la cohérence de W",
                   command=self.verifier_coherence).grid(row=3, column=0, columnspan=2,
                                                         sticky="w", pady=(6, 0))

        # --- Défauts D
        cd = ttk.LabelFrame(corps, text=" DÉFAUTS D ", padding=8)
        cd.grid(row=0, column=1, sticky="nsew", padx=(4, 0))
        cd.columnconfigure(1, weight=1)
        cd.rowconfigure(5, weight=1)
        self.ent_pre = self._champ(cd, "Prérequis :", 0)
        self.ent_just = self._champ(cd, "Justifications :", 1)
        self.ent_cons = self._champ(cd, "Conséquent :", 2)
        ttk.Label(cd, text="(prérequis vide autorisé ; justifications séparées par des virgules)",
                  foreground="#666").grid(row=3, column=0, columnspan=2, sticky="w")
        bd = ttk.Frame(cd)
        bd.grid(row=4, column=0, columnspan=2, sticky="w", pady=4)
        ttk.Button(bd, text="Ajouter défaut", command=self.ajouter_defaut).pack(side="left", padx=2)
        ttk.Button(bd, text="Supprimer", command=self.supprimer_defaut).pack(side="left", padx=2)
        self.liste_d = self._liste(cd, 5)

        # --- Actions
        act = ttk.Frame(self, padding=8)
        act.grid(row=2, column=0, sticky="ew")
        ttk.Button(act, text="Générer les extensions",
                   command=self.generer).pack(side="left", padx=(0, 16))
        ttk.Label(act, text="Formule φ :").pack(side="left")
        self.ent_phi = ttk.Entry(act, width=32, font=self.police)
        self.ent_phi.pack(side="left", padx=4)
        ttk.Button(act, text="Sceptique ?", command=self.sceptique).pack(side="left", padx=2)
        ttk.Button(act, text="Crédule ?", command=self.credule).pack(side="left", padx=2)
        ttk.Button(act, text="Pourquoi ces défauts ?",
                   command=self.expliquer).pack(side="left", padx=(16, 2))

        # --- Résultats
        cr = ttk.LabelFrame(self, text=" RÉSULTATS ", padding=6)
        cr.grid(row=3, column=0, sticky="nsew", padx=8)
        cr.rowconfigure(0, weight=1)
        cr.columnconfigure(0, weight=1)
        self.zone = tk.Text(cr, font=self.police, wrap="word", height=12,
                            state="disabled", padx=8, pady=6)
        self.zone.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(cr, orient="vertical", command=self.zone.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.zone.configure(yscrollcommand=sb.set)
        gras = self.police.copy()
        gras.configure(weight="bold")
        self.zone.tag_configure("titre", font=gras, foreground="#003366")
        self.zone.tag_configure("ok", font=gras, foreground="#0a7a0a")
        self.zone.tag_configure("ko", font=gras, foreground="#b00000")
        self.zone.tag_configure("ext", font=gras, foreground="#0b3d91")
        self.zone.tag_configure("av", foreground="#a05a00")
        self.zone.tag_configure("info", foreground="#555555")

        self.statut = tk.StringVar()
        ttk.Label(self, textvariable=self.statut, relief="sunken", anchor="w",
                  padding=(6, 2)).grid(row=4, column=0, sticky="ew", pady=(6, 0))

    def _champ(self, parent, libelle, ligne):
        ttk.Label(parent, text=libelle).grid(row=ligne, column=0, sticky="w", pady=1)
        e = ttk.Entry(parent, font=self.police)
        e.grid(row=ligne, column=1, sticky="ew", padx=4, pady=1)
        e.bind("<Return>", lambda ev: self.ajouter_defaut())
        return e

    def _liste(self, parent, ligne):
        cadre = ttk.Frame(parent)
        cadre.grid(row=ligne, column=0, columnspan=2, sticky="nsew")
        cadre.rowconfigure(0, weight=1)
        cadre.columnconfigure(0, weight=1)
        lb = tk.Listbox(cadre, font=self.police, exportselection=False, height=8)
        lb.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(cadre, orient="vertical", command=lb.yview)
        sb.grid(row=0, column=1, sticky="ns")
        lb.configure(yscrollcommand=sb.set)
        return lb

    # ------------------------------------------------------------ affichage
    def _ecrire(self, morceaux):
        """morceaux : liste de (texte, étiquette ou None)."""
        self.zone.configure(state="normal")
        self.zone.delete("1.0", "end")
        for texte, tag in morceaux:
            self.zone.insert("end", texte, tag) if tag else self.zone.insert("end", texte)
        self.zone.configure(state="disabled")
        self.zone.see("1.0")

    def _rafraichir_listes(self, incoherents=()):
        self.liste_w.delete(0, "end")
        for i, f in enumerate(self.theorie.W):
            self.liste_w.insert("end", "%d. %s" % (i + 1, afficher_formule(f)))
            if i in incoherents:
                self.liste_w.itemconfig(i, bg="#ffcccc", fg="#b00000")
        self.liste_d.delete(0, "end")
        for i, d in enumerate(self.theorie.D, 1):
            self.liste_d.insert("end", "d%d : %s" % (i, d.afficher()))
        self.statut.set("Théorie : %s   |   |W| = %d   |D| = %d"
                        % (self.chemin or self.theorie.nom, len(self.theorie.W),
                           len(self.theorie.D)))

    def _modifie(self):
        self.extensions = None
        self._rafraichir_listes()

    def _lignes_extensions(self, exts):
        if not exts:
            return [("Aucune extension.\n", "ko"),
                    ("Les défauts interagissent de façon à détruire leurs propres "
                     "justifications (cours, diapo 20).\n", "info")]
        titre = "%d extension%s\n" % (len(exts), "s" if len(exts) > 1 else "")
        out = [(titre, "titre")]
        for k, e in enumerate(exts, 1):
            info = decrire_extension(e, k)
            out += [("%s = %s\n" % (info["nom"], info["base"]), "ext"),
                    ("    littéraux : %s\n    défauts appliqués : %s\n"
                     % (info["litteraux"], info["defauts"]), None)]
        return out

    def _calculer(self):
        """Calcule les extensions si nécessaire ; None en cas d'erreur."""
        if self.extensions is None:
            try:
                self.extensions = extensions_de(self.theorie)
            except ErreurCalcul as e:
                messagebox.showerror("Calcul impossible", str(e))
                return None
        return self.extensions

    # ---------------------------------------------------------------- fichiers
    def nouveau(self):
        if (self.theorie.W or self.theorie.D) and not messagebox.askyesno(
                "Nouveau", "Effacer la théorie actuelle ?"):
            return
        self.theorie.vider()
        self.chemin = None
        self.extensions = None
        self._rafraichir_listes()
        self._ecrire([("Nouvelle théorie vide.\n", "info")])

    def ouvrir(self):
        chemin = filedialog.askopenfilename(
            title="Ouvrir une théorie",
            filetypes=[("Théories", "*.json *.txt"), ("Tous les fichiers", "*.*")])
        if not chemin:
            return
        try:
            t, av = Theorie.charger(chemin)
        except ValueError as e:
            messagebox.showerror("Ouverture impossible", str(e))
            return
        self.theorie, self.chemin, self.extensions = t, chemin, None
        self._rafraichir_listes()
        sortie = [("Théorie « %s » chargée.\n" % t.nom, "titre")]
        sortie += [("Attention : %s\n" % a, "av") for a in av]
        if t.extensions_sauvegardees is not None:
            sortie.append(("Extensions retrouvées dans le fichier :\n", "titre"))
            for k, e in enumerate(t.extensions_sauvegardees, 1):
                sortie.append(("E%d = Th({%s})\n" % (k, ", ".join(e["base"])), "ext"))
                sortie.append(("    littéraux : %s\n" % (", ".join(e.get("litteraux", [])) or "(aucun)"),
                               None))
            if not t.extensions_sauvegardees:
                sortie.append(("(la théorie sauvegardée n'avait aucune extension)\n", "info"))
        self._ecrire(sortie)

    def enregistrer(self):
        chemin = filedialog.asksaveasfilename(
            title="Enregistrer la théorie", defaultextension=".json",
            filetypes=[("JSON (avec extensions)", "*.json"), ("Texte", "*.txt")])
        if not chemin:
            return
        exts = self._calculer() if chemin.lower().endswith(".json") else None
        try:
            self.theorie.sauvegarder(chemin, exts)
        except OSError as e:
            messagebox.showerror("Enregistrement impossible", str(e))
            return
        self.chemin = chemin
        self._rafraichir_listes()
        self._ecrire([("Théorie enregistrée : %s\n" % chemin, "ok")])

    def charger_un_exemple(self, nom):
        t, av = charger_exemple(nom)
        self.theorie, self.chemin, self.extensions = t, None, None
        self._rafraichir_listes()
        self._ecrire([(nom + "\n", "titre"), (EXEMPLES[nom][0] + "\n", "info")]
                     + [("Attention : %s\n" % a, "av") for a in av])

    # ------------------------------------------------------------------- W et D
    def ajouter_formule(self):
        try:
            self.theorie.ajouter_formule(self.ent_formule.get())
        except ValueError as e:
            messagebox.showerror("Formule incorrecte", str(e))
            return
        self.ent_formule.delete(0, "end")
        self._modifie()

    def supprimer_formule(self):
        sel = self.liste_w.curselection()
        if not sel:
            messagebox.showinfo("Supprimer", "Sélectionnez d'abord une formule.")
            return
        self.theorie.supprimer_formule(sel[0])
        self._modifie()

    def verifier_coherence(self):
        indices = noyau_incoherent(self.theorie.W)
        self._rafraichir_listes(indices)
        if not indices:
            self._ecrire([("W est cohérent.\n", "ok")])
            return
        out = [("W est INCOHÉRENT.\n", "ko"),
               ("Sous-ensemble incohérent minimal (en rouge dans la liste) :\n", "titre")]
        out += [("   %d. %s\n" % (i + 1, afficher_formule(self.theorie.W[i])), None)
                for i in indices]
        out.append(("Si W est incohérent, son unique extension contient toutes les "
                    "formules.\n", "info"))
        self._ecrire(out)

    def ajouter_defaut(self):
        texte = "%s : %s / %s" % (self.ent_pre.get(), self.ent_just.get(), self.ent_cons.get())
        try:
            d, av = self.theorie.ajouter_defaut(texte)
        except ValueError as e:
            messagebox.showerror("Défaut incorrect", str(e))
            return
        for e in (self.ent_pre, self.ent_just, self.ent_cons):
            e.delete(0, "end")
        self._modifie()
        sortie = [("Défaut ajouté : %s (%s)\n" % (d.afficher(), d.type()), "ok")]
        sortie += [("Avertissement : %s\n" % a, "av") for a in av]
        self._ecrire(sortie)
        if av:
            messagebox.showwarning("Avertissement", "\n\n".join(av))

    def supprimer_defaut(self):
        sel = self.liste_d.curselection()
        if not sel:
            messagebox.showinfo("Supprimer", "Sélectionnez d'abord un défaut.")
            return
        self.theorie.supprimer_defaut(sel[0])
        self._modifie()

    # --------------------------------------------------- extensions et conséquences
    def generer(self):
        self.extensions = None
        exts = self._calculer()
        if exts is not None:
            self._ecrire([("%s\n" % a, "av") for a in self.theorie.avertissements_instances()]
                         + self._lignes_extensions(exts))

    def _lire_phi(self):
        try:
            return lire_formule(self.ent_phi.get())
        except ValueError as e:
            messagebox.showerror("Formule φ incorrecte", str(e))
            return None

    def _tester(self, fonction):
        phi = self._lire_phi()
        exts = self._calculer() if phi is not None else None
        if phi is None or exts is None:
            return
        res = fonction(exts, phi)
        niveau = niveau_acceptation(self.theorie.W, exts, phi)
        out = [("%s ?\n" % res.mode.capitalize(), "titre"),
               (res.texte() + "\n", "ok" if res.reponse else "ko")]
        if niveau is not None:
            out.append((NIVEAUX[niveau] + "\n", "info"))
        self._ecrire(out + [("\n", None)] + self._lignes_extensions(exts))

    def sceptique(self):
        self._tester(consequence_sceptique)

    def credule(self):
        self._tester(consequence_credule)

    def expliquer(self):
        exts = self._calculer()
        if exts is None:
            return
        if not exts:
            self._ecrire([("Aucune extension à expliquer.\n", "ko")])
            return
        instances = self.theorie.instances()
        out = []
        for k, e in enumerate(exts, 1):
            out.append(("E%d : %s\n" % (k, e.texte_base()), "ext"))
            for etiq, statut, texte in expliquer_extension(e, instances):
                out.append(("   %s %s\n" % (etiq, texte), "ok" if statut == "appliqué" else "ko"))
            out.append(("\n", None))
        self._ecrire(out)
