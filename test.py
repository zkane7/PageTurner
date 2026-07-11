from settings import Settings
from midi import MIDIManager

s = Settings()

m = MIDIManager(s)

print(m.list_devices())