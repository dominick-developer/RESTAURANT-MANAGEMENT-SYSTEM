from .mpesa import MpesaAdapter
from .airtel import AirtelAdapter
from .mixx import MixxAdapter
from .halopesa import HaloPesaAdapter


REGISTRY = {
    "M_PESA": MpesaAdapter,
    "AIRTEL": AirtelAdapter,
    "MIXX": MixxAdapter,
    "HALOPESA": HaloPesaAdapter,
}


def get_adapter(method, restaurant):
    """Return adapter instance for a given method, or None if not found."""
    cls = REGISTRY.get(method)
    if not cls:
        return None
    return cls.from_restaurant(restaurant)


def get_enabled_methods(restaurant):
    """Return list of methods enabled for a restaurant."""
    from ..models import PaymentProviderConfig
    return list(
        PaymentProviderConfig.objects
        .filter(restaurant=restaurant, enabled=True)
        .values_list("method", flat=True)
    )