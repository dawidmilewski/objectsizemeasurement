import { useEffect } from "react";

const THRESHOLD_PCT = 90;

export default function DetailsModal({ object, isOpen, onClose }) {
  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [isOpen, onClose]);

  const isQuad = object?.metoda === "czworokat";

  return (
    <aside className={`details-drawer ${isOpen ? "open" : ""}`} aria-hidden={!isOpen}>
      <div className="details-drawer-inner">
        {object && (
          <>
            <div className="modal-header">
              <h2>Szczegóły — Obiekt {object.displayIndex}</h2>
              <button className="btn-icon" onClick={onClose} title="Zamknij (Esc)">
                ✕
              </button>
            </div>

            <div className="details-section">
              <h3>Pole powierzchni</h3>
              <ul className="details-metrics">
                <li>
                  <span>Pole obiektu</span>
                  <strong>{object.pole_powierzchni_cm2.toFixed(2)} cm²</strong>
                </li>
              </ul>
              <p className="details-hint">
                Obliczone na podstawie rzeczywistego obrysu obiektu (uwzględnia
                zaokrąglenia i wklęsłości kształtu).
              </p>
            </div>

            <div className="details-section details-divider">
              <h3>Klasyfikacja kształtu</h3>
              <div className="method-card">
                <strong>
                  {isQuad
                    ? "Obiekt prostokątny"
                    : "Obiekt nieregularny lub zaokrąglony"}
                </strong>
                <span>
                  {isQuad
                    ? "Metoda pomiaru: approxPolyDP (czworokąt wpisany)"
                    : "Metoda pomiaru: minAreaRect (prostokąt opisany)"}
                </span>
              </div>
              <ul className="details-metrics">
                <li>
                  <span>Stosunek pól (czworokąt / otoczka)</span>
                  <strong>{object.stosunek_pol_proc.toFixed(1)}%</strong>
                </li>
              </ul>
              <p className="details-hint">
                {isQuad
                  ? `Czworokąt wpisany pokrywa ${object.stosunek_pol_proc.toFixed(1)}% pola otoczki wypukłej (≥ ${THRESHOLD_PCT}%), dlatego wymiary wyznaczono metodą approxPolyDP.`
                  : `Czworokąt wpisany pokrywa ${object.stosunek_pol_proc.toFixed(1)}% pola otoczki wypukłej (< ${THRESHOLD_PCT}%), dlatego wymiary wyznaczono metodą minAreaRect.`}
              </p>
            </div>
          </>
        )}
      </div>
    </aside>
  );
}