from abc import ABC, abstractmethod


class PaymentResult:
    def __init__(self, success, reference="", message="", provider_data=None):
        self.success = success
        self.reference = reference
        self.message = message
        self.provider_data = provider_data or {}

    def __repr__(self):
        return f"PaymentResult(success={self.success}, ref={self.reference})"


class PaymentAdapter(ABC):
    code = ""
    name = ""

    def __init__(self, config=None):
        self.config = config

    @classmethod
    def from_restaurant(cls, restaurant):
        from ..models import PaymentProviderConfig
        config = PaymentProviderConfig.objects.filter(
            restaurant=restaurant, method=cls.code, enabled=True,
        ).first()
        return cls(config=config)

    @abstractmethod
    def initiate(self, order, phone):
        """Anzisha malipo. Returns PaymentResult."""
        pass

    @abstractmethod
    def verify(self, reference):
        """Hakiki malipo kwa reference. Returns PaymentResult."""
        pass

    @abstractmethod
    def parse_webhook(self, payload, headers):
        """Chambua webhook kutoka provider. Returns (reference, status, raw_data)."""
        pass


class UnconfiguredAdapter(PaymentAdapter):
    """Kwa providers ambao hawajawekwa bado."""
    def initiate(self, order, phone):
        return PaymentResult(
            success=False,
            message=f"{self.name} haijawekwa. Mpangilio wa API unahitajika kwenye Mipangilio.",
        )

    def verify(self, reference):
        return PaymentResult(success=False, message="Provider haijawekwa.")

    def parse_webhook(self, payload, headers):
        return None, "UNKNOWN", payload