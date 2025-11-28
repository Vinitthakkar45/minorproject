from scapy.all import *

for i in range(1000):
    pkt = IP(dst="127.0.0.1") / TCP(dport=80, flags="S")
    send(pkt, verbose=0)
