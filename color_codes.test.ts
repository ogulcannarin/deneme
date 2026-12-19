import { describe, it, expect } from 'vitest';
import { ColorError, parseColor, toHex, toHsl, mix, contrast } from './color_codes';

function errorOf(f: () => unknown): unknown {
  try {
    f();
  } catch (e) {
    return e;
  }
  return undefined;
}

describe('parseColor', () => {
  it('parseColor ignores letter case and spaces at the start and end of the text', () => {
    expect(parseColor('  #FF8800  ')).toEqual({ r: 255, g: 136, b: 0, a: 1 });
    expect(parseColor(' RGB(255, 136, 0) ')).toEqual({ r: 255, g: 136, b: 0, a: 1 });
  });

  it('#f80 is expanded by doubling each digit to #ff8800 with alpha 1', () => {
    expect(parseColor('#f80')).toEqual({ r: 255, g: 136, b: 0, a: 1 });
  });

  it('#f808 gives r 255, g 136, b 0 and alpha 136/255', () => {
    const c = parseColor('#f808');
    expect(c.r).toBe(255);
    expect(c.g).toBe(136);
    expect(c.b).toBe(0);
    expect(c.a).toBeCloseTo(136 / 255, 10);
  });

  it('#rrggbbaa takes alpha as the byte value divided by 255', () => {
    const c = parseColor('#ff880080');
    expect(c.r).toBe(255);
    expect(c.g).toBe(136);
    expect(c.b).toBe(0);
    expect(c.a).toBeCloseTo(128 / 255, 10);
  });

  it('#rrggbb gives an opaque colour with alpha 1', () => {
    expect(parseColor('#ff8800')).toEqual({ r: 255, g: 136, b: 0, a: 1 });
  });

  it('rgb(r, g, b) accepts channels 0 and 255 and gives alpha 1', () => {
    expect(parseColor('rgb(0,0,0)')).toEqual({ r: 0, g: 0, b: 0, a: 1 });
    expect(parseColor('rgb(255, 255, 255)')).toEqual({ r: 255, g: 255, b: 255, a: 1 });
  });

  it('rgb accepts values without spaces and with spaces around them', () => {
    expect(parseColor('rgb(255,136,0)')).toEqual({ r: 255, g: 136, b: 0, a: 1 });
    expect(parseColor('rgb( 255 , 136 , 0 )')).toEqual({ r: 255, g: 136, b: 0, a: 1 });
  });

  it('rgba accepts alpha written as 0.5, .5 or 1', () => {
    expect(parseColor('rgba(255,136,0,0.5)').a).toBe(0.5);
    expect(parseColor('rgba(0,0,0,.5)').a).toBe(0.5);
    expect(parseColor('rgba(0,0,0,1)').a).toBe(1);
  });

  it('rgba accepts alpha written as 1.0, 0.50, 0. and 0', () => {
    expect(parseColor('rgba(0,0,0,1.0)').a).toBe(1);
    expect(parseColor('rgba(0,0,0,0.50)').a).toBe(0.5);
    expect(parseColor('rgba(0,0,0,0.)').a).toBe(0);
    expect(parseColor('rgba(0,0,0,0)').a).toBe(0);
  });

  it('rgba rejects an exponent alpha such as 5e-1 with ColorError', () => {
    expect(() => parseColor('rgba(0,0,0,5e-1)')).toThrow(ColorError);
  });

  it('rgba rejects alpha above 1 or below 0 with ColorError', () => {
    expect(() => parseColor('rgba(0,0,0,1.5)')).toThrow(ColorError);
    expect(() => parseColor('rgba(0,0,0,-0.1)')).toThrow(ColorError);
  });

  it('rgb rejects a channel above 255 or below 0 with ColorError', () => {
    expect(() => parseColor('rgb(256,0,0)')).toThrow(ColorError);
    expect(() => parseColor('rgb(-1,0,0)')).toThrow(ColorError);
  });

  it('rgb rejects a channel that is not a whole number with ColorError', () => {
    expect(() => parseColor('rgb(1.5,0,0)')).toThrow(ColorError);
  });

  it('rgb takes exactly three values and rejects two or four', () => {
    expect(() => parseColor('rgb(1,2)')).toThrow(ColorError);
    expect(() => parseColor('rgb(1,2,3,0.5)')).toThrow(ColorError);
  });

  it('rgba takes exactly four values and rejects three or five', () => {
    expect(() => parseColor('rgba(1,2,3)')).toThrow(ColorError);
    expect(() => parseColor('rgba(1,2,3,0.5,1)')).toThrow(ColorError);
  });

  it('commas are required between values: rgb(1 2 3) is a ColorError', () => {
    expect(() => parseColor('rgb(1 2 3)')).toThrow(ColorError);
  });

  it('no space is allowed before the opening parenthesis', () => {
    expect(() => parseColor('rgb (1,2,3)')).toThrow(ColorError);
  });

  it('hsl(32, 100%, 50%) gives r 255, g 136, b 0 with alpha 1', () => {
    expect(parseColor('hsl(32, 100%, 50%)')).toEqual({ r: 255, g: 136, b: 0, a: 1 });
  });

  it('hsla(32, 100%, 50%, 0.5) gives the same colour with alpha 0.5', () => {
    expect(parseColor('hsla(32, 100%, 50%, 0.5)')).toEqual({ r: 255, g: 136, b: 0, a: 0.5 });
  });

  it('hue wraps around: hsl(360, 100%, 50%) is red and hsl(480, 100%, 25%) equals hsl(120, 100%, 25%)', () => {
    expect(parseColor('hsl(360, 100%, 50%)')).toEqual({ r: 255, g: 0, b: 0, a: 1 });
    expect(parseColor('hsl(480, 100%, 25%)')).toEqual(parseColor('hsl(120, 100%, 25%)'));
  });

  it('a negative hue wraps around: hsl(-120, 100%, 25%) gives (0, 0, 128)', () => {
    expect(parseColor('hsl(-120, 100%, 25%)')).toEqual({ r: 0, g: 0, b: 128, a: 1 });
  });

  it('hsl(120, 100%, 25%) gives (0, 128, 0) with channels rounded by Math.round', () => {
    expect(parseColor('hsl(120, 100%, 25%)')).toEqual({ r: 0, g: 128, b: 0, a: 1 });
  });

  it('hsl saturation and lightness accept 0% and 100%', () => {
    expect(parseColor('hsl(32, 0%, 0%)')).toEqual({ r: 0, g: 0, b: 0, a: 1 });
    expect(parseColor('hsl(32, 100%, 100%)')).toEqual({ r: 255, g: 255, b: 255, a: 1 });
  });

  it('hsl rejects saturation or lightness above 100% with ColorError', () => {
    expect(() => parseColor('hsl(32, 101%, 50%)')).toThrow(ColorError);
    expect(() => parseColor('hsl(32, 100%, 101%)')).toThrow(ColorError);
  });

  it('hsl rejects percentages written without the % sign with ColorError', () => {
    expect(() => parseColor('hsl(32, 100, 50)')).toThrow(ColorError);
    expect(() => parseColor('hsla(32, 100%, 50, 0.5)')).toThrow(ColorError);
  });

  it('hsl rejects a hue that is not a whole number with ColorError', () => {
    expect(() => parseColor('hsl(1.5, 100%, 50%)')).toThrow(ColorError);
  });

  it('hsl takes exactly three values and hsla exactly four', () => {
    expect(() => parseColor('hsl(1, 2%, 3%, 0.5)')).toThrow(ColorError);
    expect(() => parseColor('hsla(1, 2%, 3%)')).toThrow(ColorError);
  });

  it('named colours black, white, red, green and blue are accepted in any letter case', () => {
    expect(parseColor('BLACK')).toEqual({ r: 0, g: 0, b: 0, a: 1 });
    expect(parseColor('White')).toEqual({ r: 255, g: 255, b: 255, a: 1 });
    expect(parseColor('Red')).toEqual({ r: 255, g: 0, b: 0, a: 1 });
    expect(parseColor('GREEN')).toEqual({ r: 0, g: 128, b: 0, a: 1 });
    expect(parseColor('blue')).toEqual({ r: 0, g: 0, b: 255, a: 1 });
  });

  it('green is (0, 128, 0) and blue is (0, 0, 255) with alpha 1', () => {
    expect(parseColor('green')).toEqual({ r: 0, g: 128, b: 0, a: 1 });
    expect(parseColor('blue')).toEqual({ r: 0, g: 0, b: 255, a: 1 });
  });

  it('transparent gives all components 0', () => {
    expect(parseColor(' Transparent ')).toEqual({ r: 0, g: 0, b: 0, a: 0 });
  });

  it('an unknown name such as purple is a ColorError', () => {
    expect(() => parseColor('purple')).toThrow(ColorError);
  });

  it('a hex colour of another length such as #ff, #fffff or #ggg is a ColorError', () => {
    expect(() => parseColor('#ff')).toThrow(ColorError);
    expect(() => parseColor('#fffff')).toThrow(ColorError);
    expect(() => parseColor('#ggg')).toThrow(ColorError);
  });

  it('empty text is a ColorError', () => {
    expect(() => parseColor('')).toThrow(ColorError);
  });

  it('text after a complete colour, such as rgb(1,2,3)x, is a ColorError', () => {
    expect(() => parseColor('rgb(1,2,3)x')).toThrow(ColorError);
  });

  it('ColorError is an exported Error subclass thrown by parseColor', () => {
    const caught = errorOf(() => parseColor('nope'));
    expect(caught).toBeInstanceOf(ColorError);
    expect(caught).toBeInstanceOf(Error);
  });
});

describe('toHex', () => {
  it('toHex gives lower-case #rrggbb when alpha is 1', () => {
    expect(toHex({ r: 171, g: 205, b: 239, a: 1 })).toBe('#abcdef');
  });

  it('toHex appends alpha times 255 rounded as two hex digits when alpha is 0.5', () => {
    expect(toHex({ r: 255, g: 136, b: 0, a: 0.5 })).toBe('#ff880080');
  });

  it('toHex gives #00000000 for alpha 0', () => {
    expect(toHex({ r: 0, g: 0, b: 0, a: 0 })).toBe('#00000000');
  });

  it('toHex gives 8 digits whenever alpha is below 1, even when alpha times 255 rounds to ff', () => {
    expect(toHex({ r: 255, g: 255, b: 255, a: 0.999 })).toBe('#ffffffff');
  });
});

describe('toHsl', () => {
  it('toHsl of (255, 136, 0) gives h 32, s 100, l 50', () => {
    expect(toHsl({ r: 255, g: 136, b: 0, a: 1 })).toEqual({ h: 32, s: 100, l: 50 });
  });

  it('toHsl gives h 0 for red, h 120 for green and h 240 for blue', () => {
    expect(toHsl({ r: 255, g: 0, b: 0, a: 1 }).h).toBe(0);
    expect(toHsl({ r: 0, g: 128, b: 0, a: 1 }).h).toBe(120);
    expect(toHsl({ r: 0, g: 0, b: 255, a: 1 }).h).toBe(240);
  });

  it('toHsl gives greys hue 0 and saturation 0', () => {
    expect(toHsl({ r: 128, g: 128, b: 128, a: 1 })).toEqual({ h: 0, s: 0, l: 50 });
    expect(toHsl({ r: 255, g: 255, b: 255, a: 1 })).toEqual({ h: 0, s: 0, l: 100 });
    expect(toHsl({ r: 0, g: 0, b: 0, a: 1 })).toEqual({ h: 0, s: 0, l: 0 });
  });

  it('toHsl rounds saturation and lightness to whole numbers: (1, 2, 3) gives h 210, s 50, l 1', () => {
    expect(toHsl({ r: 1, g: 2, b: 3, a: 1 })).toEqual({ h: 210, s: 50, l: 1 });
  });

  it('toHsl maps a hue that rounds to 360 to 0', () => {
    expect(toHsl({ r: 255, g: 0, b: 1, a: 1 })).toEqual({ h: 0, s: 100, l: 50 });
  });

  it('toHsl ignores alpha', () => {
    expect(toHsl({ r: 255, g: 136, b: 0, a: 0.2 })).toEqual({ h: 32, s: 100, l: 50 });
  });
});

describe('mix', () => {
  const black = { r: 0, g: 0, b: 0, a: 1 };
  const white = { r: 255, g: 255, b: 255, a: 1 };
  const red = { r: 255, g: 0, b: 0, a: 1 };
  const blue = { r: 0, g: 0, b: 255, a: 1 };

  it('mix at share 0 returns the first colour and at share 1 returns the second', () => {
    expect(mix(black, white, 0)).toEqual(black);
    expect(mix(black, white, 1)).toEqual(white);
  });

  it('mix rounds r, g and b with Math.round: black and white at 0.25 give 64 and at 0.5 give 128', () => {
    expect(mix(black, white, 0.25)).toEqual({ r: 64, g: 64, b: 64, a: 1 });
    expect(mix(black, white, 0.5)).toEqual({ r: 128, g: 128, b: 128, a: 1 });
  });

  it('mix of red and blue at share 0.5 gives (128, 0, 128)', () => {
    expect(mix(red, blue, 0.5)).toEqual({ r: 128, g: 0, b: 128, a: 1 });
  });

  it('mix interpolates alpha with the same formula without rounding', () => {
    expect(mix({ r: 0, g: 0, b: 0, a: 0 }, white, 0.5).a).toBe(0.5);
    expect(mix({ r: 0, g: 0, b: 0, a: 0 }, { r: 0, g: 0, b: 0, a: 1 }, 0.3).a).toBeCloseTo(0.3, 10);
  });

  it('mix accepts share 0 and 1 at the boundaries', () => {
    expect(() => mix(black, white, 0)).not.toThrow();
    expect(() => mix(black, white, 1)).not.toThrow();
    expect(mix(black, white, 1)).toEqual(white);
  });

  it('mix throws RangeError for share below 0, above 1 or NaN', () => {
    expect(() => mix(black, white, -0.01)).toThrow(RangeError);
    expect(() => mix(black, white, 1.01)).toThrow(RangeError);
    expect(() => mix(black, white, NaN)).toThrow(RangeError);
  });
});

describe('contrast', () => {
  const black = { r: 0, g: 0, b: 0, a: 1 };
  const white = { r: 255, g: 255, b: 255, a: 1 };
  const grey = { r: 128, g: 128, b: 128, a: 1 };

  it('contrast of white and black is 21 in either argument order', () => {
    expect(contrast(white, black)).toBeCloseTo(21, 10);
    expect(contrast(black, white)).toBeCloseTo(21, 10);
  });

  it('contrast of a colour with itself is 1', () => {
    expect(contrast(grey, grey)).toBe(1);
  });

  it('contrast ignores alpha', () => {
    expect(contrast({ r: 0, g: 0, b: 0, a: 0.1 }, { r: 255, g: 255, b: 255, a: 0.2 })).toBeCloseTo(21, 10);
  });

  it('contrast of grey (128,128,128) and black is about 5.3', () => {
    expect(contrast(grey, black)).toBeCloseTo(5.3, 1);
  });

  it('contrast is unrounded: white against grey (128,128,128) is about 3.95 and not an integer', () => {
    const ratio = contrast(white, grey);
    expect(ratio).toBeCloseTo(3.95, 1);
    expect(Number.isInteger(ratio)).toBe(false);
  });
});
