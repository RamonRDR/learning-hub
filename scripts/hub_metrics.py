"""Shared projection of validated registry inventory."""
def hub_metrics(data):
    guides = data["guides"]
    return (len(guides), sum(g["inventory"]["modules"] for g in guides),
            sum(g["inventory"]["entries"] for g in guides),
            len(data["supported_locales"]))
