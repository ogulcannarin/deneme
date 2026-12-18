export class TemplateError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'TemplateError';
  }
}

type Node =
  | { kind: 'text'; value: string }
  | { kind: 'var'; path: string; escape: boolean }
  | { kind: 'if'; path: string; body: Node[]; alt: Node[] }
  | { kind: 'each'; path: string; body: Node[] };

interface Frame {
  kind: 'if' | 'each';
  path: string;
  body: Node[];
  alt: Node[];
  inElse: boolean;
}

interface EachFrame {
  item: unknown;
  index: number;
}

function hasOwnKey(obj: object, key: string): boolean {
  return Object.getOwnPropertyDescriptor(obj, key) !== undefined;
}

const ESCAPES: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
};

function escapeHtml(s: string): string {
  return s.replace(/[&<>"']/g, (c) => ESCAPES[c] ?? c);
}

function parse(template: string): Node[] {
  const root: Node[] = [];
  const stack: Frame[] = [];

  const current = (): Node[] => {
    const top = stack[stack.length - 1];
    if (top === undefined) return root;
    return top.inElse ? top.alt : top.body;
  };

  let pos = 0;
  while (pos < template.length) {
    const open = template.indexOf('{{', pos);
    if (open === -1) {
      current().push({ kind: 'text', value: template.slice(pos) });
      break;
    }
    if (open > pos) {
      current().push({ kind: 'text', value: template.slice(pos, open) });
    }

    const triple = template.startsWith('{{{', open);
    const contentStart = open + (triple ? 3 : 2);
    const closer = triple ? '}}}' : '}}';
    const close = template.indexOf(closer, contentStart);
    if (close === -1) {
      throw new TemplateError(
        triple ? 'unclosed triple-brace tag' : 'unclosed double-brace tag',
      );
    }
    const content = template.slice(contentStart, close).trim();
    pos = close + closer.length;

    if (content === '') {
      throw new TemplateError('empty tag');
    }

    if (triple) {
      current().push({ kind: 'var', path: content, escape: false });
      continue;
    }

    if (content.startsWith('#')) {
      const parts = content.slice(1).trim().split(/\s+/);
      const keyword = parts[0];
      if (keyword !== 'if' && keyword !== 'each') {
        throw new TemplateError(`unknown block keyword: ${keyword}`);
      }
      if (parts.length !== 2) {
        throw new TemplateError(`${keyword} block needs exactly one path`);
      }
      stack.push({
        kind: keyword,
        path: parts[1],
        body: [],
        alt: [],
        inElse: false,
      });
    } else if (content.startsWith('/')) {
      const name = content.slice(1).trim();
      const top = stack[stack.length - 1];
      if (top === undefined) {
        throw new TemplateError(`closing tag {{/${name}}} with no open block`);
      }
      if (top.kind !== name) {
        throw new TemplateError(
          `closing tag {{/${name}}} does not match open block ${top.kind}`,
        );
      }
      stack.pop();
      const node: Node =
        top.kind === 'if'
          ? { kind: 'if', path: top.path, body: top.body, alt: top.alt }
          : { kind: 'each', path: top.path, body: top.body };
      current().push(node);
    } else if (content === 'else') {
      const top = stack[stack.length - 1];
      if (top === undefined || top.kind !== 'if') {
        throw new TemplateError('{{else}} outside an if block');
      }
      if (top.inElse) {
        throw new TemplateError('second {{else}} in the same if block');
      }
      top.inElse = true;
    } else {
      current().push({ kind: 'var', path: content, escape: true });
    }
  }

  if (stack.length > 0) {
    throw new TemplateError(`block {{#${stack[stack.length - 1].kind}}} is not closed`);
  }
  return root;
}

function resolvePath(
  path: string,
  data: Record<string, unknown>,
  frames: EachFrame[],
): unknown {
  const innermost = frames[frames.length - 1];
  if (path === '@index') {
    return innermost === undefined ? undefined : innermost.index;
  }
  if (path === '.') {
    return innermost === undefined ? data : innermost.item;
  }

  const segs = path.split('.');
  const first = segs[0];
  let value: unknown = undefined;
  let found = false;

  for (let i = frames.length - 1; i >= 0 && !found; i--) {
    const item = frames[i].item;
    if (typeof item === 'object' && item !== null && hasOwnKey(item, first)) {
      value = (item as Record<string, unknown>)[first];
      found = true;
    }
  }
  if (!found && hasOwnKey(data, first)) {
    value = data[first];
  }

  for (let i = 1; i < segs.length; i++) {
    if (typeof value !== 'object' || value === null) return undefined;
    const seg = segs[i];
    if (!hasOwnKey(value, seg)) return undefined;
    value = (value as Record<string, unknown>)[seg];
  }
  return value;
}

function isTruthy(v: unknown): boolean {
  if (v === false || v === 0 || v === '' || v === null || v === undefined) return false;
  if (typeof v === 'number' && Number.isNaN(v)) return false;
  if (Array.isArray(v) && v.length === 0) return false;
  return true;
}

function renderNodes(
  nodes: Node[],
  data: Record<string, unknown>,
  frames: EachFrame[],
  out: string[],
): void {
  for (const node of nodes) {
    switch (node.kind) {
      case 'text':
        out.push(node.value);
        break;
      case 'var': {
        const v = resolvePath(node.path, data, frames);
        const s = v === null || v === undefined ? '' : String(v);
        out.push(node.escape ? escapeHtml(s) : s);
        break;
      }
      case 'if': {
        const v = resolvePath(node.path, data, frames);
        if (isTruthy(v)) {
          renderNodes(node.body, data, frames, out);
        } else {
          renderNodes(node.alt, data, frames, out);
        }
        break;
      }
      case 'each': {
        const v = resolvePath(node.path, data, frames);
        if (Array.isArray(v)) {
          for (let i = 0; i < v.length; i++) {
            renderNodes(
              node.body,
              data,
              [...frames, { item: v[i], index: i }],
              out,
            );
          }
        }
        break;
      }
    }
  }
}

export function render(template: string, data: Record<string, unknown>): string {
  const nodes = parse(template);
  const out: string[] = [];
  renderNodes(nodes, data, [], out);
  return out.join('');
}
