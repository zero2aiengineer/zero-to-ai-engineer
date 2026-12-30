"""Put each USER (not each request) in A or B, by hashing their id."""
import hashlib


def variant(exp, customer, b_share=50):
    h = hashlib.sha256(f"{exp}:{customer}".encode())
    bucket = int(h.hexdigest(), 16) % 100  # 0..99
    return "B" if bucket < b_share else "A"
