# Plugin `audit`

Audite la maturité agentique d'un dépôt, c'est-à-dire ce qui permet à un agent d'y travailler de façon fiable, puis corrige ce que l'utilisateur a validé.

Chapitres de référence : [14 — Équipe et adoption](../../knowledge/14-equipe-et-adoption.md), [08 — Workflows de développement](../../knowledge/08-workflows-developpement.md), [09 — Vérification et évaluation](../../knowledge/09-verification-et-evaluation.md).

## Installation

```text
/plugin install audit --marketplace wApMorty/AtelierAgentique
```

ou, en deux temps :

```text
/plugin marketplace add wApMorty/AtelierAgentique
/plugin install audit@atelier-agentique
```

Le plugin ne dépend ni de `workflow` ni de `garde-fous`. Un audit étant ponctuel, il peut être désinstallé ensuite.

## Usage

| Étape | Commande | Sortie | Chapitre |
|---|---|---|---|
| 1. Diagnostiquer | `/audit:diagnostiquer` | `specs/audit-<date>/audit.md`, revue de chaque composant, écarts prouvés et classés par gravité | [14](../../knowledge/14-equipe-et-adoption.md) |
| 2. Prioriser | `/audit:prioriser` | `specs/audit-<date>/plan.md`, tâches validées par l'utilisateur | [08](../../knowledge/08-workflows-developpement.md) |
| 3. Corriger | `/audit:corriger [tâches]` | Un commit par tâche validée, contrôle avant et après | [09](../../knowledge/09-verification-et-evaluation.md) |

La [grille](skills/diagnostiquer/references/grille.md) commence par une revue de chaque agent, skill et fichier d'instructions (objectif, moyens, mécanisme, cohérence, fiabilité), puis couvre la vérification, les instructions, les skills et subagents, les hooks, les permissions, les secrets, MCP et les exécutions autonomes ; chaque point cite le chapitre qui le justifie.

Hors périmètre : la qualité du code applicatif, et l'hygiène de l'installation de Claude Code, couverte par la commande intégrée [`/doctor`](https://code.claude.com/docs/en/skills) (consulté le 2026-12-19).

Coût permanent en contexte : environ 410 tokens par session, d'après `claude plugin details audit`.

## Composants

Trois skills au format standard [Agent Skills](https://agentskills.io/specification), sans hook, subagent ni serveur MCP. Les deux premiers n'écrivent que dans `specs/audit-<date>/`.

**Extension propre à Claude Code** : `disable-model-invocation: true` sur `corriger`, seul skill qui modifie le dépôt et crée des commits, pour qu'il ne se déclenche jamais sans demande explicite ([ADR-003](../../docs/decisions/ADR-003-portabilite.md), [chapitre 05](../../knowledge/05-skills.md)).

## Équivalents

| Composant | GitHub Copilot | OpenAI Codex |
|---|---|---|
| Skills | Copier `skills/*` dans `.github/skills/` ou `.claude/skills/` du projet | Copier `skills/*` dans `.agents/skills/` du projet ou de l'utilisateur |
| `disable-model-invocation` | Non standard : à retirer, et ne lancer `corriger` que sur demande | Idem |

Sources des emplacements : [chapitre 13](../../knowledge/13-portabilite-et-standards.md).
