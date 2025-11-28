from scapy.all import IP, TCP, UDP


def extract_features(pkt):
    # Basic features (customize as needed)
    pktcount = 1
    bytecount = len(pkt)
    dur = 0  # Not available in live sniff, set to 0 or estimate
    dur_nsec = 0
    tot_dur = 0
    flows = 1
    packetins = 1
    pktperflow = 1
    byteperflow = bytecount
    pktrate = 1
    Pairflow = 0
    tx_bytes = bytecount
    rx_bytes = 0
    tx_kbps = bytecount / 1024
    rx_kbps = 0
    tot_kbps = tx_kbps

    # Switch, src, dst, port_no, Protocol (one-hot encoded in training)
    # For demo, use last octet for src/dst, and fixed switch/port_no
    switch = "1"
    src = pkt[IP].src.split(".")[-1] if IP in pkt else "0"
    dst = pkt[IP].dst.split(".")[-1] if IP in pkt else "0"
    port_no = (
        str(pkt[TCP].dport)
        if TCP in pkt
        else (str(pkt[UDP].dport) if UDP in pkt else "0")
    )
    protocol = "TCP" if TCP in pkt else ("UDP" if UDP in pkt else "ICMP")

    # One-hot encoding placeholders (adjust as per your training columns)
    switch_cols = ["switch_" + str(i) for i in range(1, 11)]
    src_cols = ["src_" + str(i) for i in range(1, 21)]
    dst_cols = ["dst_" + str(i) for i in range(1, 19)]
    port_cols = ["port_no_" + str(i) for i in range(1, 6)]
    protocol_cols = ["Protocol_ICMP", "Protocol_TCP", "Protocol_UDP"]

    def one_hot(val, cols):
        return [1 if col.endswith("_" + str(val)) else 0 for col in cols]

    switch_oh = one_hot(switch, switch_cols)
    src_oh = one_hot(src, src_cols)
    dst_oh = one_hot(dst, dst_cols)
    port_oh = one_hot(port_no, port_cols)
    protocol_oh = [1 if protocol == col.split("_")[1] else 0 for col in protocol_cols]

    # Combine all features
    features = (
        [
            pktcount,
            bytecount,
            dur,
            dur_nsec,
            tot_dur,
            flows,
            packetins,
            pktperflow,
            byteperflow,
            pktrate,
            Pairflow,
            tx_bytes,
            rx_bytes,
            tx_kbps,
            rx_kbps,
            tot_kbps,
        ]
        + switch_oh
        + src_oh
        + protocol_oh
        + dst_oh
        + port_oh
    )

    # Pad/truncate to 71 features
    features = features[:71] + [0] * (71 - len(features))
    return features
