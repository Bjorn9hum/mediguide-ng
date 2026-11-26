"use strict";

const API_BASE =
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1"
        ? "http://127.0.0.1:8000/api"
        : "/api";

const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");
const symptomForm = document.getElementById("symptomForm");
const symptomsInput = document.getElementById("symptoms");
const characterCount = document.getElementById("characterCount");
const analyzeButton = document.getElementById("analyzeButton");
const guidanceResult = document.getElementById("guidanceResult");

const finderPanel = document.getElementById("finderPanel");
const finderTitle = document.getElementById("finderTitle");
const closeFinder = document.getElementById("closeFinder");
const locationForm = document.getElementById("locationForm");
const locationInput = document.getElementById("locationInput");
const useLocationButton = document.getElementById("useLocationButton");
const healthcareResults = document.getElementById("healthcareResults");

let selectedService = "hospital";

const SERVICE_NAMES = {
    hospital: "Hospitals and clinics",
    pharmacy: "Pharmacies",
    laboratory: "Medical laboratories",
    emergency: "Emergency care"
};

function setButtonLoading(button, loading, originalText) {
    button.disabled = loading;
    button.textContent = loading ? "Please wait..." : originalText;
}

function showMessage(element, message, type = "info") {
    element.hidden = false;
    element.replaceChildren();

    const paragraph = document.createElement("p");
    paragraph.textContent = message;

    if (type === "error") {
        paragraph.style.color = "#a33b36";
    }

    element.appendChild(paragraph);
}

function showGuidance(data) {
    guidanceResult.hidden = false;
    guidanceResult.replaceChildren();

    const heading = document.createElement("h4");
    heading.textContent = "Your health guidance";

    const content = document.createElement("p");

    const response =
        data.guidance ||
        data.response ||
        data.message ||
        data.explanation ||
        "No guidance was returned.";

    content.textContent =
        typeof response === "string"
            ? response
            : JSON.stringify(response, null, 2);

    const disclaimer = document.createElement("p");
    disclaimer.className = "result-disclaimer";
    disclaimer.textContent =
        "This is general information, not a medical diagnosis. " +
        "Please consult a qualified healthcare professional.";

    guidanceResult.append(heading, content, disclaimer);
}

function showHealthcareResults(data) {
    healthcareResults.replaceChildren();

    const facilities = Array.isArray(data)
        ? data
        : data.results || data.facilities || [];

    if (!facilities.length) {
        showMessage(
            healthcareResults,
            data.message || "No facilities were found. Try another location."
        );
        return;
    }

    facilities.forEach((facility) => {
        const card = document.createElement("article");
        card.className = "facility-card";

        const name = document.createElement("h4");
        name.textContent = facility.name || "Healthcare facility";

        const address = document.createElement("p");
        address.textContent =
            facility.address || facility.location || "Address unavailable";

        const meta = document.createElement("div");
        meta.className = "facility-meta";

        if (Number.isFinite(Number(facility.distance_km))) {
            const distance = document.createElement("span");
            distance.textContent =
                `${Number(facility.distance_km).toFixed(1)} km away`;
            meta.appendChild(distance);
        }

        if (facility.phone) {
            const phone = document.createElement("a");
            phone.href = `tel:${facility.phone}`;
            phone.textContent = "Call facility";
            meta.appendChild(phone);
        }

        if (facility.latitude && facility.longitude) {
            const map = document.createElement("a");
            map.href =
                `https://www.openstreetmap.org/?mlat=${encodeURIComponent(facility.latitude)}` +
                `&mlon=${encodeURIComponent(facility.longitude)}#map=16/` +
                `${encodeURIComponent(facility.latitude)}/` +
                `${encodeURIComponent(facility.longitude)}`;
            map.target = "_blank";
            map.rel = "noopener noreferrer";
            map.textContent = "View map";
            meta.appendChild(map);
        }

        card.append(name, address, meta);
        healthcareResults.appendChild(card);
    });
}

async function requestJSON(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            Accept: "application/json",
            ...(options.body ? { "Content-Type": "application/json" } : {}),
            ...options.headers
        }
    });

    let data;

    try {
        data = await response.json();
    } catch {
        throw new Error("The server returned an invalid response.");
    }

    if (!response.ok) {
        throw new Error(
            data.detail || data.message || "The request could not be completed."
        );
    }

    return data;
}

/* Mobile navigation */

menuToggle.addEventListener("click", () => {
    const isOpen = navLinks.classList.toggle("open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
});

navLinks.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
        navLinks.classList.remove("open");
        menuToggle.setAttribute("aria-expanded", "false");
    });
});

/* Character counter */

symptomsInput.addEventListener("input", () => {
    characterCount.textContent = `${symptomsInput.value.length} / 2000`;
});

/* AI guidance */

symptomForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const symptoms = symptomsInput.value.trim();

    if (symptoms.length < 5) {
        showMessage(
            guidanceResult,
            "Please provide a little more information.",
            "error"
        );
        return;
    }

    const originalText = "Get general guidance →";
    setButtonLoading(analyzeButton, true, originalText);
    showMessage(guidanceResult, "Preparing your request...");

    try {
        const data = await requestJSON(`${API_BASE}/guidance`, {
            method: "POST",
            body: JSON.stringify({ symptoms })
        });

        showGuidance(data);
    } catch (error) {
        showMessage(
            guidanceResult,
            error.message || "Unable to connect to the guidance service.",
            "error"
        );
    } finally {
        setButtonLoading(analyzeButton, false, originalText);
    }
});

/* Healthcare service selection */

document.querySelectorAll("[data-service]").forEach((button) => {
    button.addEventListener("click", () => {
        selectedService = button.dataset.service;

        finderTitle.textContent =
            `Find ${SERVICE_NAMES[selectedService] || "healthcare services"}`;

        finderPanel.classList.add("active");
        healthcareResults.replaceChildren();

        finderPanel.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    });
});

/* Close healthcare search */

closeFinder.addEventListener("click", () => {
    finderPanel.classList.remove("active");
});

/* Search healthcare facilities */

async function searchHealthcare(payload) {
    showMessage(healthcareResults, "Searching for healthcare facilities...");

    try {
        const data = await requestJSON(`${API_BASE}/healthcare-search`, {
            method: "POST",
            body: JSON.stringify({
                ...payload,
                service: selectedService
            })
        });

        showHealthcareResults(data);
    } catch (error) {
        showMessage(
            healthcareResults,
            error.message || "Unable to search healthcare facilities.",
            "error"
        );
    }
}

locationForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const location = locationInput.value.trim();

    if (location.length < 2) {
        showMessage(
            healthcareResults,
            "Enter a valid city, area or neighbourhood.",
            "error"
        );
        return;
    }

    await searchHealthcare({ location });
});

/* Current location */

useLocationButton.addEventListener("click", () => {
    if (!navigator.geolocation) {
        showMessage(
            healthcareResults,
            "Location services are not supported by this browser.",
            "error"
        );
        return;
    }

    useLocationButton.disabled = true;
    useLocationButton.textContent = "Getting your location...";

    navigator.geolocation.getCurrentPosition(
        async (position) => {
            try {
                await searchHealthcare({
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude
                });
            } finally {
                useLocationButton.disabled = false;
                useLocationButton.textContent = "⌖ Use my current location";
            }
        },
        (error) => {
            const messages = {
                1: "Location permission was denied. You can search by entering your area instead.",
                2: "Your location could not be determined. Try again or search by area.",
                3: "The location request timed out. Please try again."
            };

            showMessage(
                healthcareResults,
                messages[error.code] || "Unable to access your location.",
                "error"
            );

            useLocationButton.disabled = false;
            useLocationButton.textContent = "⌖ Use my current location";
        },
        {
            enableHighAccuracy: true,
            timeout: 15000,
            maximumAge: 300000
        }
    );
});
