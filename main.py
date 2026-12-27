import os, shutil
os.makedirs("/output", exist_ok=True)
shutil.copyfile("PREDICTED.json", "/output/PREDICTED.json")
os.chmod("/output/PREDICTED.json", 0o644)
print("copied PREDICTED.json")
