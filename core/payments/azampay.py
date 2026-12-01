"""
Azampay adapter - inatumia Azampay API moja kwa moja kupitia requests.
Required env vars: AZAMPAY_CLIENT_ID, AZAMPAY_CLIENT_SECRET, AZAMPAY_ENV
"""
import os
import requests
from .base import PaymentAdapter, PaymentResult


AZAMPAY_URLS = {
    "sandbox": {
        "auth": "https://authenticator-sandbox.azampay.co.tz/App/Auth/Token",
        "checkout": "https://sandbox.azampay.co.tz/azampay/mno/checkout",
    },
    "production": {
        "auth": "https://authenticator.azampay.co.tz/App/Auth/Token",
        "checkout": "https://checkout.azampay.co.tz/azampay/mno/checkout",
    },
}


class AzampayAdapter(PaymentAdapter):
    code = "AZAMPAY"
    name = "Azampay"

    def __init__(self, config=None):
        super().__init__(config)
        self.client_id = os.getenv("AZAMPAY_CLIENT_ID", "")
        self.client_secret = os.getenv("AZAMPAY_CLIENT_SECRET", "")
        self.env = os.getenv("AZAMPAY_ENV", "sandbox").lower()
        if self.env not in AZAMPAY_URLS:
            self.env = "sandbox"
        self.urls = AZAMPAY_URLS[self.env]

    def _get_token(self):
        if not self.client_id or not self.client_secret:
            return None
        try:
            r = requests.post(
                self.urls["auth"],
                json={
                    "appName": "MDS Restaurant",
                    "clientId": self.client_id,
                    "clientSecret": self.client_secret,
                },
                timeout=10,
            )
            if r.status_code == 200:
                data = r.json()
                return data.get("data", {}).get("accessToken") or data.get("accessToken")
        except Exception:
            pass
        return None

    def initiate(self, order, phone, external_id="", method="M_PESA"):
        if not external_id:
            import uuid
            external_id = str(uuid.uuid4())

        if not self.client_id or not self.client_secret:
            return PaymentResult(
                success=False,
                message="Azampay haijawekwa. Weka AZAMPAY_CLIENT_ID na AZAMPAY_CLIENT_SECRET kwenye .env",
            )

        token = self._get_token()
        if not token:
            return PaymentResult(
                success=False,
                message="Imeshindwa kupata token kutoka Azampay. Angalia credentials.",
            )

        phone_clean = phone.strip().replace(" ", "").replace("-", "")
        if phone_clean.startswith("+255"):
            phone_clean = "0" + phone_clean[4:]
        elif phone_clean.startswith("255"):
            phone_clean = "0" + phone_clean[3:]

        provider_map = {
            "M_PESA": "Mpesa", "AIRTEL": "Airtel",
            "MIXX": "Tigo", "HALOPESA": "Halopesa",
        }
        provider = provider_map.get(method, "Mpesa")

        try:
            r = requests.post(
                self.urls["checkout"],
                headers={
                    "Authorization": "Bearer " + token,
                    "Content-Type": "application/json",
                },
                json={
                    "accountNumber": phone_clean,
                    "amount": str(int(order.total_amount)),
                    "currency": "TZS",
                    "externalId": external_id,
                    "provider": provider,
                    "additionalProperties": {
                        "orderNumber": order.order_number,
                    },
                },
                timeout=15,
            )
            data = r.json() if r.text else {}
            if r.status_code in (200, 201):
                return PaymentResult(
                    success=True,
                    reference=external_id,
                    message="USSD prompt imetumwa kwa simu yako.",
                    provider_data=data,
                )
            error_msg = data.get("message") or data.get("error") or ("HTTP " + str(r.status_code))
            return PaymentResult(
                success=False,
                message="Azampay: " + str(error_msg),
                provider_data=data,
            )
        except requests.Timeout:
            return PaymentResult(success=False, message="Azampay timeout.")
        except Exception as e:
            return PaymentResult(success=False, message="Hitilafu: " + str(e))

    def verify(self, reference):
        return PaymentResult(success=False, message="Tumia callback kwa verification.")

    def parse_webhook(self, payload, headers):
        ext = payload.get("utilityref") or payload.get("externalId")
        status = (payload.get("transactionstatus") or payload.get("status") or "").lower()
        return ext, status, payload