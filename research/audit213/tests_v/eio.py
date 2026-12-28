import sys, inspect, importlib.metadata as m
import engineio
from engineio import client, packet
C = client.Client
print(sys.prefix.replace("\\", "/").split("/")[-1], "| engineio", m.version("python-engineio"),
      "| _read_loop_websocket:", callable(getattr(C, "_read_loop_websocket", None)),
      "| _receive_packet:", callable(getattr(C, "_receive_packet", None)),
      "| _trigger_event params:", list(inspect.signature(C._trigger_event).parameters),
      "| packet.MESSAGE:", getattr(packet, "MESSAGE", None))
