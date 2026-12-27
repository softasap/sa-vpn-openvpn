sa-vpn-openvpn
==============

[![Build Status](https://github.com/softasap/sa-vpn-openvpn/workflows/CI/badge.svg?event=push)](https://github.com/softasap/sa-vpn-openvpn/actions?query=workflow%3ACI)

Installs an [OpenVPN](https://openvpn.net/) server, builds a complete PKI
with [easy-rsa 3](https://github.com/OpenVPN/easy-rsa) (CA, server
certificate, DH parameters, `ta.key` HMAC secret, per-user client
certificates), deploys `server.conf`, arranges firewall/NAT (iptables or
ufw) and generates ready-to-use inline `.ovpn` client profiles.

Supported platforms: Ubuntu (jammy, noble), Debian (bookworm, trixie),
Rocky Linux 9 (openvpn + easy-rsa from EPEL 9), Alpine 3.19+ (community
repo, openrc).

Example of use: check box-example

Possible configuration:
```YAML

```

Simple:

```YAML

vars:
     - my_vpn_users:
        - {
            name: "my_user",
            password: "my_password"
          }

roles:

     - {
         role: "sa-vpn-openvpn",
         openvpn_users: "{{my_vpn_users}}"
       }

```



Advanced:

```YAML

vars:
     - my_vpn_users:
        - {
            name: "my_user",
            password: "my_password"
          }

     - extra_server_conf:
        - {regexp: "^;?max-clients(.*)", line: "max-clients 100"}

roles:
     - {
         role: "sa-vpn-openvpn",
         openvpn_users: "{{my_vpn_users}}",
         openvpn_server_conf_properties_extra: "{{extra_server_conf}}"
       }

```



What the role does
------------------

1. Installs `openvpn`, `easy-rsa` and `unzip` from the distro repositories
   (apt / EPEL 9 via `epel-release` + dnf / apk).
2. Initializes an easy-rsa 3 PKI in `openvpn_ca_dir` (default
   `/root/openvpn-ca`): `init-pki`, `build-ca nopass`,
   `build-server-full <name> nopass`, `gen-dh`, `openvpn --genkey secret`,
   `build-client-full <user> nopass` (or passphrase-protected clients via
   `EASYRSA_PASSIN`/`EASYRSA_PASSOUT` when `password` is given).
3. Copies `ca.crt`, `ca.key`, `<server>.crt`, `<server>.key`, `ta.key`,
   `dh2048.pem` into `/etc/openvpn` — private keys with `0600`.
4. Templates `/etc/openvpn/server.conf` (systemd hosts) or
   `/etc/openvpn/openvpn.conf` (Alpine/openrc) from
   `templates/server.conf.j2`, then applies the
   `openvpn_server_conf_properties[_extra]` lineinfile patches.
5. Sets `net.ipv4.ip_forward` via sysctl and arranges NAT
   (`iptables -t nat POSTROUTING MASQUERADE`, or the ufw `before.rules`
   block with `firewall_used: ufw`).
6. Enables and starts the service: `openvpn@<name>` on systemd hosts,
   `openvpn` on openrc (Alpine). Config changes restart through the role
   handler.
7. Generates per-user inline client profiles
   (`client-configs/files/<user>.ovpn` via `make_config.sh`) and pulls them
   to the controller `playbook_dir`.

Role variables (defaults, see `defaults/main.yml`):

| Variable | Default | Purpose |
|----------|---------|---------|
| `openvpn_ca_dir` | `/root/openvpn-ca` | easy-rsa 3 working dir (PKI lives in `pki/`) |
| `openvpn_ca_key_name` | `server` | server certificate common name (also `openvpn@<name>` unit suffix) |
| `openvpn_users` | `[{name: my_user}]` | client list; add `password:` for passphrase-protected keys |
| `openvpn_ca_country/city/org/email/ou` | UA/LVIV/PRIVATE PERSON/... | CA subject fields (easy-rsa `vars`) |
| `openvpn_ca_vars_properties[_extra]` | (see defaults) | lineinfile patches for the easy-rsa 3 `vars` file (`set_var EASYRSA_REQ_*` syntax) |
| `openvpn_server_conf_properties[_extra]` | (see defaults) | lineinfile patches for `server.conf` |
| `openvpn_client_properties[_extra]` | (see defaults) | lineinfile patches for the client `base.conf` |
| `openvpn_remote_network` | `10.8.0.0 255.255.255.0` | VPN tunnel subnet (`server` directive) |
| `openvpn_interface` | `eth0` | outbound interface for the MASQUERADE rule |
| `openvpn_sysctl_conf_lines` | `net.ipv4.ip_forward=1` | sysctl keys applied by the role |
| `openvpn_firewall` / `firewall_used` | `iptables` | firewall backend (`iptables` or `ufw`) |
| `openvpn_packages` | openvpn, easy-rsa, unzip | package list installed on every family |

Migration from easy-rsa 2
-------------------------

The legacy role drove the easy-rsa 2.x scripts (`make-cadir`, `vars` with
`export KEY_*`, `build-ca`, `pkitool`, `build-dh`, `clean-all`). Every
supported distro now ships easy-rsa 3.x, where those scripts no longer
exist. The role drives the easy-rsa 3 CLI instead; the PKI now lives in
`{{ openvpn_ca_dir }}/pki/` and the `vars` file uses the `set_var
EASYRSA_REQ_*` syntax. If you pinned extra `KEY_*` patches in
`openvpn_ca_vars_properties_extra`, migrate them to `set_var` lines.
`server.conf` keeps the same template and patch interface.

Molecule testing
----------------

Default scenario (libvirt/KVM, local): `make molecule-libvirt`
(= `MOLECULE_TEST_ROLE=sa-vpn-openvpn poetry run molecule test -s default`)
across ubuntu2404, debian13, rocky9 and alpine319. Docker scenario (CI):
`make molecule-docker` — geerlingguy ubuntu2404/ubuntu2604 containers with
the safe cgroup-v2 recipe; acceptance there is package + config/key layout
+ `openvpn --version` (no tun device, no firewall, no systemd in
containers). The libvirt verify additionally proves a REAL tunnel: an
openvpn client connects to the local server and brings up `tun0`.

Copyright and license
---------------------

Copyright - Vyacheslav Voronenko

Code licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) or the [MIT License] (http://opensource.org/licenses/MIT).

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)
