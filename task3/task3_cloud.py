#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - TASK 3
Student ID : 25098359

Cloud access emulation:  H1, H2 -- s1 -- s2 -- s3 -- NAT -- Internet (render.com)
  - 3 switches, 2 hosts.
  - A Mininet NAT node on s3 is the "cloud" edge: it gives the hosts a
    default route and masquerades their traffic out of the VM's real
    network interface.
  - H1 then opens the static site hosted on render.com in its xterm
    (lynx / curl).

Run with:  sudo python3 task3_cloud.py
"""

from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info

# Public DNS servers given to the hosts. Ubuntu normally points
# /etc/resolv.conf at 127.0.0.53, which a Mininet host cannot reach.
DNS_SERVERS = ['8.8.8.8', '1.1.1.1']
RESOLV_FILE = '/tmp/mn_task3_resolv.conf'


def cloud():
    # The default Mininet controller (ovs-testcontroller) gives L2 learning.
    net = Mininet(switch=OVSSwitch, ipBase='10.0.0.0/8')
    net.addController('c0')

    info('*** Adding hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1/8', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='10.0.0.2/8', mac='00:00:00:00:00:02')

    info('*** Adding 3 switches\n')
    s1 = net.addSwitch('s1')
    s2 = net.addSwitch('s2')
    s3 = net.addSwitch('s3')

    info('*** Creating links\n')
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)

    # build first so h1/h2 already have their IPs when the NAT
    # sets their default route (same order as Mininet's examples/nat.py)
    net.build()

    info('*** Adding NAT on s3 (gateway to the Internet / cloud)\n')
    # addNAT links nat0 to s3 and sets "default via <nat0 IP>" on h1 and h2
    nat = net.addNAT(name='nat0', connect=s3, ip='10.0.0.254/8')
    nat.configDefault()

    net.start()

    info('*** Giving the hosts public DNS servers\n')
    with open(RESOLV_FILE, 'w') as f:
        for server in DNS_SERVERS:
            f.write('nameserver %s\n' % server)
    for host in (h1, h2):
        # each Mininet host has its own mount namespace, so this bind mount
        # changes resolv.conf for that host only, not for the VM
        host.cmd('mount --bind %s /etc/resolv.conf' % RESOLV_FILE)

    info('\n*** Routing table of h1:\n')
    info(h1.cmd('ip route'))
    info('\n*** Useful commands (see README):\n')
    info('    h1 ping -c 4 8.8.8.8\n')
    info('    h1 ping -c 4 google.com\n')
    info('    xterm h1\n')
    info('    (h1) lynx https://<your-site>.onrender.com\n\n')

    CLI(net)

    for host in (h1, h2):
        host.cmd('umount /etc/resolv.conf')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    cloud()
