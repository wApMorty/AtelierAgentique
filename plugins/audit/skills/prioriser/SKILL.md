---
name: prioriser
description: Transforme le rapport d'audit agentique specs/audit-<date>/audit.md en plan de correction court, écrit dans plan.md à côté du rapport, et recueille les tâches que l'utilisateur valide, sans rien corriger. À utiliser après diagnostiquer, ou quand l'utilisateur demande quoi corriger en premier après un audit.
license: MIT
metadata:
  chapitre: knowledge/08-workflows-developpement.md
  etape: "2/3"
---

# Prioriser

Deuxième étape de l'audit. Le plan est le point de contrôle le moins coûteux (`knowledge/08-workflows-developpement.md`) : l'utilisateur y décide ce qui sera modifié, et voit d'avance ce qui sera écrit.

## Méthode

1. Lis le `specs/audit-*/audit.md` le plus récent. S'il n'existe pas, propose `diagnostiquer` et arrête-toi. Si le dépôt a changé depuis le commit audité, vérifie que les écarts tiennent encore.
2. Retiens les écarts dont la correction vaut son coût, les plus graves d'abord, en sept tâches au plus. Une tâche tient dans un commit.
3. Donne à chaque tâche un contrôle : une commande ou un test qui échoue aujourd'hui et passera après la correction.
4. Écris `plan.md` à côté du rapport, présente-le et demande quelles tâches sont validées.
5. Inscris les tâches validées sur la ligne « Validées », puis arrête-toi.

## Gabarit

```markdown
# Plan de correction — <dépôt>

Audit : ./audit.md
Commande de vérification : <commande unique>
Validées : aucune | T1, T3

| # | Tâche | Fichiers | Contrôle | Écarts | Dépend de |
|---|---|---|---|---|---|
| T1 | … | … | … | E1 | — |

## Contenu exact
Pour chaque tâche qui touche un hook, une permission ou un serveur MCP : le texte qui sera écrit.

## Suivi
- [ ] T1

## Écarts non retenus
Ceux qui ne valent pas leur coût, avec la raison.
```

## Règles

- N'écris que `plan.md`. Demander un plan ne vaut pas validation de ses tâches.
- Ne propose un composant que s'il répond à un écart constaté ; préfère supprimer ou raccourcir à ajouter.
- Ne propose jamais d'élargir une permission ni de désactiver un garde-fou existant.
- Vérifie le format d'un hook, d'un skill ou d'un réglage dans la documentation officielle avant de l'inscrire au plan ; n'affirme rien de mémoire.
- Un secret commité : retire-le du fichier et recommande sa révocation à l'utilisateur ; ne propose pas de réécrire l'historique. N'en recopie jamais la valeur.
- Étape suivante, lancée par l'utilisateur : `corriger`.
