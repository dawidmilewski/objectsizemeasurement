import cv2
import numpy as np
from core_math import przelicz_punkty, oblicz_dlugosc_boku


def oblicz_wymiary_obiektu(H, kontur_px, H_inv=None, prog_decyzyjny=0.90):
    # Surowy kontur w cm
    kontur_cm = przelicz_punkty(H, kontur_px.reshape(-1, 2))
    kontur_pole_cm2 = float(cv2.contourArea(np.float32(kontur_cm)))

    # Otoczka wypukła (convexHull)
    hull_px = cv2.convexHull(kontur_px)
    hull_cm = przelicz_punkty(H, hull_px.reshape(-1, 2))
    hull_pole_cm2 = float(cv2.contourArea(np.float32(hull_cm)))

    # Metoda minAreaRect — minimalny obrócony prostokąt opisany
    minrect_box = cv2.minAreaRect(np.float32(hull_cm))
    minrect_cm = cv2.boxPoints(minrect_box)
    (_, _), (minrect_bok_a, minrect_bok_b), _ = minrect_box
    minrect_dl_cm = float(max(minrect_bok_a, minrect_bok_b))
    minrect_szer_cm = float(min(minrect_bok_a, minrect_bok_b))

    # Metoda approxPolyDP — uproszczony czworokąt wpisany w otoczke
    obwod_hull_cm = cv2.arcLength(np.float32(hull_cm), True)
    approx_cm = None
    approx_znaleziono = False

    for eps in np.linspace(0.005, 0.3, 300):
        kandydat = cv2.approxPolyDP(np.float32(hull_cm), eps * obwod_hull_cm, True)
        if len(kandydat) == 4:
            approx_cm = kandydat.reshape(4, 2)
            approx_znaleziono = True
            break

    # Jeśli pętla nie znalazła czworokąta, używamy narożników z minAreaRect
    if approx_cm is None:
        approx_cm = minrect_cm

    p0, p1, p2, p3 = approx_cm
    approx_boki_cm = [
        oblicz_dlugosc_boku(p0, p1),
        oblicz_dlugosc_boku(p1, p2),
        oblicz_dlugosc_boku(p2, p3),
        oblicz_dlugosc_boku(p3, p0),
    ]
    approx_wym_a = (approx_boki_cm[0] + approx_boki_cm[2]) / 2.0
    approx_wym_b = (approx_boki_cm[1] + approx_boki_cm[3]) / 2.0
    approx_dl_cm = float(max(approx_wym_a, approx_wym_b))
    approx_szer_cm = float(min(approx_wym_a, approx_wym_b))
    approx_pole_cm2 = float(cv2.contourArea(np.float32(approx_cm)))

    # Reguła decyzyjna (domyślnie próg 90% = 0.90)
    stosunek_pol = (approx_pole_cm2 / hull_pole_cm2) if hull_pole_cm2 > 0 else 0.0

    if hull_pole_cm2 > 0 and stosunek_pol >= prog_decyzyjny:
        dlugosc_cm = approx_dl_cm
        szerokosc_cm = approx_szer_cm
        metoda_pomiaru = "czworokat"  
    else:
        dlugosc_cm = minrect_dl_cm
        szerokosc_cm = minrect_szer_cm
        metoda_pomiaru = "minAreaRect"   

    # Rzutowanie odwrotne na piksele (pod nakładkę SVG w przeglądarce)
    if H_inv is None:
        H_inv = np.linalg.inv(H)
    minrect_px = przelicz_punkty(H_inv, minrect_cm)
    approx_px = przelicz_punkty(H_inv, approx_cm)

    return {
        # 1. Surowy kontur
        "kontur_px": kontur_px,
        "kontur_cm": kontur_cm,
        "kontur_pole_cm2": kontur_pole_cm2,

        # 2. Otoczka wypukła
        "hull_px": hull_px,
        "hull_cm": hull_cm,
        "hull_pole_cm2": hull_pole_cm2,

        # 3. czworokąt aproksymowany (approxPolyDP)
        "approx_px": approx_px,
        "approx_cm": approx_cm,
        "approx_boki_cm": approx_boki_cm,
        "approx_dl_cm": approx_dl_cm,
        "approx_szer_cm": approx_szer_cm,
        "approx_pole_cm2": approx_pole_cm2,
        "approx_znaleziono": approx_znaleziono,

        # 4. prostokąt opisany (minAreaRect)
        "minrect_px": minrect_px,
        "minrect_cm": minrect_cm,
        "minrect_dl_cm": minrect_dl_cm,
        "minrect_szer_cm": minrect_szer_cm,

        # Wynik koncowy
        "stosunek_pol": stosunek_pol,
        "dlugosc_cm": dlugosc_cm,
        "szerokosc_cm": szerokosc_cm,
        "metoda": metoda_pomiaru,
    }