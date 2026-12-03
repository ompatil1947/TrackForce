(function () {
  var slot = document.getElementById("validation-slot");
  if (!slot) return;

  var match = window.location.pathname.match(/\/tasks\/([^/]+)\/?$/);
  if (!match) return;
  var taskId = decodeURIComponent(match[1]);

  var CHECK_ORDER = [
    ["repo_version", "a. Repo Version Hash"],
    ["old_tests", "b. Baseline Project Tests"],
    ["new_tests_fail_early", "c. New Tests Fail Without Solution"],
    ["apply_patch", "d1. Apply solution.patch"],
    ["solution_passes", "d2. Solved Project Tests Pass"],
    ["stability", "e. 3x Fresh-Copy Stability"],
    ["required_functions", "f. Required Functions AST Check"]
  ];

  function escapeHtml(text) {
    return String(text == null ? "" : text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatCheckDetail(key, info) {
    if (!info) return "Not executed (stopped at earlier check)";
    if (key === "repo_version") {
      return info.ok
        ? "Matches " + String(info.hash || "").slice(0, 10)
        : "Mismatch: expected " + String(info.expected || "").slice(0, 10) + ", got " + String(info.actual || "").slice(0, 10);
    }
    if (key === "old_tests" || key === "solution_passes") {
      var detail = (info.passed || 0) + " passed, " + (info.failed || 0) + " failed, " + (info.errors || 0) + " errors";
      if (info.failed_tests && info.failed_tests.length) {
        detail += " (" + info.failed_tests.slice(0, 3).join(", ") + ")";
      }
      return detail;
    }
    if (key === "new_tests_fail_early") {
      if (info.ok) {
        return "Old passed: " + (info.old_passed || 0) + "; new failed/errored: " + ((info.new_failed || 0) + (info.new_errors || 0));
      }
      return "New tests did not all fail before patch";
    }
    if (key === "apply_patch") {
      return info.ok ? "Patch applied cleanly" : "git apply failed";
    }
    if (key === "stability") {
      if (info.ok && Array.isArray(info.passed_counts)) {
        return "3/3 runs consistent (" + info.passed_counts.join(", ") + " passed)";
      }
      return "Inconsistent across repeated runs";
    }
    if (key === "required_functions") {
      if (info.ok) {
        var reqs = Array.isArray(info.required) ? info.required : [];
        return "Verified " + reqs.length + " symbol(s): " + reqs.join(", ");
      }
      var missing = Array.isArray(info.missing) ? info.missing : [];
      return "Missing in AST: " + missing.join(", ");
    }
    return info.ok ? "Passed" : "Failed";
  }

  function renderUnvalidated() {
    slot.innerHTML =
      '<div class="card-header">' +
      '  <h2 class="card-title">Validation result</h2>' +
      '  <span class="badge badge-muted">Not validated yet</span>' +
      "</div>" +
      '<p class="text-muted" style="margin: 0;">' +
      '  No validation report found for <code>' + escapeHtml(taskId) + '</code>. Run <code>python validator.py --task tasks/raw/' + escapeHtml(taskId) + '</code> or click <strong>Re-validate all</strong> on <a href="/validation">/validation</a>.' +
      "</p>";
  }

  function renderReport(data) {
    var badgeClass = data.ok ? "badge-ok" : "badge-fail";
    var badgeLabel = data.ok ? "VERIFIED" : ("REJECTED: " + (data.stage || "failed"));
    var checks = data.checks || {};

    var rowsHtml = CHECK_ORDER.map(function (pair) {
      var key = pair[0];
      var label = pair[1];
      var info = checks[key];
      var statusBadge = '<span class="badge badge-muted">SKIPPED</span>';
      if (info) {
        statusBadge = info.ok
          ? '<span class="badge badge-ok">PASS</span>'
          : '<span class="badge badge-fail">FAIL</span>';
      }
      var detail = formatCheckDetail(key, info);
      return (
        "<tr>" +
        "  <td>" + escapeHtml(label) + "</td>" +
        "  <td>" + statusBadge + "</td>" +
        '  <td class="mono" style="font-size: 0.84rem;">' + escapeHtml(detail) + "</td>" +
        "</tr>"
      );
    }).join("");

    slot.innerHTML =
      '<div class="card-header">' +
      '  <h2 class="card-title">Validation result</h2>' +
      '  <div style="display: flex; gap: 0.5rem; align-items: center;">' +
      '    <span class="mono text-muted" style="font-size: 0.84rem;">' + escapeHtml(data.duration_s) + "s</span>" +
      '    <span class="badge ' + badgeClass + '">' + escapeHtml(badgeLabel) + "</span>" +
      "  </div>" +
      "</div>" +
      '<p style="margin: 0 0 0.9rem 0;"><strong>Summary:</strong> ' + escapeHtml(data.reason || "") + "</p>" +
      '<div class="table-wrap">' +
      '  <table class="table">' +
      "    <thead><tr><th>Check</th><th>Status</th><th>Detail</th></tr></thead>" +
      "    <tbody>" + rowsHtml + "</tbody>" +
      "  </table>" +
      "</div>";
  }

  fetch("/api/validation/" + encodeURIComponent(taskId), {
    headers: { "Accept": "application/json" }
  })
    .then(function (resp) {
      if (!resp.ok) {
        renderUnvalidated();
        return null;
      }
      return resp.json();
    })
    .then(function (data) {
      if (data && typeof data.ok === "boolean") {
        renderReport(data);
      }
    })
    .catch(function () {
      renderUnvalidated();
    });
})();
