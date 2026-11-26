import re
path = "core/models.py"
content = open(path, encoding="utf-8").read()

# Find the Order class and add customer_session after session field
old = '''    session = models.ForeignKey(DiningSession, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")'''
new = '''    session = models.ForeignKey(DiningSession, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    customer_session = models.ForeignKey("CustomerSession", on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")'''

if old in content and "customer_session = models.ForeignKey" not in content:
    content = content.replace(old, new, 1)
    open(path, "w", encoding="utf-8").write(content)
    print("OK: customer_session FK imeongezwa kwenye Order")
else:
    print("SKIP: FK tayari ipo au field haijapatikana")