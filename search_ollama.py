import os
roots = [r'C:\Program Files', r'C:\Program Files (x86)', r'C:\Users\aztec\AppData\Local', r'C:\Users\aztec\AppData\Roaming']
found = set()
for root in roots:
    if os.path.exists(root):
        for dirpath, dirnames, filenames in os.walk(root):
            low = dirpath.lower()
            if 'ollama' in low or any('ollama' in name.lower() for name in dirnames) or any('ollama' in name.lower() for name in filenames):
                found.add(dirpath)
                break
print('\n'.join(sorted(found)))
