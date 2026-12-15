# qr_decoder

Pure Python standard-library QR code decoder.

Usage:

    from qr_decoder import decode_matrix
    text = decode_matrix(matrix)

The matrix is a list of rows, top to bottom. Each row is a list of 0 and 1 values, left to right, where 1 is a dark module. The matrix must contain only the symbol, without a quiet zone.

Supported: versions 1 to 40, error correction levels L, M, Q and H, numeric, alphanumeric and byte modes. Byte segments are decoded as ISO-8859-1.

Errors within the error correction capacity of each block are corrected. Malformed matrices, unreadable format information, uncorrectable blocks, unsupported mode indicators and truncated data all raise ValueError.
