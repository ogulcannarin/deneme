# qr_image

Standard-library-only Python module that reads a QR code from PNG bytes and returns its module matrix.

## API

`png_to_matrix(data: bytes) -> list[list[int]]`

* Input: the raw bytes of a PNG image containing one axis-aligned QR symbol.
* Output: rows from top to bottom, each row a list of 0/1 values from left to right. 1 is a dark module, 0 a light one. The quiet zone is not included; the result is the symbol only (21x21 up to 177x177 modules).
* Raises `ValueError` for non-PNG or damaged input, for images without a valid QR symbol, and for symbol sizes that are not 21 + 4k with k in 0..39.

## Supported PNG variants

* Colour types 0 (grayscale), 2 (RGB), 3 (palette), 4 (grayscale with alpha), 6 (RGBA).
* Bit depths 1, 2, 4, 8 and 16, as allowed by the PNG format for each colour type.
* Adam7 interlacing and all five scanline filters.
* tRNS transparency for palette, grayscale and RGB images.

## Pixel classification

A pixel is dark when its luminance is below half of the channel maximum; otherwise it is light. Luminance uses the Rec.601 weights 0.299 R + 0.587 G + 0.114 B. A fully transparent pixel is always light.

## Limits

* Images are limited to 4,000,000 pixels.
* Only axis-aligned symbols are located; rotated, mirrored or perspective-distorted symbols are not handled.
