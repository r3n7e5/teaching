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
    if command -v VBoxManage &>/dev/null; then VBOXMANAGE=VBoxManage
    elif [[ -x "/c/Program Files/Oracle/VirtualBox/VBoxManage.exe" ]]; then VBOXMANAGE="/c/Program Files/Oracle/VirtualBox/VBoxManage.exe"
    else echo "VBoxManage introuvable : définir VBOXMANAGE." >&2; exit 1; fi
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
  2. scp -r vm exploit@<adresse>:/tmp/
  3. ssh exploit@<adresse>   puis   unset HISTFILE; sudo bash /tmp/vm/prepare-vm.sh <gw|srv|client>
Puis : quelques « ssh exploit@192.168.56.x » (pour « last »), éteindre, et : $0 exporter
EOF
}

exporter() {
    local sortie=${1:-valtorine-linux1.ova}
    for vm in "${VMS[@]}"; do
        existe "$vm" || { echo "« $vm » manquante." >&2; exit 1; }
        allumee "$vm" && { echo "Éteindre d'abord « $vm »." >&2; exit 1; }
    done
    vbox export "${VMS[@]}" -o "$sortie" --options manifest
    ls -lh "$sortie"
}

case ${1:-} in
    cloner)   shift; cloner "$@" ;;
    exporter) shift; exporter "$@" ;;
    *) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
