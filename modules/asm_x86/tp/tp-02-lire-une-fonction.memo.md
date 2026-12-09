---
title: "Mémo C ↔ assembleur"
sous-titre: "Fiche mémo"
version: "1.0"
numerotation: false
---

| En C | En assembleur x86 (32 bits, syntaxe Intel) |
|---|---|
| `a = b;` | `mov a, b` |
| `a = *p;` / `*p = a;` | `mov eax, [ebx]` / `mov [ebx], eax` |
| `p = &a;` | `lea eax, [ebp-8]` |
| `t[i]` (tableau d'`int`) | `[eax+ecx*4]` |
| `s[i]` (tableau de `char`) | `byte ptr [eax+ecx]` |
| `p->champ` | `[eax+8]` |
| variable locale / argument | `[ebp-4]`, `[ebp-8]`… / `[ebp+8]`, `[ebp+12]`… |
| `a + b`, `a - b`, `a * b` | `add`, `sub`, `imul` |
| `a / b`, `a % b` | `cdq` puis `idiv` : quotient dans `eax`, reste dans `edx` |
| `a++`, `a--`, `-a` | `inc`, `dec`, `neg` |
| `a & b`, `a | b`, `a ^ b`, `~a` | `and`, `or`, `xor`, `not` |
| `a << n`, `a >> n` | `shl` ; `shr` (non signé) ou `sar` (signé) |
| `a = 0;` | `xor eax, eax` |
| `if (a == b)` | `cmp a, b` puis `jne` (on saute si c'est **faux**) |
| `if (a < b)` | `cmp a, b` puis `jge` (signé) ou `jae` (non signé) |
| `if (a == 0)` | `test eax, eax` puis `jne` |
| `while`, `for` | un saut conditionnel **vers l'arrière** |
| `f(a, b);` | `push b` / `push a` / `call f` / `add esp, 8` |
| `return x;` | `mov eax, x` puis `ret` |

| Registre | Rôle |
|---|---|
| `eax` | calculs, **valeur de retour** |
| `ebx`, `ecx`, `edx`, `esi`, `edi` | calculs, compteurs, adresses |
| `ebp` | base de la *frame* : arguments en `[ebp+…]`, variables locales en `[ebp-…]` |
| `esp` | sommet de la pile |
| `eip` | adresse de la prochaine instruction |
