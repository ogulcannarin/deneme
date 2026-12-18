export interface AmqpUrlParts {
  protocol: 'amqp' | 'amqps';
  user: string;
  password: string;
  host: string;
  port: number;
  vhost: string;
}

function decodePart(value: string): string {
  return decodeURIComponent(value);
}

export function parseAmqpUrl(url: string): { protocol: 'amqp' | 'amqps'; user: string; password: string; host: string; port: number; vhost: string; } {
  if (typeof url !== 'string') {
    throw new TypeError('AMQP URL must be a string');
  }

  const schemeMatch = /^([A-Za-z][A-Za-z0-9+.-]*):\/\/(.*)$/s.exec(url);
  if (schemeMatch === null) {
    throw new TypeError('AMQP URL must contain a scheme and "://"');
  }
  const scheme = schemeMatch[1].toLowerCase();
  if (scheme !== 'amqp' && scheme !== 'amqps') {
    throw new TypeError(`Unsupported protocol: ${scheme}`);
  }
  const protocol: 'amqp' | 'amqps' = scheme;
  const rest = schemeMatch[2];

  // Split authority from path at the first '/'.
  const slashIndex = rest.indexOf('/');
  const authority = slashIndex === -1 ? rest : rest.slice(0, slashIndex);
  const pathPart = slashIndex === -1 ? '' : rest.slice(slashIndex + 1);

  // Userinfo is everything before the last '@' in the authority.
  let userinfo: string | null = null;
  let hostPort = authority;
  const atIndex = authority.lastIndexOf('@');
  if (atIndex !== -1) {
    userinfo = authority.slice(0, atIndex);
    hostPort = authority.slice(atIndex + 1);
  }

  let rawUser = '';
  let rawPassword = '';
  if (userinfo !== null) {
    const colonIndex = userinfo.indexOf(':');
    if (colonIndex === -1) {
      rawUser = userinfo;
    } else {
      rawUser = userinfo.slice(0, colonIndex);
      rawPassword = userinfo.slice(colonIndex + 1);
    }
  }
  const user = rawUser === '' ? 'guest' : decodePart(rawUser);
  const password = rawPassword === '' ? 'guest' : decodePart(rawPassword);

  // Host and optional port (supports bracketed IPv6).
  let host: string;
  let portText: string | null = null;
  if (hostPort.startsWith('[')) {
    const closeIndex = hostPort.indexOf(']');
    if (closeIndex === -1) {
      throw new TypeError('Malformed IPv6 host in AMQP URL');
    }
    host = hostPort.slice(1, closeIndex);
    const after = hostPort.slice(closeIndex + 1);
    if (after.startsWith(':')) {
      portText = after.slice(1);
    } else if (after !== '') {
      throw new TypeError('Malformed host in AMQP URL');
    }
  } else {
    const colonIndex = hostPort.lastIndexOf(':');
    if (colonIndex === -1) {
      host = hostPort;
    } else {
      host = hostPort.slice(0, colonIndex);
      portText = hostPort.slice(colonIndex + 1);
    }
  }

  let port: number;
  if (portText === null || portText === '') {
    port = protocol === 'amqps' ? 5671 : 5672;
  } else {
    if (!/^\d+$/.test(portText)) {
      throw new RangeError(`Invalid port: ${portText}`);
    }
    port = Number(portText);
    if (port > 65535) {
      throw new RangeError(`Port out of range: ${portText}`);
    }
  }

  const vhost = pathPart === '' ? '/' : decodePart(pathPart);

  return { protocol, user, password, host, port, vhost };
}
