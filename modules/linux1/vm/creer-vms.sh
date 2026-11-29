#!/usr/bin/env bash
# creer-vms.sh — côté poste du formateur : clone la VM de base en gw, srv, client, puis exporte l'.ova.
#
#     ./creer-vms.sh cloner <vm-de-base>      # crée gw, srv, client (clones intégraux, VM de base éteinte)
#     ./creer-vms.sh exporter [fichier.ova]   # exporte gw + srv + client (défaut : valtorine-linux1.ova)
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
vbox() { "$VBOXMANAGE" "$@"; }
existe() { vbox showvminfo "$1" &>/dev/null; }
allumee() { vbox list runningvms | tr -d '\r' | grep -q "^\"$1\""; }

cloner() {
    local base=${1:?Usage : $0 cloner <vm-de-base>}
    existe "$base" || { echo "VM « $base » introuvable." >&2; exit 1; }
    allumee "$base" && { echo "Éteindre d'abord « $base »." >&2; exit 1; }

    local hostonly=${HOSTONLY:-$(vbox list hostonlyifs | tr -d '\r' | sed -n 's/^Name: *//p' | head -n1)}
    [[ -n $hostonly ]] || { echo "Aucun réseau host-only : en créer un (192.168.56.1/24)." >&2; exit 1; }
    vbox list hostonlyifs | tr -d '\r' | grep -A3 "^Name: *$hostonly\$" | grep -q '192\.168\.56\.1$' \
        || echo "Attention : « $hostonly » n'est pas en 192.168.56.1, les adresses des TP ne colleront pas." >&2

    for vm in "${VMS[@]}"; do
        if existe "$vm"; then echo "« $vm » existe déjà : ignorée."; continue; fi
        echo "== $vm"
        vbox clonevm "$base" --name "$vm" --mode machine --register   # nouvelles adresses MAC par défaut
        vbox modifyvm "$vm" --groups "/valtorine" --memory 1024 --cpus 1 \
            --nic1 nat --nic2 hostonly --hostonlyadapter2 "$hostonly" \
            --cableconnected1 on --cableconnected2 on --nic3 none --nic4 none
    done
    cat <<EOF

Clones prêts. Pour chacun (un à la fois) :
  1. démarrer la VM, relever son adresse host-only provisoire : ip -br address
  2. scp -r vm valtorine@<adresse>:/tmp/
  3. ssh valtorine@<adresse>   puis   unset HISTFILE; sudo bash /tmp/vm/prepare-vm.sh <gw|srv|client>
Puis : quelques « ssh valtorine@192.168.56.x » (pour « last »), éteindre, et : $0 exporter
EOF
}

exporter() {
    local sortie=${1:-valtorine-linux1.ova}
    for vm in "${VMS[@]}"; do
        existe "$vm" || { echo "« $vm » manquante." >&2; exit 1; }
        allumee "$vm" && { echo "Éteindre d'abord « $vm »." >&2; exit 1; }
    done
    local cible=$sortie
    if [[ $VBOXMANAGE == *.exe ]] && command -v wslpath &>/dev/null; then
        # WSL : VBoxManage.exe est un programme Windows, il lui faut un chemin Windows
        sortie=$(realpath -m "$sortie")
        [[ $sortie == /mnt/* ]] || echo "Attention : écrire l'.ova dans le disque Linux de WSL est lent ; préférer /mnt/c/…" >&2
        cible=$(wslpath -w "$sortie")
    fi
    vbox export "${VMS[@]}" -o "$cible" --options manifest
    ls -lh "$sortie"
}

case ${1:-} in
    cloner)   shift; cloner "$@" ;;
    exporter) shift; exporter "$@" ;;
    *) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
