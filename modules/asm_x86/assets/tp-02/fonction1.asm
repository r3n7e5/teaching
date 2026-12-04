; =============== S U B R O U T I N E =======================================

; Attributes: bp-based frame

sub_401000      proc near               ; CODE XREF: sub_401000+21↓p
                                        ; sub_401050+45↓p

arg_0           = dword ptr  8

                push    ebp
                mov     ebp, esp
                cmp     [ebp+arg_0], 0
                jnz     short loc_40100D
                xor     eax, eax
                jmp     short loc_40102D
; ---------------------------------------------------------------------------

loc_40100D:                             ; CODE XREF: sub_401000+7↑j
                cmp     [ebp+arg_0], 1
                jnz     short loc_40101A
                mov     eax, 1
                jmp     short loc_40102D
; ---------------------------------------------------------------------------

loc_40101A:                             ; CODE XREF: sub_401000+11↑j
                mov     eax, [ebp+arg_0]
                sub     eax, 1
                push    eax
                call    sub_401000
                add     esp, 4
                imul    eax, [ebp+arg_0]

loc_40102D:                             ; CODE XREF: sub_401000+B↑j
                                        ; sub_401000+18↑j
                pop     ebp
                retn
sub_401000      endp
