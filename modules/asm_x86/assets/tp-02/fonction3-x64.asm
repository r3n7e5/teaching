.text:00000000004015B3 ; =============== S U B R O U T I N E =======================================
.text:00000000004015B3
.text:00000000004015B3 ; Attributes: bp-based frame
.text:00000000004015B3
.text:00000000004015B3 sub_4015B3      proc near               ; CODE XREF: sub_401180+242↑p
.text:00000000004015B3                                         ; DATA XREF: .pdata:0000000000405078↓o ...
.text:00000000004015B3
.text:00000000004015B3 var_4           = dword ptr -4
.text:00000000004015B3 arg_0           = dword ptr  10h
.text:00000000004015B3 arg_8           = qword ptr  18h
.text:00000000004015B3
.text:00000000004015B3                 push    rbp
.text:00000000004015B4                 mov     rbp, rsp
.text:00000000004015B7                 sub     rsp, 30h
.text:00000000004015BB                 mov     [rbp+arg_0], ecx
.text:00000000004015BE                 mov     [rbp+arg_8], rdx
.text:00000000004015C2                 call    sub_4016C0
.text:00000000004015C7                 mov     [rbp+var_4], 0
.text:00000000004015CE                 jmp     short loc_4015F4
.text:00000000004015D0 ; ---------------------------------------------------------------------------
.text:00000000004015D0
.text:00000000004015D0 loc_4015D0:                             ; CODE XREF: sub_4015B3+45↓j
.text:00000000004015D0                 mov     eax, [rbp+var_4]
.text:00000000004015D3                 mov     ecx, eax
.text:00000000004015D5                 call    sub_40158F
.text:00000000004015DA                 mov     edx, eax
.text:00000000004015DC                 mov     eax, [rbp+var_4]
.text:00000000004015DF                 mov     r8d, edx
.text:00000000004015E2                 mov     edx, eax
.text:00000000004015E4                 lea     rcx, Format     ; "%d = %x\n"
.text:00000000004015EB                 call    printf
.text:00000000004015F0                 add     [rbp+var_4], 1
.text:00000000004015F4
.text:00000000004015F4 loc_4015F4:                             ; CODE XREF: sub_4015B3+1B↑j
.text:00000000004015F4                 cmp     [rbp+var_4], 63h
.text:00000000004015F8                 jle     short loc_4015D0
.text:00000000004015FA                 nop
.text:00000000004015FB                 add     rsp, 30h
.text:00000000004015FF                 pop     rbp
.text:0000000000401600                 retn
.text:0000000000401600 sub_4015B3      endp
.text:0000000000401600
.text:0000000000401600 ; ---------------------------------------------------------------------------
.text:0000000000401601 algn_401601:                            ; DATA XREF: .pdata:0000000000405084↓o
.text:0000000000401601                 align 10h

.text:000000000040158F ; =============== S U B R O U T I N E =======================================
.text:000000000040158F
.text:000000000040158F ; Attributes: bp-based frame
.text:000000000040158F
.text:000000000040158F sub_40158F      proc near               ; CODE XREF: sub_4015B3+22↓p
.text:000000000040158F                                         ; DATA XREF: .pdata:000000000040506C↓o ...
.text:000000000040158F
.text:000000000040158F arg_0           = dword ptr  10h
.text:000000000040158F
.text:000000000040158F                 push    rbp
.text:0000000000401590                 mov     rbp, rsp
.text:0000000000401593                 sub     rsp, 20h
.text:0000000000401597                 mov     [rbp+arg_0], ecx
.text:000000000040159A                 mov     r8d, 0
.text:00000000004015A0                 mov     edx, 1
.text:00000000004015A5                 mov     ecx, [rbp+arg_0]
.text:00000000004015A8                 call    sub_401550
.text:00000000004015AD                 add     rsp, 20h
.text:00000000004015B1                 pop     rbp
.text:00000000004015B2                 retn
.text:00000000004015B2 sub_40158F      endp
.text:00000000004015B2
.text:00000000004015B3

.text:0000000000401550 ; =============== S U B R O U T I N E =======================================
.text:0000000000401550
.text:0000000000401550 ; Attributes: bp-based frame
.text:0000000000401550
.text:0000000000401550 sub_401550      proc near               ; CODE XREF: sub_401550+34↓p
.text:0000000000401550                                         ; sub_40158F+19↓p
.text:0000000000401550                                         ; DATA XREF: ...
.text:0000000000401550
.text:0000000000401550 arg_0           = dword ptr  10h
.text:0000000000401550 arg_8           = dword ptr  18h
.text:0000000000401550 arg_10          = dword ptr  20h
.text:0000000000401550
.text:0000000000401550                 push    rbp
.text:0000000000401551                 mov     rbp, rsp
.text:0000000000401554                 sub     rsp, 20h
.text:0000000000401558                 mov     [rbp+arg_0], ecx
.text:000000000040155B                 mov     [rbp+arg_8], edx
.text:000000000040155E                 mov     [rbp+arg_10], r8d
.text:0000000000401562                 cmp     [rbp+arg_0], 0
.text:0000000000401566                 jnz     short loc_40156D
.text:0000000000401568                 mov     eax, [rbp+arg_10]
.text:000000000040156B                 jmp     short loc_401589
.text:000000000040156D ; ---------------------------------------------------------------------------
.text:000000000040156D
.text:000000000040156D loc_40156D:                             ; CODE XREF: sub_401550+16↑j
.text:000000000040156D                 mov     edx, [rbp+arg_10]
.text:0000000000401570                 mov     eax, [rbp+arg_8]
.text:0000000000401573                 lea     ecx, [rdx+rax]
.text:0000000000401576                 mov     eax, [rbp+arg_0]
.text:0000000000401579                 sub     eax, 1
.text:000000000040157C                 mov     edx, [rbp+arg_10]
.text:000000000040157F                 mov     r8d, ecx
.text:0000000000401582                 mov     ecx, eax
.text:0000000000401584                 call    sub_401550
.text:0000000000401589
.text:0000000000401589 loc_401589:                             ; CODE XREF: sub_401550+1B↑j
.text:0000000000401589                 add     rsp, 20h
.text:000000000040158D                 pop     rbp
.text:000000000040158E                 retn
.text:000000000040158E sub_401550      endp
