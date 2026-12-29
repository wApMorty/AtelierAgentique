---
chapitre: 06
titre: Subagents et orchestration
statut: relu
derniere_revision: 2026-12-30
---

# 06 — Subagents et orchestration

> Déléguer une sous-tâche à un agent qui travaille dans sa propre fenêtre, en sachant ce que l'on y gagne, ce que l'on y perd, et quand il vaut mieux ne pas le faire.

## Objectifs

À l'issue de ce chapitre, le lecteur sait :

- décrire le fonctionnement d'un subagent dans Claude Code et le format de sa définition ;
- identifier les tâches qui se prêtent à la délégation et celles qui ne s'y prêtent pas ;
- concevoir un subagent : rôle, outils, modèle, format de retour ;
- distinguer un agent personnalisé justifié d'un skill déguisé ;
- organiser du travail parallèle sans conflit ;
- situer le débat sur les systèmes multi-agents.

## Concepts clés

**Subagent.** Agent lancé par l'agent principal, avec son propre prompt système, ses propres outils et sa propre fenêtre de contexte ; seul son résultat final revient à l'appelant [1], [2].

**Agent personnalisé** (*custom agent*, Copilot). Configuration réutilisable qui réunit des instructions, des outils et, en option, un modèle pour un rôle donné [11]. L'utilisateur le sélectionne pour la conversation, où il reste actif jusqu'au changement d'agent ; un autre agent peut aussi l'appeler comme subagent [11]. Dans le premier cas, il n'isole aucun contexte.

**Fork.** Variante qui démarre avec une copie de la conversation en cours ; ses appels d'outils restent également hors du contexte principal [2].

**Orchestrateur-exécutants.** Motif où un agent central découpe une tâche, délègue les morceaux et synthétise les résultats [3].

## Mécanismes

### Définition d'un subagent dans Claude Code

Un subagent est un fichier Markdown à frontmatter YAML, dont le corps est le prompt système [1]. Seuls `name` et `description` sont requis ; les champs utiles incluent `tools` (liste blanche ; omis, il hérite des outils de l'appelant), `disallowedTools`, `model`, `effort`, `permissionMode`, `skills`, `memory`, `isolation: worktree` et `background` [1].

Emplacements, du plus prioritaire au moins prioritaire : réglages gérés, option `--agents`, `.claude/agents/` du projet, `~/.claude/agents/` de l'utilisateur, répertoire `agents/` d'un plugin [1]. Les subagents de plugin ignorent `hooks`, `mcpServers` et `permissionMode`, « for security reasons » [1].

Les subagents intégrés Explore et Plan sont en lecture seule et démarrent sans les fichiers CLAUDE.md [1], [4]. Un subagent peut en lancer d'autres, dans une limite de profondeur configurable ; retirer l'outil `Agent` de sa liste l'en empêche [1] **(Daté)**.

### Ce que l'on gagne

- **Un contexte principal préservé** : les lectures et sorties d'outils du subagent n'y entrent pas [4] (voir [chapitre 02](02-ingenierie-du-contexte.md)).
- **Un regard indépendant** : un relecteur qui n'a pas vu la production n'en partage pas les présupposés ; c'est le fondement de la revue en contexte neuf (voir [chapitre 08](08-workflows-developpement.md)).
- **Un moindre privilège** : un subagent de revue limité à `Read, Grep, Glob` ne peut rien modifier [5].
- **Un modèle adapté** : Anthropic juge Haiku adapté aux subagents qui accomplissent des tâches simples [5].

### Ce que l'on perd

- **Du contexte** : le subagent ne voit pas la conversation ; son prompt doit être autoporteur ([chapitre 03](03-prompting-pour-agents.md)).
- **De l'information** : le résumé renvoyé est une compression avec perte.
- **Des tokens** : chaque subagent consomme son propre budget ; dans le système de recherche d'Anthropic, un système multi-agents consomme environ 15 fois plus de tokens qu'une conversation [3].
- **De la cohérence** : des agents qui écrivent en parallèle prennent des décisions implicites incompatibles [6].

### Agent personnalisé ou skill ?

La documentation de VS Code répartit les consignes ainsi : conventions du projet dans les instructions, étapes propres à une tâche dans les skills, consignes propres à un rôle dans les agents personnalisés [12]. Un agent peut utiliser des skills : les deux se combinent [12].

**Test proposé par ce dépôt** (déduit des sources, non repris d'un éditeur) : retirer du fichier la phrase de persona (« Tu es un expert… »), puis se demander si l'agent restreint les outils ou impose un modèle. Sinon, le skill est le choix par défaut.

| Argument en faveur de l'agent | Recevable sous Copilot ? | Pourquoi |
|---|---|---|
| Restreindre les outils | Oui | Le harnais applique la restriction, dans les limites de sa compatibilité ; les consignes d'un skill dépendent du modèle [12]. |
| Imposer un modèle | Oui | Champ `model` de l'agent [13] ; aucun champ équivalent parmi ceux que VS Code documente pour `SKILL.md` [14]. |
| Isoler le contexte | Rarement suffisant | Un skill avec `context: fork` s'exécute aussi dans un subagent, sous réserve d'un réglage à activer [14]. |
| Enchaîner des étapes (`handoffs`) | Non, à lui seul | La transition garde la même conversation et son historique [11] ; elle ajoute une validation humaine, et sa valeur tient au changement d'outils ou de modèle. |
| Tenir un rôle toute la session | Non, à lui seul | Dans une conversation courte, les instructions d'un skill chargé, ajoutées au contexte de l'agent principal [14], suffisent. |

Trois réserves :

- **La persistance joue dans les deux sens** : une consigne de planification (« ne modifier aucun fichier ») reste présente au moment d'implémenter. Changer de conversation à chaque étape règle le problème (voir [chapitre 02](02-ingenierie-du-contexte.md)).
- **La prise en charge varie selon l'IDE** : d'après GitHub, Eclipse et Xcode acceptent les agents personnalisés (en préversion), mais pas les skills [15] **(Daté)**.
- **Une liste `tools` ne garantit pas la lecture seule** : omise ou égale à `*`, elle donne tous les outils ; avec `execute`, elle donne un shell [17]. Un agent privé d'`edit` mais doté d'`execute` a donc un outillage restreint, mais peut encore écrire par une commande (déduction de ce dépôt). S'il promet de ne rien modifier, retirer `execute` ou contrôler ses commandes par un hook ([chapitre 07](07-hooks-et-garde-fous.md)).

Le test vise l'agent que l'utilisateur sélectionne, non le subagent. Pour ce dernier, la documentation de Claude Code retient trois motifs : une sortie volumineuse à tenir hors du contexte principal, des restrictions d'outils à imposer, un travail autonome qui peut revenir sous forme de résumé ; elle réserve les skills aux procédures réutilisables qui s'exécutent dans la conversation principale [18]. L'isolation du contexte y suffit donc à justifier un subagent, même si ses outils sont peu restreints.

Même pour un agent que l'utilisateur sélectionne, le test ne se transpose pas tel quel à Claude Code, où un skill peut déclarer `model` et `disallowed-tools`. Sans `context: fork`, ces champs ne valent toutefois que pour le tour en cours, et `model` ne s'applique que si l'utilisateur lance lui-même le skill [16] **(Daté)**.

### Paralléliser l'écriture

Pour des modifications en parallèle, l'isolation du contexte ne suffit pas : il faut isoler le système de fichiers. Claude Code propose des sessions dans des worktrees Git (`claude --worktree <nom>`) et un champ `isolation: worktree` pour les subagents [1], [7]. Les conditions de rentabilité sont détaillées au [chapitre 08](08-workflows-developpement.md) : tâches indépendantes, vérification propre à chacune, capacité de revue suffisante.

## Bonnes pratiques

1. **Déléguer la lecture, garder l'écriture** : exploration, recherche documentaire, analyse de journaux et revue sont de bons candidats ; l'écriture de parties interdépendantes ne l'est pas [3], [6].
2. **Un rôle par subagent**, décrit dans `description` de façon à guider le choix de l'agent principal.
3. **Des outils minimaux** : liste blanche explicite ; aucun droit d'écriture pour un relecteur ou un chercheur [5].
4. **Un format de retour imposé** : structure et longueur maximale, pour que la synthèse n'encombre pas le contexte principal. Anthropic cite des synthèses de 1 000 à 2 000 tokens [8].
5. **Un modèle proportionné** : un modèle léger pour l'exploration simple, le modèle principal pour le jugement [5].
6. **Des descriptions courtes** : elles occupent le contexte de chaque session ; Claude Code avertit au-delà de 15 000 tokens cumulés [1].

## Pièges et anti-patterns

- **L'agent sans rôle** : un subagent « assistant général » dupliqué n'apporte qu'un coût.
- **La procédure déguisée en agent** : une persona suivie d'une liste d'étapes, sans restriction d'outils ni modèle imposé. L'utilisateur doit penser à sélectionner l'agent, alors qu'un skill peut être chargé automatiquement selon la demande [15]. VS Code conseille de donner à l'agent des décisions concrètes et un résultat utile, « rather than only naming a persona » [11].
- **La délégation de l'essentiel** : confier à un subagent la décision qui demande tout le contexte de la session.
- **L'éventail systématique** : lancer plusieurs agents en parallèle par habitude, au prix d'un multiplicateur de tokens [3], incompatible avec un quota limité ([chapitre 11](11-couts-quotas-modeles.md)).
- **Le relecteur qui hérite de tout** : un subagent de revue lancé avec l'historique complet (fork) perd son indépendance.
- **Les agents parallèles sur les mêmes fichiers** : conflits garantis sans worktrees [9].

## État du débat

**Contesté : faut-il des systèmes multi-agents ?** Cognition défend des agents mono-fil qui partagent tout leur contexte, et souligne que les subagents de Claude Code répondent à des questions étroites sans écrire de code en parallèle [6]. Anthropic rapporte un gain de 90,2 % d'un système multi-agents sur son évaluation interne de recherche, mais note que les tâches nécessitant un contexte partagé s'y prêtent mal et que le code offre moins de parallélisme réel que la recherche [3]. Thoughtworks place l'usage de subagents pour mieux gérer le contexte en *Trial* dans le volume 35 de son Radar [10]. La position la mieux étayée : subagents pour isoler la lecture et le jugement, agent unique pour l'écriture cohérente.

## Dans ce dépôt

- **Composants** : le plugin [`workflow`](../plugins/workflow/) définit deux subagents seulement, `relecteur` (revue indépendante ; lecture seule par consigne, car il dispose de `Bash`) et `chercheur` (recherche documentaire, lecture seule) ; tout autre agent devra justifier un rôle non couvert.
- **Labs** : à venir.

## Sources

Consultées le 2026-11-26 ou le 2026-11-27, sauf mention contraire.

1. **[O]** Anthropic, *Subagents*. <https://code.claude.com/docs/en/sub-agents>
2. **[O]** Anthropic, *How Claude Code works*. <https://code.claude.com/docs/en/how-claude-code-works>
3. **[O]** Anthropic (Hadfield et al.), *How we built our multi-agent research system*, 13/06/2025. Évaluations internes. <https://www.anthropic.com/engineering/multi-agent-research-system>
4. **[O]** Anthropic, *Context window*. <https://code.claude.com/docs/en/context-window>
5. **[O]** Anthropic, *Best practices for Claude Code*. <https://code.claude.com/docs/en/best-practices>
6. **[P]** Yan (Cognition), *Don't Build Multi-Agents*, 12/06/2025. <https://cognition.com/blog/dont-build-multi-agents>
7. **[O]** Anthropic, *Common workflows*. <https://code.claude.com/docs/en/common-workflows>
8. **[O]** Anthropic, *Effective context engineering for AI agents*, 29/09/2025. <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>
9. **[O]** OpenAI, *Codex — Best practices*. <https://learn.chatgpt.com/guides/best-practices.md>
10. **[P]** Thoughtworks, *Technology Radar*, vol. 35, novembre 2026 (anneaux relevés, fiches non lues). <https://www.thoughtworks.com/radar>
11. **[O]** Microsoft, *Custom agents in VS Code*, version du 15/12/2026, consulté le 2026-12-28. <https://github.com/microsoft/vscode-docs/blob/main/docs/agent-customization/custom-agents.md>
12. **[O]** Microsoft, *Understand agent customization*, version du 15/12/2026, consulté le 2026-12-28. <https://github.com/microsoft/vscode-docs/blob/main/docs/agents/concepts/customization.md>
13. **[O]** Microsoft, *Custom agent file reference*, version du 15/12/2026, consulté le 2026-12-28. <https://github.com/microsoft/vscode-docs/blob/main/docs/agents/reference/custom-agent-file-reference.md>
14. **[O]** Microsoft, *Agent Skills reference*, version du 15/12/2026, consulté le 2026-12-28. <https://github.com/microsoft/vscode-docs/blob/main/docs/agents/reference/agent-skills-reference.md>
15. **[O]** GitHub, *Customization cheat sheet*, consulté le 2026-12-28. <https://github.com/github/docs/blob/main/content/copilot/reference/customization-cheat-sheet.md>
16. **[O]** Anthropic, *Skills* (Claude Code), consulté le 2026-12-28. <https://code.claude.com/docs/en/skills>
17. **[O]** GitHub, *Custom agents configuration*, consulté le 2026-12-30. <https://github.com/github/docs/blob/main/content/copilot/reference/custom-agents-configuration.md>
18. **[O]** Anthropic, *Subagents*, section « Choose between subagents and main conversation », consulté le 2026-12-30. <https://code.claude.com/docs/en/sub-agents>
