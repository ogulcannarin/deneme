# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `color_codes.test.ts`, the acceptance suite the task owner approved before any code was written (ts3636754f5764).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| contrast > contrast ignores alpha | passed |
| contrast > contrast is unrounded: white against grey (128,128,128) is about 3.95 and not an integer | passed |
| contrast > contrast of a colour with itself is 1 | passed |
| contrast > contrast of grey (128,128,128) and black is about 5.3 | passed |
| contrast > contrast of white and black is 21 in either argument order | passed |
| mix > mix accepts share 0 and 1 at the boundaries | passed |
| mix > mix at share 0 returns the first colour and at share 1 returns the second | passed |
| mix > mix interpolates alpha with the same formula without rounding | passed |
| mix > mix of red and blue at share 0.5 gives (128, 0, 128) | passed |
| mix > mix rounds r, g and b with Math.round: black and white at 0.25 give 64 and at 0.5 give 128 | passed |
| mix > mix throws RangeError for share below 0, above 1 or NaN | passed |
| parseColor > #f80 is expanded by doubling each digit to #ff8800 with alpha 1 | passed |
| parseColor > #f808 gives r 255, g 136, b 0 and alpha 136/255 | passed |
| parseColor > #rrggbb gives an opaque colour with alpha 1 | passed |
| parseColor > #rrggbbaa takes alpha as the byte value divided by 255 | passed |
| parseColor > ColorError is an exported Error subclass thrown by parseColor | passed |
| parseColor > a hex colour of another length such as #ff, #fffff or #ggg is a ColorError | passed |
| parseColor > a negative hue wraps around: hsl(-120, 100%, 25%) gives (0, 0, 128) | passed |
| parseColor > an unknown name such as purple is a ColorError | passed |
| parseColor > commas are required between values: rgb(1 2 3) is a ColorError | passed |
| parseColor > empty text is a ColorError | passed |
| parseColor > green is (0, 128, 0) and blue is (0, 0, 255) with alpha 1 | passed |
| parseColor > hsl rejects a hue that is not a whole number with ColorError | passed |
| parseColor > hsl rejects percentages written without the % sign with ColorError | passed |
| parseColor > hsl rejects saturation or lightness above 100% with ColorError | passed |
| parseColor > hsl saturation and lightness accept 0% and 100% | passed |
| parseColor > hsl takes exactly three values and hsla exactly four | passed |
| parseColor > hsl(120, 100%, 25%) gives (0, 128, 0) with channels rounded by Math.round | passed |
| parseColor > hsl(32, 100%, 50%) gives r 255, g 136, b 0 with alpha 1 | passed |
| parseColor > hsla(32, 100%, 50%, 0.5) gives the same colour with alpha 0.5 | passed |
| parseColor > hue wraps around: hsl(360, 100%, 50%) is red and hsl(480, 100%, 25%) equals hsl(120, 100%, 25%) | passed |
| parseColor > named colours black, white, red, green and blue are accepted in any letter case | passed |
| parseColor > no space is allowed before the opening parenthesis | passed |
| parseColor > parseColor ignores letter case and spaces at the start and end of the text | passed |
| parseColor > rgb accepts values without spaces and with spaces around them | passed |
| parseColor > rgb rejects a channel above 255 or below 0 with ColorError | passed |
| parseColor > rgb rejects a channel that is not a whole number with ColorError | passed |
| parseColor > rgb takes exactly three values and rejects two or four | passed |
| parseColor > rgb(r, g, b) accepts channels 0 and 255 and gives alpha 1 | passed |
| parseColor > rgba accepts alpha written as 0.5, .5 or 1 | passed |
| parseColor > rgba accepts alpha written as 1.0, 0.50, 0. and 0 | passed |
| parseColor > rgba rejects alpha above 1 or below 0 with ColorError | passed |
| parseColor > rgba rejects an exponent alpha such as 5e-1 with ColorError | passed |
| parseColor > rgba takes exactly four values and rejects three or five | passed |
| parseColor > text after a complete colour, such as rgb(1,2,3)x, is a ColorError | passed |
| parseColor > transparent gives all components 0 | passed |
| toHex > toHex appends alpha times 255 rounded as two hex digits when alpha is 0.5 | passed |
| toHex > toHex gives #00000000 for alpha 0 | passed |
| toHex > toHex gives 8 digits whenever alpha is below 1, even when alpha times 255 rounds to ff | passed |
| toHex > toHex gives lower-case #rrggbb when alpha is 1 | passed |
| toHsl > toHsl gives greys hue 0 and saturation 0 | passed |
| toHsl > toHsl gives h 0 for red, h 120 for green and h 240 for blue | passed |
| toHsl > toHsl ignores alpha | passed |
| toHsl > toHsl maps a hue that rounds to 360 to 0 | passed |
| toHsl > toHsl of (255, 136, 0) gives h 32, s 100, l 50 | passed |
| toHsl > toHsl rounds saturation and lightness to whole numbers: (1, 2, 3) gives h 210, s 50, l 1 | passed |
