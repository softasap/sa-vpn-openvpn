import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ["MOLECULE_INVENTORY_FILE"]).get_hosts("all")


def test_hosts_file(host):
    f = host.file("/etc/hosts")

    assert f.exists
    assert f.user == "root"
    assert f.group == "root"


def test_openvpn_installed(host):
    assert host.package("openvpn").is_installed
    assert host.package("easy-rsa").is_installed


def test_openvpn_config(host):
    # family paths: debian/ubuntu /etc/openvpn/server.conf, EL
    # /etc/openvpn/server/, alpine /etc/openvpn/openvpn.conf
    dist = host.system_info.os
    if dist in ("ubuntu", "debian"):
        conf = host.file("/etc/openvpn/server.conf")
        ca = host.file("/etc/openvpn/ca.crt")
        key = host.file("/etc/openvpn/server.key")
    elif dist == "alpine":
        conf = host.file("/etc/openvpn/openvpn.conf")
        ca = host.file("/etc/openvpn/ca.crt")
        key = host.file("/etc/openvpn/server.key")
    else:
        conf = host.file("/etc/openvpn/server/server.conf")
        ca = host.file("/etc/openvpn/server/ca.crt")
        key = host.file("/etc/openvpn/server/server.key")
    assert conf.exists
    assert ca.exists
    assert key.exists


def test_openvpn_client_profile(host):
    # role default openvpn_ca_dir + openvpn_users[0].name (my_user)
    f = host.file("/root/openvpn-ca/client-configs/files/my_user.ovpn")
    assert f.exists
    assert "<ca>" in f.content_string
