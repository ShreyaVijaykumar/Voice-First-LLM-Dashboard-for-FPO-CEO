const vegetableSelect = document.getElementById("vegetableSelect");
const micButton = document.getElementById("micButton");
const resultsDiv = document.getElementById("results");
let priceChart;

// Load vegetable list from backend (local database unique commodities)
async function loadVegetables() {
    try {
        const res = await fetch("http://127.0.0.1:8000/prices/commodities"); // endpoint returns unique vegetables
        const data = await res.json();
        data.forEach(veg => {
            const option = document.createElement("option");
            option.value = veg;
            option.text = veg;
            vegetableSelect.appendChild(option);
        });
    } catch (err) {
        console.error("Failed to load vegetables:", err);
    }
}

// Fetch last 5 days price data
async function fetchPriceHistory(commodity) {
    const apiKey = "YOUR_GOVT_API_KEY"; // replace with actual API key
    const state = "NCT of Delhi";
    const district = "Delhi";

    try {
        const res = await fetch(`http://127.0.0.1:8000/prices/prices/history?commodity=${encodeURIComponent(commodity)}&state=${encodeURIComponent(state)}&district=${encodeURIComponent(district)}&api_key=${apiKey}`);
        const data = await res.json();
        return data;
    } catch (err) {
        console.error("Failed to fetch price history:", err);
        return [];
    }
}

// Draw chart using Chart.js
function drawChart(data) {
    const labels = data.map(d => d.date);
    const localPrices = data.map(d => d.local_price);
    const govtPrices = data.map(d => d.govt_price);

    const ctx = document.getElementById("priceChart").getContext("2d");

    if (priceChart) priceChart.destroy(); // destroy old chart

    priceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels.reverse(),
            datasets: [
                {
                    label: 'Local Price (per kg)',
                    data: localPrices.reverse(),
                    borderColor: 'blue',
                    backgroundColor: 'rgba(0,0,255,0.1)',
                    fill: true
                },
                {
                    label: 'Govt Price (per kg)',
                    data: govtPrices.reverse(),
                    borderColor: 'green',
                    backgroundColor: 'rgba(0,255,0,0.1)',
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const idx = context.dataIndex;
                            const diff = data[idx].difference;
                            const status = data[idx].status;
                            if(diff != null){
                                const sign = status === "profit" ? "+" : "-";
                                return `${context.dataset.label}: ${context.parsed.y} (${sign}${diff}, ${data[idx].percentage}%)`;
                            }
                            return `${context.dataset.label}: ${context.parsed.y}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: false
                }
            }
        }
    });
}

// Handle vegetable selection
vegetableSelect.addEventListener("change", async () => {
    const commodity = vegetableSelect.value;
    if(!commodity) return;

    const data = await fetchPriceHistory(commodity);
    drawChart(data);
});

// Live mic ASR using browser SpeechRecognition
micButton.addEventListener("click", () => {
    if (!('webkitSpeechRecognition' in window)) {
        alert("Your browser does not support live speech recognition!");
        return;
    }

    const recognition = new webkitSpeechRecognition();
    recognition.lang = "hi-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.start();

    recognition.onresult = async (event) => {
        const transcript = event.results[0][0].transcript;
        resultsDiv.innerHTML = `<b>Spoken:</b> ${transcript}`;
        
        // Optionally send to backend for intent processing
        try {
            const formData = new FormData();
            const blob = new Blob([new Uint8Array([].map(() => 0))]); // placeholder
            formData.append("file", blob, "voice.wav");
            const res = await fetch("http://127.0.0.1:8000/voice/process", {
                method: "POST",
                body: formData
            });
            const json = await res.json();
            console.log("Intent:", json.intent);
        } catch (err) {
            console.error("ASR backend failed:", err);
        }
    };

    recognition.onerror = (event) => {
        console.error("Speech recognition error", event);
    };
});

// Init
loadVegetables();
