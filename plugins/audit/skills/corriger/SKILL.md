---
name: corriger
description: Implémente les tâches validées de specs/audit-<date>/plan.md, une par une, avec un contrôle avant et après et un commit atomique par tâche. Ne se déclenche que sur demande explicite de l'utilisateur.
license: MIT
disable-model-invocation: true
metadata:
  chapitre: knowledge/09-verification-et-evaluation.md
  etape: "3/3"
---

# Corriger

Troisième étape de l'audit. Elle prouve chaque correction (`knowledge/09-verification-et-evaluation.md`). Ce skill crée des commits et peut modifier des hooks ou des permissions : il ne se déclenche que sur demande explicite (`disable-model-invocation`, extension propre à Claude Code, voir `docs/decisions/ADR-003-portabilite.md`).

## Méthode

1. Lis le `specs/audit-*/plan.md` le plus récent. Une tâche que l'utilisateur nomme dans sa demande est validée par là même : ajoute-la à la ligne « Validées » et ne traite que celles qu'il a nommées. S'il n'en nomme aucune, traite les tâches de cette ligne qui ne sont pas cochées. S'il n'y en a pas non plus, demande-les et arrête-toi.
2. Vérifie que l'arbre de travail est propre, hormis `specs/audit-*/` ; sinon, demande quoi faire. Sur la branche principale, crée d'abord une branche `chore/audit-<date>`.
3. Pour chaque tâche, dans l'ordre du plan :
   1. lance son contrôle et montre qu'il échoue ; s'il passe déjà, signale-le et passe à la suivante ;
   2. corrige au plus court ; un hook ou un script s'accompagne d'un test ;
   3. relance le contrôle et la commande de vérification, et montre leur sortie ;
   4. crée un commit atomique en Conventional Commits qui référence la tâche (`chore(<portée>): … (T1)`), puis coche la tâche dans `plan.md`.
4. Termine par les écarts corrigés avec leur preuve, les écarts restants et ce que l'utilisateur doit faire lui-même (révoquer un secret, régler la forge).

## Règles

- Ne traite aucune tâche ni nommée ni inscrite comme validée, même triviale. Si une tâche dépend d'une autre qui ne l'est pas, demande.
- Un hook, une permission ou un serveur MCP s'écrit tel que le plan le donne. S'il faut s'en écarter, montre le nouveau texte et attends l'accord.
- N'élargis jamais une permission et ne désactive aucun garde-fou existant.
- N'écris que dans le dépôt, jamais dans la configuration de l'utilisateur.
- Ne recopie jamais la valeur d'un secret, y compris dans un message de commit.
- Après deux tentatives infructueuses sur la même tâche, arrête-toi et expose le problème.
- Ne pousse jamais.
