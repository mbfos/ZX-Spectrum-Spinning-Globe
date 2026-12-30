;----------------------------------------------------------------
; Interrupt - count television frames
;
; The main program only ever meets it while waiting in HALT, with SP on
; the real stack. It leaves interrupts off, and they stay off until the
; next HALT. So an interrupt can never land while SP is moving data, and
; every frame starts at the same moment.
;----------------------------------------------------------------
Install_Interrupt:
        LD      HL, Int_Table           ; 257 bytes of 0xFD
        LD      DE, Int_Table + 1
        LD      BC, 256
        LD      (HL), HIGH Int_Jump
        LDIR
        LD      A, 0xC3                 ; JP Interrupt
        LD      (Int_Jump), A
        LD      HL, Interrupt
        LD      (Int_Jump + 1), HL
        LD      A, HIGH Int_Table
        LD      I, A
        IM      2
        RET

Interrupt:
        LD      HL, (Frames)            ; HL is free at every HALT
        INC     HL
        LD      (Frames), HL
        RET                             ; no EI, see above

Frames:         DEFW 0                  ; frames the TV has shown

Stack           EQU 0xFDF0
Int_Jump        EQU 0xFDFD
Int_Table       EQU 0xFE00
