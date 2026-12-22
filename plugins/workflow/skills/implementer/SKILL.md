---
name: implementer
description: Implémente les tâches non cochées de specs/<slug>/plan.md, ou seulement celles que l'utilisateur désigne, l'une après l'autre en TDD (test qui échoue, code minimal, refactorisation), avec vérification et commit atomique pour chacune. Ne se déclenche que sur demande explicite de l'utilisateur.
license: MIT
disable-model-invocation: true
metadata:
  chapitre: knowledge/08-workflows-developpement.md
  etape: "3/5"
---

# Implémenter

Troisième étape du workflow (voir `knowledge/08-workflows-developpement.md`). Ce skill crée des commits : il ne se déclenche que sur demande explicite (`disable-model-invocation`, extension propre à Claude Code, voir `docs/decisions/ADR-003-portabilite.md`).

## Méthode

Si l'utilisateur désigne une ou plusieurs tâches, ne traite que celles-là. Sinon, enchaîne toutes les tâches non cochées, sans demander confirmation entre deux. Déroule le cycle complet, commit compris, pour une tâche avant d'ouvrir la suivante.

1. Lis `plan.md` et la spec. Prends la prochaine tâche à traiter dont les dépendances sont cochées.
2. **Rouge** : écris le test prévu par le plan. Lance-le et montre qu'il échoue pour la bonne raison.
3. **Vert** : écris le code minimal qui le fait passer.
4. **Refactorise** si nécessaire, sans changer le comportement.
5. Lance la **commande de vérification** du plan et montre sa sortie.
6. Crée un commit atomique en Conventional Commits qui référence la tâche (`feat(<portée>): … (T1)`), puis coche la tâche dans `plan.md`.
7. Rends compte en trois lignes au plus : tâche, preuve (sortie de la vérification), tâche suivante. Puis reprends à l'étape 1 s'il reste une tâche à traiter.

## Règles

- Ne modifie ni ne supprime un test existant sans l'accord explicite de l'utilisateur. Un test qui échoue signale un problème, pas un obstacle.
- Ne code pas pour les seules entrées de test ; pas de valeurs en dur destinées à faire passer un test.
- Aucune fonctionnalité non demandée par la tâche.
- Ne mélange pas changement de structure et changement de comportement dans un même commit.
- Après deux tentatives infructueuses sur la même erreur, arrête-toi et expose le problème au lieu d'essayer une troisième fois.
- Arrête-toi, sans passer à la tâche suivante, si la vérification reste rouge, si le plan ne tient pas face au code ou si la spec est ambiguë.
- Ne pousse jamais.
- Étape suivante quand toutes les tâches sont cochées : `verifier`, puis `relire`.
