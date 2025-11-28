#!/usr/bin/env python3
"""
Real-Time DDoS Detection Demo
==============================
Perfect for project evaluation - shows live detection with visual feedback!
"""

import os
import time
import numpy as np
from tensorflow.keras.models import load_model
from scapy.all import sniff, IP, TCP, UDP
from extract_features import extract_features
import threading
from datetime import datetime

class DDoSDetector:
    def __init__(self):
        print("🔄 Loading DDoS Detection Model...")
        try:
            self.model = load_model("best_weights.hdf5", compile=False)
            print("✅ Model loaded successfully!")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return
        
        self.packet_count = 0
        self.attack_count = 0
        self.normal_count = 0
        self.recent_predictions = []
        
    def predict_packet(self, pkt):
        """Analyze a single packet and predict if it's malicious"""
        try:
            # Extract features
            features = np.array(extract_features(pkt)).reshape(1, -1)
            
            # Make prediction
            pred = self.model.predict(features, verbose=0)
            prediction = int(np.round(pred)[0][0])
            
            # Update counters
            self.packet_count += 1
            if prediction == 1:
                self.attack_count += 1
                status = "🚨 ATTACK"
                color = "\033[91m"  # Red
            else:
                self.normal_count += 1
                status = "✅ NORMAL"
                color = "\033[92m"  # Green
            
            # Get packet info
            src_ip = pkt[IP].src if IP in pkt else "Unknown"
            dst_ip = pkt[IP].dst if IP in pkt else "Unknown"
            protocol = "TCP" if TCP in pkt else ("UDP" if UDP in pkt else "OTHER")
            
            # Store recent predictions for trend analysis
            self.recent_predictions.append(prediction)
            if len(self.recent_predictions) > 20:
                self.recent_predictions.pop(0)
            
            # Display result
            reset_color = "\033[0m"
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            print(f"{color}[{timestamp}] Packet #{self.packet_count:03d} | "
                  f"{status} | {src_ip} → {dst_ip} ({protocol}){reset_color}")
            
            # Show statistics every 10 packets
            if self.packet_count % 10 == 0:
                self.show_statistics()
                
        except Exception as e:
            print(f"❌ Error processing packet: {e}")
    
    def show_statistics(self):
        """Display current detection statistics"""
        total = self.packet_count
        attack_rate = (self.attack_count / total * 100) if total > 0 else 0
        normal_rate = (self.normal_count / total * 100) if total > 0 else 0
        
        print("\n" + "="*60)
        print(f"📊 DETECTION STATISTICS (Total: {total} packets)")
        print(f"🚨 Attacks Detected: {self.attack_count} ({attack_rate:.1f}%)")
        print(f"✅ Normal Traffic: {self.normal_count} ({normal_rate:.1f}%)")
        
        if len(self.recent_predictions) >= 5:
            recent_attacks = sum(self.recent_predictions[-10:])
            if recent_attacks >= 7:
                print("⚠️  HIGH ALERT: Potential DDoS attack in progress!")
            elif recent_attacks >= 4:
                print("⚡ MEDIUM ALERT: Suspicious activity detected")
        
        print("="*60 + "\n")
    
    def start_monitoring(self, interface=None, packet_count=50):
        """Start real-time packet monitoring"""
        print("\n🔍 Starting Real-Time DDoS Detection...")
        print(f"📡 Monitoring {packet_count} packets...")
        print("⚠️  Generate traffic in another terminal to see detection in action!")
        print("\n" + "-"*60)
        
        try:
            # Start packet capture
            sniff(prn=self.predict_packet, count=packet_count, iface=interface)
            
            print("\n🏁 Monitoring completed!")
            self.show_statistics()
            
        except KeyboardInterrupt:
            print("\n⏹️  Monitoring stopped by user")
            self.show_statistics()
        except Exception as e:
            print(f"❌ Error during monitoring: {e}")

def main():
    print("🛡️  REAL-TIME DDOS DETECTION SYSTEM")
    print("===================================")
    
    # Initialize detector
    detector = DDoSDetector()
    
    # Ask user for monitoring preferences
    try:
        packet_count = int(input("Enter number of packets to monitor (default 50): ") or "50")
    except ValueError:
        packet_count = 50
    
    print(f"\n💡 TIP: In another terminal, run:")
    print(f"   python3 generate_ddos.py     # Generate DDoS traffic")
    print(f"   curl http://google.com       # Generate normal traffic")
    print(f"   ping 8.8.8.8                 # Generate ICMP traffic")
    
    input("\nPress ENTER when ready to start monitoring...")
    
    # Start monitoring
    detector.start_monitoring(packet_count=packet_count)

if __name__ == "__main__":
    main()