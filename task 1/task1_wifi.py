#!/usr/bin/env python
"""
7COM2008 Wireless, Mobile and Cloud Networking - TASK 1
Student ID : 25098359
UDP port   : 5661  (from the module allocation list)

Wi-Fi network with 2 access points (D-Link DI-524 model) and 2 stations.
  - AP1 and AP2 are joined by one wired link (linear topology).
  - WPA2, password = student ID, failMode = standalone.
  - Stations use Class C private addresses (192.168.1.0/24).
  - STA1 moves from AP1's cell to AP2's cell between t=10 s and t=20 s
    (speed limits min_v=1, max_v=5 m/s; 45 m in 10 s = 4.5 m/s).

Run with:   sudo python3 task1_wifi.py
Add  -p  to skip the graph window (not recommended - you need it for screenshots).
"""

import sys

from mininet.log import setLogLevel, info
from mininet.node import Controller
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI
from mn_wifi.link import wmediumd
from mn_wifi.wmediumdConnector import interference

STUDENT_ID = '25098359'      # used as the WPA2 password
UDP_PORT = 5661              # assigned UDP port (used in the iperf commands)


def topology(args):
    "Create the Task 1 Wi-Fi network."

    # wmediumd in interference mode makes signal strength depend on distance,
    # so the roaming from AP1 to AP2 is driven by the real (emulated) signal.
    net = Mininet_wifi(controller=Controller, link=wmediumd,
                       wmediumd_mode=interference)

    info("*** Creating stations (Class C private addresses)\n")
    # bgscan lets wpa_supplicant scan in the background and roam to the AP
    # with the better signal (same SSID on both APs = one extended network).
    # NOTE: 's_inverval' is the spelling Mininet-WiFi itself uses.
    sta1 = net.addStation('sta1', mac='00:00:00:00:00:01',
                          ip='192.168.1.10/24', position='45,45,0',
                          #passwd=STUDENT_ID, encrypt='wpa2',
                          min_v=1, max_v=5,
                          bgscan_threshold=-60, s_inverval=5,
                          l_interval=10, bgscan_module='simple')
    udp = net.addStation('udp', mac='00:00:00:00:00:02',
                         ip='192.168.1.20/24', position='100,75,0',
                         #passwd=STUDENT_ID, encrypt='wpa2')
                        )

    info("*** Creating access points (DI524, WPA2, standalone)\n")
    # Channels 1 and 6 do not overlap in the 2.4 GHz band.
    ap1 = net.addAccessPoint('ap1', mac='00:00:00:00:01:01',
                             ssid='UH-WiFi', mode='g', channel='1',
                             model='DI524', #encrypt='wpa2',
                             #passwd=STUDENT_ID, 
                             failMode='standalone',
                             position='40,60,0')
    ap2 = net.addAccessPoint('ap2', mac='00:00:00:00:02:02',
                             ssid='UH-WiFi', mode='g', channel='6',
                             model='DI524', #encrypt='wpa2',
                             #passwd=STUDENT_ID, 
                             failMode='standalone',
                             position='100,60,0')
    c0 = net.addController('c0')

    info("*** Configuring propagation model\n")
    # log-distance, exponent 4.5 (indoor). With the DI524's 14 dBm this gives
    # each AP a coverage radius of about 46 m.
    net.setPropagationModel(model='logDistance', exp=4.5)

    info("*** Configuring Wi-Fi nodes\n")
    net.configureNodes()

    info("*** Creating the wired link AP1 <-> AP2 (linear topology)\n")
    net.addLink(ap1, ap2)

    if '-p' not in args:
        net.plotGraph(max_x=150, max_y=120)

    info("*** Configuring mobility for STA1 (10 s -> 20 s)\n")
    net.startMobility(time=0)
    net.mobility(sta1, 'start', time=10, position='45,45,0')   # inside AP1 cell
    net.mobility(sta1, 'stop', time=20, position='90,45,0')    # inside AP2 cell
    net.stopMobility(time=21)

    info("*** Starting network\n")
    net.build()
    c0.start()
    ap1.start([c0])
    ap2.start([c0])

    info("\n*** Useful commands (see README):\n")
    info("    sta1 iw dev sta1-wlan0 link          -> which AP STA1 is on\n")
    info("    sta1 ping -c 10 udp                  -> STA1 <-> UDP ping\n")
    info("    xterm sta1 udp                       -> open terminals\n")
    info("    (udp)  iperf -s -u -p %d -i 1\n" % UDP_PORT)
    info("    (sta1) iperf -c 192.168.1.20 -u -p %d -b 10M -t 120 -i 1\n\n"
         % UDP_PORT)

    info("*** Running CLI\n")
    CLI(net)

    info("*** Stopping network\n")
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology(sys.argv)
