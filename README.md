# fiat

- Workflow consists of `Rule`s
- `Rule` has input(s), optionally action(s), and if an action then output(s)
- Actions are (lists of) strings or (lists of) no-argument callables
- Inputs and outputs can be dictionaries. Then actions do string interpolation with 'input' and 'output', as simple namespaces
- If they are lists, can do string interpolation with those lists.
- Add `interpolate=False` to Rule, or change the global setting
- `fiat.run(rules)`
- Avoid boilerplate by passing a JSON to `fiat` app?
- Wildcards are important; requires regexing inputs and outputs
