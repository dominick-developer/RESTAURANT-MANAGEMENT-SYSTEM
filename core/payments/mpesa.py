from .base import PaymentAdapter, PaymentResult, UnconfiguredAdapter


class MpesaAdapter(UnconfiguredAdapter):
    code = "M_PESA"
    name = "M-Pesa (Vodacom)"

    def initiate(self, order, phone):
        if not self.config or not self.config.api_key:
            return super().initiate(order, phone)
        # TODO: real M-Pesa API call (Vodacom Daraja)
        return PaymentResult(
            success=False,
            message="M-Pesa API integration inakuja. Wasiliana na MDS kwa msaada.",
        )