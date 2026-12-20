"""Settle shared expenses with the minimum-style greedy transfer plan using integer kuruş."""


def _validate(spent: object) -> dict:
    if not isinstance(spent, dict):
        raise TypeError('spent must be a dict mapping names to kuruş amounts')
    for name, amount in spent.items():
        if not isinstance(name, str):
            raise TypeError('participant names must be strings')
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise TypeError('amount for ' + repr(name) + ' must be an int kuruş value')
        if amount < 0:
            raise ValueError('amount for ' + repr(name) + ' must not be negative')
    return spent


def settle(spent: dict[str, int]) -> list[tuple[str, str, int]]:
    """Return (payer, receiver, amount) transfers that equalize all payments.

    Names are ordered with plain Python string ordering. Any leftover kuruş
    from an uneven split goes one each to the alphabetically first names.
    """
    _validate(spent)
    n = len(spent)
    if n == 0:
        return []

    total = sum(spent.values())
    share, remainder = divmod(total, n)
    names = sorted(spent)

    debtors: list[list] = []
    creditors: list[list] = []
    for index, name in enumerate(names):
        assigned = share + 1 if index < remainder else share
        balance = spent[name] - assigned
        if balance < 0:
            debtors.append([name, -balance])
        elif balance > 0:
            creditors.append([name, balance])

    transfers: list[tuple[str, str, int]] = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        payer = debtors[i][0]
        owed = debtors[i][1]
        receiver = creditors[j][0]
        due = creditors[j][1]
        amount = min(owed, due)
        transfers.append((payer, receiver, amount))
        debtors[i][1] = owed - amount
        creditors[j][1] = due - amount
        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1
    return transfers
