# floor_coverage

Standard-library Python module for floor covering plans with axis-aligned integer rectangles.

A piece is given as (x1, y1, x2, y2) with integers, x1 < x2 and y1 < y2. Invalid pieces, invalid rooms and more than 60 pieces raise ValueError.

Functions:

- covered_area(pieces): area of the union of the pieces, overlaps counted once. Empty list gives 0.
- bare_area(room, pieces): area of the room not covered by any piece. Pieces are clipped to the room.
- outline_length(pieces): total boundary length of the covered region, including the edges of holes. Shared edges between adjacent pieces are not counted.
- deepest(pieces): (k, area), where k is the largest number of pieces overlapping at one point and area is the total area covered by exactly k pieces. Empty list gives (0, 0). Pieces that only touch along an edge or at a corner do not overlap.

The implementation uses coordinate compression, so cost depends on the number of pieces and not on the size of the coordinates.
