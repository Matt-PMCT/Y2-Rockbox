"""Create a fake Y2 storage layout under argv[1]. argv[2]=='card' adds a microSD."""
import os, sys, wave, struct
root = sys.argv[1]; card = len(sys.argv) > 2 and sys.argv[2] == 'card'
def wav(path, title_seed):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
        w.writeframes(struct.pack('<h', title_seed) * 800)
    os.utime(path, (1700000000, 1700000000))  # fixed mtime -> deterministic DB
os.makedirs(os.path.join(root, '.rockbox'), exist_ok=True)
wav(os.path.join(root, 'storage/sdcard0/Music/ArtistA/a1.wav'), 1)
wav(os.path.join(root, 'storage/sdcard0/Music/ArtistA/a2.wav'), 2)
wav(os.path.join(root, 'storage/sdcard0/Podcasts/p1.wav'), 3)
os.symlink('storage/sdcard0', os.path.join(root, 'sdcard'))
if card:
    wav(os.path.join(root, 'storage/sdcard1/Music/c1.wav'), 4)
