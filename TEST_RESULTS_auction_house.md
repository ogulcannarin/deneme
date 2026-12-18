# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `auction_house.test.ts`, the acceptance suite the task owner approved before any code was written (tsff5f4096cdb5).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| auction house > AuctionError instances are Error instances carrying the given message | passed |
| auction house > AuctionHouse can be created without arguments and reports an unknown item as AuctionError | passed |
| auction house > a latest accepted bid of a bidder replaces their earlier maximum, so the leader and price follow the new | passed |
| auction house > a leading bidder must raise their own maximum: an equal or lower maximum throws AuctionError, a higher o | passed |
| auction house > a non-leading bidder may bid lower than their earlier maximum, and the new lower value replaces it | passed |
| auction house > a non-leading bidder must offer at least price plus increment: 109 throws and 110 is accepted when the p | passed |
| auction house > a rejected bid leaves status and the close outcome unchanged | passed |
| auction house > a single bidder leads at the start price whatever the maximum | passed |
| auction house > bid on a closed item throws AuctionError | passed |
| auction house > bid on an unknown item throws AuctionError | passed |
| auction house > close pays max(price, reserve): with reserve 300, A 500 and B 350 close gives A at 360 | passed |
| auction house > close returns winner null and price null when the leader maximum is below the reserve | passed |
| auction house > close with no bids returns winner null and price null and leaves the item closed | passed |
| auction house > close with the reserve above the price charges the reserve: reserve 300, single bid of exactly 300 close | passed |
| auction house > closing an item twice throws AuctionError, and closing an unknown item throws AuctionError | passed |
| auction house > equal maxima: the bidder who placed the maximum first keeps the lead | passed |
| auction house > open rejects a reserve that is negative or not an integer with AuctionError, and accepts 0 | passed |
| auction house > open rejects a start price that is zero, negative or not an integer with AuctionError, and accepts 1 | passed |
| auction house > open rejects an increment that is zero, negative or not an integer with AuctionError, and accepts 1 | passed |
| auction house > open without a reserve argument uses reserve 0, so a bid at the start price already meets the reserve | passed |
| auction house > opening an item id a second time throws AuctionError, even with the same terms | passed |
| auction house > reserveMet is false below the reserve and true when the leader maximum equals the reserve | passed |
| auction house > status after close keeps the final leader and price and reports open false | passed |
| auction house > status before any bid reports leader null, price null, open true and reserveMet false, with reserve 0 | passed |
| auction house > status on an unknown item throws AuctionError | passed |
| auction house > with no bids yet a maximum below the start price throws AuctionError, and a maximum equal to the start p | passed |
| auction house > with several bidders the leader pays the leader maximum when that is below the runner-up maximum plus in | passed |
| auction house > worked example: open lamp 100/10; A 500 leads at 100; B 300 gives A 310; B 600 gives B 510; A 600 leaves | passed |
