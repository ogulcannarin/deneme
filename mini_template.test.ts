import { describe, it, expect } from 'vitest';
import { render, TemplateError } from './mini_template';

describe('mini_template', () => {
  it('TemplateError is an Error subclass, and render throws instances of it for syntax errors', () => {
    expect(new TemplateError('x')).toBeInstanceOf(Error);
    expect(new TemplateError('x')).toBeInstanceOf(TemplateError);
    expect(() => render('{{#if a}}', { a: 1 })).toThrow(TemplateError);
  });

  it('render returns a string, and plain text without tags is returned unchanged', () => {
    expect(render('hello world', {})).toBe('hello world');
  });

  it('a {{name}} tag inserts the value of a root data key', () => {
    expect(render('Hi {{name}}!', { name: 'Bo' })).toBe('Hi Bo!');
  });

  it('whitespace inside the braces is ignored: {{ user.name }} gives the same result as {{user.name}}', () => {
    const data = { user: { name: 'Ann' } };
    expect(render('{{ user.name }}', data)).toBe('Ann');
    expect(render('{{ user.name }}', data)).toBe(render('{{user.name}}', data));
  });

  it('a number value is inserted as String(value): 42 gives "42" and 1.5 gives "1.5"', () => {
    expect(render('{{n}}', { n: 42 })).toBe('42');
    expect(render('{{n}}', { n: 1.5 })).toBe('1.5');
  });

  it('a missing key in a double-brace tag renders as an empty string', () => {
    expect(render('[{{missing}}]', {})).toBe('[]');
  });

  it('null and undefined values in a double-brace tag render as an empty string', () => {
    expect(render('[{{a}}][{{b}}]', { a: null, b: undefined })).toBe('[][]');
  });

  it('a double-brace tag escapes the five characters & < > " and apostrophe to &amp; &lt; &gt; &quot; &#39;', () => {
    expect(render('{{s}}', { s: `&<>"'` })).toBe('&amp;&lt;&gt;&quot;&#39;');
  });

  it('text outside tags is not escaped, and an escaped value is inserted between the literal text', () => {
    expect(render('a & b {{x}}', { x: '<i>' })).toBe('a & b &lt;i&gt;');
  });

  it('a triple-brace tag inserts the value without escaping', () => {
    expect(render('{{{s}}}', { s: '<b>&' })).toBe('<b>&');
  });

  it('a triple-brace tag with whitespace inside the braces inserts the value without escaping', () => {
    expect(render('{{{ s }}}', { s: '<b>&' })).toBe('<b>&');
  });

  it('a dotted path follows nested objects: {{a.b.c}} gives the value at a.b.c', () => {
    expect(render('{{a.b.c}}', { a: { b: { c: 'deep' } } })).toBe('deep');
  });

  it('a dotted path through a missing segment renders an empty string', () => {
    expect(render('[{{a.x.c}}]', { a: {} })).toBe('[]');
  });

  it('a dotted path through a null value renders an empty string', () => {
    expect(render('[{{a.b}}]', { a: null })).toBe('[]');
  });

  it('a value that is an object renders as String(value), which is [object Object] for a plain object', () => {
    expect(render('{{o}}', { o: {} })).toBe('[object Object]');
  });

  it('an array value renders as String(value): [1,2,3] gives "1,2,3"', () => {
    expect(render('{{a}}', { a: [1, 2, 3] })).toBe('1,2,3');
  });

  it('an if block renders its body for the truthy values 1, "x", true, {}, [1], "0" and "false"', () => {
    for (const v of [1, 'x', true, {}, [1], '0', 'false']) {
      expect(render('{{#if a}}Y{{/if}}', { a: v })).toBe('Y');
    }
  });

  it('an if block renders nothing for the falsy values false, 0, "", null, undefined, NaN and an empty array', () => {
    for (const v of [false, 0, '', null, undefined, NaN, []]) {
      expect(render('{{#if a}}Y{{/if}}', { a: v })).toBe('');
    }
  });

  it('a missing key inside if is falsy and renders nothing', () => {
    expect(render('{{#if nope}}Y{{/if}}', {})).toBe('');
  });

  it('if with else renders the else branch when the value is falsy', () => {
    expect(render('{{#if a}}Y{{else}}N{{/if}}', { a: 0 })).toBe('N');
  });

  it('if with else renders only the body when the value is truthy', () => {
    expect(render('{{#if a}}Y{{else}}N{{/if}}', { a: 1 })).toBe('Y');
  });

  it('if without else renders nothing when the value is falsy, and the text around it is kept', () => {
    expect(render('x{{#if a}}Y{{/if}}z', { a: false })).toBe('xz');
  });

  it('a second else in the same if block throws TemplateError', () => {
    expect(() => render('{{#if a}}Y{{else}}N{{else}}M{{/if}}', { a: true })).toThrow(TemplateError);
  });

  it('an else tag outside any block throws TemplateError', () => {
    expect(() => render('{{else}}', {})).toThrow(TemplateError);
  });

  it('an else whose innermost open block is each throws TemplateError', () => {
    expect(() => render('{{#if a}}{{#each xs}}{{else}}{{/each}}{{/if}}', { a: true, xs: [] })).toThrow(TemplateError);
  });

  it('an else after a closed each inside an if belongs to the if and renders its alternative when falsy', () => {
    expect(render('{{#if a}}{{#each xs}}{{/each}}{{else}}N{{/if}}', { a: false, xs: [1] })).toBe('N');
  });

  it('each repeats the body once per array element, in order', () => {
    expect(render('{{#each xs}}{{.}}{{/each}}', { xs: [1, 2, 3] })).toBe('123');
  });

  it('@index is the 0-based index of the current each element', () => {
    expect(render('{{#each xs}}{{@index}}{{/each}}', { xs: ['a', 'b', 'c'] })).toBe('012');
  });

  it('. is the current each element, so {{.}} renders each primitive element', () => {
    expect(render('{{#each xs}}{{.}}{{/each}}', { xs: [1, 2] })).toBe('12');
  });

  it('inside each, a key of the current object element is used before the data root value', () => {
    expect(render('{{#each xs}}{{name}}{{/each}}', { name: 'root', xs: [{ name: 'a' }, { name: 'b' }] })).toBe('ab');
  });

  it('each over a non-array value (object, string, number, missing key) renders nothing', () => {
    expect(render('{{#each o}}x{{/each}}', { o: { k: 1 } })).toBe('');
    expect(render('{{#each s}}x{{/each}}', { s: 'abc' })).toBe('');
    expect(render('{{#each n}}x{{/each}}', { n: 3 })).toBe('');
    expect(render('{{#each m}}x{{/each}}', {})).toBe('');
  });

  it('each over an empty array renders nothing', () => {
    expect(render('[{{#each xs}}x{{/each}}]', { xs: [] })).toBe('[]');
  });

  it('inside each, an element object without the key falls back to the data root value', () => {
    expect(render('{{#each xs}}{{name}}{{/each}}', { name: 'root', xs: [{}, { name: 'b' }] })).toBe('rootb');
  });

  it('a nested each searches the inner element first, then the enclosing element, then data', () => {
    const data = { x: 'root', a: [{ x: 'outer', b: [{}, { x: 'inner' }] }] };
    expect(render('{{#each a}}{{#each b}}{{x}},{{/each}}{{/each}}', data)).toBe('outer,inner,');
  });

  it('@index inside a nested each is the index in the innermost each', () => {
    expect(render('{{#each a}}{{#each b}}{{@index}}{{/each}}{{/each}}', { a: [{ b: [1, 2] }, { b: [3] }] })).toBe('010');
  });

  it('a dotted path whose first segment is found in the each element follows the rest from that element', () => {
    expect(render('{{#each xs}}{{p.q}}{{/each}}', { xs: [{ p: { q: '1' } }, { p: { q: '2' } }] })).toBe('12');
  });

  it('an if inside each renders per element, and an each inside if renders its elements', () => {
    expect(render('{{#each xs}}{{#if p}}[{{name}}]{{/if}}{{/each}}', { xs: [{ p: 1, name: 'a' }, { p: 0, name: 'b' }] })).toBe('[a]');
    expect(render('{{#if a}}{{#each xs}}{{.}}{{/each}}{{/if}}', { a: true, xs: [1, 2] })).toBe('12');
  });

  it('if and each blocks nest in any combination and render correctly', () => {
    const t = '{{#if a}}{{#each xs}}{{.}}{{/each}}{{else}}none{{/if}}';
    expect(render(t, { a: true, xs: [1, 2] })).toBe('12');
    expect(render(t, { a: false, xs: [1, 2] })).toBe('none');
  });

  it('the example from the request renders "0:Ada* 1:&lt;b&gt; "', () => {
    const t = '{{#each users}}{{@index}}:{{name}}{{#if admin}}*{{/if}} {{/each}}';
    expect(render(t, { users: [{ name: 'Ada', admin: true }, { name: '<b>' }] })).toBe('0:Ada* 1:&lt;b&gt; ');
  });

  it('an unclosed double-brace opening tag throws TemplateError', () => {
    expect(() => render('a {{name', {})).toThrow(TemplateError);
  });

  it('an unclosed triple-brace opening tag throws TemplateError', () => {
    expect(() => render('{{{name}}', {})).toThrow(TemplateError);
  });

  it('an empty tag {{}} throws TemplateError', () => {
    expect(() => render('a{{}}b', {})).toThrow(TemplateError);
  });

  it('a whitespace-only tag {{ }} throws TemplateError', () => {
    expect(() => render('a{{ }}b', {})).toThrow(TemplateError);
  });

  it('an unknown block keyword after # throws TemplateError', () => {
    expect(() => render('{{#with a}}x{{/with}}', { a: 1 })).toThrow(TemplateError);
  });

  it('a closing tag that does not match the innermost open block throws TemplateError', () => {
    expect(() => render('{{#if a}}{{#each xs}}{{/if}}{{/each}}', { a: true, xs: [] })).toThrow(TemplateError);
  });

  it('a closing tag with no open block throws TemplateError', () => {
    expect(() => render('{{/if}}', {})).toThrow(TemplateError);
  });

  it('a block still open at the end of the template throws TemplateError', () => {
    expect(() => render('{{#each xs}}x', { xs: [1] })).toThrow(TemplateError);
  });
});
