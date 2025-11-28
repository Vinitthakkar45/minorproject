from tensorflow.keras.models import load_model
import numpy as np
from scapy.all import sniff
from extract_features import extract_features

model = load_model("best_weights.hdf5", compile=False)  # <-- add compile=False


def predict_packet(pkt):
    features = np.array(extract_features(pkt)).reshape(1, -1)
    pred = model.predict(features)
    print(f"Prediction: {np.round(pred)[0][0]}")  # 1=Attack, 0=Normal


sniff(prn=predict_packet, count=100)  # Stop after 100 packets
