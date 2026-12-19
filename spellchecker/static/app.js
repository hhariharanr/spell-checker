/* Front end of the intelligent spell checker (plain JavaScript, no libraries). */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var state = { result: null, decisions: {}, selected: null, strategy: "combined" };

  var EXAMPLE = "I recieve the letter form my freind yesterday. Their going to the libary too study " +
    "for the exam. Dr Ramanujan deployed the model on Kubernetes using PyTorch. " +
    "She went to the bak to deposit her salary and bought a peace of cake.";

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /* decision per issue: {action: accepted|rejected|alternative|pending, chosen: word or null} */
  function initialDecisions(result) {
    var d = {};
    result.issues.forEach(function (i) {
      d[i.id] = i.status === "corrected"
        ? { action: "accepted", chosen: i.recommended }
        : { action: "pending", chosen: null };
    });
    return d;
  }

  function finalText() {
    var r = state.result, out = "", last = 0, html = "";
    r.issues.forEach(function (i) {
      var d = state.decisions[i.id];
      out += r.original.slice(last, i.start);
      html += esc(r.original.slice(last, i.start));
      if (d.chosen) { out += d.chosen; html += "<ins>" + esc(d.chosen) + "</ins>"; }
      else { out += i.word; html += esc(i.word); }
      last = i.end;
    });
    out += r.original.slice(last);
    html += esc(r.original.slice(last));
    return { text: out, html: html };
  }

  function renderMarked() {
    var r = state.result, html = "", last = 0;
    var spans = r.issues.map(function (i) { return { s: i.start, e: i.end, issue: i }; })
      .concat(r.retained.map(function (k) { return { s: k.start, e: k.end, kept: k }; }))
      .sort(function (a, b) { return a.s - b.s; });
    spans.forEach(function (sp) {
      html += esc(r.original.slice(last, sp.s));
      var word = esc(r.original.slice(sp.s, sp.e));
      if (sp.kept) {
        html += '<span class="kept" title="' + esc(sp.kept.reason) + '">' + word + "</span>";
      } else {
        var i = sp.issue, d = state.decisions[i.id];
        var cls = i.status !== "corrected" ? "uncertain" : (i.type === "non-word" ? "nonword" : "realword");
        if (d.action === "accepted" || d.action === "alternative") cls += " resolved-accepted";
        if (d.action === "rejected") cls += " resolved-rejected";
        if (state.selected === i.id) cls += " selected";
        html += '<mark class="' + cls + '" data-id="' + i.id + '" tabindex="0">' + word + "</mark>";
      }
      last = sp.e;
    });
    html += esc(r.original.slice(last));
    $("marked").innerHTML = html;
    $("count").textContent = r.issues.length + (r.issues.length === 1 ? " issue" : " issues");
  }

  function renderTexts() {
    var f = finalText();
    $("original").textContent = state.result.original;
    $("corrected").innerHTML = f.html;
    var n = Object.keys(state.decisions).filter(function (k) { return state.decisions[k].chosen; }).length;
    $("applied").textContent = n + " change" + (n === 1 ? "" : "s") + " applied";
  }

  function bar(v) { return '<span class="bar" style="width:' + Math.round(v * 40) + 'px"></span>' + v.toFixed(2); }

  function renderDetail() {
    var body = $("detail-body");
    if (state.selected === null) { body.innerHTML = '<p class="hint">No word selected.</p>'; return; }
    var i = state.result.issues[state.selected], d = state.decisions[i.id];
    var typeText = i.type === "non-word" ? "Non-word error" : "Real-word (context) error";
    var conf = i.explanations.combined.confidence || "none";
    var h = '<p class="headline">' + typeText + ": <b>" + esc(i.word) + "</b>";
    if (i.recommended) {
      h += (i.status === "corrected" ? " &rarr; recommended <b>" : " &mdash; kept; suggestion <b>") + esc(i.recommended) + "</b>";
    } else { h += " &mdash; kept, no candidate found"; }
    h += ' <span class="badge ' + conf + '">' + conf + " confidence</span></p>";

    if (i.candidates.length) {
      h += '<div class="scroll"><table><tr><th>#</th><th>Candidate</th><th class="num">Spelling</th>' +
        '<th class="num">Sound</th><th class="num">Frequency</th><th class="num">Context</th>' +
        '<th class="num">Final score</th><th></th></tr>';
      i.candidates.forEach(function (c) {
        var chosen = d.chosen === c.display || (c.is_original && d.action === "rejected");
        h += '<tr class="' + (c.rank === 1 ? "best " : "") + (c.is_original ? "orig" : "") + '">' +
          "<td>" + c.rank + "</td><td><b>" + esc(c.display) + "</b>" +
          (c.is_original ? " <small>(as typed)</small>" : "") + "</td>" +
          '<td class="num">' + c.scores.lexical.toFixed(2) + "</td>" +
          '<td class="num">' + c.scores.phonetic.toFixed(2) + "</td>" +
          '<td class="num">' + c.scores.frequency.toFixed(2) + "</td>" +
          '<td class="num">' + c.scores.context.toFixed(2) + "</td>" +
          '<td class="num">' + bar(c.final) + "</td><td>" +
          (c.is_original ? "" : '<button class="small ' + (chosen ? "on" : "") + '" data-use="' + esc(c.display) +
            '">' + (chosen ? "Selected" : "Use") + "</button>") + "</td></tr>";
      });
      h += "</table></div>";
    }
    h += '<div class="row">';
    if (i.recommended) {
      h += '<button class="small ' + (d.action === "accepted" ? "on" : "") + '" data-act="accept">Accept ' + esc(i.recommended) + "</button>";
    }
    h += '<button class="small danger ' + (d.action === "rejected" ? "on" : "") + '" data-act="reject">Reject (keep ' + esc(i.word) + ")</button>";
    if (i.type === "non-word") h += '<button class="small" data-act="dict">Add to dictionary</button>';
    h += "</div>";

    h += "<h3>Explanation</h3><div class='tabs'>" +
      '<button class="small ' + (state.strategy === "combined" ? "on" : "") + '" data-strategy="combined">Spelling + context</button>' +
      '<button class="small ' + (state.strategy === "lexical" ? "on" : "") + '" data-strategy="lexical">Spelling only</button></div>';
    h += '<ul class="explain">' + i.explanations[state.strategy].points.map(function (p) {
      var k = p.indexOf(":");
      return "<li>" + (k > 0 && k < 40 ? "<b>" + esc(p.slice(0, k + 1)) + "</b>" + esc(p.slice(k + 1)) : esc(p)) + "</li>";
    }).join("") + "</ul>";
    body.innerHTML = h;
  }

  function renderSummary() {
    var h = "<tr><th>Word</th><th>Type</th><th>Decision</th><th>Recommended</th><th>Candidates (final ranking score)</th><th>Your choice</th></tr>";
    state.result.issues.forEach(function (i) {
      var d = state.decisions[i.id];
      var choice = { accepted: "accepted", alternative: "alternative: " + d.chosen, rejected: "rejected", pending: "not decided (original kept)" }[d.action];
      h += "<tr><td><b>" + esc(i.word) + "</b></td><td>" + i.type + "</td><td>" +
        (i.status === "corrected" ? "corrected" : "kept (" + i.status + ")") + "</td><td>" + esc(i.recommended || "-") + "</td><td>" +
        i.candidates.slice(0, 5).map(function (c) { return esc(c.display) + " (" + c.final.toFixed(3) + ")"; }).join(", ") +
        "</td><td>" + esc(choice) + "</td></tr>";
    });
    if (!state.result.issues.length) h += '<tr><td colspan="6">No spelling issues were detected.</td></tr>';
    $("summary").innerHTML = h;
    $("meta").textContent = "Contextual model: " + state.result.context_model + ". Checked in " + state.result.seconds +
      " s. Conventional baseline output (dictionary + edit distance): " + state.result.baseline_corrected;
  }

  function renderAll() { renderMarked(); renderTexts(); renderDetail(); renderSummary(); }

  function post(url, payload) {
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || "Request failed"); return j; }); });
  }

  function check() {
    var text = $("input").value;
    if (!text.trim()) { setStatus("Please enter some text.", true); return; }
    $("check").disabled = true; setStatus("Checking ...");
    post("/api/check", { text: text }).then(function (res) {
      state.result = res; state.decisions = initialDecisions(res);
      state.selected = res.issues.length ? res.issues[0].id : null;
      $("results").hidden = false; $("final-status").textContent = "";
      setStatus("Done.");
      renderAll();
    }).catch(function (e) { setStatus(e.message, true); })
      .then(function () { $("check").disabled = false; });
  }

  function setStatus(msg, isError) { $("status").textContent = msg; $("status").className = "status" + (isError ? " error" : ""); }

  $("check").addEventListener("click", check);
  $("sample").addEventListener("click", function () { $("input").value = EXAMPLE; });
  $("clear").addEventListener("click", function () { $("input").value = ""; $("results").hidden = true; setStatus(""); });
  $("input").addEventListener("keydown", function (e) { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) check(); });

  $("marked").addEventListener("click", function (e) {
    var m = e.target.closest("mark"); if (!m) return;
    state.selected = Number(m.dataset.id); renderMarked(); renderDetail();
  });
  $("marked").addEventListener("keydown", function (e) {
    if (e.key === "Enter" && e.target.tagName === "MARK") e.target.click();
  });

  $("detail-body").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    var i = state.result.issues[state.selected];
    if (b.dataset.strategy) { state.strategy = b.dataset.strategy; renderDetail(); return; }
    if (b.dataset.use) {
      state.decisions[i.id] = b.dataset.use === i.recommended
        ? { action: "accepted", chosen: i.recommended } : { action: "alternative", chosen: b.dataset.use };
    } else if (b.dataset.act === "accept") {
      state.decisions[i.id] = { action: "accepted", chosen: i.recommended };
    } else if (b.dataset.act === "reject") {
      state.decisions[i.id] = { action: "rejected", chosen: null };
    } else if (b.dataset.act === "dict") {
      state.decisions[i.id] = { action: "rejected", chosen: null };
      post("/api/dictionary", { word: i.word }).then(function () {
        $("final-status").textContent = "'" + i.word + "' added to the dictionary; it will not be flagged again.";
      }).catch(function (err) { $("final-status").textContent = err.message; });
    }
    renderAll();
  });

  $("finalize").addEventListener("click", function () {
    var r = state.result;
    var decisions = r.issues.map(function (i) {
      var d = state.decisions[i.id];
      return { word: i.word, type: i.type, status: i.status, recommended: i.recommended, action: d.action, chosen: d.chosen };
    });
    post("/api/finalize", { original: r.original, final_text: finalText().text, decisions: decisions })
      .then(function () { $("final-status").textContent = "Final text confirmed, printed in the terminal and saved as feedback."; })
      .catch(function (e) { $("final-status").textContent = e.message; });
  });

  $("copy").addEventListener("click", function () {
    var t = finalText().text;
    if (navigator.clipboard) navigator.clipboard.writeText(t);
    $("final-status").textContent = "Copied.";
  });
})();
