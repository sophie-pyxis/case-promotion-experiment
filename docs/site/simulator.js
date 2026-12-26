// The simulator: from seven premises to a decision, a sample size and a risk.
// Called by docs/index.html after page.js; tests/test_simulator.py calls answer() through node.
// It returns numbers from answer(), and show() writes them on the page.
//   sliders -> answer(premises, table) -> show() -> verdict, causes, price

// The fixed premises, equal to World in src/promotion/market.py and to plan.toml.
const FIXED = { price: 40, spread: 0.5, shape: 1, windows: 4, minimum: 0.25, followUp: 28 };

// Pure on purpose: same input, same output, so Python can check it.
function answer(p, table) {
  // Share of the price that serving an order costs.
  const cost = 1 - p.margin;
  // List-price money per advertiser in one window of 14 days.
  const volume = p.baseline * FIXED.price;
  // Margin on orders that exist only because of the discount.
  const extra = volume * p.lift * (1 - p.discount - cost);
  // Discount given on orders that would have come anyway.
  const given = -volume * p.discount;
  // Full margin that is missing later, because the order was moved forward.
  const borrowed = -volume * p.lift * p.borrowed * p.margin;
  // What the discount really does.
  const total = extra + given + borrowed;
  // What the sales chart shows.
  const revenue = volume * ((1 + p.lift) * (1 - p.discount) - 1);
  // Second moment of the personal order rate (gamma distribution).
  const rateSquare = p.baseline ** 2 * (1 + 1 / FIXED.shape);
  // Second moment of the personal price (lognormal distribution).
  const priceSquare = FIXED.price ** 2 * Math.exp(FIXED.spread ** 2);
  // Variance of 28-day margin at full price: two windows, plus the noise of counting.
  const variance = p.margin ** 2 * (priceSquare * (4 * rateSquare + 2 * p.baseline) - (2 * volume) ** 2);
  // Number of windows in the past.
  const w = FIXED.windows;
  // Variance of the past margin, with the same reasoning.
  const past = p.margin ** 2 * (priceSquare * (w ** 2 * rateSquare + w * p.baseline) - (w * volume) ** 2);
  // Past and future share the person.
  const shared = p.margin ** 2 * (priceSquare * 2 * w * rateSquare - 2 * w * volume ** 2);
  // Variance that is left when the past is known (CUPED).
  const noise = variance - shared ** 2 / past;
  // The row of the table for this number of looks: error, extra sample, and needed drift.
  const [, careless, inflation, drift] = table[p.looks - 1];
  // Distance between the truth and the smallest useful gain.
  const distance = Math.abs(total - FIXED.minimum);
  // Advertisers per arm; no sample can separate two equal numbers.
  const perArm = distance < 1e-9 ? Infinity : Math.ceil((2 * drift ** 2 * noise) / distance ** 2);
  // Days in which people enter, in whole weeks, plus the wait for the last one.
  const days = Math.ceil(Math.ceil((2 * perArm) / p.traffic) / 7) * 7 + FIXED.followUp;
  // Everything that the page shows.
  return { extra, given, borrowed, total, revenue, perArm, days, careless, inflation };
}

// Node loads this file for the test and has no page.
if (typeof module !== "undefined") module.exports = { answer };

// The part below needs the page.
if (typeof document !== "undefined") {
  // A block keeps these names away from other scripts.
  (() => {
    // Rows of looks, error, extra sample and drift, written by Python.
    const table = JSON.parse(document.getElementById("looks-table").textContent);
    // The sliders in page order.
    const sliders = [...document.querySelectorAll("#premises input")];
    // Sliders in percent become shares; the others stay as they are.
    const shares = new Set(["baseline", "discount", "lift", "margin", "borrowed"]);
    // Units beside each number, so nobody has to guess.
    const units = { baseline: " orders", discount: "%", lift: "%", margin: "%", borrowed: "%", traffic: " a day", looks: "" };
    // Money with its sign, because a loss must be visible.
    const money = (x) => `${x < 0 ? "\u2212" : "+"}${Math.abs(x).toFixed(2)}`;
    // Large numbers need separators to be read.
    const count = (x) => (Number.isFinite(x) ? x.toLocaleString("en-GB") : "no sample is enough");
    // textContent keeps every value as text, never as HTML.
    const fill = (id, rows) => {
      // The body of one of the two tables.
      const body = document.getElementById(id);
      // Old rows go away first.
      body.replaceChildren();
      // One row per fact.
      for (const [name, value] of rows) {
        // The row is built by the browser, so nothing can break out of it.
        const row = body.insertRow();
        // What the number means.
        row.insertCell().textContent = name;
        // The number itself.
        row.insertCell().textContent = value;
      }
    };
    // Runs once at the start and after every change.
    const show = () => {
      // The premises in the units of answer().
      const p = {};
      // Read every slider once.
      for (const slider of sliders) {
        // Input values are texts.
        const value = Number(slider.value);
        // Percent to share where needed.
        p[slider.id] = shares.has(slider.id) ? value / 100 : value;
        // The words beside the slider.
        const shown = value.toLocaleString("en-GB") + units[slider.id];
        // The output element sits in the same label.
        slider.parentElement.querySelector("output").textContent = shown;
        // Screen readers get the unit as well.
        slider.setAttribute("aria-valuetext", shown);
      }
      // All numbers in one call.
      const a = answer(p, table);
      // The two readings of the same discount.
      const chart = a.revenue > 0, worth = a.total > FIXED.minimum;
      // Four cases, each with its own lesson.
      const lesson = chart && !worth ? "The sales chart says launch. Margin says keep full price: this is the trap."
        // Both agree on yes.
        : chart ? "Both agree: launch. Compare the two sizes before you promise a result."
        // Rare: a cheap product with a very high margin.
        : worth ? "The sales chart says no, but margin says launch."
        // Both agree on no.
        : "Both agree: keep full price.";
      // The answer comes before the numbers.
      document.getElementById("verdict").textContent = lesson;
      // The reasons, in the order in which the money moves.
      fill("causes", [
        // The number that people celebrate.
        ["Revenue on the sales chart", money(a.revenue)],
        // The only good news.
        ["Margin on extra orders", money(a.extra)],
        // Cannibalisation: a gift to existing demand.
        ["Discount given to orders that would come anyway", money(a.given)],
        // Pull-forward: sales borrowed from later.
        ["Margin missing in the weeks after", money(a.borrowed)],
        // The number that decides.
        ["Margin that is left", money(a.total)],
      ]);
      // What the knowledge costs.
      fill("price", [
        // Sample size for this truth.
        ["Advertisers per arm", count(a.perArm)],
        // Calendar time, which managers ask first.
        ["Length of the test", Number.isFinite(a.days) ? `${count(a.days)} days` : "no end"],
        // The danger of peeking.
        ["False finding if every look uses the 95% limit", `${(a.careless * 100).toFixed(1)}%`],
        // The remedy holds it at the promised level.
        ["False finding with the planned limits", "5.0%"],
        // The remedy is cheap.
        ["Extra advertisers that the planned limits need", `${((a.inflation - 1) * 100).toFixed(1)}%`],
      ]);
    };
    // One listener on the form catches mouse, touch and keyboard.
    document.getElementById("premises").addEventListener("input", show);
    // Show the first answer without a click.
    show();
  })();
}
