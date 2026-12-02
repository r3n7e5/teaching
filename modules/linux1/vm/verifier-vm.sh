#!/usr/bin/env bash
# verifier-vm.sh — contrôle une VM préparée par prepare-vm.sh (Linux 1, TP1). Ne modifie rien,
# sauf le test SSH (--ssh) qui ajoute puis retire un fichier dans sshd_config.d/.
#
#     scp vm/verifier-vm.sh valtorine@192.168.56.20:/tmp/     (ce script seul, pas tout le dossier vm/)
#     sudo bash /tmp/verifier-vm.sh srv       # gw | srv | client
#     sudo bash /tmp/verifier-vm.sh srv --ssh     # + test du rechargement de sshd_config.d (ssh.socket, 26.04)
#
# Le contrôle laisse des traces (journal sudo, connexions SSH locales) : prendre un snapshot AVANT,
# le restaurer APRÈS, puis seulement faire les connexions SSH destinées à « last ».
set -u

ROLE=${1:-}
case "$ROLE" in
    gw) OCTET=10 ;; srv) OCTET=20 ;; client) OCTET=30 ;;
    *) echo "Usage : sudo bash $0 gw|srv|client [--ssh]" >&2; exit 1 ;;
esac
[[ $EUID -eq 0 ]] || { echo "À lancer en root (sudo)." >&2; exit 1; }
TEST_SSH=${2:-}

V=$'\e[32m'; R=$'\e[31m'; J=$'\e[33m'; N=$'\e[0m'
ko=0
ok()    { printf '  %sOK%s   %s\n' "$V" "$N" "$1"; }
ko()    { printf '  %sKO%s   %s\n' "$R" "$N" "$1"; ko=$((ko + 1)); }
info()  { printf '  %s--%s   %s\n' "$J" "$N" "$1"; }
verif() { local libelle=$1; shift; if "$@" &>/dev/null; then ok "$libelle"; else ko "$libelle"; fi; }
titre() { printf '\n%s\n' "$*"; }

# Méthodes d'authentification annoncées par le sshd en service (sans se connecter)
methodes_ssh() {
    ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5 \
        nobody@127.0.0.1 true 2>&1 | sed -n 's/.*Permission denied (\(.*\)).*/\1/p'
}

titre "Système"
verif "nom d'hôte = $ROLE"                     test "$(hostname)" = "$ROLE"
verif "/etc/hosts : 127.0.1.1 $ROLE"           grep -qE "^127\.0\.1\.1\s+$ROLE\$" /etc/hosts
verif "fuseau Europe/Paris"                    test "$(timedatectl show -p Timezone --value)" = Europe/Paris
verif "machine-id présent"                     test -s /etc/machine-id
verif "clés d'hôte SSH présentes"              test -s /etc/ssh/ssh_host_ed25519_key
verif "cloud-init désactivé"                   test -e /etc/cloud/cloud-init.disabled -o ! -d /etc/cloud
info  "système : $(. /etc/os-release; echo "$PRETTY_NAME") · noyau $(uname -r)"
info  "machine-id : $(cat /etc/machine-id) (doit différer d'une VM à l'autre)"
info  "sudo : $(sudo --version 2>/dev/null | head -n1)"

titre "Réseau"
verif "enp0s8 = 192.168.56.$OCTET/24"          bash -c "ip -4 -br addr show enp0s8 | grep -qw 192.168.56.$OCTET/24"
verif "enp0s3 a une adresse (DHCP NAT)"        bash -c "ip -4 -br addr show enp0s3 | grep -q 10.0.2."
verif "une seule route par défaut"             test "$(ip route show default | wc -l)" -eq 1
verif "fichier netplan en 0600"                test "$(stat -c %a /etc/netplan/50-valtorine.yaml 2>/dev/null)" = 600
verif "résolution DNS (ubuntu.com)"            getent hosts ubuntu.com
verif "accès Internet (archive.ubuntu.com)"    curl -s -m 5 -o /dev/null http://archive.ubuntu.com

titre "Paquets"
for p in openssh-server python3 curl unattended-upgrades acl man-db tcpdump nftables; do
    verif "$p installé"                        dpkg -s "$p"
done

titre "Comptes"
verif "valtorine existe"                       id valtorine
verif "valtorine dans le groupe sudo"          bash -c "id -nG valtorine | grep -qw sudo"
verif "root verrouillé"                        bash -c "passwd -S root | awk '{print \$2}' | grep -q '^L'"
verif "aucun compte alice/bob (créés par les étudiants)" bash -c "! id alice && ! id bob"

titre "SSH"
verif "ssh.socket ou ssh.service actif"        bash -c "systemctl is-active -q ssh.socket || systemctl is-active -q ssh"
verif "PasswordAuthentication yes (config)"    bash -c "sshd -T 2>/dev/null | grep -qx 'passwordauthentication yes'"
m=$(methodes_ssh)
if [[ $m == *password* ]]; then ok "sshd en service accepte le mot de passe ($m)"; else ko "sshd en service : méthodes « $m »"; fi

titre "Nettoyage de la préparation"
restes=$(find /tmp /home /root -name 'prepare-*.sh' 2>/dev/null)
if [[ -z $restes ]]; then ok "aucun prepare-*.sh qui traîne (/tmp, /home, /root)"
else ko "prepare-*.sh encore présents : $(echo $restes)"; fi
verif "pas d'historique de valtorine"          bash -c "! grep -qs prepare /home/valtorine/.bash_history"
verif "journal sans trace de prepare-*.sh"     bash -c "! journalctl -q --no-pager | grep -q 'prepare-\(vm\|srv\)'"
if [[ $ROLE == srv ]]; then
    verif "authorized_keys de valtorine : seulement la clé du prestataire" \
        bash -c "test \"\$(grep -c . /home/valtorine/.ssh/authorized_keys)\" = 1 && grep -q presta@infogerance-express /home/valtorine/.ssh/authorized_keys"
else
    verif "authorized_keys de valtorine vide"  bash -c "! test -s /home/valtorine/.ssh/authorized_keys"
fi

if [[ $ROLE == srv ]]; then
    titre "Traces du prestataire (srv)"
    verif "T1 compte support"                  id support
    verif "T1 sudoers.d/99-support"            grep -q 'support ALL=(ALL) NOPASSWD: ALL' /etc/sudoers.d/99-support
    verif "T1 sudo-rs applique la règle : support devient root sans mot de passe" \
        bash -c "test \"\$(sudo -u support sudo -n id -u 2>/dev/null)\" = 0"
    if visudo -cf /etc/sudoers.d/99-support &>/dev/null; then ok "visudo -c fonctionne (sudo-rs)"; else info "visudo -c indisponible ou en échec : à signaler dans le TP"; fi
    verif "T2 sauvegarde.sh en 0777"           test "$(stat -c %a /usr/local/bin/sauvegarde.sh)" = 777
    verif "T2 tâche cron en root"              grep -q 'root /usr/local/bin/sauvegarde.sh' /etc/cron.d/sauvegarde
    verif "T2 archive /etc lisible par tous"   test "$(stat -c %a /var/backups/etc-2026-10-20.tar.gz)" = 644
    verif "T2 l'archive contient etc/shadow"   bash -c "tar -tzf /var/backups/etc-2026-10-20.tar.gz | grep -qx etc/shadow"
    verif "T3 notes lisibles par tous"         test "$(stat -c %a /opt/presta/.notes-intervention.txt)" = 644
    verif "T4 auth.log.1 : 312 échecs depuis 198.51.100.23" \
        test "$(grep -c 'Failed password.*198.51.100.23' /var/log/presta/auth.log.1)" = 312
    verif "T4 connexion réussie de support le 19/10 à 03:12:44" \
        grep -q 'Oct 19 03:12:44 .*Accepted password for support from 198.51.100.23' /var/log/presta/auth.log.1
    verif "T4 journal en 0640 root:adm" test "$(stat -c '%a %U:%G' /var/log/presta/auth.log.1)" = "640 root:adm"
    id -nG valtorine | grep -qw adm && info "valtorine est dans le groupe adm (défaut Ubuntu) : il lit les journaux sans sudo"
    verif "T5 clé du prestataire chez root"    grep -q presta@infogerance-express /root/.ssh/authorized_keys
    verif "T6 sync-presta.timer actif"         systemctl is-active -q sync-presta.timer
    verif "T7 presta-debug actif"              systemctl is-active -q presta-debug.service
    verif "T7 port 4444 en écoute"             bash -c "ss -tln | grep -q ':4444 '"
    verif "T7 /etc/shadow servi sur le port 4444" bash -c "curl -s -m 5 http://127.0.0.1:4444/etc/shadow | grep -q '^root:'"
    verif "dates vieillies (sudoers.d/99-support au 20/10)" \
        test "$(date -r /etc/sudoers.d/99-support +%F)" = 2026-10-20
fi

if [[ $TEST_SSH == --ssh ]]; then
    titre "Rechargement de sshd_config.d (TP1, 2.2)"
    f=/etc/ssh/sshd_config.d/zz-test-verif.conf
    trap 'rm -f "$f"; systemctl reload ssh 2>/dev/null' EXIT
    echo 'PasswordAuthentication no' > "$f"
    if systemctl reload ssh 2>/dev/null; then
        m=$(methodes_ssh)
        if [[ $m != *password* ]]; then ok "systemctl reload ssh suffit ($m)"
        else
            systemctl restart ssh; m=$(methodes_ssh)
            if [[ $m != *password* ]]; then ko "reload ne suffit pas, restart oui : corriger le TP1 (2.2)"
            else ko "ni reload ni restart ne prennent le fichier en compte ($m)"; fi
        fi
    else
        ko "systemctl reload ssh a échoué (ssh.service inactif ? socket seule)"
    fi
    rm -f "$f"; systemctl reload ssh 2>/dev/null || systemctl restart ssh
    m=$(methodes_ssh)
    if [[ $m == *password* ]]; then ok "état initial rétabli ($m)"; else ko "mot de passe toujours refusé : vérifier sshd_config.d/"; fi
fi

echo
if (( ko == 0 )); then printf '%sTout est bon pour %s.%s\n' "$V" "$ROLE" "$N"
else printf '%s%d point(s) en échec sur %s.%s\n' "$R" "$ko" "$ROLE" "$N"; fi
echo "Rappel : restaurer le snapshot pris avant ce contrôle, puis faire les connexions SSH pour « last »."
exit "$ko"
