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
; A colour cell can hold two colours. Inside the globe that is green on
; blue. At its edge there is black too, so there the cell is changed on
; every TV line, to green on black or blue on black.
;
; One frame:
;   HALT    waits for the interrupt
;   Lower   moves the coasts on the lower lines. This always takes the same
;           time, and is over before the video chip slows down the memory
;   Wait    until the beam is on the line above the globe
;   Race    follows the beam down the globe. While it draws one line, the
;           edge colours of the next are looked up in the map. They are
;           written right after the picture, before the next line starts
;   Upper   moves the coasts on the upper lines for the next frame. The
;           beam has passed them. The time this takes does not matter
;   Reset   puts back the colours that the next frame starts with
;----------------------------------------------------------------
        DEVICE  ZXSPECTRUM48
        INCLUDE "config.asm"
        INCLUDE "macros.asm"

SCREEN          EQU 0x4000
ATTRS           EQU 0x5800
GLOBE_ATTRS     EQU ATTRS + (GLOBE_TOP / 8) * 32 + GLOBE_LEFT
FIRST_PHASE     EQU 64                  ; phase of map column 0 at turn 0

        ASSERT  (SEA_ATTR ^ 5) == LAND_ATTR     ; EDGE counts on it

        ORG     0x7000                  ; slow memory, for what runs or is
Program:                                ; read only once
Start:
        DI
        LD      SP, Stack
        CALL    Clear_Screen
        CALL    Draw_Globe
        CALL    Draw_Stars
        CALL    Install_Interrupt
        EI
        HALT
        CALL    Wait_Beam
        CALL    Show_Globe
        JP      Main_Loop

;----------------------------------------------------------------
; Clear_Screen - black everywhere, border too. The sky gets its colours,
; but the globe's cells stay black on black for now
;----------------------------------------------------------------
Clear_Screen:
        XOR     A
        OUT     (254), A
        LD      HL, ATTRS               ; hide it first
        LD      BC, 768
        CALL    Fill
        LD      HL, SCREEN
        LD      BC, 6144
        CALL    Fill
        LD      A, SKY_ATTR
        LD      HL, ATTRS
        LD      BC, 768
        CALL    Fill
        LD      HL, GLOBE_ATTRS
        LD      A, GLOBE_LINES / 8
.row:
        LD      B, GLOBE_CELLS
.cell:
        LD      (HL), 0
        INC     HL
        DJNZ    .cell
        LD      DE, 32 - GLOBE_CELLS
        ADD     HL, DE
        DEC     A
        JR      NZ, .row
        RET

; Fill BC bytes at HL with A
Fill:
        LD      D, H
        LD      E, L
        INC     DE
        DEC     BC
        LD      (HL), A
        LDIR
        RET

;----------------------------------------------------------------
; Draw_Globe - copy the first picture to the screen, line by line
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
; Show_Globe - give the globe's cells the colours a frame starts with
;----------------------------------------------------------------
Show_Globe:
        LD      HL, Start_Attrs
        LD      DE, GLOBE_ATTRS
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
        RET

        INCLUDE "start.asm"
        ASSERT  $ <= 0x8000
        DEFS    0x8000 - $, 0

;----------------------------------------------------------------
; Fast memory from here on, not shared with the video chip
;----------------------------------------------------------------
Main_Loop:
        EI
        HALT                            ; the interrupt leaves them off
Draw:
        LD      HL, Phase               ; 10
        LD      C, (HL)                 ; 7
Lower:
        INCLUDE "lower.asm"
Wait:
        INC     C                       ; 4   the turn that is shown now
        LD      DE, WAIT_LOOPS          ; 10
.loop:
        DEC     DE                      ; 6
        LD      A, D                    ; 4
        OR      E                       ; 4
        JR      NZ, .loop               ; 12, and 7 to go on
        INCLUDE "wait.asm"
        LD      DE, 5 * 256 + SEA_ATTR  ; 10  for EDGE
Race:
        INCLUDE "race.asm"
Upper:
        INCLUDE "upper.asm"
Reset:                                  ; last: the beam is still on line 151
        INCLUDE "reset.asm"             ; when the race ends
        LD      A, C
        LD      (Phase), A
Draw_Done:
        JP      Main_Loop

Phase:          DEFB FIRST_PHASE        ; turn + 64

;----------------------------------------------------------------
; Wait_Beam - 50,700 T, from the interrupt until the beam has passed the
; globe. Used once. In slow memory it would take longer
;----------------------------------------------------------------
Wait_Beam:
        LD      DE, 1950
.loop:
        DEC     DE                      ; 26 T per pass
        LD      A, D
        OR      E
        JR      NZ, .loop
        RET

        INCLUDE "interrupt.asm"
Code_End:

        ALIGN   256                     ; COAST needs whole pages
Moves:
        INCLUDE "moves.asm"
        ASSERT  $ - Moves == MOVE_PAGES * 256
Map:
        INCLUDE "map.asm"
        ASSERT  $ - Map == MAP_PAGES * 256
Program_End:
        ASSERT  Program_End <= Stack - 16

        SAVEBIN "builds/spinning-globe.bin", Program, Program_End - Program
