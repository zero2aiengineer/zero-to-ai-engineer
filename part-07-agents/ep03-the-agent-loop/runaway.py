"""The docs' loop with no step limit, against a stub that never stops
asking for tools. We pull the plug after 3 seconds."""
import os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent import agent_no_limit, G

def pull_plug():
    print("-- pulled the plug after 3 s --", flush=True)
    os._exit(1)

threading.Timer(3, pull_plug).start()
agent_no_limit(G)
