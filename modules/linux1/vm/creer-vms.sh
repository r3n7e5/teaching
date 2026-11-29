#!/usr/bin/env bash
# creer-vms.sh — côté poste du formateur : clone la VM de base en gw, srv, client, puis exporte l'.ova.
#
#     ./creer-vms.sh cloner <vm-de-base> [vm…] # crée gw, srv, client, ou seulement celles indiquées (VM de base éteinte)
#     ./creer-vms.sh exporter [dossier] [vm…]  # un .ova par VM : valtorine-gw.ova, valtorine-srv.ova…
#     ./creer-vms.sh discard [vm…]            # disque en SSD + discard (fait par « cloner ») : fstrim rend la place
#     ./creer-vms.sh supprimer <vm…>          # supprime gw, srv ou client ET leur disque (confirmation demandée)
#
# Linux / macOS, ou Git Bash sous Windows. Variables facultatives :
#   VBOXMANAGE  chemin de VBoxManage (détecté sinon)
#   HOSTONLY    nom du réseau host-only (défaut : le premier listé, 192.168.56.1 attendu)
set -euo pipefail

VMS=(gw srv client)

if [[ -z ${VBOXMANAGE:-} ]]; then
    # PATH (Linux, macOS), puis emplacements Windows vus depuis Git Bash, MSYS/Cygwin ou WSL
    candidats=(VBoxManage vboxmanage VBoxManage.exe)
    if [[ -n ${VBOX_MSI_INSTALL_PATH:-} ]]; then
        candidats+=("$(cygpath -u "$VBOX_MSI_INSTALL_PATH" 2>/dev/null || echo "$VBOX_MSI_INSTALL_PATH")/VBoxManage.exe")
    fi
    for racine in /c /cygdrive/c /mnt/c; do
        candidats+=("$racine/Program Files/Oracle/VirtualBox/VBoxManage.exe")
    done
    candidats+=(/Applications/VirtualBox.app/Contents/MacOS/VBoxManage /usr/lib/virtualbox/VBoxManage)
    for c in "${candidats[@]}"; do
        if command -v "$c" &>/dev/null || [[ -x $c ]]; then VBOXMANAGE=$c; break; fi
    done
    if [[ -z ${VBOXMANAGE:-} ]]; then
        echo "VBoxManage introuvable. Indiquer son chemin, par exemple :" >&2
        echo '  VBOXMANAGE="/c/Program Files/Oracle/VirtualBox/VBoxManage.exe" ./creer-vms.sh cloner valtorine-base' >&2
        exit 1
    fi
fi
command -v "$VBOXMANAGE" &>/dev/null || [[ -x $VBOXMANAGE ]] || {
    echo "VBOXMANAGE=« $VBOXMANAGE » : fichier introuvable ou non exécutable." >&2
    echo "Sous WSL, le chemin commence par /mnt/c/ (pas /c/). Ou ne pas définir VBOXMANAGE : il est détecté seul." >&2
    exit 1; }
vbox() { "$VBOXMANAGE" "$@"; }
existe() { vbox list vms | tr -d '\r' | grep -qF -e "\"$1\" {" -e "{$1}"; }   # nom exact ou UUID
allumee() { vbox list runningvms | tr -d '\r' | grep -q "^\"$1\""; }

# Disque déclaré SSD + discard : chaque fstrim dans la VM rend la place libérée au poste (VDI seulement).
activer_discard() {
    local ligne ctl port dev disque
    ligne=$(vbox showvminfo "$1" --machinereadable | tr -d '\r' | grep -iE '^"[^"]+-[0-9]+-[0-9]+"=".*\.vdi"$' | head -n1)
    [[ -n $ligne ]] || { echo "  $1 : pas de disque VDI trouvé, discard non activé." >&2; return 0; }
    disque=${ligne#*=\"}; disque=${disque%\"}
    disque=$(printf '%s' "$disque" | sed 's/\\\\/\\/g')   # la sortie --machinereadable double les « \ »
    ligne=${ligne%%=*}; ligne=${ligne//\"/}            # SATA-0-0
    dev=${ligne##*-}; ligne=${ligne%-*}; port=${ligne##*-}; ctl=${ligne%-*}
    vbox storageattach "$1" --storagectl "$ctl" --port "$port" --device "$dev" \
        --type hdd --medium "$disque" --nonrotational on --discard on
    echo "  $1 : discard activé sur $disque"
}

cloner() {
    local base=${1:?Usage : $0 cloner <vm-de-base> [gw|srv|client…]}; shift
    (( $# )) || set -- "${VMS[@]}"
    for vm in "$@"; do
        [[ " ${VMS[*]} " == *" $vm "* ]] || { echo "« $vm » : nom attendu parmi ${VMS[*]}." >&2; exit 1; }
    done
    existe "$base" || {
        echo "VM « $base » introuvable. VM connues de VirtualBox :" >&2
        vbox list vms | tr -d '\r' >&2
        exit 1; }
    allumee "$base" && { echo "Éteindre d'abord « $base »." >&2; exit 1; }

    local hostonly=${HOSTONLY:-$(vbox list hostonlyifs | tr -d '\r' | sed -n 's/^Name: *//p' | head -n1)}
    [[ -n $hostonly ]] || { echo "Aucun réseau host-only : en créer un (192.168.56.1/24)." >&2; exit 1; }
    vbox list hostonlyifs | tr -d '\r' | grep -A3 "^Name: *$hostonly\$" | grep -q '192\.168\.56\.1$' \
        || echo "Attention : « $hostonly » n'est pas en 192.168.56.1, les adresses des TP ne colleront pas." >&2

    for vm in "$@"; do
        if existe "$vm"; then echo "« $vm » existe déjà : ignorée."; continue; fi
        echo "== $vm"
        vbox clonevm "$base" --name "$vm" --mode machine --register   # nouvelles adresses MAC par défaut
        vbox modifyvm "$vm" --groups "/valtorine" --memory 1024 --cpus 1 \
            --nic1 nat --nic2 hostonly --hostonlyadapter2 "$hostonly" \
            --cableconnected1 on --cableconnected2 on --nic3 none --nic4 none
        activer_discard "$vm"
    done
    cat <<EOF

Clones prêts. Pour chacun (un à la fois) :
  1. démarrer la VM, relever son adresse host-only provisoire : ip -br address
  2. scp -r vm valtorine@<adresse>:/tmp/
  3. ssh valtorine@<adresse>   puis   unset HISTFILE; sudo bash /tmp/vm/prepare-vm.sh <gw|srv|client>
Puis : quelques « ssh valtorine@192.168.56.x » (pour « last »), éteindre, et : $0 exporter
EOF
}

# Supprime des clones (VM + disques + snapshots). Limité à gw, srv, client : la VM de base est protégée.
supprimer() {
    (( $# )) || { echo "Usage : $0 supprimer <gw|srv|client…>" >&2; exit 1; }
    for vm in "$@"; do
        [[ " ${VMS[*]} " == *" $vm "* ]] || { echo "« $vm » : seules ${VMS[*]} peuvent être supprimées." >&2; exit 1; }
        existe "$vm" || { echo "« $vm » n'existe pas." >&2; exit 1; }
        allumee "$vm" && { echo "Éteindre d'abord « $vm »." >&2; exit 1; }
    done
    local reponse
    read -r -p "Supprimer définitivement $* (VM, disques et snapshots) ? Taper « oui » : " reponse
    [[ $reponse == oui ]] || { echo "Annulé."; exit 1; }
    for vm in "$@"; do
        vbox unregistervm "$vm" --delete
        echo "« $vm » supprimée."
    done
}

# Un fichier par VM : valtorine-<vm>.ova (distribution séparée, < 4 Go pour les clés en FAT32).
exporter() {
    local dossier=${1:-.}; shift || true
    # Chemin Windows (C:\…) donné sous WSL : le convertir en /mnt/c/…
    if [[ $dossier =~ ^[A-Za-z]:[\\/] ]] && command -v wslpath &>/dev/null; then dossier=$(wslpath -u "$dossier"); fi
    (( $# )) || set -- "${VMS[@]}"
    mkdir -p "$dossier"
    for vm in "$@"; do
        existe "$vm" || { echo "« $vm » manquante." >&2; exit 1; }
        allumee "$vm" && { echo "Éteindre d'abord « $vm »." >&2; exit 1; }
    done
    if [[ $VBOXMANAGE == *.exe ]] && command -v wslpath &>/dev/null; then
        dossier=$(realpath -m "$dossier")
        [[ $dossier == /mnt/* ]] || echo "Attention : écrire les .ova dans le disque Linux de WSL est lent ; préférer /mnt/c/…" >&2
    fi
    for vm in "$@"; do
        local sortie="$dossier/valtorine-$vm.ova" cible
        cible=$sortie
        # WSL : VBoxManage.exe est un programme Windows, il lui faut un chemin Windows
        # (wslpath n'accepte qu'un chemin existant : on convertit le dossier, pas le futur fichier)
        [[ $VBOXMANAGE == *.exe ]] && command -v wslpath &>/dev/null && cible="$(wslpath -w "$dossier")\\valtorine-$vm.ova"
        [[ -e $sortie ]] && { echo "$sortie existe déjà : le supprimer d'abord." >&2; exit 1; }
        echo "== $vm"
        vbox export "$vm" -o "$cible" --options manifest
        ls -lh "$sortie"
    done
}

case ${1:-} in
    cloner)   shift; cloner "$@" ;;
    exporter) shift; exporter "$@" ;;
    supprimer) shift; supprimer "$@" ;;
    discard)  shift; (( $# )) || set -- "${VMS[@]}"
              for vm in "$@"; do
                  allumee "$vm" && { echo "Éteindre d'abord « $vm »." >&2; exit 1; }
                  activer_discard "$vm"; done ;;
    *) sed -n '2,/^set /p' "$0" | grep '^#' | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
