function addNewItemRow(name = "", length = "", width = "", height = "", weight = "", qty = 1) {
    const tbody = document.getElementById("itemsTableBody");
    const tr = document.createElement("tr");
    tr.className = "item-row";
    tr.innerHTML = `
        <td><input type="text" class="input-field item-name" placeholder="Item name / SKU" value="${name}" required></td>
        <td><input type="number" step="0.1" min="0.1" class="input-field item-length" value="${length}" placeholder="L" required></td>
        <td><input type="number" step="0.1" min="0.1" class="input-field item-width" value="${width}" placeholder="W" required></td>
        <td><input type="number" step="0.1" min="0.1" class="input-field item-height" value="${height}" placeholder="H" required></td>
        <td><input type="number" step="0.01" min="0.01" class="input-field item-weight" value="${weight}" placeholder="Weight" required></td>
        <td><input type="number" min="1" class="input-field item-qty" value="${qty}" required></td>
        <td><button type="button" class="btn-icon text-danger" onclick="removeRow(this)" title="Remove item">&times;</button></td>
    `;
    tbody.appendChild(tr);
}

function removeRow(btn) {
    const tbody = document.getElementById("itemsTableBody");
    if (tbody.children.length > 1) {
        btn.closest("tr").remove();
    } else {
        alert("Order must contain at least one item row.");
    }
}

function addCatalogProduct(sku, name, length, width, height, weight) {
    addNewItemRow(name, length, width, height, weight, 1);
}

async function handleFormSubmit(event) {
    event.preventDefault();
    hideError();

    const rows = document.querySelectorAll(".item-row");
    const items = [];

    for (let idx = 0; idx < rows.length; idx++) {
        const row = rows[idx];
        const name = row.querySelector(".item-name").value.trim();
        const length = parseFloat(row.querySelector(".item-length").value);
        const width = parseFloat(row.querySelector(".item-width").value);
        const height = parseFloat(row.querySelector(".item-height").value);
        const weight = parseFloat(row.querySelector(".item-weight").value);
        const quantity = parseInt(row.querySelector(".item-qty").value, 10);

        if (!name || isNaN(length) || isNaN(width) || isNaN(height) || isNaN(weight) || isNaN(quantity)) {
            showError(`Please fill in all fields correctly for item row #${idx + 1}.`);
            return;
        }

        if (length <= 0 || width <= 0 || height <= 0 || weight <= 0) {
            showError(`Dimensions and weight for item row #${idx + 1} must be greater than 0.`);
            return;
        }

        if (quantity < 1) {
            showError(`Quantity for item row #${idx + 1} must be at least 1.`);
            return;
        }

        items.push({ name, length, width, height, weight, quantity });
    }

    // Toggle Loading state
    const submitBtn = document.getElementById("submitBtn");
    submitBtn.disabled = true;

    try {
        const response = await fetch("/api/boxes/recommend/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ items }),
        });

        const data = await response.json();

        if (!response.ok) {
            showError(data.error || "An error occurred while calculating recommendation.");
            return;
        }

        renderResult(data);
    } catch (err) {
        showError("Network error: Could not reach the recommendation API.");
        console.error(err);
    } finally {
        submitBtn.disabled = false;
    }
}

function renderResult(data) {
    document.getElementById("placeholderState").classList.add("hidden");
    const successCard = document.getElementById("successState");
    const dangerCard = document.getElementById("unpackableState");
    const evalSection = document.getElementById("evaluationsSection");

    if (data.status === "SUCCESS") {
        dangerCard.classList.add("hidden");
        successCard.classList.remove("hidden");

        const box = data.recommended_box;
        document.getElementById("boxTitle").innerText = box.name;
        document.getElementById("boxCode").innerText = `Code: ${box.code}`;
        document.getElementById("boxCost").innerText = `$${parseFloat(box.cost).toFixed(2)}`;
        document.getElementById("spaceEfficiency").innerText = `${box.space_efficiency_pct.toFixed(1)}%`;
        document.getElementById("boxDims").innerText = `${box.dimensions_cm.internal_length} × ${box.dimensions_cm.internal_width} × ${box.dimensions_cm.internal_height} cm`;
        document.getElementById("boxCapacity").innerText = `${box.max_weight_capacity_kg} kg`;

        document.getElementById("explanationText").innerText = data.message;
        document.getElementById("summaryWeight").innerText = `${data.order_summary.total_weight_kg} kg`;
        document.getElementById("summaryVolume").innerText = `${data.order_summary.total_volume_cm3.toLocaleString()} cm³`;

    } else {
        successCard.classList.add("hidden");
        dangerCard.classList.remove("hidden");

        document.getElementById("unpackableMessage").innerText = data.message;
        document.getElementById("unpackableWeight").innerText = `${data.order_summary.total_weight_kg} kg`;
        document.getElementById("unpackableVolume").innerText = `${data.order_summary.total_volume_cm3.toLocaleString()} cm³`;
    }

    // Render Candidate Evaluations Table
    if (data.evaluations && data.evaluations.length > 0) {
        evalSection.classList.remove("hidden");
        const tbody = document.getElementById("evaluationsTableBody");
        tbody.innerHTML = "";

        data.evaluations.forEach(ev => {
            const tr = document.createElement("tr");
            const statusTag = ev.is_eligible 
                ? `<span class="status-tag tag-pass">QUALIFIED</span>`
                : `<span class="status-tag tag-fail">REJECTED</span>`;
            
            const rationale = ev.is_eligible 
                ? `Fits order (${ev.packing_efficiency_pct.toFixed(1)}% efficiency, ${ev.wasted_volume_cm3} cm³ wasted)`
                : ev.rejection_reason;

            tr.innerHTML = `
                <td><strong>${ev.box_code}</strong></td>
                <td>${statusTag}</td>
                <td>${rationale}</td>
            `;
            tbody.appendChild(tr);
        });
    }
}

function showError(msg) {
    const errorAlert = document.getElementById("errorAlert");
    document.getElementById("errorMessage").innerText = msg;
    errorAlert.classList.remove("hidden");
}

function hideError() {
    document.getElementById("errorAlert").classList.add("hidden");
}
