;----------------------------------------------------------------
; Recorder test - pictures whose answers are known in advance
;
; After an interrupt it waits, then writes one attribute, one pixel byte,
; two pixel bytes by LD (nn),HL and two attributes by PUSH. test_beam.py
; fills in the wait and the addresses, and works out which TV lines must
; show the new bytes.
;----------------------------------------------------------------
        DEVICE  ZXSPECTRUM48
        ORG     0x8000
Start:
        DI
        LD      SP, Stack
        CALL    Install_Interrupt
        EI
        HALT
Wait_Count:
        LD      BC, 0                   ; 10  passes, from the test
Wait_Loop:
        DEC     BC                      ; 26 T per pass
        LD      A, B
        OR      C
        JR      NZ, Wait_Loop
Slide:
        DEFS    14, 0                   ; NOPs. The test turns pairs of
                                        ; them (8 T) into LD A,n (7 T)
Colour_At:
        LD      HL, 0x5800              ; 10
        LD      (HL), 0x38              ; 10, writes in its last 3
Pixel_At:
        LD      HL, 0x4000
        LD      (HL), 0xFF
Word_At:
        LD      HL, 0xFF7E              ; 10
        LD      (0x4000), HL            ; 16, writes in its last 6
Push_At:
        LD      SP, 0x5AF0              ; 10
        LD      DE, 0x1020              ; 10
        PUSH    DE                      ; 11, writes in its last 6
        LD      SP, Stack
        EI
        HALT
        EI
        HALT

        INCLUDE "interrupt.asm"
        SAVEBIN "builds/beam_test.bin", Start, $ - Start
