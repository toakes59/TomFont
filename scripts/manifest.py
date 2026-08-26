"""
Maps each cropped glyph image in imgs/ to its Unicode codepoint and the
ruled-line "row" it was written on in imgs/All.png. Row order/content here
mirrors the layout of the original scan exactly (including the skipped U/u).
"""

# (source scan y-center of the ruled line each row's letters sit on) is
# detected automatically from All.png at build time -- this file only lists
# row *contents* in reading order, one row per ruled line, top to bottom.
ROWS = [
    # row 0: A a B b C c D d E e F f
    [("A.png", "A", 0x41), ("a_small.png", "a", 0x61),
     ("B.png", "B", 0x42), ("b_small.png", "b", 0x62),
     ("C.png", "C", 0x43), ("c_small.png", "c", 0x63),
     ("D.png", "D", 0x44), ("d_small.png", "d", 0x64),
     ("E.png", "E", 0x45), ("e_small.png", "e", 0x65),
     ("F.png", "F", 0x46), ("f_small.png", "f", 0x66)],
    # row 1: G g H h I i J j K k L l
    [("G.png", "G", 0x47), ("g_small.png", "g", 0x67),
     ("H.png", "H", 0x48), ("h_small.png", "h", 0x68),
     ("I.png", "I", 0x49), ("i_small.png", "i", 0x69),
     ("J.png", "J", 0x4A), ("j_small.png", "j", 0x6A),
     ("K.png", "K", 0x4B), ("k_small.png", "k", 0x6B),
     ("L.png", "L", 0x4C), ("l_small.png", "l", 0x6C)],
    # row 2: M m N n O o P p Q q R r
    [("M.png", "M", 0x4D), ("m_small.png", "m", 0x6D),
     ("N.png", "N", 0x4E), ("n_small.png", "n", 0x6E),
     ("O.png", "O", 0x4F), ("o_small.png", "o", 0x6F),
     ("P.png", "P", 0x50), ("p_small.png", "p", 0x70),
     ("Q.png", "Q", 0x51), ("q_small.png", "q", 0x71),
     ("R.png", "R", 0x52), ("r_small.png", "r", 0x72)],
    # row 3: S s T t V v W w X x Y y  (U/u was never drawn on the scan)
    [("S.png", "S", 0x53), ("s_small.png", "s", 0x73),
     ("T.png", "T", 0x54), ("t_small.png", "t", 0x74),
     ("V.png", "V", 0x56), ("v_small.png", "v", 0x76),
     ("W.png", "W", 0x57), ("w_small.png", "w", 0x77),
     ("X.png", "X", 0x58), ("x_small.png", "x", 0x78),
     ("Y.png", "Y", 0x59), ("y_small.png", "y", 0x79)],
    # row 4: Z z 0 1 2 3 4 5 6 7 8 9
    [("Z.png", "Z", 0x5A), ("z_small.png", "z", 0x7A),
     ("zero.png", "zero", 0x30), ("one.png", "one", 0x31),
     ("two.png", "two", 0x32), ("three.png", "three", 0x33),
     ("four.png", "four", 0x34), ("five.png", "five", 0x35),
     ("six.png", "six", 0x36), ("seven.png", "seven", 0x37),
     ("eight.png", "eight", 0x38), ("nine.png", "nine", 0x39)],
    # row 5: . , ! ? : ; ' " - ( ) < > [ ]
    [("period.png", "period", 0x2E), ("comma.png", "comma", 0x2C),
     ("exclam.png", "exclam", 0x21), ("question.png", "question", 0x3F),
     ("colon.png", "colon", 0x3A), ("semicolon.png", "semicolon", 0x3B),
     ("quote.png", "quotesingle", 0x27), ("quotedbl.png", "quotedbl", 0x22),
     ("hyphen.png", "hyphen", 0x2D),
     ("parenthesisleft.png", "parenleft", 0x28),
     ("parenthesisright.png", "parenright", 0x29),
     ("less.png", "less", 0x3C), ("greater.png", "greater", 0x3E),
     ("bracketleft.png", "bracketleft", 0x5B),
     ("bracketright.png", "bracketright", 0x5D)],
    # row 6: { } _ = + ` ~ @ # $ % ^ & *
    [("squiggleleft.png", "braceleft", 0x7B),
     ("squiggleright.png", "braceright", 0x7D),
     ("underscore.png", "underscore", 0x5F), ("equal.png", "equal", 0x3D),
     ("plus.png", "plus", 0x2B), ("grave.png", "grave", 0x60),
     ("asciitilde.png", "asciitilde", 0x7E), ("at.png", "at", 0x40),
     ("numbersign.png", "numbersign", 0x23), ("money.png", "dollar", 0x24),
     ("percent.png", "percent", 0x25),
     ("asciicircum.png", "asciicircum", 0x5E),
     ("ampersand.png", "ampersand", 0x26),
     ("asterisk.png", "asterisk", 0x2A)],
    # row 7: / \ |
    [("slash.png", "slash", 0x2F), ("backslash.png", "backslash", 0x5C),
     ("bar.png", "bar", 0x7C)],
]

ALL_SCAN = "All.png"