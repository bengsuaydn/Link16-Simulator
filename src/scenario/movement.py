import math


def move_along_route(position, route, speed, seconds):
    """Rotadaki noktalara doğru ilerler, yeni konumu döndürür."""
    remaining = speed * seconds / 3600  # bu sürede gidilecek km
    while route and remaining > 0:
        distance = math.dist(position, route[0])
        if distance <= remaining:
            position = route.pop(0)  # noktaya vardı
            remaining -= distance
        else:
            ratio = remaining / distance
            x, y = position
            target_x, target_y = route[0]
            position = (x + (target_x - x) * ratio, y + (target_y - y) * ratio)
            remaining = 0
    return position