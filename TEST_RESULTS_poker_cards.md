# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `poker_cards.test.ts`, the acceptance suite the task owner approved before any code was written (ts06a7bf0818b3).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| bestHand > bestHand accepts six cards | passed |
| bestHand > bestHand chooses a straight over a pair among seven cards | passed |
| bestHand > bestHand of five cards equals rankFive of the same cards | passed |
| bestHand > bestHand of seven cards chooses the pair and its best three kickers | passed |
| bestHand > bestHand of seven cards chooses two pair with the best fifth card | passed |
| bestHand > bestHand of seven cards finds the royal straight flush among them | passed |
| bestHand > bestHand throws CardError for 4 or 8 cards | passed |
| compareRanks > compareRanks compares category before kickers: a flush beats a straight | passed |
| compareRanks > compareRanks compares the first kicker before later kickers: pair of aces beats pair of kings with an ace | passed |
| compareRanks > compareRanks gives 0 for hands equal in rank whatever their suits | passed |
| compareRanks > compareRanks gives a straight flush above four of a kind | passed |
| compareRanks > compareRanks is positive when the first hand is a pair and the second a high card, negative the reverse | passed |
| compareRanks > compareRanks reverses sign when its arguments are swapped | passed |
| compareRanks > compareRanks with equal pairs compares the kickers in order and a higher kicker wins | passed |
| parseCards and formatCard > CardError is an Error subclass | passed |
| parseCards and formatCard > a card repeated in the text throws CardError | passed |
| parseCards and formatCard > an unreadable card token throws CardError | passed |
| parseCards and formatCard > empty text gives an empty array | passed |
| parseCards and formatCard > formatCard maps ranks 11 12 13 to J Q K | passed |
| parseCards and formatCard > formatCard output read back with parseCards gives the same cards | passed |
| parseCards and formatCard > formatCard returns rank symbol then suit letter, e.g. As, Td, 9h, 2c | passed |
| parseCards and formatCard > maps T J Q K A to ranks 10 11 12 13 14 | passed |
| parseCards and formatCard > maps numeric ranks 2 to 9 to themselves | passed |
| parseCards and formatCard > parses each card token into rank and suit, keeping input order | passed |
| parseCards and formatCard > text containing only spaces gives an empty array | passed |
| parseCards and formatCard > the same rank with another suit is not a repeated card | passed |
| rankFive > category names are exactly high card, pair, two pair, three of a kind, straight, flush, full house, four of a | passed |
| rankFive > rankFive throws CardError for 4, 6 or 0 cards | passed |
| rankFive > ranks T J Q K A as a straight with kickers 14 13 12 11 10 | passed |
| rankFive > ranks a flush as category 5 even when the ranks are not a straight | passed |
| rankFive > ranks a full house as category 6 with the trips first in kickers | passed |
| rankFive > ranks a high card hand as category 0 high card with descending kickers | passed |
| rankFive > ranks a pair as category 1 with the pair rank first in kickers | passed |
| rankFive > ranks a straight as category 4 with descending kickers | passed |
| rankFive > ranks a straight flush as category 8 | passed |
| rankFive > ranks an ace-high hand that is not a straight as high card with kicker 14 first | passed |
| rankFive > ranks four of a kind as category 7 with the kicker last | passed |
| rankFive > ranks the wheel A 2 3 4 5 as a straight with kickers 5 4 3 2 1 | passed |
| rankFive > ranks the wheel straight flush A 2 3 4 5 of one suit with kickers 5 4 3 2 1 | passed |
| rankFive > ranks three of a kind as category 3 with the trips first in kickers | passed |
| rankFive > ranks two pair as category 2; K K 7 7 2 gives kickers 13 13 7 7 2 | passed |
| winners > winners accepts a board of 3 cards | passed |
| winners > winners accepts a single player | passed |
| winners > winners counts a flush made with board cards by a player holding one matching card | passed |
| winners > winners returns ascending indices of tied players, skipping weaker ones | passed |
| winners > winners returns only the single player with the best hand | passed |
| winners > winners returns the indices of all tied best hands in ascending order, for the example board | passed |
| winners > winners throws CardError for a board of 2 or 6 cards | passed |
| winners > winners throws CardError for an unreadable card | passed |
| winners > winners throws CardError for zero players | passed |
| winners > winners throws CardError when a hand repeats a board card | passed |
| winners > winners throws CardError when a player does not hold exactly 2 cards | passed |
| winners > winners throws CardError when the board repeats a card | passed |
| winners > winners throws CardError when two players hold the same card | passed |
| winners > winners with a royal board ties all players, who play the board | passed |
