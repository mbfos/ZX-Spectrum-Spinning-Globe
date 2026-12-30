;----------------------------------------------------------------
; Spinning globe
; The Earth, 112 pixels across, turns in front of the stars.
; 48K Spectrum, 50 frames per second, one turn in 256 frames.
;
; The globe stands upright, so every TV line is one latitude, and a coast
; that crosses it only slides along it. Nothing is ever redrawn. For each
; coast in sight, a table tells which pixels lie between its old and its
; new place, and only those are flipped. Everything else stays.
;
; One frame:
;   HALT    waits for the interrupt. The beam left the globe long ago,
;           and comes back to its first line 23,296 T later
;   Draw    moves every coast one step, from the top line down. Each line
;           is finished before the beam gets there
;   Turn    one step further, and round again
;
; The colours never change: green on blue in the cells that lie wholly
; inside the globe, blue on black at its edge, white on black in the sky.
; Colours are fixed for 8 x 8 cells, so no land is shown at the edge.
;----------------------------------------------------------------
        DEVICE  ZXSPECTRUM48
        INCLUDE "config.asm"
        INCLUDE "macros.asm"

SCREEN          EQU 0x4000
ATTRS           EQU 0x5800
FIRST_PHASE     EQU 64                  ; phase of map column 0 at turn 0

        ORG     0x8000                  ; fast memory, not shared with
Program:                                ; the video chip
Start:
        DI
        LD      SP, Stack
        CALL    Clear_Screen
        CALL    Draw_Globe
        CALL    Draw_Stars
        CALL    Install_Interrupt
        EI
        HALT                            ; show it all at once, before the
        CALL    Show_Colours            ; beam gets to the picture

Main_Loop:
        EI
        HALT                            ; the interrupt leaves them off
Draw:
        LD      HL, Phase
        LD      C, (HL)
        INC     (HL)                    ; one more step of the turn
        INCLUDE "coasts.asm"
Draw_Done:
        JP      Main_Loop

Phase:          DEFB FIRST_PHASE        ; turn + 64

;----------------------------------------------------------------
; Clear_Screen - black everywhere, border too
;----------------------------------------------------------------
Clear_Screen:
        XOR     A
        OUT     (254), A
        LD      HL, ATTRS               ; hide it first
        LD      DE, ATTRS + 1
        LD      BC, 767
        LD      (HL), A
        LDIR
        LD      HL, SCREEN
        LD      DE, SCREEN + 1
        LD      BC, 6143
        LD      (HL), A
        LDIR
        RET

;----------------------------------------------------------------
; Draw_Globe - copy the globe at turn 0 to the screen, line by line
;----------------------------------------------------------------
Draw_Globe:
        LD      HL, Start_Pixels
        LD      DE, SCREEN + ((GLOBE_TOP & 0xC0) << 5) + ((GLOBE_TOP & 0x38) << 2) + GLOBE_LEFT
        LD      A, GLOBE_LINES
.line:
        PUSH    DE
        LD      BC, GLOBE_CELLS
        LDIR
        POP     DE
        INC     D                       ; one TV line down
        EX      AF, AF'
        LD      A, D
        AND     7
        JR      NZ, .same_row
        LD      A, E                    ; next character row
        ADD     A, 32
        LD      E, A
        JR      C, .same_row            ; also into the next third
        LD      A, D
        SUB     8
        LD      D, A
.same_row:
        EX      AF, AF'
        DEC     A
        JR      NZ, .line
        RET

;----------------------------------------------------------------
; Draw_Stars - single white pixels. No star shares a cell with the globe
;----------------------------------------------------------------
Draw_Stars:
        LD      HL, Star_List
        LD      B, STARS
.star:
        LD      E, (HL)
        INC     HL
        LD      D, (HL)
        INC     HL
        LD      A, (HL)
        INC     HL
        LD      (DE), A
        DJNZ    .star
        RET

;----------------------------------------------------------------
; Show_Colours - white on black in the sky, then the globe's own cells
;----------------------------------------------------------------
Show_Colours:
        LD      HL, Start_Attrs
        LD      DE, ATTRS + (GLOBE_TOP / 8) * 32 + GLOBE_LEFT
        LD      A, GLOBE_LINES / 8
.row:
        LD      BC, GLOBE_CELLS
        LDIR
        EX      DE, HL
        LD      BC, 32 - GLOBE_CELLS
        ADD     HL, BC
        EX      DE, HL
        DEC     A
        JR      NZ, .row
        LD      HL, ATTRS               ; the cells that are still black
        LD      BC, 3 * 256             ; 768 of them: B counts blocks of
.cell:                                  ; 256, C the cells of a block
        LD      A, (HL)
        OR      A
        JR      NZ, .done
        LD      (HL), SKY_ATTR
.done:
        INC     HL
        DEC     C
        JR      NZ, .cell
        DJNZ    .cell
        RET

        INCLUDE "interrupt.asm"
        INCLUDE "start.asm"
Code_End:

        ALIGN   256                     ; COAST needs whole pages
Moves:
        INCLUDE "moves.asm"
        ASSERT  $ - Moves == MOVE_PAGES * 256
Program_End:
        ASSERT  Program_End <= Stack - 64

        SAVEBIN "builds/spinning-globe.bin", Program, Program_End - Program
