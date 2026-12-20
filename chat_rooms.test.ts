import { describe, it, expect, afterEach } from 'vitest';
import { ChatMember, UnknownMember } from './chat_rooms';
import type { ChatMessage } from './chat_rooms';
import { AMQP_URL } from './sandbox_services';

let seq = 0;
function nm(base: string): string { seq += 1; return base + seq; }
function msg(room: string | null, from: string, text: string): ChatMessage { return { room, from, text }; }
const opened: ChatMember[] = [];
function member(name: string): ChatMember { const m = new ChatMember(AMQP_URL, name); opened.push(m); return m; }
async function online(name: string): Promise<ChatMember> { const m = member(name); await m.connect(); return m; }

afterEach(async () => {
  for (const m of opened.splice(0)) {
    try { await m.disconnect(); } catch { /* already closed */ }
  }
});

describe('membership', () => {
  it('connect creates the member, so another member can whisper to it and it reads the message', async () => {
    const an = nm('a'); const bn = nm('b');
    const a = await online(an); const b = await online(bn);
    await a.whisper(bn, 'hi');
    expect(await b.inbox()).toEqual([msg(null, an, 'hi')]);
  });

  it('a member that connected stays a member after disconnect: whisper to it still resolves and the message waits', async () => {
    const an = nm('a'); const bn = nm('b');
    const a = await online(an); const b = await online(bn);
    await b.disconnect();
    await a.whisper(bn, 'x');
    const b2 = await online(bn);
    expect(await b2.inbox()).toEqual([msg(null, an, 'x')]);
  });

  it('a member name of exactly 60 characters connects and receives a whisper', async () => {
    const an = nm('a');
    const long = (nm('') + 'y'.repeat(60)).slice(0, 60);
    const a = await online(an); const b = await online(long);
    await a.whisper(long, 'long');
    expect(await b.inbox()).toEqual([msg(null, an, 'long')]);
  });

  it('whisper to a name that has never connected rejects with UnknownMember', async () => {
    const a = await online(nm('a'));
    await expect(a.whisper(nm('ghost'), 'x')).rejects.toBeInstanceOf(UnknownMember);
  });

  it('whisper to yourself arrives in your own inbox with room null', async () => {
    const an = nm('a');
    const a = await online(an);
    await a.whisper(an, 'me');
    expect(await a.inbox()).toEqual([msg(null, an, 'me')]);
  });
});

describe('rooms', () => {
  it('a joined member receives a message said in the room, with room, from and text', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await a.say(r, 'hello');
    expect(await b.inbox()).toEqual([msg(r, an, 'hello')]);
  });

  it('a joined member who is disconnected gets the message in its inbox after reconnecting', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await b.disconnect();
    await a.say(r, 'later');
    const b2 = await online(bn);
    expect(await b2.inbox()).toEqual([msg(r, an, 'later')]);
  });

  it('a member who has not joined the room does not receive its messages', async () => {
    const an = nm('a'); const bn = nm('b'); const cn = nm('c'); const r = nm('room');
    const a = await online(an); const b = await online(bn); const c = await online(cn);
    await b.join(r);
    await a.say(r, 'only b');
    expect(await c.inbox()).toEqual([]);
    expect(await b.inbox()).toEqual([msg(r, an, 'only b')]);
  });

  it('each joined member receives the text exactly once', async () => {
    const an = nm('a'); const bn = nm('b'); const cn = nm('c'); const r = nm('room');
    const a = await online(an); const b = await online(bn); const c = await online(cn);
    await b.join(r); await c.join(r);
    await a.say(r, 'once');
    expect(await b.inbox()).toEqual([msg(r, an, 'once')]);
    expect(await c.inbox()).toEqual([msg(r, an, 'once')]);
  });

  it('the sender does not need to be in the room; joined members still receive it', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await a.say(r, 'from outside');
    expect(await b.inbox()).toEqual([msg(r, an, 'from outside')]);
  });

  it('a sender who is joined never receives their own room message back', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await a.join(r); await b.join(r);
    await a.say(r, 'mine');
    expect(await a.inbox()).toEqual([]);
    expect(await b.inbox()).toEqual([msg(r, an, 'mine')]);
  });

  it('say to a room nobody joined completes without error and the message is not kept for a later joiner', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await a.say(r, 'nobody here');
    await b.join(r);
    expect(await b.inbox()).toEqual([]);
  });

  it('a member who joins after a say does not receive that message', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await a.say(r, 'before join');
    await b.join(r);
    expect(await b.inbox()).toEqual([]);
  });

  it('a member who leaves the room receives no later messages of it', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await b.leave(r);
    await a.say(r, 'after leave');
    expect(await b.inbox()).toEqual([]);
  });

  it('messages received before leave stay in the inbox', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await a.say(r, 'kept');
    await b.leave(r);
    expect(await b.inbox()).toEqual([msg(r, an, 'kept')]);
  });

  it('join twice gives one copy of each later message', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.join(r); await b.join(r);
    await a.say(r, 'single');
    expect(await b.inbox()).toEqual([msg(r, an, 'single')]);
  });

  it('leave for a room not joined does nothing and does not fail', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.leave(r);
    await b.join(r);
    await a.say(r, 'still works');
    expect(await b.inbox()).toEqual([msg(r, an, 'still works')]);
  });

  it('joined rooms stay joined across disconnect and a later connect from a different object with the same name', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await b.disconnect();
    const b2 = await online(bn);
    await a.say(r, 'again');
    expect(await b2.inbox()).toEqual([msg(r, an, 'again')]);
  });

  it('room name team.* receives only messages said to team.* and not to team.x', async () => {
    const an = nm('a'); const bn = nm('b'); const r = 'team.*' + nm('');
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await a.say(r + 'x', 'wrong room');
    expect(await b.inbox()).toEqual([]);
    await a.say(r, 'right room');
    expect(await b.inbox()).toEqual([msg(r, an, 'right room')]);
  });

  it('room names #general and a.b match only themselves', async () => {
    const an = nm('a'); const bn = nm('b'); const g = '#general' + nm('');
    const ab = 'a.b' + nm('');
    const a = await online(an); const b = await online(bn);
    await b.join(g);
    await a.say(ab, 'to a.b');
    expect(await b.inbox()).toEqual([]);
    await a.say(g, 'to general');
    expect(await b.inbox()).toEqual([msg(g, an, 'to general')]);
  });

  it('a room name of exactly 60 characters delivers messages', async () => {
    const an = nm('a'); const bn = nm('b');
    const r = (nm('') + 'z'.repeat(60)).slice(0, 60);
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await a.say(r, 'long room');
    expect(await b.inbox()).toEqual([msg(r, an, 'long room')]);
  });
});

describe('whisper', () => {
  it('whisper reaches only the named member with room null; others and the sender get nothing', async () => {
    const an = nm('a'); const bn = nm('b'); const cn = nm('c');
    const a = await online(an); const b = await online(bn); const c = await online(cn);
    await a.whisper(bn, 'secret');
    expect(await b.inbox()).toEqual([msg(null, an, 'secret')]);
    expect(await c.inbox()).toEqual([]);
    expect(await a.inbox()).toEqual([]);
  });

  it('whisper resolves only after the broker has the message: a new reader connected right after sees it', async () => {
    const an = nm('a'); const bn = nm('b');
    const a = await online(an);
    await online(bn);
    for (const t of ['p1', 'p2', 'p3']) {
      await a.whisper(bn, t);
      const reader = await online(bn);
      expect(await reader.inbox()).toEqual([msg(null, an, t)]);
      await reader.disconnect();
    }
  });
});

describe('inbox', () => {
  it('inbox returns messages oldest first and empties the inbox', async () => {
    const an = nm('a'); const bn = nm('b');
    const a = await online(an); const b = await online(bn);
    await a.whisper(bn, 'one');
    await a.whisper(bn, 'two');
    await a.whisper(bn, 'three');
    const texts = (await b.inbox()).map((m) => m.text);
    expect(texts).toEqual(['one', 'two', 'three']);
    expect(await b.inbox()).toEqual([]);
  });

  it('inbox returns [] at once when nothing waits', async () => {
    const b = await online(nm('b'));
    expect(await b.inbox()).toEqual([]);
  });

  it('messages from several senders come in the order the broker confirmed them', async () => {
    const an = nm('a'); const cn = nm('c'); const bn = nm('b');
    const a = await online(an); const c = await online(cn); const b = await online(bn);
    await a.whisper(bn, 'a1');
    await c.whisper(bn, 'c1');
    await a.whisper(bn, 'a2');
    expect(await b.inbox()).toEqual([msg(null, an, 'a1'), msg(null, cn, 'c1'), msg(null, an, 'a2')]);
  });

  it('Unicode text is delivered unchanged', async () => {
    const an = nm('a'); const bn = nm('b'); const r = nm('room');
    const text = 'héllo 世界 🎉 é “quotes” ünïcode';
    const a = await online(an); const b = await online(bn);
    await b.join(r);
    await a.say(r, text);
    await a.whisper(bn, text);
    expect(await b.inbox()).toEqual([msg(r, an, text), msg(null, an, text)]);
  });
});
