const demoAgreements = [
  {
    title: "Arabic split demo",
    text: "اتفقنا مع أحمد على 800 ريال للصيانة الآن و 150 ريال شهرياً لعقد الدعم.",
  },
  {
    title: "English one-time demo",
    text: "Customer agreed to pay SAR 950 today for AC repair and testing.",
  },
  {
    title: "English recurring demo",
    text: "Maha agreed to subscribe to a monthly design retainer for SAR 600 per month starting this week.",
  },
];

const state = {
  extracted: null,
  decision: null,
  health: null,
};

const els = {
  demoButtons: document.getElementById("demo-buttons"),
  agreementText: document.getElementById("agreement-text"),
  analyzeButton: document.getElementById("analyze-button"),
  reviewPanel: document.getElementById("review-panel"),
  resultsPanel: document.getElementById("results-panel"),
  errorPanel: document.getElementById("error-panel"),
  whyFlow: document.getElementById("why-flow"),
  customerName: document.getElementById("customer-name"),
  customerPhone: document.getElementById("customer-phone"),
  customerEmail: document.getElementById("customer-email"),
  currency: document.getElementById("currency"),
  installmentsRequested: document.getElementById("installments-requested"),
  confidence: document.getElementById("confidence"),
  oneTimeItems: document.getElementById("one-time-items"),
  recurringItems: document.getElementById("recurring-items"),
  evidenceList: document.getElementById("evidence-list"),
  missingFieldsList: document.getElementById("missing-fields-list"),
  generateButton: document.getElementById("generate-button"),
  dryRun: document.getElementById("dry-run"),
  resultSummary: document.getElementById("result-summary"),
  generatedLinks: document.getElementById("generated-links"),
  previewActions: document.getElementById("preview-actions"),
  groqStatus: document.getElementById("groq-status"),
  streamStatus: document.getElementById("stream-status"),
};

function renderDemoButtons() {
  demoAgreements.forEach((demo) => {
    const button = document.createElement("button");
    button.className = "secondary";
    button.textContent = demo.title;
    button.addEventListener("click", () => {
      els.agreementText.value = demo.text;
    });
    els.demoButtons.appendChild(button);
  });
}

function showError(message) {
  els.errorPanel.hidden = false;
  els.errorPanel.textContent = message;
}

function clearError() {
  els.errorPanel.hidden = true;
  els.errorPanel.textContent = "";
}

function updateBadge(element, text, className) {
  element.textContent = text;
  element.className = `badge ${className}`;
}

async function loadHealth() {
  const response = await fetch("/health");
  const data = await response.json();
  state.health = data;
  updateBadge(
    els.groqStatus,
    data.groq_configured ? "Groq ready" : "Groq missing",
    data.groq_configured ? "ok" : "warn",
  );
  updateBadge(
    els.streamStatus,
    data.stream_configured ? "Stream ready" : "Stream preview only",
    data.stream_configured ? "ok" : "warn",
  );
  if (!data.stream_configured) {
    els.dryRun.checked = true;
  }
}

function renderList(target, values, emptyText) {
  target.innerHTML = "";
  if (!values.length) {
    const item = document.createElement("li");
    item.textContent = emptyText;
    target.appendChild(item);
    return;
  }
  values.forEach((value) => {
    const item = document.createElement("li");
    item.textContent = value;
    target.appendChild(item);
  });
}

function itemCard(type, item, index) {
  const isRecurring = type === "recurring_items";
  const wrapper = document.createElement("div");
  wrapper.className = "item-card";
  wrapper.innerHTML = `
    <div class="item-grid">
      <label class="field-block">
        <span>Name</span>
        <input data-field="name" value="${item.name ?? ""}" />
      </label>
      <label class="field-block">
        <span>Amount</span>
        <input data-field="amount" type="number" min="0" step="0.01" value="${item.amount ?? ""}" />
      </label>
      ${
        isRecurring
          ? `<label class="field-block">
               <span>Interval unit</span>
               <input data-field="interval_unit" value="${item.interval_unit ?? ""}" />
             </label>
             <label class="field-block">
               <span>Interval count</span>
               <input data-field="interval_count" type="number" min="1" step="1" value="${item.interval_count ?? 1}" />
             </label>`
          : ""
      }
    </div>
    <button type="button" class="secondary delete-item">Remove</button>
  `;

  wrapper.querySelectorAll("input").forEach((input) => {
    input.addEventListener("input", (event) => {
      const field = event.target.dataset.field;
      const value = event.target.type === "number" ? Number(event.target.value) : event.target.value;
      state.extracted[type][index][field] = value;
    });
  });

  wrapper.querySelector(".delete-item").addEventListener("click", () => {
    state.extracted[type].splice(index, 1);
    renderReview();
  });

  return wrapper;
}

function renderItems() {
  els.oneTimeItems.innerHTML = "";
  state.extracted.one_time_items.forEach((item, index) => {
    els.oneTimeItems.appendChild(itemCard("one_time_items", item, index));
  });

  els.recurringItems.innerHTML = "";
  state.extracted.recurring_items.forEach((item, index) => {
    els.recurringItems.appendChild(itemCard("recurring_items", item, index));
  });
}

function renderReview() {
  els.reviewPanel.hidden = false;
  els.resultsPanel.hidden = true;
  els.customerName.value = state.extracted.customer.name ?? "";
  els.customerPhone.value = state.extracted.customer.phone ?? "";
  els.customerEmail.value = state.extracted.customer.email ?? "";
  els.currency.value = state.extracted.currency;
  els.installmentsRequested.checked = state.extracted.installments_requested;
  els.confidence.value = state.extracted.confidence;
  els.whyFlow.textContent = `Why this flow? ${state.decision.reasons.join(" ")}`;
  renderItems();
  renderList(els.evidenceList, state.extracted.evidence, "No evidence lines returned.");
  renderList(els.missingFieldsList, state.extracted.missing_fields, "No missing fields.");
}

function attachReviewHandlers() {
  els.customerName.addEventListener("input", (event) => {
    state.extracted.customer.name = event.target.value || null;
  });
  els.customerPhone.addEventListener("input", (event) => {
    state.extracted.customer.phone = event.target.value || null;
  });
  els.customerEmail.addEventListener("input", (event) => {
    state.extracted.customer.email = event.target.value || null;
  });
  els.currency.addEventListener("input", (event) => {
    state.extracted.currency = event.target.value || "SAR";
  });
  els.installmentsRequested.addEventListener("change", (event) => {
    state.extracted.installments_requested = event.target.checked;
  });
  els.confidence.addEventListener("input", (event) => {
    state.extracted.confidence = Number(event.target.value);
  });

  document.querySelectorAll("[data-add-item]").forEach((button) => {
    button.addEventListener("click", () => {
      const target = button.dataset.addItem;
      if (target === "one_time_items") {
        state.extracted.one_time_items.push({ name: "", amount: 0 });
      } else {
        state.extracted.recurring_items.push({
          name: "",
          amount: 0,
          interval_unit: "month",
          interval_count: 1,
        });
      }
      renderReview();
    });
  });
}

function renderResults(data) {
  els.resultsPanel.hidden = false;
  els.resultSummary.innerHTML = `
    <p><strong>Flow:</strong> ${data.flow_type}</p>
    <p><strong>Mode:</strong> ${data.dry_run ? "Dry run preview" : "Live Stream generation"}</p>
    <p><strong>Customer binding:</strong> ${data.customer_binding_used ? "Used" : "Not used"}</p>
    ${
      data.warnings.length
        ? `<p><strong>Warnings:</strong> ${data.warnings.join(" ")}</p>`
        : ""
    }
  `;

  els.generatedLinks.innerHTML = "";
  if (!data.generated_links.length) {
    const card = document.createElement("article");
    card.className = "link-card";
    card.innerHTML = "<h3>No live links returned</h3><p>Dry run mode only shows preview actions.</p>";
    els.generatedLinks.appendChild(card);
  } else {
    data.generated_links.forEach((link) => {
      const card = document.createElement("article");
      card.className = "link-card";
      card.innerHTML = `
        <h3>${link.label}</h3>
        <p><strong>Type:</strong> ${link.type}</p>
        <p><strong>Payment link ID:</strong> ${link.payment_link_id ?? "Pending"}</p>
        <p><strong>Product IDs:</strong> ${link.product_ids.join(", ") || "None"}</p>
        ${
          link.url
            ? `<p><a href="${link.url}" target="_blank" rel="noreferrer">${link.url}</a></p>`
            : "<p>URL not returned in preview mode.</p>"
        }
      `;
      els.generatedLinks.appendChild(card);
    });
  }

  els.previewActions.innerHTML = "";
  data.preview_actions.forEach((action) => {
    const card = document.createElement("article");
    card.className = "preview-card";
    card.innerHTML = `
      <h4>${action.label}</h4>
      <p>${action.method} ${action.path}</p>
      <pre>${JSON.stringify(action.payload, null, 2)}</pre>
    `;
    els.previewActions.appendChild(card);
  });
}

async function analyzeAgreement() {
  clearError();
  const agreementText = els.agreementText.value.trim();
  if (!agreementText) {
    showError("Paste an agreement first.");
    return;
  }

  els.analyzeButton.disabled = true;
  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ agreement_text: agreementText }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail?.message || data.detail || "Analyze failed.");
    }
    state.extracted = data.extracted;
    state.decision = data.decision;
    renderReview();
  } catch (error) {
    showError(error.message);
  } finally {
    els.analyzeButton.disabled = false;
  }
}

async function generateLinks() {
  clearError();
  if (!state.extracted || !state.decision) {
    showError("Run analysis first.");
    return;
  }

  els.generateButton.disabled = true;
  try {
    const response = await fetch("/decide", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ extracted: state.extracted }),
    });
    const decision = await response.json();
    if (!response.ok) {
      throw new Error(decision.detail || "Could not recompute the billing flow.");
    }
    state.decision = decision;
    els.whyFlow.textContent = `Why this flow? ${decision.reasons.join(" ")}`;

    const generateResponse = await fetch("/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        extracted: state.extracted,
        decision,
        dry_run: els.dryRun.checked,
      }),
    });

    const payload = await generateResponse.json();
    if (!generateResponse.ok) {
      const detail = payload.detail || {};
      renderResults({
        dry_run: true,
        executed: false,
        flow_type: decision.flow_type,
        customer_binding_used: false,
        generated_links: [],
        preview_actions: detail.preview_actions || [],
        warnings: [detail.message || "Generation failed."],
      });
      throw new Error(detail.message || "Generation failed.");
    }

    renderResults(payload);
  } catch (error) {
    showError(error.message);
  } finally {
    els.generateButton.disabled = false;
  }
}

renderDemoButtons();
attachReviewHandlers();
els.analyzeButton.addEventListener("click", analyzeAgreement);
els.generateButton.addEventListener("click", generateLinks);
loadHealth().catch((error) => showError(error.message));
