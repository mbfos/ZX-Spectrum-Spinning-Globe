; Made by make_globe_tables.py. Do not edit.
; for TV line 40
        LD      H, HIGH Map + 0
        EDGE    44, 1
        LD      B, A
        EDGE    83, 1
        LD      (0x58B0), A
        LD      A, B
        LD      (0x58AF), A
; for TV line 41
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    25, 2
        LD      B, A
        EDGE    102, 2
        LD      (0x58B1), A
        LD      A, B
        LD      (0x58AE), A
        LD      A, GLOBE_ATTR
        LD      (0x58AF), A
        LD      (0x58B0), A
; for TV line 42
        NOP
        NOP
        NOP
        NOP
        LD      L, 0
        PAUSE38
        EDGE    3, 4
        LD      B, A
        EDGE    124, 4
        LD      (0x58B2), A
        LD      A, B
        LD      (0x58AD), A
        LD      A, GLOBE_ATTR
        LD      (0x58AE), A
        LD      (0x58B1), A
; for TV line 43
        NOP
        NOP
        NOP
        NOP
        LD      L, 0
        PAUSE38
        EDGE    18, 8
        LD      B, A
        EDGE    109, 8
        LD      (0x58B2), A
        LD      A, B
        LD      (0x58AD), A
; for TV line 44
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    23, 16
        LD      B, A
        EDGE    105, 16
        LD      (0x58B2), A
        LD      A, B
        LD      (0x58AD), A
; for TV line 45
        NOP
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        LD      A, GLOBE_ATTR
        LD      (0x58AD), A
        LD      (0x58B2), A
; for TV line 46
        NOP
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 64
        LD      B, A
        EDGE    114, 64
        LD      (0x58B3), A
        LD      A, B
        LD      (0x58AC), A
; for TV line 47
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    17, 128
        LD      B, A
        EDGE    110, 128
        LD      (0x58B3), A
        LD      A, B
        LD      (0x58AC), A
; for TV line 48
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 1
        EDGE    18, 1
        LD      B, A
        EDGE    107, 1
        LD      (0x58D3), A
        LD      A, B
        LD      (0x58CC), A
; for TV line 49
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    20, 2
        LD      B, A
        EDGE    107, 2
        LD      (0x58D3), A
        LD      A, B
        LD      (0x58CC), A
; for TV line 50
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    3, 4
        LD      B, A
        EDGE    124, 4
        LD      (0x58D4), A
        LD      A, B
        LD      (0x58CB), A
        LD      A, GLOBE_ATTR
        LD      (0x58CC), A
        LD      (0x58D3), A
; for TV line 51
        NOP
        NOP
        NOP
        NOP
        LD      L, 0
        PAUSE38
        EDGE    11, 8
        LD      B, A
        EDGE    115, 8
        LD      (0x58D4), A
        LD      A, B
        LD      (0x58CB), A
; for TV line 52
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    12, 16
        LD      B, A
        EDGE    115, 16
        LD      (0x58D4), A
        LD      A, B
        LD      (0x58CB), A
; for TV line 53
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 32
        LD      B, A
        EDGE    114, 32
        LD      (0x58D4), A
        LD      A, B
        LD      (0x58CB), A
; for TV line 54
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 64
        LD      B, A
        EDGE    112, 64
        LD      (0x58D4), A
        LD      A, B
        LD      (0x58CB), A
; for TV line 55
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 128
        LD      B, A
        EDGE    111, 128
        LD      (0x58D4), A
        LD      A, B
        LD      (0x58CB), A
; for TV line 57
        LD      L, 0
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 2
        EDGE    3, 2
        LD      B, A
        EDGE    124, 2
        LD      (0x58F5), A
        LD      A, B
        LD      (0x58EA), A
; for TV line 58
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    9, 4
        LD      B, A
        EDGE    118, 4
        LD      (0x58F5), A
        LD      A, B
        LD      (0x58EA), A
; for TV line 59
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    9, 8
        LD      B, A
        EDGE    117, 8
        LD      (0x58F5), A
        LD      A, B
        LD      (0x58EA), A
; for TV line 60
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 16
        LD      B, A
        EDGE    116, 16
        LD      (0x58F5), A
        LD      A, B
        LD      (0x58EA), A
; for TV line 61
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 32
        LD      B, A
        EDGE    114, 32
        LD      (0x58F5), A
        LD      A, B
        LD      (0x58EA), A
; for TV line 62
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 64
        LD      B, A
        EDGE    112, 64
        LD      (0x58F5), A
        LD      A, B
        LD      (0x58EA), A
; for TV line 63
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 128
        LD      B, A
        EDGE    112, 128
        LD      (0x58F5), A
        LD      A, B
        LD      (0x58EA), A
; for TV line 64
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 3
        EDGE    15, 1
        LD      B, A
        EDGE    112, 1
        LD      (0x5915), A
        LD      A, B
        LD      (0x590A), A
; for TV line 65
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    15, 2
        LD      B, A
        EDGE    112, 2
        LD      (0x5915), A
        LD      A, B
        LD      (0x590A), A
; for TV line 66
        NOP
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        LD      A, GLOBE_ATTR
        LD      (0x590A), A
        LD      (0x5915), A
; for TV line 68
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        EDGE    4, 16
        LD      B, A
        EDGE    123, 16
        LD      (0x5916), A
        LD      A, B
        LD      (0x5909), A
; for TV line 69
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    7, 32
        LD      B, A
        EDGE    120, 32
        LD      (0x5916), A
        LD      A, B
        LD      (0x5909), A
; for TV line 70
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    8, 64
        LD      B, A
        EDGE    119, 64
        LD      (0x5916), A
        LD      A, B
        LD      (0x5909), A
; for TV line 71
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    9, 128
        LD      B, A
        EDGE    118, 128
        LD      (0x5916), A
        LD      A, B
        LD      (0x5909), A
; for TV line 72
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 4
        EDGE    9, 1
        LD      B, A
        EDGE    118, 1
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 73
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    10, 2
        LD      B, A
        EDGE    117, 2
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 74
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 4
        LD      B, A
        EDGE    116, 4
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 75
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 8
        LD      B, A
        EDGE    115, 8
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 76
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 16
        LD      B, A
        EDGE    115, 16
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 77
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 32
        LD      B, A
        EDGE    115, 32
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 78
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 64
        LD      B, A
        EDGE    115, 64
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 79
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 128
        LD      B, A
        EDGE    114, 128
        LD      (0x5936), A
        LD      A, B
        LD      (0x5929), A
; for TV line 80
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 5
        EDGE    14, 1
        LD      B, A
        EDGE    112, 1
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 81
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 2
        LD      B, A
        EDGE    112, 2
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 82
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    15, 4
        LD      B, A
        EDGE    113, 4
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 83
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 8
        LD      B, A
        EDGE    114, 8
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 84
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 16
        LD      B, A
        EDGE    114, 16
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 85
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 32
        LD      B, A
        EDGE    113, 32
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 86
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 64
        LD      B, A
        EDGE    113, 64
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 87
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    15, 128
        LD      B, A
        EDGE    112, 128
        LD      (0x5956), A
        LD      A, B
        LD      (0x5949), A
; for TV line 88
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 6
        EDGE    15, 1
        LD      B, A
        EDGE    112, 1
        LD      (0x5976), A
        LD      A, B
        LD      (0x5969), A
; for TV line 89
        NOP
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        PAUSE38
        LD      A, GLOBE_ATTR
        LD      (0x5969), A
        LD      (0x5976), A
; while the beam is on TV line 89
        LD      L, 0
        LD      L, 0
        PAUSE21
        PAUSE38
        PAUSE38
        LINE    22, 0x46E0      ; TV line 62
        EVEN_COAST 42
        EVEN_COAST 74
; while the beam is on TV line 90
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 125
        EVEN_COAST 127
; while the beam is on TV line 91
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 130
        EVEN_COAST 133
; while the beam is on TV line 92
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 149
        EVEN_COAST 217
; while the beam is on TV line 93
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 224
        EVEN_COAST 228
; while the beam is on TV line 94
        LD      L, 0
        PAUSE38
        LINE    23, 0x47E0      ; TV line 63
        EVEN_COAST 43
        EVEN_COAST 74
; while the beam is on TV line 95
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 125
        EVEN_COAST 135
; while the beam is on TV line 96
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 152
        EVEN_COAST 216
; while the beam is on TV line 97
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 221
        EVEN_COAST 228
; while the beam is on TV line 98
        LD      L, 0
        PAUSE38
        LINE    24, 0x4800      ; TV line 64
        EVEN_COAST 44
        EVEN_COAST 73
; while the beam is on TV line 99
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 124
        EVEN_COAST 136
; while the beam is on TV line 100
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 153
        EVEN_COAST 215
; while the beam is on TV line 101
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 220
        EVEN_COAST 227
; for TV line 103
        NOP
        NOP
        LD      DE, 5 * 256 + SEA_ATTR
        LD      H, HIGH Map + 7
        EDGE    15, 128
        LD      B, A
        EDGE    112, 128
        LD      (0x5996), A
        LD      A, B
        LD      (0x5989), A
; for TV line 104
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 8
        EDGE    15, 1
        LD      B, A
        EDGE    112, 1
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 105
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 2
        LD      B, A
        EDGE    113, 2
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 106
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 4
        LD      B, A
        EDGE    113, 4
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 107
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 8
        LD      B, A
        EDGE    114, 8
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 108
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 16
        LD      B, A
        EDGE    114, 16
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 109
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    14, 32
        LD      B, A
        EDGE    114, 32
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 110
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 64
        LD      B, A
        EDGE    116, 64
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 111
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 128
        LD      B, A
        EDGE    116, 128
        LD      (0x59B6), A
        LD      A, B
        LD      (0x59A9), A
; for TV line 112
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 9
        EDGE    13, 1
        LD      B, A
        EDGE    115, 1
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 113
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 2
        LD      B, A
        EDGE    114, 2
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 114
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    12, 4
        LD      B, A
        EDGE    114, 4
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 115
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    12, 8
        LD      B, A
        EDGE    114, 8
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 116
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    12, 16
        LD      B, A
        EDGE    115, 16
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 117
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 32
        LD      B, A
        EDGE    116, 32
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 118
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    10, 64
        LD      B, A
        EDGE    117, 64
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 119
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    9, 128
        LD      B, A
        EDGE    118, 128
        LD      (0x59D6), A
        LD      A, B
        LD      (0x59C9), A
; for TV line 120
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 10
        EDGE    9, 1
        LD      B, A
        EDGE    119, 1
        LD      (0x59F6), A
        LD      A, B
        LD      (0x59E9), A
; for TV line 121
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    8, 2
        LD      B, A
        EDGE    120, 2
        LD      (0x59F6), A
        LD      A, B
        LD      (0x59E9), A
; for TV line 122
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    7, 4
        LD      B, A
        EDGE    120, 4
        LD      (0x59F6), A
        LD      A, B
        LD      (0x59E9), A
; for TV line 123
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    4, 8
        LD      B, A
        EDGE    123, 8
        LD      (0x59F6), A
        LD      A, B
        LD      (0x59E9), A
; while the beam is on TV line 123
        PAUSE38
        PAUSE38
        PAUSE38
        LINE    25, 0x4900      ; TV line 65
        EVEN_COAST 45
        EVEN_COAST 72
; while the beam is on TV line 124
        LD      L, 0
        PAUSE21
        PAUSE38
        EVEN_COAST 123
        EVEN_COAST 137
; for TV line 126
        NOP
        NOP
        LD      DE, 5 * 256 + SEA_ATTR
        LD      H, HIGH Map + 10
        EDGE    16, 64
        LD      B, A
        EDGE    111, 64
        LD      (0x59F5), A
        LD      A, B
        LD      (0x59EA), A
; for TV line 127
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 128
        LD      B, A
        EDGE    111, 128
        LD      (0x59F5), A
        LD      A, B
        LD      (0x59EA), A
; for TV line 128
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 11
        EDGE    15, 1
        LD      B, A
        EDGE    112, 1
        LD      (0x5A15), A
        LD      A, B
        LD      (0x5A0A), A
; for TV line 129
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    13, 2
        LD      B, A
        EDGE    112, 2
        LD      (0x5A15), A
        LD      A, B
        LD      (0x5A0A), A
; for TV line 130
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    12, 4
        LD      B, A
        EDGE    113, 4
        LD      (0x5A15), A
        LD      A, B
        LD      (0x5A0A), A
; for TV line 131
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 8
        LD      B, A
        EDGE    116, 8
        LD      (0x5A15), A
        LD      A, B
        LD      (0x5A0A), A
; for TV line 132
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    10, 16
        LD      B, A
        EDGE    117, 16
        LD      (0x5A15), A
        LD      A, B
        LD      (0x5A0A), A
; for TV line 133
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    9, 32
        LD      B, A
        EDGE    118, 32
        LD      (0x5A15), A
        LD      A, B
        LD      (0x5A0A), A
; for TV line 134
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    3, 64
        LD      B, A
        EDGE    124, 64
        LD      (0x5A15), A
        LD      A, B
        LD      (0x5A0A), A
; while the beam is on TV line 134
        PAUSE38
        PAUSE38
        PAUSE38
        LINE    25, 0x4900      ; TV line 65
        EVEN_COAST 153
        EVEN_COAST 215
; for TV line 136
        NOP
        NOP
        LD      DE, 5 * 256 + SEA_ATTR
        LD      H, HIGH Map + 12
        EDGE    16, 1
        LD      B, A
        EDGE    111, 1
        LD      (0x5A34), A
        LD      A, B
        LD      (0x5A2B), A
; for TV line 137
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 2
        LD      B, A
        EDGE    111, 2
        LD      (0x5A34), A
        LD      A, B
        LD      (0x5A2B), A
; for TV line 138
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 4
        LD      B, A
        EDGE    111, 4
        LD      (0x5A34), A
        LD      A, B
        LD      (0x5A2B), A
; for TV line 139
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    12, 8
        LD      B, A
        EDGE    115, 8
        LD      (0x5A34), A
        LD      A, B
        LD      (0x5A2B), A
; for TV line 140
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    12, 16
        LD      B, A
        EDGE    115, 16
        LD      (0x5A34), A
        LD      A, B
        LD      (0x5A2B), A
; for TV line 141
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    3, 32
        LD      B, A
        EDGE    124, 32
        LD      (0x5A34), A
        LD      A, B
        LD      (0x5A2B), A
; for TV line 142
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    20, 64
        LD      B, A
        EDGE    107, 64
        LD      (0x5A33), A
        LD      A, B
        LD      (0x5A2C), A
; for TV line 143
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    16, 128
        LD      B, A
        EDGE    110, 128
        LD      (0x5A33), A
        LD      A, B
        LD      (0x5A2C), A
; for TV line 144
        NOP
        LD      L, 0
        PAUSE38
        PAUSE38
        LD      H, HIGH Map + 13
        EDGE    15, 1
        LD      B, A
        EDGE    112, 1
        LD      (0x5A53), A
        LD      A, B
        LD      (0x5A4C), A
; for TV line 145
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    11, 2
        LD      B, A
        EDGE    115, 2
        LD      (0x5A53), A
        LD      A, B
        LD      (0x5A4C), A
; while the beam is on TV line 145
        PAUSE38
        PAUSE38
        PAUSE38
        LINE    25, 0x4900      ; TV line 65
        EVEN_COAST 220
        EVEN_COAST 224
; for TV line 147
        NOP
        NOP
        LD      DE, 5 * 256 + SEA_ATTR
        LD      H, HIGH Map + 13
        EDGE    21, 8
        LD      B, A
        EDGE    106, 8
        LD      (0x5A52), A
        LD      A, B
        LD      (0x5A4D), A
; for TV line 148
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    18, 16
        LD      B, A
        EDGE    109, 16
        LD      (0x5A52), A
        LD      A, B
        LD      (0x5A4D), A
; for TV line 149
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    3, 32
        LD      B, A
        EDGE    124, 32
        LD      (0x5A52), A
        LD      A, B
        LD      (0x5A4D), A
; for TV line 150
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    25, 64
        LD      B, A
        EDGE    102, 64
        LD      (0x5A51), A
        LD      A, B
        LD      (0x5A4E), A
; for TV line 151
        NOP
        LD      L, 0
        LD      L, 0
        PAUSE38
        PAUSE38
        EDGE    44, 128
        LD      B, A
        EDGE    83, 128
        LD      (0x5A50), A
        LD      A, B
        LD      (0x5A4F), A
