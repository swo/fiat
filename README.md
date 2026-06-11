# fiat

## Overview

### Philosophy

- Workflow orchestration only. No tasks or task look-alikes, like `make`'s phony rules.
- Flexibility over performance. Make something that works for many kinds of small workflows, rather than a few kinds of big workflows.

### Ontology and algorithm

- A workflow is represented by a set of _rules_.
- A rule consists of:
  - zero or more _inputs_
  - one or more _outputs_
  - an _action_
  - a method for determining if the rule is _stale_
- The inputs and outputs are _puts_, unique, hashable markers of the rule's actions' actual inputs and outputs.
- A rule is a _direct predecessor_ of another rule if any of its outputs are among the other rule's inputs. In the normal language of DAGs, define _predecessors_ and _successors_.
- To _execute_ a ruleset:
  - Determine which rules are stale
  - Execute each stale rule, and all successors of stale rules, in topological order

### Example and explanation

In the most familiar example, puts are file paths and a rule is stale if any of its output files are younger than any of its input files. Note that the "actual" inputs and outputs are files, while the puts are the file _paths_, which are the unique markers of those files.

Puts could just as easily be unique identifiers of remote databases that the actions upload to and download from. In this case, the staleness determination method might be a query of the remote database's metadata, to determine the time of the last update.

A rule might make a scheduled download of a remote dataset. In this case, the rule action would locally cache the time of the last download, and the staleness determination method would determine if, say, at least 24 hours have passed since the last download.

## Prototype

- Puts are file paths
- Actions are a list of strings, passed to `subprocess.run`, or a no-argument Python callable

## Backlog functionality

- Generalize Puts away from just file paths
- Wildcards: requires regexing inputs and outputs
- More flexible Put entry
  - Puts can be dictionaries. Then actions do string interpolation with 'input' and 'output', as simple namespaces
  - If they are lists, can do string interpolation with those lists.
- More flexible Action entry: allow strings, lists of actions
- Avoid boilerplate by passing a JSON to `fiat` app
- Add `interpolate=False` to Rule, or change the global setting
- Port to Rust, since it makes things like generic types a lot clearer
