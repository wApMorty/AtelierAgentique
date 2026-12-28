# Grille d'audit

Chaque point renvoie au chapitre de [la base](https://github.com/wApMorty/AtelierAgentique/tree/main/knowledge) qui le justifie. Les seuils chiffrés sont datés du 2026-12-19 ; en cas de doute, la documentation de l'outil fait foi.

## Emplacements à inventorier

| Composant | Claude Code | GitHub Copilot | OpenAI Codex |
|---|---|---|---|
| Instructions | `CLAUDE.md` (racine et sous-répertoires), `.claude/rules/` | `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/` | `AGENTS.md` |
| Skills | `.claude/skills/`, `.claude/commands/` | `.github/skills/`, `.claude/skills/`, `.agents/skills/` | `.agents/skills/` |
| Subagents et agents personnalisés | `.claude/agents/` | `.github/agents/` | `.codex/agents/` |
| Hooks et permissions | `.claude/settings.json`, `.claude/settings.local.json` | `.github/hooks/` | `.codex/hooks.json`, `.codex/config.toml` |
| MCP | `.mcp.json` | `mcp.json` (chemin variable selon l'IDE) ou réglages du dépôt sur GitHub | `.codex/config.toml` |
| Plugins | `.claude-plugin/`, `enabledPlugins` dans les réglages | — | — |

Sources, consultées le 2026-12-19 : [Claude Code, réglages](https://code.claude.com/docs/en/settings) et [mémoire](https://code.claude.com/docs/en/memory) ; [Copilot](https://docs.github.com/en/copilot/reference/customization-cheat-sheet) ; [Codex, hooks](https://learn.chatgpt.com/docs/hooks) et [MCP](https://learn.chatgpt.com/docs/extend/mcp). Un tiret signale un emplacement non trouvé dans ces pages.

Communs : scripts du projet (`package.json`, `Makefile`, `pyproject.toml`…), CI, hooks git, `.gitignore`, `specs/`.

## Vérification

| # | Point | Comment le constater | Chapitre |
|---|---|---|---|
| V1 | Une commande de vérification (tests, lint, types, build selon le projet) existe, est indiquée à l'agent et passe | La lancer une fois et garder sa sortie | 08, 09 |
| V2 | Les tests exercent le comportement principal et échouent quand il casse | Lire quelques tests ; repérer les tests ignorés ou sans assertion | 09 |
| V3 | La CI exécute les mêmes contrôles sur chaque PR | Comparer la CI à V1 | 14 |
| V4 | La branche principale est protégée si un agent pousse ou ouvre des PR | Réglages de la forge ; « non vérifié » sans accès | 12 |

## Instructions

| # | Point | Comment le constater | Chapitre |
|---|---|---|---|
| I1 | Un fichier d'instructions donne la commande de vérification et les conventions non déductibles du code | Le lire en entier | 03 |
| I2 | Une seule source de vérité : `CLAUDE.md` importe `AGENTS.md` s'ils coexistent, sans copie divergente ni lien symbolique | Comparer les fichiers | 13 |
| I3 | Court : moins de 200 lignes par fichier, des consignes et non des descriptions | Pour chaque ligne : l'agent la trouverait-il dans le code, et irait-il chercher ? | 02, 03 |
| I4 | Exact : commandes, chemins et noms cités existent | Les rechercher un par un | 03 |
| I5 | Sans contradiction entre fichiers d'instructions, règles et skills | Comparer les consignes sur un même sujet | 03 |
| I6 | Une règle sans exception est portée par un hook ou une règle `deny`, pas seulement par du texte | Relever les « jamais » et « toujours », chercher leur contrôle | 03, 07 |

## Skills et subagents

| # | Point | Comment le constater | Chapitre |
|---|---|---|---|
| S1 | Format valide : `name` identique au répertoire, `description` de 1 024 caractères au plus | Lire le frontmatter | 05 |
| S2 | La description dit ce que fait le skill et quand l'utiliser, sans recouvrir un autre skill | Comparer les descriptions | 05 |
| S3 | Un skill à effet de bord (commit, push, déploiement, message) exige une demande explicite | Chercher `disable-model-invocation` | 05 |
| S4 | Un skill ou plugin tiers a une origine connue, et ses scripts ont été lus | Origine, scripts, accès réseau | 10 |
| S5 | Un subagent a un rôle, des outils minimaux et un format de retour ; un relecteur n'écrit pas | Lire `tools` et le prompt | 06 |
| S6 | Un agent personnalisé Copilot restreint les outils ou impose un modèle ; sinon, sa procédure relève d'un skill | Chercher `tools` (autre que `*`) et `model` dans `.github/agents/` ; sans objet s'il ne sert que de subagent (`user-invocable: false`) ou si l'équipe emploie un IDE sans skills (Eclipse, Xcode au 2026-12-28) | 06 |

## Hooks

| # | Point | Comment le constater | Chapitre |
|---|---|---|---|
| H1 | Un hook de sécurité bloque réellement : code de sortie 2 et `onFailure: "block"` | Lire la déclaration et le script | 07 |
| H2 | Le script déclaré existe, fonctionne sur les systèmes de l'équipe et est testé | Chemins, interpréteur, tests | 07 |
| H3 | Un hook fréquent (`PostToolUse`, `Stop`) est rapide et ciblé | Lire la commande lancée | 07 |

## Permissions, secrets et MCP

| # | Point | Comment le constater | Chapitre |
|---|---|---|---|
| P1 | Aucun secret suivi par git ; les fichiers de secrets sont ignorés | Noms dans `git ls-files` et motifs de clés, en n'affichant que fichier et ligne | 10 |
| P2 | La lecture des fichiers de secrets présents est interdite par une règle `deny` | Lire les réglages | 10 |
| P3 | Pas d'autorisation générale (`Bash(*)`, `bypassPermissions`) hors d'un environnement isolé | Lire les réglages, les scripts et la CI | 10 |
| P4 | Un même agent ne réunit pas données privées, contenu non fiable et sortie vers l'extérieur sans contrôle | Croiser outils, MCP et réseau | 10 |
| P5 | Chaque serveur MCP répond à un besoin qu'aucune CLI ne couvre, avec une origine connue et des portées réduites | Lire `.mcp.json` | 04, 10 |

## Exécutions autonomes

À examiner seulement si un agent tourne sans surveillance (CI, tâche planifiée, `claude -p`).

| # | Point | Comment le constater | Chapitre |
|---|---|---|---|
| X1 | Permissions en liste blanche ; tours, budget et durée plafonnés | Lire la commande et le workflow | 12 |
| X2 | Le résultat passe par une branche et une PR relue | Lire le workflow | 12 |
| X3 | Un utilisateur externe ne peut pas déclencher l'agent sans contrôle | Lire les déclencheurs et conditions | 12 |
