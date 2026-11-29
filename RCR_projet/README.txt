LOGIQUE DES DÉFAUTS (Reiter) — Mini-projet 1, RCR, 4-ING-IA, USTHB
===================================================================

1. Installation
---------------
- Python 3.9 ou plus récent.
- Tkinter (interface graphique) :
    Windows / macOS : inclus dans l'installateur de python.org
    Linux (Debian/Ubuntu) : sudo apt install python3-tk
- pytest, uniquement pour lancer les tests : pip install -r requirements.txt

2. Lancement
------------
    python main.py            interface graphique
    python main.py --demo     extensions des exemples du cours, en console
    python main.py --tests    tests automatiques (ou simplement : pytest)

3. Utilisation de l'interface
-----------------------------
1) Saisir les formules de W (zone « MONDE W ») et les défauts de D.
   Un défaut se saisit avec trois champs : prérequis / justifications / conséquent
   (justifications séparées par des virgules, prérequis vide autorisé).
   Menu « Exemples » : théories du cours prêtes à l'emploi.
2) « Générer les extensions » : liste toutes les extensions de (W, D).
3) Saisir une formule φ puis « Sceptique ? » ou « Crédule ? ».
4) « Enregistrer » / « Ouvrir » : sauvegarde et rechargement d'une théorie
   (.json avec les extensions, ou .txt avec sections [W] et [D]).
5) Fonctionnalité supplémentaire (étape 6) :
   - « Pourquoi ces défauts ? » : pour chaque extension, explique pourquoi chaque défaut
     est appliqué (et dans quel ordre) ou non (prérequis non prouvé / justification réfutée) ;
   - après un test sceptique/crédule, affichage du niveau d'acceptation de φ
     (hiérarchie 1 à 4 du cours) ;
   - défauts ouverts : un défaut avec variable, ex.  Oiseau(x) : Vole(x) / Vole(x),
     est instancié automatiquement sur toutes les constantes de la théorie.

4. Syntaxe
----------
  non ~   et &   ou |   implique ->   équivaut <->   constantes true / false
  proposition : p, v, Q          prédicat : majuscule initiale, ex. Oiseau(tweety)
  variable : une seule lettre minuscule (x) ; constante : tout autre mot
  défaut : prérequis : just1, just2 / conséquent

5. Organisation du code (l'interface ne fait aucun calcul logique)
------------------------------------------------------------------
  formules.py      structures de formules, lecture (lire_formule), affichage
  raisonnement.py  satisfiabilité (Tseitin + DPLL), conséquence, cohérence
  defauts.py       classe Defaut, lecture/validation « prérequis : just / conséquent »
  theories.py      théorie (W, D), instanciation, sauvegarde/chargement
  extensions.py    algorithme des extensions, sceptique/crédule, explications
  exemples.py      exemples du cours
  interface.py     interface Tkinter
  main.py          point d'entrée
  tests/           tests pytest (exemples du cours inclus)
  nixon.json, tst.json   théories d'exemple avec leurs extensions
