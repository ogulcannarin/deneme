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

export function parseAmqpUrl(url: string): AmqpUrlParts {
  const match = /^([A-Za-z][A-Za-z0-9+.-]*):\/\/(.*)$/s.exec(url);
  if (match === null) {
    throw new Error('invalid AMQP URL: missing scheme');
  }

  const scheme = match[1].toLowerCase();
  if (scheme !== 'amqp' && scheme !== 'amqps') {
    throw new Error(`unsupported protocol: ${scheme}`);
  }
  const protocol: 'amqp' | 'amqps' = scheme;

  const rest = match[2];
  const slash = rest.indexOf('/');
  const authority = slash === -1 ? rest : rest.slice(0, slash);
  const afterSlash = slash === -1 ? '' : rest.slice(slash + 1);

  // Userinfo is everything before the last '@' of the authority.
  let userinfo: string | undefined;
  let hostport = authority;
  const at = authority.lastIndexOf('@');
  if (at !== -1) {
    userinfo = authority.slice(0, at);
    hostport = authority.slice(at + 1);
  }

  // Host and optional port.
  let host: string;
  let portText: string | undefined;
  if (hostport.startsWith('[')) {
    const end = hostport.indexOf(']');
    if (end === -1) {
      throw new Error('invalid AMQP URL: unterminated IPv6 host');
    }
    host = hostport.slice(1, end);
    const remainder = hostport.slice(end + 1);
    if (remainder.length > 0) {
      if (!remainder.startsWith(':')) {
        throw new Error('invalid AMQP URL: unexpected text after IPv6 host');
      }
      portText = remainder.slice(1);
    }
  } else {
    const colon = hostport.lastIndexOf(':');
    if (colon === -1) {
      host = hostport;
    } else {
      host = hostport.slice(0, colon);
      portText = hostport.slice(colon + 1);
    }
  }

  if (host.length === 0) {
    throw new Error('invalid AMQP URL: empty host');
  }

  let port: number;
  if (portText === undefined || portText.length === 0) {
    port = protocol === 'amqps' ? 5671 : 5672;
  } else {
    if (!/^\d+$/.test(portText)) {
      throw new Error(`invalid AMQP URL: bad port ${portText}`);
    }
    port = Number(portText);
    if (port > 65535) {
      throw new Error(`invalid AMQP URL: port out of range ${portText}`);
    }
  }

  // Credentials, percent-decoded; default to guest per field.
  let user = 'guest';
  let password = 'guest';
  if (userinfo !== undefined) {
    const colon = userinfo.indexOf(':');
    const userPart = colon === -1 ? userinfo : userinfo.slice(0, colon);
    const passPart = colon === -1 ? '' : userinfo.slice(colon + 1);
    const decodedUser = decodePart(userPart);
    if (decodedUser.length > 0) {
      user = decodedUser;
    }
    const decodedPass = decodePart(passPart);
    if (decodedPass.length > 0) {
      password = decodedPass;
    }
  }

  // Vhost from the path; drop any query string.
  const questionMark = afterSlash.indexOf('?');
  const pathOnly = questionMark === -1 ? afterSlash : afterSlash.slice(0, questionMark);
  const decodedVhost = decodePart(pathOnly);
  const vhost = decodedVhost.length > 0 ? decodedVhost : '/';

  return { protocol, user, password, host, port, vhost };
}
