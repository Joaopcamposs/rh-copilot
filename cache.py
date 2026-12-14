_cache = {}


def get_cached_resposta(key: str):
    return _cache.get(key)


def set_cached_resposta(key: str, value: str):
    _cache[key] = value
