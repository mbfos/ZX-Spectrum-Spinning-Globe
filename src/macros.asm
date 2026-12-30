;----------------------------------------------------------------
; The macros that the files in src/gen are made of
;
; Registers while the coasts are moved:
;   C   turn + 63, so that coast + C is the phase a coast moves on from
;   H   page of the line's move table
;   D   high byte of the line's screen address
;   B   low byte of the line's screen address, column 0
;   A, L, E  free
;
; Moving a coast means flipping the 0, 1 or 2 pixels it passes over.
; Flipping cannot go wrong where two coasts meet: the order does not
; matter, and two flips of one pixel cancel out. For a coast that stays on
; its pixel, column 0 of the line is written back unchanged.
;----------------------------------------------------------------

; Begin a TV line. 21 T, 6 bytes.
        MACRO   LINE page, address
        LD      H, HIGH Moves + page    ; 7
        LD      D, HIGH address         ; 7
        LD      B, LOW address          ; 7
        ENDM

; Move one coast. 21 T behind the globe, 69 T in sight, plus the wait for
; the video chip. 15 bytes.
        MACRO   COAST column
        LD      A, column               ; 7
        ADD     A, C                    ; 4   its phase, 0-127 if in sight
        JP      M, .next                ; 10
        LD      L, A                    ; 4
        LD      A, (HL)                 ; 7   screen column, or 0
        ADD     A, B                    ; 4
        LD      E, A                    ; 4
        SET     7, L                    ; 8
        LD      A, (DE)                 ; 7
        XOR     (HL)                    ; 7   the pixels to flip
        LD      (DE), A                 ; 7
.next:
        ENDM

; The same in 79 T, always. A coast behind the globe is taken for one at
; phase 0, which never moves. 17 bytes.
        MACRO   EVEN_COAST column
        LD      A, column               ; 7
        ADD     A, C                    ; 4   its phase
        LD      L, A                    ; 4
        ADD     A, A                    ; 4   carry: behind the globe
        SBC     A, A                    ; 4
        CPL                             ; 4   0 if behind, 255 in sight
        AND     L                       ; 4
        LD      L, A                    ; 4
        LD      A, (HL)                 ; 7
        ADD     A, B                    ; 4
        LD      E, A                    ; 4
        SET     7, L                    ; 8
        LD      A, (DE)                 ; 7
        XOR     (HL)                    ; 7
        LD      (DE), A                 ; 7
        ENDM

; Look up the colour of a strip at the globe's edge: green or blue, on
; black. Needs H = page of the map, C = turn + 64, D = 5, E = SEA_ATTR.
; Always 48 T, 12 bytes.
        MACRO   EDGE phase, line_bit
        LD      A, phase                ; 7
        SUB     C                       ; 4
        LD      L, A                    ; 4   the map column there now
        LD      A, (HL)                 ; 7
        AND     line_bit                ; 7
        ADD     A, 0xFF                 ; 7   carry: land
        SBC     A, A                    ; 4
        AND     D                       ; 4
        XOR     E                       ; 4
        ENDM

; Waste time. Both leave every register as it was.
        MACRO   PAUSE38                 ; 2 bytes
        EX      (SP), HL                ; 19
        EX      (SP), HL                ; 19
        ENDM

        MACRO   PAUSE21                 ; 2 bytes
        PUSH    AF                      ; 11
        POP     AF                      ; 10
        ENDM
