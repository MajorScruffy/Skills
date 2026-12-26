---
name: ast-grep
description: Search, refactor, or lint code structurally with ast-grep (sg). Use for syntax-aware pattern searches, AST-based rewrites, or custom ast-grep lint rules.
---

# ast-grep

Use `ast-grep` (alias `sg`) for structural search, rewrite, and linting where text grep falls short.

## Search

```bash
ast-grep run -p '<pattern>' -l <lang>
```

Quote patterns in single quotes. Use `$VAR` for one AST node and `$$$` for zero or more nodes.

Examples:
- `ast-grep run -p 'console.log($$$)' -l js`
- `ast-grep run -p 'var $NAME = $VALUE' -l js`

## Refactor

Preview first, then apply:

```bash
ast-grep run -p '<pattern>' -r '<replacement>' -l <lang>
ast-grep run -p '<pattern>' -r '<replacement>' -l <lang> --update-all
```

Example:
- `ast-grep run -p '$OBJ && $OBJ()' -r '$OBJ?.()' -l js --update-all`

Ensure the tree is clean (or committed) before running `--update-all`.

## Custom lint rules

For creating, testing, or fixing project lint rules (`sgconfig.yml`), read [rules.md](rules.md).
