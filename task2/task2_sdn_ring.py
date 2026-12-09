#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - TASK 2
Student ID : 25098359
TCP test   : server = Server 2, client = H6, TCP port 1205 (allocation list)

Campus SDN network controlled by a remote ONOS controller.
  - One switch per lecture room (A-F) and one in the server room = 7 switches.
  - Switches form a RING:  A-B-C-D-ServerRoom-F-E-(back to A)
    Old building : Lecture rooms A, B, C, D   (s1-s4)
    Server room  : s7
    New building : Lecture rooms E, F         (s5-s6)
  - One PC per lecture room (h1-h6) and two servers in the server room.
  - All hosts use Class B addresses in 172.16.0.0/16.

Start ONOS first (see README), then run:
    sudo python3 task2_sdn_ring.py            (ONOS on 127.0.0.1)
    sudo python3 task2_sdn_ring.py 192.168.56.101   (ONOS on another IP)
"""

import sys

from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info

TCP_PORT = 1205


def campus(controller_ip='127.0.0.1'):
    net = Mininet(controller=None, switch=OVSSwitch, link=TCLink,
                  autoSetMacs=False)

    info('*** Adding remote ONOS controller at %s:6653\n' % controller_ip)
    net.addController('c0', controller=RemoteController,
                      ip=controller_ip, port=6653)

    info('*** Adding one switch per room (OpenFlow 1.3)\n')
    of13 = dict(protocols='OpenFlow13')
    s1 = net.addSwitch('s1', dpid='0000000000000001', **of13)  # Lecture Room A
    s2 = net.addSwitch('s2', dpid='0000000000000002', **of13)  # Lecture Room B
    s3 = net.addSwitch('s3', dpid='0000000000000003', **of13)  # Lecture Room C
    s4 = net.addSwitch('s4', dpid='0000000000000004', **of13)  # Lecture Room D
    s5 = net.addSwitch('s5', dpid='0000000000000005', **of13)  # Lecture Room E
    s6 = net.addSwitch('s6', dpid='0000000000000006', **of13)  # Lecture Room F
    s7 = net.addSwitch('s7', dpid='0000000000000007', **of13)  # Server Room

    info('*** Adding PCs and servers (Class B, /16)\n')
    h1 = net.addHost('h1', ip='172.16.1.1/16', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='172.16.1.2/16', mac='00:00:00:00:00:02')
    h3 = net.addHost('h3', ip='172.16.1.3/16', mac='00:00:00:00:00:03')
    h4 = net.addHost('h4', ip='172.16.1.4/16', mac='00:00:00:00:00:04')
    h5 = net.addHost('h5', ip='172.16.2.5/16', mac='00:00:00:00:00:05')
    h6 = net.addHost('h6', ip='172.16.2.6/16', mac='00:00:00:00:00:06')
    server1 = net.addHost('server1', ip='172.16.10.1/16',
                          mac='00:00:00:00:00:11')
    server2 = net.addHost('server2', ip='172.16.10.2/16',
                          mac='00:00:00:00:00:12')

    info('*** Access links (100 Mbit/s)\n')
    access = dict(bw=100)
    net.addLink(h1, s1, **access)
    net.addLink(h2, s2, **access)
    net.addLink(h3, s3, **access)
    net.addLink(h4, s4, **access)
    net.addLink(h5, s5, **access)
    net.addLink(h6, s6, **access)
    net.addLink(server1, s7, **access)
    net.addLink(server2, s7, **access)

    info('*** Ring backbone (1 Gbit/s)\n')
    ring = dict(bw=1000)
    net.addLink(s1, s2, **ring)   # A - B   (old building)
    net.addLink(s2, s3, **ring)   # B - C   (old building)
    net.addLink(s3, s4, **ring)   # C - D   (old building)
    net.addLink(s4, s7, **ring)   # D - Server room
    net.addLink(s7, s6, **ring)   # Server room - F
    net.addLink(s6, s5, **ring)   # F - E   (new building)
    net.addLink(s5, s1, **ring)   # E - A   (closes the ring between buildings)

    info('*** Starting network\n')
    net.build()
    net.start()

    info('\n*** Useful commands (see README):\n')
    info('    pingall\n')
    info('    xterm h6 server2\n')
    info('    (server2) iperf -s -p %d -i 1\n' % TCP_PORT)
    info('    (h6)      iperf -c 172.16.10.2 -p %d -t 120 -i 1\n\n' % TCP_PORT)

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    ip = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
    campus(ip)
