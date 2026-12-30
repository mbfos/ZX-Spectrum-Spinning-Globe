;----------------------------------------------------------------
; The two macros that src/gen/coasts.asm is made of
;
; Registers while the coasts are moved:
;   C   turn + 64, so that coast + C is the phase of a coast
;   H   page of the line's move table
;   D   high byte of the line's screen address
;   B   low byte of the line's screen address, column 0
;   A, L, E  free
;----------------------------------------------------------------

; Begin a TV line. 21 T, 6 bytes.
        MACRO   LINE page, address
        LD      H, HIGH Moves + page    ; 7
        LD      D, HIGH address         ; 7
        LD      B, LOW address          ; 7
        ENDM

; Take one coast on to its next phase, by flipping the 0, 1 or 2 pixels
; it passes over. Flipping cannot go wrong where two coasts meet: the
; order does not matter, and two flips of one pixel cancel out.
; 21 T behind the globe, 48 T if it stays on its pixel, 80 T if it moves,
; plus the wait for the video chip. 18 bytes.
        MACRO   COAST column
        LD      A, column               ; 7
        ADD     A, C                    ; 4   its phase, 0-127 if in sight
        JP      M, .next                ; 10
        LD      L, A                    ; 4
        LD      A, (HL)                 ; 7   screen column, or 0
        OR      A                       ; 4
        JR      Z, .next                ; 12, or 7 to go on
        ADD     A, B                    ; 4
        LD      E, A                    ; 4
        SET     7, L                    ; 8
        LD      A, (DE)                 ; 7
        XOR     (HL)                    ; 7   the pixels to flip
        LD      (DE), A                 ; 7
.next:
        ENDM
