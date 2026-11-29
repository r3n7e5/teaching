#!/usr/bin/env bash
# prepare-vm.sh — met un clone de la VM de base dans l'état de départ du TP1 (Linux 1).
#
# À lancer en root dans le clone, depuis une copie du dossier vm/ (avec prepare-srv.sh à côté) :
#     unset HISTFILE                          # sinon cette commande finit dans l'historique de valtorine
#     sudo bash /tmp/vm/prepare-vm.sh srv     # gw | srv | client
#
# Ce que fait le script :
#   nom d'hôte, netplan (NAT en DHCP + host-only fixe), paquets, compte valtorine dans sudo,
#   SSH par mot de passe actif, root verrouillé, nouveaux machine-id et clés d'hôte SSH (clones),
#   traces du prestataire sur srv (prepare-srv.sh), effacement des traces de la préparation, redémarrage.
#
# Options (variables d'environnement) :
#   PAS_DE_REBOOT=1   ne pas redémarrer à la fin
#   GARDER_CLES=1     ne pas vider ~valtorine/.ssh/authorized_keys (clé du formateur ajoutée pour la préparation)
set -euo pipefail

ROLE=${1:-}
case "$ROLE" in
    gw)     OCTET=10 ;;
    srv)    OCTET=20 ;;
    client) OCTET=30 ;;
    *) echo "Usage : sudo bash $0 gw|srv|client" >&2; exit 1 ;;
esac
[[ $EUID -eq 0 ]] || { echo "À lancer en root (sudo)." >&2; exit 1; }

ICI=$(dirname "$(readlink -f "$0")")
IF_NAT=enp0s3          # carte 1 VirtualBox (NAT)
IF_ADMIN=enp0s8        # carte 2 VirtualBox (host-only)
ADMIN_IP="192.168.56.${OCTET}/24"
PAQUETS=(openssh-server python3 curl unattended-upgrades acl)
OUTILS=(less nano vim man-db bash-completion iputils-ping traceroute dnsutils tcpdump nftables)

etape() { printf '\n== %s\n' "$*"; }

etape "Vérifications"
for i in "$IF_NAT" "$IF_ADMIN"; do
    ip link show "$i" &>/dev/null || {
        echo "Interface $i absente. Cartes vues :" >&2; ip -br link >&2
        echo "Vérifier les cartes 1 (NAT) et 2 (host-only) de la VM." >&2; exit 1; }
done
[[ $ROLE != srv || -f "$ICI/prepare-srv.sh" ]] || { echo "prepare-srv.sh introuvable dans $ICI" >&2; exit 1; }

etape "Nom d'hôte : $ROLE"
hostnamectl set-hostname "$ROLE"
if grep -q '^127\.0\.1\.1' /etc/hosts; then
    sed -i -E "s/^127\.0\.1\.1.*/127.0.1.1\t$ROLE/" /etc/hosts
else
    printf '127.0.1.1\t%s\n' "$ROLE" >> /etc/hosts
fi
timedatectl set-timezone Europe/Paris || true

etape "Paquets"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q "${PAQUETS[@]}" "${OUTILS[@]}"
apt-get clean

etape "Réseau : $IF_NAT en DHCP, $IF_ADMIN en $ADMIN_IP (appliqué au redémarrage)"
# cloud-init ne doit plus réécrire le réseau ni les clés SSH
[[ -d /etc/cloud ]] && touch /etc/cloud/cloud-init.disabled
rm -f /etc/netplan/*.yaml
cat > /etc/netplan/50-valtorine.yaml <<EOF
network:
  version: 2
  ethernets:
    $IF_NAT:
      dhcp4: true
    $IF_ADMIN:
      dhcp4: false
      addresses: [$ADMIN_IP]
EOF
chmod 0600 /etc/netplan/50-valtorine.yaml
netplan generate

etape "Compte valtorine"
if ! id valtorine &>/dev/null; then
    useradd --create-home --shell /bin/bash --comment "Compte partage Valtorine" valtorine
    echo "Mot de passe du compte partagé valtorine :"
    passwd valtorine
fi
usermod -aG sudo valtorine
passwd -l root >/dev/null

etape "SSH : authentification par mot de passe active (point de départ du TP)"
for f in /etc/ssh/sshd_config.d/*.conf; do
    [[ -e $f ]] && grep -qi '^\s*PasswordAuthentication' "$f" && rm -f "$f"
done
if [[ -z ${GARDER_CLES:-} ]]; then
    install -d -m 0700 -o valtorine -g valtorine /home/valtorine/.ssh
    : > /home/valtorine/.ssh/authorized_keys
    chown valtorine:valtorine /home/valtorine/.ssh/authorized_keys
    chmod 0600 /home/valtorine/.ssh/authorized_keys
fi

etape "Identité de la machine (indispensable pour des clones)"
rm -f /etc/machine-id /var/lib/dbus/machine-id
systemd-machine-id-setup
rm -f /etc/ssh/ssh_host_*
ssh-keygen -A
systemctl enable ssh.socket 2>/dev/null || systemctl enable ssh

if [[ $ROLE == srv ]]; then
    etape "Traces du prestataire"
    bash "$ICI/prepare-srv.sh"
fi

etape "Effacement des traces de la préparation"
# Les connexions (wtmp, donc « last ») sont conservées : le TP les exploite.
journalctl --rotate >/dev/null 2>&1 || true
journalctl --vacuum-time=1s >/dev/null 2>&1 || true
for f in /var/log/auth.log /var/log/syslog /var/log/btmp; do [[ -f $f ]] && : > "$f"; done
rm -f /var/log/cloud-init*.log /home/valtorine/.bash_history /root/.bash_history /home/valtorine/.lesshst
[[ $ICI == /tmp/* ]] && rm -rf "$ICI"
# Rend au poste la place libérée (paquets téléchargés…) : effectif si le disque a « discard » (creer-vms.sh)
fstrim -av || true

etape "Contrôle"
sshd -T 2>/dev/null | grep -E '^passwordauthentication' || true
id valtorine
[[ $ROLE == srv ]] && { systemctl is-enabled presta-debug.service sync-presta.timer || true; }
echo
echo "VM $ROLE prête. Après le redémarrage : ssh valtorine@192.168.56.${OCTET}"
echo "Rappel : vous connecter 3 ou 4 fois en valtorine depuis le poste (sortie de « last »), puis éteindre."

if [[ -z ${PAS_DE_REBOOT:-} ]]; then
    read -r -t 120 -p "Entrée pour redémarrer (automatique dans 2 minutes)… " || true
    echo; systemctl reboot
fi
