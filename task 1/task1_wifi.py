#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - TASK 1
Based on the task1_wifi.py in the supplied wireless-main.zip.

Wi-Fi network with two DI-524 access points and two stations:
- AP1 and AP2 share the UH-WiFi SSID and WPA2 passphrase.
- STA1 starts associated with AP1 and moves towards AP2 from 10 to 20 s.
- UDP remains associated with AP2.
- AP1 and AP2 are connected by a wired backhaul link.
- Station addresses use 192.168.1.0/24; UDP port is 5661.

Run: sudo python3 task1_wifi_fixed.py
Use -p to skip the graph window.
"""

import sys

from mininet.log import setLogLevel, info
from mininet.node import Controller
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI
from mn_wifi.link import wmediumd
from mn_wifi.wmediumdConnector import interference

STUDENT_ID = '25098359'
UDP_PORT = 5661
SSID = 'UH-WiFi'


def topology(args):
    """Create and run the Task 1 Wi-Fi network."""
    net = Mininet_wifi(controller=Controller,
                       link=wmediumd,
                       wmediumd_mode=interference)

    info('*** Creating stations\n')
    sta1 = net.addStation(
        'sta1',
        mac='00:00:00:00:00:01',
        ip='192.168.1.10/24',
        position='45,45,0',
        passwd=STUDENT_ID,
        encrypt='wpa2',
        min_v=1,
        max_v=5,
        bgscan_threshold=-60,
        s_inverval=5,
        l_interval=10,
        bgscan_module='simple'
    )

    udp = net.addStation(
        'udp',
        mac='00:00:00:00:00:02',
        ip='192.168.1.20/24',
        position='100,75,0',
        passwd=STUDENT_ID,
        encrypt='wpa2'
    )

    info('*** Creating WPA2 access points\n')
    # User-space OVS datapath is required by Mininet-WiFi for WPA/WPA2 APs.
    ap1 = net.addAccessPoint(
        'ap1',
        mac='00:00:00:00:01:01',
        ssid=SSID,
        mode='g',
        channel='1',
        model='DI524',
        encrypt='wpa2',
        passwd=STUDENT_ID,
        datapath='user',
        failMode='standalone',
        position='40,60,0'
    )

    ap2 = net.addAccessPoint(
        'ap2',
        mac='00:00:00:00:02:02',
        ssid=SSID,
        mode='g',
        channel='6',
        model='DI524',
        encrypt='wpa2',
        passwd=STUDENT_ID,
        datapath='user',
        failMode='standalone',
        position='100,60,0'
    )

    c0 = net.addController('c0')

    info('*** Configuring propagation model\n')
    net.setPropagationModel(model='logDistance', exp=4.5)

    info('*** Configuring Wi-Fi nodes\n')
    net.configureNodes()

    info('*** Setting initial wireless associations\n')
    # These links establish the intended starting AP for each station.
    # STA1 can then roam within the shared SSID using wpa_supplicant bgscan.
    net.addLink(sta1, ap1)
    net.addLink(udp, ap2)

    info('*** Creating wired AP1 <-> AP2 backhaul\n')
    net.addLink(ap1, ap2)

    if '-p' not in args:
        net.plotGraph(max_x=150, max_y=120)

    info('*** Configuring STA1 mobility (10 s to 20 s)\n')
    net.startMobility(time=0)
    net.mobility(sta1, 'start', time=10, position='45,45,0')
    net.mobility(sta1, 'stop', time=20, position='90,45,0')
    net.stopMobility(time=21)

    info('*** Building and starting network\n')
    net.build()
    c0.start()
    ap1.start([c0])
    ap2.start([c0])

    info('\n*** Useful Mininet-WiFi CLI commands\n')
    info('    sta1 iw dev sta1-wlan0 link\n')
    info('    udp iw dev udp-wlan0 link\n')
    info('    sta1 ping -c 10 udp\n')
    info('    xterm sta1 udp\n')
    info('    UDP server: iperf -s -u -p %d -i 1\n' % UDP_PORT)
    info('    STA1 client: iperf -c 192.168.1.20 -u -p %d -b 10M -t 120 -i 1\n\n'
         % UDP_PORT)

    info('*** Running Mininet-WiFi CLI\n')
    CLI(net)

    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology(sys.argv)
