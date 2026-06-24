import os
from cryptography.fernet import Fernet

# --- CONFIGURATION ---
user_profile = os.path.expanduser("~")
folders_to_restore = [
    os.path.join(user_profile, "Desktop"),
    os.path.join(user_profile, "Documents"),
    os.path.join(user_profile, "Pictures")
]
KEY_PATH = os.path.join(user_profile, ".laptop_master.key")

if not os.path.exists(KEY_PATH):
    print("❌ CRITICAL ERROR: Recovery key (.laptop_master.key) not found!")
    exit()

with open(KEY_PATH, "rb") as f:
    key = f.read()
cipher = Fernet(key)

print("🔓 Attempting Full Laptop Restoration...")

for target in folders_to_restore:
    if not os.path.exists(target):
        continue
    
    for root, dirs, files in os.walk(target):
        for file in files:
            if file.endswith(".enc"):
                enc_path = os.path.join(root, file)
                # The original path is the name without '.enc'
                original_path = enc_path[:-4] 
                vbs_trap = original_path + ".vbs"
                
                try:
                    # 1. Read encrypted data
                    with open(enc_path, "rb") as f:
                        encrypted_data = f.read()
                    
                    # 2. Decrypt
                    decrypted_data = cipher.decrypt(encrypted_data)
                    
                    # 3. Restore original file
                    with open(original_path, "wb") as f_o:
                        f_o.write(decrypted_data)
                    
                    # 4. Cleanup
                    if os.path.exists(vbs_trap):
                        os.remove(vbs_trap)
                    os.remove(enc_path)
                    print(f"✅ Restored: {os.path.basename(original_path)}")

                except Exception as e:
                    # This handles the 'InvalidToken' error (Wrong Key)
                    print(f"❌ FAILED: {file} (Key does not match or file corrupted)")

print("\n[+] Restoration process finished.")