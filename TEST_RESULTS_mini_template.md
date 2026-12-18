# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `mini_template.test.ts`, the acceptance suite the task owner approved before any code was written (tsd614b035a0c3).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 47 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| mini_template > . is the current each element, so {{.}} renders each primitive element | passed |
| mini_template > @index inside a nested each is the index in the innermost each | passed |
| mini_template > @index is the 0-based index of the current each element | passed |
| mini_template > TemplateError is an Error subclass, and render throws instances of it for syntax errors | passed |
| mini_template > a block still open at the end of the template throws TemplateError | passed |
| mini_template > a closing tag that does not match the innermost open block throws TemplateError | passed |
| mini_template > a closing tag with no open block throws TemplateError | passed |
| mini_template > a dotted path follows nested objects: {{a.b.c}} gives the value at a.b.c | passed |
| mini_template > a dotted path through a missing segment renders an empty string | passed |
| mini_template > a dotted path through a null value renders an empty string | passed |
| mini_template > a dotted path whose first segment is found in the each element follows the rest from that element | passed |
| mini_template > a double-brace tag escapes the five characters & < > " and apostrophe to &amp; &lt; &gt; &quot; &#39; | passed |
| mini_template > a missing key in a double-brace tag renders as an empty string | passed |
| mini_template > a missing key inside if is falsy and renders nothing | passed |
| mini_template > a nested each searches the inner element first, then the enclosing element, then data | passed |
| mini_template > a number value is inserted as String(value): 42 gives "42" and 1.5 gives "1.5" | passed |
| mini_template > a second else in the same if block throws TemplateError | passed |
| mini_template > a triple-brace tag inserts the value without escaping | passed |
| mini_template > a triple-brace tag with whitespace inside the braces inserts the value without escaping | passed |
| mini_template > a value that is an object renders as String(value), which is [object Object] for a plain object | passed |
| mini_template > a whitespace-only tag {{ }} throws TemplateError | passed |
| mini_template > a {{name}} tag inserts the value of a root data key | passed |
| mini_template > an array value renders as String(value): [1,2,3] gives "1,2,3" | passed |
| mini_template > an else after a closed each inside an if belongs to the if and renders its alternative when falsy | passed |
| mini_template > an else tag outside any block throws TemplateError | passed |
| mini_template > an else whose innermost open block is each throws TemplateError | passed |
| mini_template > an empty tag {{}} throws TemplateError | passed |
| mini_template > an if block renders its body for the truthy values 1, "x", true, {}, [1], "0" and "false" | passed |
| mini_template > an if block renders nothing for the falsy values false, 0, "", null, undefined, NaN and an empty array | passed |
| mini_template > an if inside each renders per element, and an each inside if renders its elements | passed |
| mini_template > an unclosed double-brace opening tag throws TemplateError | passed |
| mini_template > an unclosed triple-brace opening tag throws TemplateError | passed |
| mini_template > an unknown block keyword after # throws TemplateError | passed |
| mini_template > each over a non-array value (object, string, number, missing key) renders nothing | passed |
| mini_template > each over an empty array renders nothing | passed |
| mini_template > each repeats the body once per array element, in order | passed |
| mini_template > if and each blocks nest in any combination and render correctly | passed |
| mini_template > if with else renders only the body when the value is truthy | passed |
| mini_template > if with else renders the else branch when the value is falsy | passed |
| mini_template > if without else renders nothing when the value is falsy, and the text around it is kept | passed |
| mini_template > inside each, a key of the current object element is used before the data root value | passed |
| mini_template > inside each, an element object without the key falls back to the data root value | passed |
| mini_template > null and undefined values in a double-brace tag render as an empty string | passed |
| mini_template > render returns a string, and plain text without tags is returned unchanged | passed |
| mini_template > text outside tags is not escaped, and an escaped value is inserted between the literal text | passed |
| mini_template > the example from the request renders "0:Ada* 1:&lt;b&gt; " | passed |
| mini_template > whitespace inside the braces is ignored: {{ user.name }} gives the same result as {{user.name}} | passed |
