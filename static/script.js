// Initialize on load
document.addEventListener("DOMContentLoaded", () => {
    generateMatrixInputs();
    renderPhysicsFields();
});

function openConceptsModal() {
    const modal = document.getElementById("concepts-modal");
    if (modal) modal.style.display = "block";
}

function closeConceptsModal() {
    const modal = document.getElementById("concepts-modal");
    if (modal) modal.style.display = "none";
}

function generateMatrixInputs() {
    const sizeElem = document.getElementById("matrix-size");
    const gridA = document.getElementById("matrix-a-grid");
    const gridB = document.getElementById("matrix-b-grid");

    if (!sizeElem || !gridA || !gridB) return;

    const size = parseInt(sizeElem.value);
    gridA.style.gridTemplateColumns = `repeat(${size}, 48px)`;
    gridB.style.gridTemplateColumns = `repeat(${size}, 48px)`;

    gridA.innerHTML = "";
    gridB.innerHTML = "";

    for (let i = 0; i < size * size; i++) {
        gridA.innerHTML += `<input type="number" class="cell-a" value="0">`;
        gridB.innerHTML += `<input type="number" class="cell-b" value="0">`;
    }
}

function getMatrixData(className) {
    const sizeElem = document.getElementById("matrix-size");
    if (!sizeElem) return [];
    
    const size = parseInt(sizeElem.value);
    const inputs = document.querySelectorAll(`.${className}`);
    let matrix = [];
    for (let i = 0; i < size; i++) {
        let row = [];
        for (let j = 0; j < size; j++) {
            row.push(parseFloat(inputs[i * size + j].value) || 0);
        }
        matrix.push(row);
    }
    return matrix;
}

async function computeMatrix(operation) {
    const matrixA = getMatrixData("cell-a");
    const matrixB = getMatrixData("cell-b");

    try {
        const response = await fetch("/api/matrix", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ operation, matrixA, matrixB })
        });

        const data = await response.json();
        const outputBox = document.getElementById("matrix-output");
        outputBox.classList.remove("hidden");

        if (data.success) {
            outputBox.innerText = "Result:\n" + JSON.stringify(data.result, null, 2);
        } else {
            outputBox.innerText = "Error: " + data.error;
        }
    } catch (e) {
        alert("Server communication failed. Please refresh.");
    }
}

function renderPhysicsFields() {
    const formulaElem = document.getElementById("physics-formula");
    const container = document.getElementById("physics-fields");

    if (!formulaElem || !container) return;

    const formula = formulaElem.value;
    container.innerHTML = "";

    if (formula === "velocity") {
        container.innerHTML = `
            <input type="number" id="u" placeholder="Initial Velocity (u) in m/s">
            <input type="number" id="a" placeholder="Acceleration (a) in m/s²">
            <input type="number" id="t" placeholder="Time (t) in s">`;
    } else if (formula === "kinetic_energy") {
        container.innerHTML = `
            <input type="number" id="m" placeholder="Mass (m) in kg">
            <input type="number" id="v" placeholder="Velocity (v) in m/s">`;
    } else if (formula === "bragg") {
        container.innerHTML = `
            <input type="number" id="d" placeholder="Lattice Spacing (d) in meters">
            <input type="number" id="theta" placeholder="Angle (θ) in degrees">
            <input type="number" id="n" placeholder="Order of reflection (n)" value="1">`;
    } else if (formula === "de_broglie") {
        container.innerHTML = `
            <input type="number" id="m" placeholder="Mass (m) in kg">
            <input type="number" id="v" placeholder="Velocity (v) in m/s">`;
    } else if (formula === "numerical_aperture") {
        container.innerHTML = `
            <input type="number" id="n1" step="0.01" placeholder="Core Refractive Index (n1) e.g. 1.50">
            <input type="number" id="n2" step="0.01" placeholder="Cladding Refractive Index (n2) e.g. 1.45">`;
    } else if (formula === "heisenberg") {
        container.innerHTML = `
            <input type="number" id="dx" placeholder="Uncertainty in Position (Δx) in meters">`;
    }
}

async function computePhysics() {
    const formulaElem = document.getElementById("physics-formula");
    if (!formulaElem) return;

    const formula = formulaElem.value;
    const inputs = {};
    document.querySelectorAll("#physics-fields input").forEach(input => {
        inputs[input.id] = input.value;
    });

    try {
        const response = await fetch("/api/physics", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ formula, inputs })
        });

        const data = await response.json();
        const outputBox = document.getElementById("physics-output");
        outputBox.classList.remove("hidden");

        if (data.success) {
            outputBox.innerText = data.result;
        } else {
            outputBox.innerText = "Error: " + data.error;
        }
    } catch (e) {
        alert("Server communication failed. Please refresh.");
    }
}

async function getAISuggestion() {
    const inputElem = document.getElementById("ai-input");
    if (!inputElem) return;
    
    const text = inputElem.value;
    if (!text) return;

    try {
        const response = await fetch("/api/suggest", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });

        const data = await response.json();
        const outputBox = document.getElementById("ai-output");
        outputBox.classList.remove("hidden");
        outputBox.innerHTML = `<strong>Suggested Formula:</strong> ${data.suggestion}<br><em>${data.reason}</em>`;
    } catch (e) {
        alert("Server communication failed. Please refresh.");
    }
}
