import { describe, it, expect, afterEach } from 'vitest';
import { AMQP_URL } from './sandbox_services';
import { ChatMember, UnknownMember } from './chat_rooms';

let seq = 0;
function uniq(prefix: string): string {
  seq += 1;
  return prefix + seq;
}

const opened: ChatMember[] = [];
async function open(name: string): Promise<ChatMember> {
  const m = new ChatMember(AMQP_URL, name);
  opened.push(m);
  await m.connect();
  return m;
}

afterEach(async () => {
  while (opened.length > 0) {
    const m = opened.pop();
    if (m) {
      try {
        await m.disconnect();
      } catch {
        // cleanup only
      }
    }
  }
});

describe('membership', () => {
  it('a member exists after connect, so a whisper to its name is accepted', async () => {
    const bName = uniq('bob');
    const b = await open(bName);
    const aName = uniq('ann');
    const a = await open(aName);
    await a.whisper(bName, 'hi');
    expect(await b.inbox()).toEqual([{ room: null, from: aName, text: 'hi' }]);
  });

  it('whisper to a name that never connected rejects with UnknownMember', async () => {
    const a = await open(uniq('ann'));
    await expect(a.whisper(uniq('ghost'), 'x')).rejects.toBeInstanceOf(UnknownMember);
  });

  it('a member still exists after disconnect, so a whisper to its name is accepted', async () => {
    const bName = uniq('bob');
    const b = await open(bName);
    await b.disconnect();
    const aName = uniq('ann');
    const a = await open(aName);
    await a.whisper(bName, 'later');
    const b2 = await open(bName);
    expect(await b2.inbox()).toEqual([{ room: null, from: aName, text: 'later' }]);
  });

  it('joined rooms stay joined across disconnect and a later connect of the same object', async () => {
    const r = uniq('room');
    const bName = uniq('mem');
    const aName = uniq('ann');
    const a = await open(aName);
    const b = await open(bName);
    await b.join(r);
    await b.disconnect();
    await b.connect();
    await a.say(r, 'hello');
    expect(await b.inbox()).toEqual([{ room: r, from: aName, text: 'hello' }]);
  });

  it('joined rooms stay joined when the member reconnects from a new ChatMember object with the same name', async () => {
    const r = uniq('room');
    const n = uniq('mem');
    const aName = uniq('ann');
    const a = await open(aName);
    const b1 = await open(n);
    await b1.join(r);
    await b1.disconnect();
    const b2 = await open(n);
    await a.say(r, 'hello');
    expect(await b2.inbox()).toEqual([{ room: r, from: aName, text: 'hello' }]);
  });
});

describe('say', () => {
  it('say delivers the text once to each member joined at sending, with room and from set', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const cName = uniq('cy');
    const b = await open(bName);
    const c = await open(cName);
    await b.join(r);
    await c.join(r);
    await a.say(r, 'hello');
    expect(await b.inbox()).toEqual([{ room: r, from: aName, text: 'hello' }]);
    expect(await c.inbox()).toEqual([{ room: r, from: aName, text: 'hello' }]);
  });

  it('say reaches a joined member who is disconnected, and the message waits in its inbox', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await b.join(r);
    await b.disconnect();
    await a.say(r, 'while away');
    const b2 = await open(bName);
    expect(await b2.inbox()).toEqual([{ room: r, from: aName, text: 'while away' }]);
  });

  it('the sender of a say does not need to be in the room', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await b.join(r);
    await a.say(r, 'from outside');
    expect(await b.inbox()).toEqual([{ room: r, from: aName, text: 'from outside' }]);
    expect(await a.inbox()).toEqual([]);
  });

  it('a sender who is in the room never gets its own room message back', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await a.join(r);
    await b.join(r);
    await a.say(r, 'mine');
    expect(await a.inbox()).toEqual([]);
    expect(await b.inbox()).toEqual([{ room: r, from: aName, text: 'mine' }]);
  });

  it('say to a room nobody joined resolves without error and delivers nothing', async () => {
    const a = await open(uniq('ann'));
    const bName = uniq('bob');
    const b = await open(bName);
    await expect(a.say(uniq('empty'), 'x')).resolves.toBeUndefined();
    expect(await b.inbox()).toEqual([]);
  });

  it('a member who joins after a say does not receive that say', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await a.say(r, 'old');
    await b.join(r);
    await a.say(r, 'new');
    expect(await b.inbox()).toEqual([{ room: r, from: aName, text: 'new' }]);
  });

  it('a member who left before a say does not receive it', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await b.join(r);
    await b.leave(r);
    await a.say(r, 'after leave');
    expect(await b.inbox()).toEqual([]);
  });

  it('messages received before leaving a room stay in the inbox', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await b.join(r);
    await a.say(r, 'one');
    await b.leave(r);
    expect(await b.inbox()).toEqual([{ room: r, from: aName, text: 'one' }]);
  });

  it('join twice is the same as join once: one copy per say', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await b.join(r);
    await b.join(r);
    await a.say(r, 'once');
    expect(await b.inbox()).toEqual([{ room: r, from: aName, text: 'once' }]);
  });

  it('leave for a room the member is not in does nothing and does not throw', async () => {
    const b = await open(uniq('bob'));
    await expect(b.leave(uniq('never'))).resolves.toBeUndefined();
    expect(await b.inbox()).toEqual([]);
  });

  it('say resolves only after broker confirmation, so a new ChatMember object with the same name sees the message at once', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b1 = await open(bName);
    await b1.join(r);
    await a.say(r, 'confirmed');
    const b2 = await open(bName);
    expect(await b2.inbox()).toEqual([{ room: r, from: aName, text: 'confirmed' }]);
  });
});

describe('whisper', () => {
  it('a whisper reaches only the named member, with room null and from set', async () => {
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    const c = await open(uniq('cy'));
    await a.whisper(bName, 'psst');
    expect(await b.inbox()).toEqual([{ room: null, from: aName, text: 'psst' }]);
    expect(await c.inbox()).toEqual([]);
  });

  it('a member can whisper to itself and receive the whisper', async () => {
    const aName = uniq('ann');
    const a = await open(aName);
    await a.whisper(aName, 'note');
    expect(await a.inbox()).toEqual([{ room: null, from: aName, text: 'note' }]);
  });
});

describe('inbox', () => {
  it('inbox returns waiting messages oldest first and removes them', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await b.join(r);
    await a.say(r, 'one');
    await a.whisper(bName, 'two');
    await a.say(r, 'three');
    expect(await b.inbox()).toEqual([
      { room: r, from: aName, text: 'one' },
      { room: null, from: aName, text: 'two' },
      { room: r, from: aName, text: 'three' },
    ]);
    expect(await b.inbox()).toEqual([]);
  });

  it('inbox returns an empty array when nothing waits', async () => {
    const b = await open(uniq('bob'));
    expect(await b.inbox()).toEqual([]);
  });
});

describe('names and texts', () => {
  it('room names team.*, #general and a.b match only themselves', async () => {
    const aName = uniq('ann');
    const a = await open(aName);
    const x = await open('w_team_x');
    const star = await open('w_team_star');
    const g = await open('w_general');
    await x.join('team.x');
    await star.join('team.*');
    await g.join('#general');
    await a.say('team.*', 'w');
    expect(await x.inbox()).toEqual([]);
    expect(await star.inbox()).toEqual([{ room: 'team.*', from: aName, text: 'w' }]);
    expect(await g.inbox()).toEqual([]);
  });

  it('member names with dots match only themselves, and a 60-character name works as a whisper target', async () => {
    const aName = uniq('ann');
    const a = await open(aName);
    const ab = await open('a.b');
    const ac = await open('a.c');
    await a.whisper('a.b', 'dot');
    expect(await ab.inbox()).toEqual([{ room: null, from: aName, text: 'dot' }]);
    expect(await ac.inbox()).toEqual([]);
    const long = 'x'.repeat(60);
    const lm = await open(long);
    await a.whisper(long, 'long');
    expect(await lm.inbox()).toEqual([{ room: null, from: aName, text: 'long' }]);
  });

  it('message text with any Unicode characters is delivered unchanged', async () => {
    const r = uniq('room');
    const aName = uniq('ann');
    const a = await open(aName);
    const bName = uniq('bob');
    const b = await open(bName);
    await b.join(r);
    const text = 'Grüße, 世界 🚀 ñ é';
    await a.say(r, text);
    await a.whisper(bName, text);
    expect(await b.inbox()).toEqual([
      { room: r, from: aName, text },
      { room: null, from: aName, text },
    ]);
  });
});
