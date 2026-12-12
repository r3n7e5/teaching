---
marp: true
theme: eliden
paginate: true
title: "Assembleur x86 : animations"
version: "1.0"
lang: fr-FR
---

<style>
/* Cours de C et d'assembleur : pas de ligatures. Titres classiques : l'invite « $ » du thème devient « ; ». */
code, pre, pre code { font-variant-ligatures: none; }
h2::before { content: "; "; }
</style>

<!--
FICHIER GÉNÉRÉ par outils/animations.py : modifier le script puis le relancer, ne pas éditer ce fichier.
-->

<!-- _class: titre -->
<!-- _paginate: skip -->

### Assembleur x86

# Animations : la pile et le processeur

**Renan DARCEL**

<!--
Deck à projeter à la demande, en complément de 01-lire-assembleur-x86 : une diapo par étape, flèches du clavier pour avancer et reculer.
Animation 1 (appel de fonction) : au chapitre 5 du cours (second créneau), à la place des diapos « Un appel complet » et « Dans la fonction inc ». ⏱ 10 min.
Animation 2 (cycle du processeur) : au chapitre 1, après « Des octets et des instructions ». ⏱ 5 à 7 min. Elle répond aussi à la question : comment le processeur connaît-il la longueur d'une instruction ?
Les mêmes animations existent en page autonome, à donner aux étudiants : dist/modules/asm_x86/slides/animations-interactives.html.
-->

---

<!-- _class: chapitre -->

### 01

# Un appel de fonction, pas à pas

<!--
Objectif : voir la pile se construire et se défaire pendant un appel. Faire prédire chaque étape.
-->

---

## Le programme

<div class="colonnes">
<div>

```c
int inc(int arg)
{
    int var;

    var = arg + 1;
    return var;
}

int main()
{
    inc(10);
    return 0;
}
```

</div>
<div>

On suit **un seul appel**, instruction par instruction :

- comment `10` arrive jusqu'à `inc` ;
- comment `inc` retrouve son argument et loge sa variable ;
- comment le programme sait **où revenir**.

Trois registres à surveiller : **`esp`**, **`ebp`** et **`eax`**.

</div>
</div>

<!--
Programme compilé sans optimisation (Visual Studio /Od), convention cdecl : c'est l'exemple du cours.
Avant de dérouler, demander : où est rangé 10 ? où est rangée var ? où est la valeur de retour ?
-->

---

## inc(10) : départ

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="8" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="116" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<rect x="428" y="138" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="170" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<rect x="428" y="192" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="224" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<rect x="428" y="246" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<text x="658" y="321" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<text x="658" y="342" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">Avant l'appel</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">?</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FF4</text>
<rect x="775" y="140" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FF4</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Nous sommes dans main, juste après</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">son prologue : esp et ebp désignent</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">la même case, la base de la frame de</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">main. La pile est dessinée comme dans</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">un débogueur, adresses basses en haut</text>
<text x="775" y="349" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">: elle monte quand on empile.</text>
<text x="775" y="376" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Prochaine instruction : push 10.</text>
</svg>

<!--
Rappeler le C : int inc(int arg) { int var; var = arg + 1; return var; } appelé par inc(10). Convention de lecture : la ligne ambre vient d'être exécutée, « eip » désigne la suivante. Faire prédire chaque étape à la salle avant d'avancer.
-->

---

## inc(10) : étape 1 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<rect x="6" y="76" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="8" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="116" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<rect x="428" y="138" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="170" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<rect x="428" y="192" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="224" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="658" y="279" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<text x="658" y="333" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="243" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">push 10</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">?</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FF4</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FF0</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">L'argument est empilé : esp diminue</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">de 4, puis la valeur 10 est écrite au</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">nouveau sommet. C'est l'appelant qui</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">prépare les arguments, avant</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">d'appeler.</text>
</svg>

---

## inc(10) : étape 2 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<rect x="6" y="99" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="8" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="116" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<rect x="428" y="138" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="170" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="224" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="658" y="225" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<text x="658" y="333" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="189" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">call inc</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">?</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FF4</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FEC</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">call fait deux choses : il empile</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">l'adresse de retour, celle de</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">l'instruction qui suit le call (add</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">esp, 4), puis il place dans eip</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">l'adresse de inc. On change de</text>
<text x="775" y="349" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">fonction.</text>
</svg>

<!--
L'adresse de retour est une donnée comme une autre, posée sur la pile : l'écraser, c'est choisir où le programme reprendra. Tout le principe du débordement de tampon.
-->

---

## inc(10) : étape 3 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<rect x="6" y="237" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="8" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="116" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="170" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="658" y="171" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="224" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<text x="658" y="333" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="135" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">push ebp</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">?</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FF4</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FE8</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Prologue, première moitié : inc</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">sauvegarde le ebp de main sur la</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">pile, pour pouvoir le lui rendre à la</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">fin.</text>
</svg>

---

## inc(10) : étape 4 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<rect x="6" y="260" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="8" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="108" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<text x="418" y="126" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp-4]</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="162" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="418" y="180" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp]</text>
<text x="658" y="159" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">← ebp</text>
<text x="658" y="180" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="216" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="418" y="234" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+4]</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="270" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="418" y="288" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+8]</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<polyline points="326,142 316,142 316,242 326,242" fill="none" stroke="#b0700e" stroke-width="3"/>
<text x="308" y="192" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#b0700e" transform="rotate(-90 308 192)">frame de inc</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">mov ebp, esp</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">?</text>
<rect x="775" y="98" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FE8</text>
<rect x="775" y="140" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE8</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Prologue, seconde moitié : ebp prend</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">la valeur de esp. Il ne bougera plus</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">jusqu'à la fin de inc : c'est le</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">repère fixe de sa frame. Plus bas sur</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">le schéma, [ebp+8] est l'argument ;</text>
<text x="775" y="349" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">plus haut viendront les variables</text>
<text x="775" y="376" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">locales.</text>
</svg>

<!--
LE moment clé : faire lire les décalages sur le schéma. [ebp] = ancien ebp, [ebp+4] = adresse de retour, [ebp+8] = premier argument.
-->

---

## inc(10) : étape 5 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<rect x="6" y="283" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="8" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#f2a93b" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">?</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">var, non initialisée</text>
<text x="418" y="108" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<text x="418" y="126" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp-4]</text>
<text x="658" y="117" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="162" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="418" y="180" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp]</text>
<text x="658" y="171" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="216" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="418" y="234" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+4]</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="270" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="418" y="288" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+8]</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="81" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<polyline points="326,88 316,88 316,242 326,242" fill="none" stroke="#b0700e" stroke-width="3"/>
<text x="308" y="165" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#b0700e" transform="rotate(-90 308 165)">frame de inc</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">push ecx</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">?</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE8</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FE4</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Réserve 4 octets pour la variable</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">locale var. La valeur de ecx n'a</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">aucune importance : push ecx est une</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">façon courte d'écrire sub esp, 4. La</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">variable n'est pas initialisée.</text>
</svg>

---

## inc(10) : étape 6 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<rect x="6" y="306" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="8" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#f2a93b" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">?</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">var, non initialisée</text>
<text x="418" y="108" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<text x="418" y="126" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp-4]</text>
<text x="658" y="117" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="162" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="418" y="180" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp]</text>
<text x="658" y="171" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="216" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="418" y="234" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+4]</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="270" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="418" y="288" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+8]</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="243" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<polyline points="326,88 316,88 316,242 326,242" fill="none" stroke="#b0700e" stroke-width="3"/>
<text x="308" y="165" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#b0700e" transform="rotate(-90 308 165)">frame de inc</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">mov eax, [ebp+8]</text>
<rect x="775" y="56" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">10</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE8</text>
<rect x="775" y="140" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE4</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Lecture de l'argument : la case</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">[ebp+8] contient 10, copié dans eax.</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">On lit un argument par un décalage</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">positif par rapport à ebp.</text>
</svg>

---

## inc(10) : étape 7 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<rect x="6" y="329" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="8" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#f2a93b" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">?</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">var, non initialisée</text>
<text x="418" y="108" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<text x="418" y="126" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp-4]</text>
<text x="658" y="117" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="162" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="418" y="180" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp]</text>
<text x="658" y="171" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="216" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="418" y="234" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+4]</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="270" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="418" y="288" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+8]</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<polyline points="326,88 316,88 316,242 326,242" fill="none" stroke="#b0700e" stroke-width="3"/>
<text x="308" y="165" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#b0700e" transform="rotate(-90 308 165)">frame de inc</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">add eax, 1</text>
<rect x="775" y="56" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">11</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE8</text>
<rect x="775" y="140" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE4</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Le calcul arg + 1 se fait dans le</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">registre : eax vaut maintenant 11. La</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">pile ne change pas.</text>
</svg>

---

## inc(10) : étape 8 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<rect x="6" y="352" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="8" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#f2a93b" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">11</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">var</text>
<text x="418" y="108" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<text x="418" y="126" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp-4]</text>
<text x="658" y="117" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="162" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="418" y="180" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp]</text>
<text x="658" y="171" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="216" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="418" y="234" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+4]</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="270" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="418" y="288" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+8]</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="81" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<polyline points="326,88 316,88 316,242 326,242" fill="none" stroke="#b0700e" stroke-width="3"/>
<text x="308" y="165" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#b0700e" transform="rotate(-90 308 165)">frame de inc</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">mov [ebp-4], eax</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">11</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE8</text>
<rect x="775" y="140" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE4</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Le résultat est rangé dans la</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">variable locale : var = arg + 1. On</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">atteint une variable locale par un</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">décalage négatif par rapport à ebp.</text>
</svg>

---

## inc(10) : étape 9 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<rect x="6" y="375" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="8" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#f2a93b" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">11</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">var</text>
<text x="418" y="108" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<text x="418" y="126" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp-4]</text>
<text x="658" y="117" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="162" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="418" y="180" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp]</text>
<text x="658" y="171" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="216" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="418" y="234" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+4]</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="270" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="418" y="288" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+8]</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="81" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<polyline points="326,88 316,88 316,242 326,242" fill="none" stroke="#b0700e" stroke-width="3"/>
<text x="308" y="165" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#b0700e" transform="rotate(-90 308 165)">frame de inc</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">mov eax, [ebp-4]</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">11</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE8</text>
<rect x="775" y="140" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE4</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">return var : la valeur de retour doit</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">être dans eax. Il contenait déjà 11 :</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">sans optimisation, le compilateur</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">traduit ligne à ligne, d'où cet</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">aller-retour inutile.</text>
</svg>

---

## inc(10) : étape 10 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<rect x="6" y="398" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="8" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">11</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="108" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<text x="418" y="126" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp-4]</text>
<rect x="428" y="138" width="220" height="54" fill="#0c3542" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">ebp de main</text>
<text x="418" y="162" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<text x="418" y="180" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp]</text>
<text x="658" y="159" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<text x="658" y="180" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="216" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="418" y="234" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+4]</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="270" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="418" y="288" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">[ebp+8]</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<polyline points="326,142 316,142 316,242 326,242" fill="none" stroke="#b0700e" stroke-width="3"/>
<text x="308" y="192" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#b0700e" transform="rotate(-90 308 192)">frame de inc</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">mov esp, ebp</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">11</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FE8</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FE8</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Épilogue, première moitié : esp</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">revient sur ebp, la variable locale</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">est libérée. Le 11 reste en mémoire,</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">mais il n'appartient plus à personne</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">: le prochain push l'écrasera.</text>
</svg>

<!--
D'où les variables locales non initialisées qui contiennent « n'importe quoi » : les restes d'un appel précédent.
-->

---

## inc(10) : étape 11 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<rect x="6" y="421" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="8" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">11</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="116" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<rect x="428" y="138" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="170" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<rect x="428" y="192" width="220" height="54" fill="#3d5f68" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#f3f5f2">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#f3f5f2">adresse de retour</text>
<text x="418" y="224" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<text x="658" y="225" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<text x="658" y="333" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="135" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">pop ebp</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">11</text>
<rect x="775" y="98" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FF4</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FEC</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Épilogue, seconde moitié : pop ebp</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">dépile l'ancien ebp. main retrouve le</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">repère de sa frame, celle de inc</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">n'existe plus.</text>
</svg>

---

## inc(10) : étape 12 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  esp, 4</text>
<text x="8" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<rect x="6" y="444" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">11</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="116" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<rect x="428" y="138" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="170" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<rect x="428" y="192" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="224" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<rect x="428" y="246" width="220" height="54" fill="#fdf1dd" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">l'argument</text>
<text x="418" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<text x="658" y="279" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<text x="658" y="333" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<rect x="425" y="189" width="226" height="60" fill="none" stroke="#c0392b" stroke-width="4"/>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">retn</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">11</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FF4</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FF0</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">retn dépile l'adresse de retour dans</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">eip : l'exécution reprend dans main,</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">juste après le call. Il reste</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">l'argument sur la pile.</text>
</svg>

---

## inc(10) : étape 13 / 13

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="290" height="500" fill="#0c3542"/>
<text x="14" y="24" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">main:</text>
<text x="62" y="47" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="70" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="93" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push 10</text>
<text x="62" y="116" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">call inc</text>
<rect x="6" y="122" width="278" height="23" fill="#f2a93b"/>
<text x="62" y="139" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">add  esp, 4</text>
<text x="62" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">xor  eax, eax</text>
<text x="8" y="162" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:15px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="62" y="185" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="208" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<text x="14" y="231" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f2a93b">inc:</text>
<text x="62" y="254" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ebp</text>
<text x="62" y="277" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  ebp, esp</text>
<text x="62" y="300" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">push ecx</text>
<text x="62" y="323" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp+8]</text>
<text x="62" y="346" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">add  eax, 1</text>
<text x="62" y="369" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  [ebp-4], eax</text>
<text x="62" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  eax, [ebp-4]</text>
<text x="62" y="415" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">mov  esp, ebp</text>
<text x="62" y="438" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">pop  ebp</text>
<text x="62" y="461" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px" fill="#f3f5f2">retn</text>
<rect x="14" y="477" width="12" height="12" fill="#f2a93b"/>
<text x="32" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">exécutée</text>
<text x="104" y="488" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:12px;font-weight:700" fill="#f2a93b">eip▸</text>
<text x="140" y="488" style="font-family:InterVar,sans-serif;font-size:12px" fill="#f3f5f2">la suivante</text>
<text x="538" y="18" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses basses</text>
<text x="538" y="430" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:14px" fill="#5f6f75">adresses hautes</text>
<rect x="428" y="30" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="418" y="62" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE0</text>
<rect x="428" y="84" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="110" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">11</text>
<text x="538" y="128" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="116" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE4</text>
<rect x="428" y="138" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="164" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">0x0FF4</text>
<text x="538" y="182" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="170" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FE8</text>
<rect x="428" y="192" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="218" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">→ add esp, 4</text>
<text x="538" y="236" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="224" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FEC</text>
<rect x="428" y="246" width="220" height="54" fill="#fff" stroke="#5f6f75" stroke-width="1.5" stroke-dasharray="6 5"/>
<text x="538" y="272" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-style:italic" fill="#9aa8ad">10</text>
<text x="538" y="290" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#9aa8ad">reste en mémoire</text>
<text x="418" y="278" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF0</text>
<rect x="428" y="300" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="326" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="344" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">ebp sauvegardé par main</text>
<text x="418" y="332" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF4</text>
<text x="658" y="321" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">← ebp</text>
<text x="658" y="342" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">← esp</text>
<rect x="428" y="354" width="220" height="54" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="538" y="380" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">…</text>
<text x="538" y="398" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:12.5px" fill="#0c3542">adresse de retour de main</text>
<text x="418" y="386" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x0FF8</text>
<text x="775" y="34" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">add esp, 4</text>
<rect x="775" y="56" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="80" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">eax</text>
<text x="1106" y="80" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">11</text>
<rect x="775" y="98" width="345" height="36" fill="#e7eef0"/>
<text x="789" y="122" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">ebp</text>
<text x="1106" y="122" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px" fill="#0c3542">0x0FF4</text>
<rect x="775" y="140" width="345" height="36" fill="#fdf1dd" stroke="#b0700e" stroke-width="2.5"/>
<text x="789" y="164" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">esp</text>
<text x="1106" y="164" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x0FF4</text>
<text x="775" y="214" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">Convention cdecl : c'est l'appelant</text>
<text x="775" y="241" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">qui retire l'argument, en ajoutant 4</text>
<text x="775" y="268" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">à esp. La pile est revenue exactement</text>
<text x="775" y="295" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">à son état de départ, et le résultat</text>
<text x="775" y="322" style="font-family:InterVar,sans-serif;font-size:18px" fill="#0c3542">de inc(10) est dans eax : 11.</text>
</svg>

<!--
Question finale : que change stdcall ? → c'est inc qui nettoierait, avec retn 4, et main n'aurait pas de add esp, 4. Ensuite xor eax, eax écrase le 11 : main n'utilise pas le résultat et renvoie 0.
-->

---

<!-- _class: chapitre -->

### 02

# Le cycle du processeur

<!--
Objectif : comprendre que le processeur ne fait que lire des octets à l'adresse eip, les décoder et les exécuter.
-->

---

## Le processeur : départ

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="292" y="51" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="78" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<rect x="0" y="124" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x1000</text>
<rect x="420" y="150" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">—</text>
<rect x="420" y="244" width="200" height="92" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">—</text>
<rect x="670" y="170" width="200" height="166" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Au départ</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Le programme est en mémoire : une suite d'octets, rien d'autre. Le registre eip contient l'adresse de la</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">prochaine instruction. Le processeur répète sans fin le même cycle : lire, décoder, exécuter.</text>
</svg>

<!--
Modèle volontairement simplifié : un vrai processeur x86 traite plusieurs instructions à la fois (pipeline, exécution dans le désordre), les découpe en micro-opérations et garde les octets en cache. Mais vu de l'extérieur, tout se passe comme ici : c'est le modèle à avoir en tête pour lire de l'assembleur. Colonne de gauche : la mémoire ne contient pas « mov eax, 5 », elle contient B8 05 00 00 00 ; la traduction n'apparaît qu'une fois l'instruction décodée.
-->

---

## Le processeur : étape 1 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="292" y="51" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="78" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<rect x="0" y="124" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#b0700e"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#b0700e"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x1000</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">B8 05 00 00 00 83 …</text>
<rect x="420" y="244" width="200" height="92" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">—</text>
<rect x="670" y="170" width="200" height="166" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Lire à 0x1000</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">eip vaut 0x1000 : le processeur lit un bloc d'octets à partir de cette adresse. Il ne sait pas encore où</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">s'arrête l'instruction : il lit plus que nécessaire (16 octets d'un coup sur un vrai processeur, 6 ici).</text>
</svg>

---

## Le processeur : étape 2 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="292" y="97" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="124" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#b0700e"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">0x1005</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">B8 05 00 00 00</text>
<rect x="420" y="244" width="200" height="92" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">mov eax, 5</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">B8 : + 4 octets de constante</text>
<rect x="670" y="170" width="200" height="166" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Décoder : 5 octets</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Le premier octet, B8, annonce : « copier dans eax une constante de 32 bits ». La constante occupe les 4 octets</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">suivants, 05 00 00 00, qui valent 5 en little-endian. L'instruction fait donc 5 octets : eip avance de 5 et</text>
<text x="0" y="476" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">désigne déjà la suivante (0x1005).</text>
</svg>

---

## Le processeur : étape 3 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="292" y="97" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="124" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#b0700e"/>
<polyline points="870,200 896,200" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#b0700e"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x1005</text>
<rect x="420" y="150" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<rect x="420" y="244" width="200" height="92" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">mov eax, 5</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">B8 : + 4 octets de constante</text>
<rect x="670" y="170" width="200" height="166" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">copie de 5</text>
<rect x="910" y="164" width="190" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">5</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Exécuter mov eax, 5</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">La valeur 5 est copiée dans eax. Un mov ne touche pas aux drapeaux. Le cycle est terminé : le processeur</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">recommence, à l'adresse contenue dans eip.</text>
</svg>

<!--
Point clé : la longueur d'une instruction x86 n'est écrite nulle part. Le processeur la découvre en décodant, octet après octet : le premier octet (l'opcode) dit ce qui suit. Les octets lus en trop (83 …) ne sont pas perdus : ils serviront à l'instruction suivante.
-->

---

## Le processeur : étape 4 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="292" y="97" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="124" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#b0700e"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#b0700e"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x1005</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">83 C0 03 83 F8 08 …</text>
<rect x="420" y="244" width="200" height="92" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">—</text>
<rect x="670" y="170" width="200" height="166" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">5</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Lire à 0x1005</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">eip vaut 0x1005 : le processeur lit un bloc d'octets à partir de cette adresse. Il ne sait pas encore où</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">s'arrête l'instruction : il lit plus que nécessaire (16 octets d'un coup sur un vrai processeur, 6 ici).</text>
</svg>

---

## Le processeur : étape 5 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="292" y="143" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#b0700e"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">0x1008</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">83 C0 03</text>
<rect x="420" y="244" width="200" height="92" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">add eax, 3</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">83 + C0 : + 1 octet de constante</text>
<rect x="670" y="170" width="200" height="166" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">5</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">?</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Décoder : 3 octets</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">83 annonce : « opération entre un registre et une constante de 8 bits », sans dire laquelle. Il faut lire</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">l'octet suivant, C0, pour savoir que c'est une addition sur eax. Reste la constante, sur 1 octet : 03.</text>
<text x="0" y="476" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">L'instruction fait donc 3 octets : eip avance de 3 et désigne déjà la suivante (0x1008).</text>
</svg>

---

## Le processeur : étape 6 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="292" y="143" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#b0700e"/>
<polyline points="870,200 896,200" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#b0700e"/>
<polyline points="870,290 896,290" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#b0700e"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x1008</text>
<rect x="420" y="150" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">83 C0 03</text>
<rect x="420" y="244" width="200" height="92" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">add eax, 3</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">83 + C0 : + 1 octet de constante</text>
<rect x="670" y="170" width="200" height="166" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">5 + 3 = 8</text>
<rect x="910" y="164" width="190" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">8</text>
<rect x="910" y="254" width="190" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">0</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Exécuter add eax, 3</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">L'unité de calcul additionne 5 et 3. Le résultat, 8, remplace eax, et les drapeaux sont mis à jour : le résultat</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">n'est pas nul, donc ZF vaut 0.</text>
</svg>

<!--
C0 est l'octet « ModR/M » : il précise l'opération (ici add) et l'opérande (ici eax). Pour d'autres valeurs, il annonce encore des octets supplémentaires (un déplacement pour un accès mémoire). C'est pour cela que la longueur ne se connaît qu'au fil du décodage.
-->

---

## Le processeur : étape 7 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="292" y="143" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#b0700e"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#b0700e"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x1008</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">83 F8 08 74 03 31 …</text>
<rect x="420" y="244" width="200" height="92" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">—</text>
<rect x="670" y="170" width="200" height="166" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">8</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Lire à 0x1008</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">eip vaut 0x1008 : le processeur lit un bloc d'octets à partir de cette adresse. Il ne sait pas encore où</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">s'arrête l'instruction : il lit plus que nécessaire (16 octets d'un coup sur un vrai processeur, 6 ici).</text>
</svg>

---

## Le processeur : étape 8 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="74" y="160" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">cmp eax, 8</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<text x="292" y="189" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#b0700e"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">0x100B</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">83 F8 08</text>
<rect x="420" y="244" width="200" height="92" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">cmp eax, 8</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">83 + F8 : + 1 octet de constante</text>
<rect x="670" y="170" width="200" height="166" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">8</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Décoder : 3 octets</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">Encore 83 : même forme que l'instruction précédente. Cette fois, l'octet F8 indique une comparaison avec eax. La</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">constante, sur 1 octet, vaut 08. L'instruction fait donc 3 octets : eip avance de 3 et désigne déjà la suivante</text>
<text x="0" y="476" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">(0x100B).</text>
</svg>

---

## Le processeur : étape 9 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="74" y="160" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">cmp eax, 8</text>
<rect x="0" y="170" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<text x="292" y="189" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#b0700e"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#b0700e"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x100B</text>
<rect x="420" y="150" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">83 F8 08</text>
<rect x="420" y="244" width="200" height="92" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">cmp eax, 8</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">83 + F8 : + 1 octet de constante</text>
<rect x="670" y="170" width="200" height="166" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">8 − 8 = 0</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">8</text>
<rect x="910" y="254" width="190" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">1</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Exécuter cmp eax, 8</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">cmp est une soustraction dont on jette le résultat : eax ne change pas. Seuls les drapeaux comptent : 8 − 8 = 0,</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">le résultat est nul, donc ZF passe à 1. Les deux valeurs étaient égales.</text>
</svg>

---

## Le processeur : étape 10 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="74" y="160" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">cmp eax, 8</text>
<rect x="0" y="170" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<text x="292" y="189" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#b0700e"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#b0700e"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#b0700e">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">0x100B</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">74 03 31 C0 90 C3 …</text>
<rect x="420" y="244" width="200" height="92" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">—</text>
<rect x="670" y="170" width="200" height="166" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">8</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">1</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Lire à 0x100B</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">eip vaut 0x100B : le processeur lit un bloc d'octets à partir de cette adresse. Il ne sait pas encore où</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">s'arrête l'instruction : il lit plus que nécessaire (16 octets d'un coup sur un vrai processeur, 6 ici).</text>
</svg>

---

## Le processeur : étape 11 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="74" y="160" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">cmp eax, 8</text>
<rect x="0" y="170" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<text x="74" y="206" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">je 0x1010</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">31 C0</text>
<text x="292" y="235" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">90</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#b0700e"/>
<polyline points="620,290 656,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#d6dfe1"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#d6dfe1"/>
<rect x="420" y="60" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">0x100D</text>
<rect x="420" y="150" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">74 03</text>
<rect x="420" y="244" width="200" height="92" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#b0700e">je 0x1010</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">74 : + 1 octet de distance</text>
<rect x="670" y="170" width="200" height="166" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">—</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">8</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">1</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Décoder : 2 octets</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">74 annonce le saut conditionnel je (« sauter si ZF vaut 1 »), suivi de la distance du saut sur 1 octet : 03,</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">comptée depuis l'instruction suivante, soit 0x100D + 3 = 0x1010. L'instruction fait donc 2 octets : eip avance</text>
<text x="0" y="476" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">de 2 et désigne déjà la suivante (0x100D).</text>
</svg>

---

## Le processeur : étape 12 / 12

<svg viewBox="0 0 1120 500" width="1120" height="500" xmlns="http://www.w3.org/2000/svg">
<text x="0" y="20" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Mémoire</text>
<rect x="0" y="32" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1000</text>
<text x="74" y="51" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">B8 05 00 00 00</text>
<text x="74" y="68" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">mov eax, 5</text>
<rect x="0" y="78" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1005</text>
<text x="74" y="97" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 C0 03</text>
<text x="74" y="114" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">add eax, 3</text>
<rect x="0" y="124" width="300" height="42" fill="#e7eef0" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1008</text>
<text x="74" y="143" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">83 F8 08</text>
<text x="74" y="160" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#3d5f68">cmp eax, 8</text>
<rect x="0" y="170" width="300" height="42" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="10" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100B</text>
<text x="74" y="189" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">74 03</text>
<text x="74" y="206" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#b0700e">je 0x1010</text>
<rect x="0" y="216" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100D</text>
<text x="74" y="235" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#9aa8ad">31 C0</text>
<text x="74" y="252" style="font-family:InterVar,sans-serif;font-size:12.5px;font-style:italic" fill="#9aa8ad">jamais lu</text>
<rect x="0" y="262" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x100F</text>
<text x="74" y="281" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#9aa8ad">90</text>
<text x="74" y="298" style="font-family:InterVar,sans-serif;font-size:12.5px;font-style:italic" fill="#9aa8ad">jamais lu</text>
<rect x="0" y="308" width="300" height="42" fill="#fff" stroke="#d6dfe1" stroke-width="1.5"/>
<text x="10" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:13px" fill="#5f6f75">0x1010</text>
<text x="74" y="327" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:16px;font-weight:700" fill="#0c3542">C3</text>
<text x="292" y="327" text-anchor="end" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:14px;font-weight:700" fill="#b0700e">◂ eip</text>
<polyline points="400,96 316,96" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="304,96 318,88 318,104" fill="#d6dfe1"/>
<text x="352" y="84" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">adresse</text>
<polyline points="304,186 388,186" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="400,186 386,178 386,194" fill="#d6dfe1"/>
<text x="352" y="174" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets</text>
<rect x="400" y="0" width="720" height="356" fill="#fff" stroke="#0c3542" stroke-width="2"/>
<text x="416" y="27" style="font-family:Jost,sans-serif;font-weight:600;font-size:20px" fill="#0c3542">Processeur</text>
<rect x="760" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="814" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">1 · Lire</text>
<rect x="876" y="9" width="108" height="28" rx="14" fill="#e7eef0"/>
<text x="930" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#5f6f75">2 · Décoder</text>
<rect x="992" y="9" width="108" height="28" rx="14" fill="#f2a93b"/>
<text x="1046" y="28" text-anchor="middle" style="font-family:Jost,sans-serif;font-weight:600;font-size:15px" fill="#0c3542">3 · Exécuter</text>
<polyline points="520,222 520,232" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="520,244 512,230 528,230" fill="#d6dfe1"/>
<polyline points="620,290 656,290" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="668,290 654,282 654,298" fill="#b0700e"/>
<polyline points="870,200 896,200" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,200 894,192 894,208" fill="#d6dfe1"/>
<polyline points="870,290 896,290" fill="none" stroke="#d6dfe1" stroke-width="4" stroke-linejoin="round"/><polygon points="908,290 894,282 894,298" fill="#d6dfe1"/>
<polyline points="770,170 770,96 634,96" fill="none" stroke="#b0700e" stroke-width="4" stroke-linejoin="round"/><polygon points="622,96 636,88 636,104" fill="#b0700e"/>
<rect x="420" y="60" width="200" height="72" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="430" y="79" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eip : prochaine instruction</text>
<text x="520" y="113" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#b0700e">0x1010</text>
<rect x="420" y="150" width="200" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="169" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">octets lus</text>
<text x="520" y="203" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#0c3542">74 03</text>
<rect x="420" y="244" width="200" height="92" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="430" y="263" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">décodeur</text>
<text x="520" y="298" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:18px;font-weight:700" fill="#0c3542">je 0x1010</text>
<text x="520" y="324" text-anchor="middle" style="font-family:InterVar,sans-serif;font-size:13px" fill="#0c3542">74 : + 1 octet de distance</text>
<rect x="670" y="170" width="200" height="166" fill="#fdf1dd" stroke="#b0700e" stroke-width="3"/>
<text x="680" y="189" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">unité de calcul</text>
<text x="770" y="270" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:17px;font-weight:700" fill="#b0700e">0x100D + 3</text>
<rect x="910" y="164" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="183" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">eax</text>
<text x="1005" y="217" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">8</text>
<rect x="910" y="254" width="190" height="72" fill="#e7eef0" stroke="#0c3542" stroke-width="1.5"/>
<text x="920" y="273" style="font-family:InterVar,sans-serif;font-size:13px" fill="#5f6f75">drapeau ZF</text>
<text x="1005" y="307" text-anchor="middle" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:22px;font-weight:700" fill="#0c3542">1</text>
<text x="0" y="392" style="font-family:'JetBrains Mono',monospace;font-variant-ligatures:none;font-size:20px;font-weight:700" fill="#0c3542">Exécuter je 0x1010</text>
<text x="0" y="422" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">ZF vaut 1 : le saut est pris. Sauter, c'est simplement écrire dans eip, qui passe à 0x1010. Les octets 31 C0 et</text>
<text x="0" y="449" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">90 ont peut-être été lus dans le bloc, mais ne seront jamais décodés : le processeur ne saura même pas que</text>
<text x="0" y="476" style="font-family:InterVar,sans-serif;font-size:19px" fill="#0c3542">c'était xor eax, eax.</text>
</svg>

<!--
Conclusion : un if, c'est un cmp qui positionne ZF et un saut qui choisit la valeur de eip. Si eax avait valu autre chose que 8, ZF serait resté à 0, eip à 0x100D, et xor eax, eax aurait été exécuté. Prendre le contrôle de eip, c'est prendre le contrôle du programme.
-->
