<!-- kit-owned: docs-factory template; delete this line and the guidance comments when you fill the document -->
# Documents of this repository

The rules: [DOCS_CONSTITUTION.md](DOCS_CONSTITUTION.md). Where everything stands right now:
`python3 tools/docs/factory.py status`.

| Folder | What goes in it |
|---|---|
| [work/](work/README.md) | work items: one per change, with its route, gate log and handover log |
| [specs/](specs/README.md) | one folder per feature: spec, plan, tasks |
| [adr/](adr/README.md) | architecture decision records |
| `product/` | PR/FAQs: why we build something |
| `rfcs/` | design proposals for cross-cutting changes |
| `architecture/` | arc42 description with C4 diagrams and component assurance levels |
| `guides/` | tutorials, how-to, reference, explanation |
| `runbooks/`, `slo/`, `postmortems/` | operating the service |
| `security/` | threat models |
| `agents/` | cards of production AI agents and models |
| `results/` | measured results of finished milestones |

A folder exists only when it holds a document; `factory.py new` creates it with its index.
