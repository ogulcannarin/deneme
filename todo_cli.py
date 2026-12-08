"""Yapılacaklar (todo) komut satırı aracı.

Giriş noktası main(argv) fonksiyonudur. Argüman listesini alır ve çıkış kodunu
döndürür: başarıda 0, hatada 1. Hata mesajları stderr'e, normal çıktı stdout'a
yazılır.

Veri, JSON nesnesi olarak saklanır: {"next_id": int, "tasks": [{"id", "text", "done"}]}.
next_id kalıcı bir sayaçtır; silinen id'ler tekrar kullanılmaz.
"""

from __future__ import annotations

import json
import logging
import os
import tempfile
from typing import Any

COMMANDS = ('add', 'list', 'done', 'remove')


class _UsageError(Exception):
    """Kullanıcıya gösterilecek hata. main() bunu yakalayıp 1 döndürür."""


def _error(message: str) -> None:
    """Hata mesajını o anki sys.stderr'e yazar.

    StreamHandler() akışı oluşturulduğu anda sys.stderr'den alır; böylece
    stderr yönlendirmesi (ör. test yakalama) doğru çalışır.
    """
    stream = logging.StreamHandler().stream
    stream.write('error: ' + message + '\n')
    stream.flush()


def _split_file_option(argv: list[str]) -> tuple[str, list[str]]:
    """--file <yol> seçeneğini ayıklar; kalan tokenları döndürür.

    Seçenek herhangi bir konumda olabilir. İlk --file geçerli sayılır; sonraki
    --file tokenları komut/argüman olarak kalır.
    """
    path: str | None = None
    rest: list[str] = []
    index = 0
    while index < len(argv):
        token = argv[index]
        if path is None and token == '--file':
            if index + 1 >= len(argv):
                raise _UsageError('--file requires a path value')
            path = argv[index + 1]
            index += 2
            continue
        rest.append(token)
        index += 1
    if path is None:
        raise _UsageError('--file <path> is required')
    if path == '':
        raise _UsageError('--file path must not be empty')
    return path, rest


def _parse_id(raw: str) -> int:
    """Görev id'sini tamsayıya çevirir."""
    try:
        return int(raw)
    except ValueError:
        raise _UsageError('invalid task id: ' + raw) from None


def _is_int(value: Any) -> bool:
    """bool dahil edilmeden tamsayı kontrolü."""
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_state(data: Any, path: str) -> dict[str, Any]:
    """Yüklenen veri yapısını doğrular ve temiz bir kopya döndürür."""
    if not isinstance(data, dict):
        raise _UsageError('corrupt task file ' + path + ': top-level value must be an object')
    next_id = data.get('next_id')
    tasks = data.get('tasks')
    if not _is_int(next_id) or next_id < 1:
        raise _UsageError('corrupt task file ' + path + ': next_id must be a positive integer')
    if not isinstance(tasks, list):
        raise _UsageError('corrupt task file ' + path + ': tasks must be a list')

    clean_tasks: list[dict[str, Any]] = []
    seen_ids: set[int] = set()
    for item in tasks:
        if not isinstance(item, dict):
            raise _UsageError('corrupt task file ' + path + ': each task must be an object')
        task_id = item.get('id')
        text = item.get('text')
        done = item.get('done')
        if not _is_int(task_id) or task_id < 1:
            raise _UsageError('corrupt task file ' + path + ': task id must be a positive integer')
        if task_id in seen_ids:
            raise _UsageError('corrupt task file ' + path + ': duplicate task id')
        if task_id >= next_id:
            raise _UsageError('corrupt task file ' + path + ': task id must be below next_id')
        if not isinstance(text, str):
            raise _UsageError('corrupt task file ' + path + ': task text must be a string')
        if not isinstance(done, bool):
            raise _UsageError('corrupt task file ' + path + ': task done must be a boolean')
        seen_ids.add(task_id)
        clean_tasks.append({'id': task_id, 'text': text, 'done': done})

    return {'next_id': next_id, 'tasks': clean_tasks}


def _load(path: str) -> dict[str, Any]:
    """Görev durumunu yükler. Dosya yoksa boş durum döner.

    Bozuk içerikte _UsageError fırlatır; dosyaya asla yazmaz.
    """
    try:
        with open(path, 'r', encoding='utf-8') as handle:
            raw = handle.read()
    except FileNotFoundError:
        return {'next_id': 1, 'tasks': []}
    except (OSError, UnicodeDecodeError) as exc:
        raise _UsageError('cannot read ' + path + ': ' + str(exc)) from None

    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise _UsageError('corrupt task file ' + path + ': ' + str(exc)) from None
    return _validate_state(data, path)


def _save(path: str, state: dict[str, Any]) -> None:
    """Durumu aynı dizinde geçici dosyaya yazar, sonra os.replace ile yerine koyar."""
    directory = os.path.dirname(os.path.abspath(path))
    payload = json.dumps(state, ensure_ascii=False, indent=2) + '\n'
    try:
        fd, temp_path = tempfile.mkstemp(dir=directory, prefix='.todo-', suffix='.tmp')
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    except OSError as exc:
        raise _UsageError('cannot write ' + path + ': ' + str(exc)) from None


def _find_task(state: dict[str, Any], task_id: int) -> dict[str, Any]:
    """Verilen id'li görevi bulur; yoksa _UsageError fırlatır."""
    for task in state['tasks']:
        if task['id'] == task_id:
            return task
    raise _UsageError('unknown task id: ' + str(task_id))


def _cmd_list(state: dict[str, Any]) -> None:
    """Görevleri id sırasıyla yazdırır."""
    tasks = sorted(state['tasks'], key=lambda item: item['id'])
    if not tasks:
        print('No tasks')
        return
    for task in tasks:
        mark = 'x' if task['done'] else ' '
        print(f"{task['id']} [{mark}] {task['text']}")


def _run(argv: list[str]) -> int:
    """Komutu çalıştırır; hata durumunda _UsageError fırlatır."""
    path, rest = _split_file_option(argv)
    if not rest:
        raise _UsageError('missing command; usage: add <text> | list | done <id> | remove <id>')
    command = rest[0]
    args = rest[1:]
    if command not in COMMANDS:
        raise _UsageError('unknown command: ' + command)

    if command == 'list':
        if args:
            raise _UsageError('list takes no arguments')
        _cmd_list(_load(path))
        return 0

    if command == 'add':
        if not args:
            raise _UsageError('add requires task text')
        text = ' '.join(args).strip()
        if text == '':
            raise _UsageError('task text must not be empty')
        state = _load(path)
        task_id = state['next_id']
        state['tasks'].append({'id': task_id, 'text': text, 'done': False})
        state['next_id'] = task_id + 1
        _save(path, state)
        print(f'Added {task_id}')
        return 0

    # done ve remove tam olarak bir id bekler.
    if len(args) != 1:
        raise _UsageError(command + ' requires exactly one task id')
    task_id = _parse_id(args[0])
    state = _load(path)
    task = _find_task(state, task_id)
    if command == 'done':
        task['done'] = True
    else:
        state['tasks'] = [item for item in state['tasks'] if item['id'] != task_id]
    _save(path, state)
    return 0


def main(argv: list[str]) -> int:
    """Giriş noktası. argv: komut satırı argümanları (program adı hariç).

    Döndürülen değer çıkış kodudur: 0 başarı, 1 hata.
    """
    try:
        return _run(list(argv))
    except _UsageError as exc:
        _error(str(exc))
        return 1
