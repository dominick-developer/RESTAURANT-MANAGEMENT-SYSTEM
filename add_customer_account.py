from pathlib import Path
p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

if "class CustomerAccount" in c:
    print("[SKIP] CustomerAccount already exists")
    raise SystemExit(0)

model = '''

class CustomerAccount(AbstractBaseUser):
    """Global customer account (across all restaurants)."""
    phone = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True)
    full_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    birthday = models.DateField(null=True, blank=True)
    profile_image = models.ImageField(upload_to="customers/", blank=True, null=True)
    language = models.CharField(max_length=5, default="sw", choices=[("sw","Kiswahili"),("en","English")])
    notif_transactional = models.BooleanField(default=True)
    notif_marketing = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomerAccountManager()

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["full_name"]

    def __str__(self):
        return f"{self.full_name} <{self.phone}>"


class CustomerAccountManager(BaseUserManager):
    def create_customer(self, phone, password, full_name, **extra):
        if not phone:
            raise ValueError("Phone required")
        acc = self.model(phone=phone, full_name=full_name, **extra)
        acc.set_password(password)
        acc.save(using=self._db)
        return acc
'''

# CustomerAccountManager lazima ifafanuliwe KABLA ya CustomerAccount
if "class CustomerAccountManager" not in c:
    c = c.rstrip() + "\n\n\n" + model.replace(
        "class CustomerAccount(AbstractBaseUser):",
        "class CustomerAccountManager(BaseUserManager):\n    def create_customer(self, phone, password, full_name, **extra):\n        if not phone:\n            raise ValueError(\"Phone required\")\n        acc = self.model(phone=phone, full_name=full_name, **extra)\n        acc.set_password(password)\n        acc.save(using=self._db)\n        return acc\n\n\nclass CustomerAccount(AbstractBaseUser):"
    ).replace(
        "\n\nclass CustomerAccountManager(BaseUserManager):\n    def create_customer(self, phone, password, full_name, **extra):\n        if not phone:\n            raise ValueError(\"Phone required\")\n        acc = self.model(phone=phone, full_name=full_name, **extra)\n        acc.set_password(password)\n        acc.save(using=self._db)\n        return acc\n",
        "", 1
    )
    p.write_text(c, encoding="utf-8")
    print("[OK] CustomerAccount model added")
else:
    print("[SKIP] Already present")
