# -*- coding: utf-8 -*-
"""O ângulo da carta em texto. Sem QGIS, para o teste do CLI."""


def formatAngle(angle: float, seconds: bool = False) -> str:
    """Writes the angle in degrees and minutes, or also in seconds, rounded to the last unit.

    O arredondamento é no total de minutos (ou de segundos), e por isso 59,6' vira o
    grau seguinte, e nunca 60'. O sinal vai à frente, também entre -1° e 0°.
    """
    total = int(abs(angle) * (3600 if seconds else 60) + 0.5)
    sign = "-" if angle < 0 and total else ""
    if seconds:
        minutes, secs = divmod(total, 60)
        return f"{sign}{minutes // 60}° {minutes % 60:02d}' {secs:02d}\""
    return f"{sign}{total // 60}° {total % 60}'"
