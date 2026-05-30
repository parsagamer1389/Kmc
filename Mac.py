# professional_crypt.py
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.primitives import hashes
import base64
import os
import sys
import getpass

class ScriptEncryptor:
    def __init__(self):
        self.mode = None
    
    def generate_key_file(self):
        """روش 1: تولید کلید در فایل جدا"""
        key = Fernet.generate_key()
        with open("secret.key", "wb") as f:
            f.write(key)
        os.chmod("secret.key", 0o400)  # فقط خواندنی
        print("✅ کلید در فایل 'secret.key' ذخیره شد")
        return key
    
    def encrypt_with_key_file(self, input_file, output_file):
        """رمزنگاری با کلید فایل"""
        if not os.path.exists("secret.key"):
            self.generate_key_file()
        
        with open("secret.key", "rb") as f:
            key = f.read()
        
        cipher = Fernet(key)
        
        with open(input_file, "rb") as f:
            original = f.read()
        
        encrypted = cipher.encrypt(original)
        
        with open(output_file, "wb") as f:
            f.write(encrypted)
        
        print(f"✅ فایل {input_file} به {output_file} رمزنگاری شد")
        
        # ساخت لودر
        self._create_key_loader(output_file)
    
    def _create_key_loader(self, enc_file):
        loader = f'''from cryptography.fernet import Fernet

with open("secret.key", "rb") as f:
    key = f.read()

cipher = Fernet(key)

with open("{enc_file}", "rb") as f:
    encrypted = f.read()

code = cipher.decrypt(encrypted)
exec(code)
'''
        with open("run_secure.py", "w") as f:
            f.write(loader)
        
        print("✅ فایل run_secure.py ساخته شد")
        print("اجرا: python3 run_secure.py")
    
    def encrypt_with_password(self, input_file):
        """روش 2: رمزنگاری با رمز عبور (امن‌تر)"""
        password = getpass.getpass("رمز عبور خود را وارد کنید: ")
        confirm = getpass.getpass("تکرار رمز عبور: ")
        
        if password != confirm:
            print("❌ رمزها مطابقت ندارند!")
            return
        
        # تولید salt تصادفی
        salt = os.urandom(16)
        
        # مشتق کردن کلید از رمز عبور
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        
        cipher = Fernet(key)
        
        with open(input_file, "rb") as f:
            original = f.read()
        
        encrypted = cipher.encrypt(original)
        
        # ذخیره فایل رمز شده با salt در ابتدا
        with open(f"{input_file}.enc", "wb") as f:
            f.write(salt + encrypted)
        
        print(f"✅ فایل {input_file}.enc ساخته شد")
        
        # ساخت لودر با رمز عبور
        self._create_password_loader(input_file)
    
    def _create_password_loader(self, input_file):
        loader = f'''from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.primitives import hashes
import base64
import sys

def decrypt_and_run():
    password = input("Password: ")
    
    try:
        with open("{input_file}.enc", "rb") as f:
            data = f.read()
        
        salt = data[:16]
        encrypted = data[16:]
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        
        cipher = Fernet(key)
        code = cipher.decrypt(encrypted)
        exec(code)
    
    except Exception as e:
        print("❌ رمز عبور اشتباه است یا فایل خراب شده")
        print(f"Error: {{e}}")

if __name__ == "__main__":
    decrypt_and_run()
'''
        with open(f"run_{input_file}.py", "w") as f:
            f.write(loader)
        
        print(f"✅ فایل run_{input_file}.py ساخته شد")
        print(f"اجرا: python3 run_{input_file}.py")
    
    def encrypt_with_double_layer(self, input_file):
        """روش 3: رمزنگاری دو لایه (بیشترین امنیت)"""
        print("=== رمزنگاری دو لایه ===")
        
        # لایه اول: کلید تصادفی
        key1 = Fernet.generate_key()
        cipher1 = Fernet(key1)
        
        with open(input_file, "rb") as f:
            original = f.read()
        
        layer1 = cipher1.encrypt(original)
        
        # لایه دوم: رمز عبور کاربر
        password = getpass.getpass("رمز عبور برای لایه دوم: ")
        salt = os.urandom(16)
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key2 = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        cipher2 = Fernet(key2)
        
        final = cipher2.encrypt(layer1)
        
        # ذخیره فایل نهایی
        with open(f"{input_file}.double_enc", "wb") as f:
            f.write(salt + final)
        
        # ذخیره کلید لایه اول در فایل مخفی
        with open(".layer1_key", "wb") as f:
            f.write(key1)
        os.chmod(".layer1_key", 0o400)
        
        # ساخت لودر دو لایه
        loader = f'''from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.primitives import hashes
import base64
import os

# بارگذاری کلید لایه اول
with open(".layer1_key", "rb") as f:
    key1 = f.read()

cipher1 = Fernet(key1)

# دریافت رمز لایه دوم
password = input("Password: ")

with open("{input_file}.double_enc", "rb") as f:
    data = f.read()

salt = data[:16]
encrypted_layer2 = data[16:]

kdf = PBKDF2(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000)
key2 = base64.urlsafe_b64encode(kdf.derive(password.encode()))
cipher2 = Fernet(key2)

# رمزگشایی لایه دوم
layer1 = cipher2.decrypt(encrypted_layer2)

# رمزگشایی لایه اول و اجرا
code = cipher1.decrypt(layer1)
exec(code)
'''
        with open(f"run_double_{input_file}.py", "w") as f:
            f.write(loader)
        
        print("✅ رمزنگاری دو لایه کامل شد!")
        print("⚠️  فایل .layer1_key رو در جای امن نگه دار!")
    
    def run(self):
        print("="*60)
        print("🔐 محافظ اسکریپت پایتون با cryptography")
        print("="*60)
        print("\n1. رمزنگاری با کلید فایل (ساده)")
        print("2. رمزنگاری با رمز عبور (امن)")
        print("3. رمزنگاری دو لایه (فوق امن)")
        print("4. فقط تولید کلید جدید")
        
        choice = input("\nانتخاب کنید (1-4): ")
        
        if choice in ['1', '2', '3']:
            input_file = input("نام فایل پایتون (مثلاً script.py): ")
            
            if not os.path.exists(input_file):
                print(f"❌ فایل {input_file} پیدا نشد!")
                return
            
            if choice == '1':
                output_file = f"{input_file}.enc"
                self.encrypt_with_key_file(input_file, output_file)
            elif choice == '2':
                self.encrypt_with_password(input_file)
            elif choice == '3':
                self.encrypt_with_double_layer(input_file)
        
        elif choice == '4':
            self.generate_key_file()
        
        else:
            print("❌ انتخاب نامعتبر!")

if __name__ == "__main__":
    encryptor = ScriptEncryptor()
    encryptor.run()