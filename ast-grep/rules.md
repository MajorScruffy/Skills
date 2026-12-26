# ast-grep Custom Rules

Read `sgconfig.yml` in the repo root to find `ruleDirs` before adding or editing rules.

## Workflow

1. Identify the failing pattern and check `sgconfig.yml` for the rule directory.
2. Fix existing occurrences with a previewed rewrite (`ast-grep run -p '<bad>' -r '<good>' -l <lang> --update-all`).
3. Create a rule: `ast-grep new rule <name>` inside the configured rule directory.
4. Edit the YAML rule with the pattern, message, severity, and optional `fix`.
5. Verify with `ast-grep test` or `ast-grep scan --rule <path>`.

## Example

Error: `console.log` found.
- Refactor: `ast-grep run -p 'console.log($$$)' -r 'logger.info($$$)' -l js --update-all`
- Rule: `ast-grep new rule ban-console-log` flagging `console.log($$$)` with `"Use logger instead"`.
