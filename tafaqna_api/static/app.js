(function () {
  const e = React.createElement;
  const useState = React.useState;

  const defaultRoom = {
    id: "room-demo-001",
    creator_name: "Noor Studio",
    brand_name: "Luna Beauty",
    brief: "Luna Beauty is commissioning Noor Studio for a summer launch content package.",
    deliverables: [
      { title: "1 reel", due: "Kickoff now, reel by next Friday, stories within two days of approval." },
      { title: "3 story frames", due: "Kickoff now, reel by next Friday, stories within two days of approval." },
      { title: "14-day paid usage", due: "Kickoff now, reel by next Friday, stories within two days of approval." }
    ],
    timeline: "Kickoff now, reel by next Friday, stories within two days of approval.",
    payment_status: "pending",
    messages: [
      { sender: "Luna Beauty", body: "We need 1 reel and 3 story frames for our summer launch." },
      { sender: "Noor Studio", body: "I can deliver the reel by next Friday and the stories two days later." },
      { sender: "Luna Beauty", body: "Budget is 3,000 SAR with 1,500 SAR upfront and 1,500 SAR after approval." }
    ],
    milestones: [
      { label: "Deposit", amount: 1500, status: "pending" },
      { label: "Final delivery", amount: 1500, status: "pending" }
    ],
    total_amount: 3000,
    currency: "SAR"
  };

  const defaultExtraction = {
    deliverables: ["1 reel", "3 story frames", "14-day paid usage"],
    price_amount: 3000,
    price_currency: "SAR",
    price_label: "3,000 SAR",
    timeline: "Kickoff now, reel by next Friday, stories within two days of approval."
  };

  const simpleExample = "2 posts and 3 stories for 2000 SAR";

  const englishExample = [
    "Brand: We need 1 reel and 3 story frames for our summer launch.",
    "Creator: I can deliver the reel by next Friday and the stories two days later.",
    "Brand: Budget is 3,000 SAR with 1,500 SAR upfront and 1,500 SAR after approval.",
    "Creator: Sounds good, include 14-day paid usage and one revision."
  ].join("\n");

  const arabicExample = [
    "\u0627\u0644\u0639\u0644\u0627\u0645\u0629 \u0627\u0644\u062a\u062c\u0627\u0631\u064a\u0629: \u0646\u062d\u062a\u0627\u062c \u0631\u064a\u0644 \u0648\u0627\u062d\u062f \u06483 \u0633\u062a\u0648\u0631\u064a\u0627\u062a \u0644\u062d\u0645\u0644\u0629 \u0627\u0644\u0635\u064a\u0641.",
    "\u0635\u0627\u0646\u0639 \u0627\u0644\u0645\u062d\u062a\u0648\u0649: \u0623\u0642\u062f\u0631 \u0623\u0633\u0644\u0645 \u0627\u0644\u0631\u064a\u0644 \u0642\u0628\u0644 \u0627\u0644\u062c\u0645\u0639\u0629 \u0627\u0644\u0642\u0627\u062f\u0645\u0629 \u0648\u0627\u0644\u0633\u062a\u0648\u0631\u064a\u0627\u062a \u0628\u0639\u062f\u0647\u0627 \u0628\u064a\u0648\u0645\u064a\u0646.",
    "\u0627\u0644\u0639\u0644\u0627\u0645\u0629 \u0627\u0644\u062a\u062c\u0627\u0631\u064a\u0629: \u0627\u0644\u0645\u064a\u0632\u0627\u0646\u064a\u0629 4000 SAR\u060c \u0646\u062f\u0641\u0639 2000 \u0645\u0642\u062f\u0645 \u06482000 \u0628\u0639\u062f \u0627\u0644\u0645\u0648\u0627\u0641\u0642\u0629.",
    "\u0635\u0627\u0646\u0639 \u0627\u0644\u0645\u062d\u062a\u0648\u0649: \u0645\u0646\u0627\u0633\u0628\u060c \u064a\u0634\u0645\u0644 \u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u0645\u062f\u0641\u0648\u0639 \u0644\u0645\u062f\u0629 14 \u064a\u0648\u0645 \u0648\u062a\u0639\u062f\u064a\u0644 \u0648\u0627\u062d\u062f."
  ].join("\n");

  function money(amount, currency) {
    return new Intl.NumberFormat("en", {
      style: "currency",
      currency: currency || "SAR",
      maximumFractionDigits: 0
    }).format(amount);
  }

  function statusPill(status) {
    return e("span", { className: "status-pill " + status }, status);
  }

  function statCard(label, value, accent) {
    return e(
      "div",
      { className: "rounded-3xl border border-white/70 bg-white/80 p-5 shadow-panel" },
      e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, label),
      e("p", { className: "mt-3 text-2xl font-semibold " + accent }, value)
    );
  }

  function App() {
    const [conversation, setConversation] = useState(simpleExample);
    const [room, setRoom] = useState(defaultRoom);
    const [extraction, setExtraction] = useState(defaultExtraction);
    const [loading, setLoading] = useState(false);
    const [paying, setPaying] = useState(false);
    const [streamMeta, setStreamMeta] = useState(null);
    const [error, setError] = useState("");

    async function extractDeal() {
      setLoading(true);
      setError("");
      setStreamMeta(null);
      try {
        const response = await fetch("/api/demo/analyze", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ conversation: conversation })
        });
        if (!response.ok) {
          throw new Error("Failed to analyze conversation.");
        }
        const payload = await response.json();
        setRoom(payload.room);
        setExtraction(payload.extraction);
      } catch (err) {
        setError(err.message || "Unexpected error");
      } finally {
        setLoading(false);
      }
    }

    async function simulatePayment() {
      setPaying(true);
      setError("");
      try {
        const response = await fetch("/api/demo/pay", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ room: room })
        });
        if (!response.ok) {
          throw new Error("Failed to simulate payment.");
        }
        const payload = await response.json();
        setRoom(payload.room);
        setStreamMeta(payload);
      } catch (err) {
        setError(err.message || "Unexpected error");
      } finally {
        setPaying(false);
      }
    }

    return e(
      "main",
      { className: "mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8" },
      e(
        "section",
        { className: "grid-sheen overflow-hidden rounded-[2rem] border border-white/60 bg-white/80 shadow-panel" },
        e(
          "div",
          { className: "relative grid gap-8 p-6 lg:grid-cols-[1.05fr_0.95fr] lg:p-10" },
          e(
            "div",
            { className: "relative z-10" },
            e("p", { className: "text-xs uppercase tracking-[0.35em] text-ember" }, "Demo Flow"),
            e("h1", { className: "mt-4 max-w-xl text-4xl font-semibold leading-tight sm:text-5xl" }, "Convert raw text into structured deal data."),
            e("p", { className: "mt-4 max-w-2xl text-base leading-7 text-slate-600" }, "Paste a short creator brief or a messy negotiation. The demo extracts deliverables, price, and timeline first, then maps that output into a deal room and payment milestones."),
            e(
              "div",
              { className: "mt-6 flex flex-wrap gap-3" },
              e("button", {
                className: "rounded-full bg-ink px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800",
                onClick: function () { setConversation(simpleExample); }
              }, "Load Simple input"),
              e("button", {
                className: "rounded-full border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-700 transition hover:border-slate-400",
                onClick: function () { setConversation(englishExample); }
              }, "Load English sample"),
              e("button", {
                className: "rounded-full border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-700 transition hover:border-slate-400",
                onClick: function () { setConversation(arabicExample); }
              }, "Load Arabic sample")
            ),
            e(
              "div",
              { className: "mt-8 rounded-[1.75rem] bg-ink p-4 text-white sm:p-6" },
              e("div", { className: "flex items-center justify-between gap-4" },
                e("p", { className: "text-sm uppercase tracking-[0.3em] text-slate-400" }, "Raw Input"),
                statusPill(room.payment_status)
              ),
              e("textarea", {
                className: "mt-4 h-72 w-full resize-none rounded-[1.25rem] border border-white/10 bg-white/5 p-4 text-sm leading-7 text-white outline-none ring-0 placeholder:text-slate-400",
                value: conversation,
                dir: "auto",
                placeholder: "Paste raw deal text like: 2 posts and 3 stories for 2000 SAR",
                onChange: function (event) { setConversation(event.target.value); }
              }),
              e(
                "div",
                { className: "mt-4 flex flex-col gap-3 sm:flex-row" },
                e("button", {
                  className: "rounded-full bg-sand px-5 py-3 text-sm font-semibold text-ink transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-70",
                  onClick: extractDeal,
                  disabled: loading || !conversation.trim()
                }, loading ? "Extracting..." : "Extract Structure"),
                e("button", {
                  className: "rounded-full border border-white/20 px-5 py-3 text-sm font-semibold text-white transition hover:border-white/40 disabled:cursor-not-allowed disabled:opacity-40",
                  onClick: simulatePayment,
                  disabled: paying
                }, paying ? "Sending payment..." : "Simulate Stream Payment")
              ),
              error ? e("p", { className: "mt-4 text-sm text-amber-300" }, error) : null
            )
          ),
          e(
            "div",
            { className: "relative z-10 grid gap-4" },
            statCard("Route", "/demo", "text-ink"),
            statCard("Extracted Price", extraction.price_label, "text-tide"),
            statCard("Deal Value", money(room.total_amount, room.currency), "text-ember")
          )
        )
      ),
      renderStructuredOutput(extraction),
      renderDealRoom(room, streamMeta),
      e("footer", { className: "px-2 py-8 text-sm text-slate-500" }, "Arabic-ready demo copy is included. AI extraction and Stream updates are mocked for the local flow.")
    );
  }

  function renderStructuredOutput(extraction) {
    return e(
      "section",
      { className: "mt-6 rounded-[2rem] border border-white/70 bg-white/90 p-6 shadow-panel" },
      e("div", { className: "flex flex-wrap items-start justify-between gap-4" },
        e("div", null,
          e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, "Structured Output"),
          e("h2", { className: "mt-3 text-3xl font-semibold" }, "Mock AI extraction"),
          e("p", { className: "mt-2 text-slate-600" }, "The extracted fields below are built directly from the pasted input.")
        ),
        e("span", { className: "status-pill pending" }, "extracted")
      ),
      e("div", { className: "mt-6 grid gap-4 lg:grid-cols-3" },
        e(
          "div",
          { className: "rounded-[1.5rem] border border-slate-200 bg-slate-50 p-4" },
          e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, "Deliverables"),
          e("div", { className: "mt-3 grid gap-2" },
            extraction.deliverables.map(function (item, index) {
              return e(
                "div",
                { key: "extract-deliverable-" + index, className: "rounded-2xl bg-white px-3 py-2 text-sm text-slate-700 shadow-sm" },
                item
              );
            })
          )
        ),
        e(
          "div",
          { className: "rounded-[1.5rem] border border-slate-200 bg-slate-50 p-4" },
          e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, "Price"),
          e("p", { className: "mt-3 text-3xl font-semibold text-slate-900" }, extraction.price_label),
          e("p", { className: "mt-2 text-sm text-slate-600" }, "Currency: " + extraction.price_currency)
        ),
        e(
          "div",
          { className: "rounded-[1.5rem] border border-slate-200 bg-slate-50 p-4" },
          e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, "Timeline"),
          e("p", { className: "mt-3 text-sm leading-7 text-slate-700" }, extraction.timeline)
        )
      )
    );
  }

  function renderDealRoom(room, streamMeta) {
    return e(
      "section",
      { className: "mt-6 grid gap-6 lg:grid-cols-[1.15fr_0.85fr]" },
      e(
        "div",
        { className: "rounded-[2rem] border border-white/70 bg-white/90 p-6 shadow-panel" },
        e("div", { className: "flex flex-wrap items-start justify-between gap-4" },
          e("div", null,
            e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, room.id),
            e("h2", { className: "mt-3 text-3xl font-semibold" }, room.brief),
            e("p", { className: "mt-2 text-slate-600" }, room.creator_name + " x " + room.brand_name)
          ),
          statusPill(room.payment_status)
        ),
        e("div", { className: "mt-6 grid gap-4 sm:grid-cols-3" },
          statCard("Total", money(room.total_amount, room.currency), "text-ink"),
          statCard("Timeline", room.timeline, "text-tide"),
          statCard("Milestones", String(room.milestones.length), "text-ember")
        ),
        e("div", { className: "mt-8" },
          e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, "Deliverables"),
          e("div", { className: "mt-4 grid gap-3" },
            room.deliverables.map(function (item, index) {
              return e(
                "div",
                { key: "deliverable-" + index, className: "rounded-[1.5rem] border border-slate-200 bg-slate-50 p-4" },
                e("p", { className: "font-medium text-slate-900" }, item.title),
                e("p", { className: "mt-2 text-sm text-slate-600" }, item.due)
              );
            })
          )
        )
      ),
      e(
        "div",
        { className: "grid gap-6" },
        e(
          "div",
          { className: "rounded-[2rem] border border-white/70 bg-white/90 p-6 shadow-panel" },
          e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, "Payment Milestones"),
          e("div", { className: "mt-4 grid gap-3" },
            room.milestones.map(function (milestone, index) {
              return e(
                "div",
                { key: "milestone-" + index, className: "rounded-[1.5rem] border border-slate-200 p-4" },
                e("div", { className: "flex items-center justify-between gap-4" },
                  e("p", { className: "font-medium text-slate-900" }, milestone.label),
                  statusPill(milestone.status)
                ),
                e("p", { className: "mt-2 text-sm text-slate-600" }, money(milestone.amount, room.currency))
              );
            })
          ),
          streamMeta ? e(
            "div",
            { className: "mt-5 rounded-[1.5rem] bg-mist p-4 text-sm text-slate-700" },
            e("p", { className: "font-semibold text-slate-900" }, "Mock Stream status: " + streamMeta.stream_status),
            e("p", { className: "mt-1" }, "Reference: " + streamMeta.stream_reference)
          ) : null
        ),
        e(
          "div",
          { className: "rounded-[2rem] border border-white/70 bg-white/90 p-6 shadow-panel" },
          e("p", { className: "text-xs uppercase tracking-[0.3em] text-slate-500" }, "Conversation Log"),
          e("div", { className: "mt-4 grid gap-3" },
            room.messages.map(function (message, index) {
              return e(
                "div",
                { key: "message-" + index, className: "rounded-[1.5rem] bg-slate-50 p-4" },
                e("p", { className: "text-sm font-semibold text-slate-900" }, message.sender),
                e("p", { className: "mt-2 text-sm leading-6 text-slate-600", dir: "auto" }, message.body)
              );
            })
          )
        )
      )
    );
  }

  ReactDOM.createRoot(document.getElementById("root")).render(e(App));
})();
