document.getElementById("submit").addEventListener("click", async (e) => {
  const btn = e.target;
  const answers = {};

  // Collect every rule dropdown + line-number input, keyed like "4-6" (problem-line)
  document.querySelectorAll("select.rule").forEach(sel => {
    const key = sel.dataset.key;
    const refs = document.querySelector(`input.refs[data-key="${key}"]`).value;
    answers[key] = { rule: sel.value, refs: refs };
  });

  btn.disabled = true;
  try {
    const res = await fetch("/api/part2/grade", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answers })
    });
    const data = await res.json();

    for (const [key, ok] of Object.entries(data.results)) {
      const row = document.getElementById("row-" + key);
      row.classList.remove("correct", "wrong");
      row.classList.add(ok ? "correct" : "wrong");
    }
    document.getElementById("score").textContent =
      `Score: ${data.score} / ${data.total}`;
    document.getElementById("score").insertAdjacentHTML("beforeend",
      ' <a href="/result">See final results →</a>');
  } catch (err) {
    document.getElementById("score").textContent = "Something went wrong. Try again.";
  }
  btn.disabled = false;
});